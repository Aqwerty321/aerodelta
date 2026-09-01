import { useEffect, useMemo, useState } from 'react';
import type { TabProps } from './OverviewTab';
import { C, domChannel, evMarks } from '../lib/charts';
import Panel from '../components/Panel';
import LineChart from '../components/LineChart';

interface CouplingData {
  bound_c: number[];
  contraction: { channel: string[]; lipschitz_state: number[]; retained_rate_frac: number[]; certified: boolean };
  whiteness: { cht_rms_before: number; cht_rms_after: number; cht_bias_before: number; cht_bias_after: number; chi2_before: number; chi2_after: number; cusum_drift: number };
  no_masking: { fault_peak_cht_c: number; max_correction_c: number; bound_cht_c: number; fault_preserved_frac: number };
  note: string;
}

export default function TwinTab({ data, frame }: TabProps) {
  const s = data.series;
  const dom = domChannel(data);
  const d = data.meta.dominant;
  const resid = useMemo(
    () => dom.obs.map((v, i) => +(v - dom.mirror[i]).toFixed(2)),
    [dom],
  );

  return (
    <div className="page scroll-y">
      <Panel
        title={`${dom.label} · observed vs healthy twin`}
        right={
          <div className="chart__legend">
            <span className="legend-item"><span className="legend-swatch" style={{ background: dom.color }} /> observed</span>
            <span className="legend-item"><span className="legend-swatch" style={{ background: C.mirror }} /> healthy twin</span>
          </div>
        }
      >
        <LineChart
          t={s.t}
          cur={frame}
          height={230}
          unit={dom.unit}
          series={[
            { key: 'obs', label: 'obs', color: dom.color, values: dom.obs, width: 1.6 },
            { key: 'mir', label: 'twin', color: C.mirror, values: dom.mirror, width: 1.6 },
          ]}
          hlines={d === 'cht' ? [{ y: dom.redline, color: C.redline, label: 'REDLINE' }] : []}
          markers={evMarks(data.meta)}
        />
      </Panel>

      <div className="row row--2" style={{ marginTop: 14 }}>
        <Panel title={`${dom.label} residual · observed − twin`}>
          <LineChart
            t={s.t}
            cur={frame}
            height={168}
            unit="Δ"
            series={[{ key: 'r', label: 'residual', color: C.detect, values: resid, width: 1.5 }]}
            hlines={[{ y: 0, color: '#3a4048' }]}
            markers={evMarks(data.meta)}
          />
        </Panel>
        <Panel title="Whitened innovation ‖z‖">
          <LineChart
            t={s.t}
            cur={frame}
            height={168}
            series={[{ key: 'z', label: 'z', color: C.z, values: s.z_norm, width: 1.4 }]}
            hlines={[{ y: 3, color: '#565d65', label: '3σ' }]}
            markers={evMarks(data.meta)}
          />
        </Panel>
      </div>

      <div style={{ marginTop: 14 }}>
        <Panel
          title="Per-cylinder CHT · analytical redundancy"
          right={<span className="tag">{(s.cht_cyl?.length ?? 4)}-cyl · median-rejected</span>}
        >
          <LineChart
            t={s.t}
            cur={frame}
            height={168}
            unit="°C"
            series={(s.cht_cyl?.length ? s.cht_cyl : [s.cht1, s.cht2, s.cht3, s.cht4]).map((v, i) => ({
              key: 'c' + i,
              label: 'CHT' + (i + 1),
              color: i === data.meta.sensor_channel ? '#d1685e' : ['#8fb2c6', '#7f9bbf', '#9aa1a8', '#5f6b74', '#a8b0b8', '#6b7883'][i % 6],
              values: v,
              width: i === data.meta.sensor_channel ? 1.9 : 1.1,
            }))}
            markers={evMarks(data.meta)}
          />
        </Panel>
      </div>

      <div className="row row--3" style={{ marginTop: 14 }}>
        <Panel title="Exhaust gas temp">
          <LineChart t={s.t} cur={frame} height={150} unit="°C" series={[{ key: 'egt', label: 'egt', color: C.egt, values: s.egt_obs, width: 1.4 }]} />
        </Panel>
        <Panel title="Oil temperature">
          <LineChart t={s.t} cur={frame} height={150} unit="°C" series={[{ key: 'oil', label: 'oil', color: C.oil, values: s.oil_obs, width: 1.4 }]} />
        </Panel>
        <Panel title="Crank speed">
          <LineChart t={s.t} cur={frame} height={150} unit="rpm" series={[{ key: 'rpm', label: 'rpm', color: C.rpm, values: s.rpm, width: 1.4 }]} />
        </Panel>
      </div>

      <div style={{ marginTop: 14 }}>
        <CouplingPanel />
      </div>
    </div>
  );
}

function CouplingPanel() {
  const [c, setC] = useState<CouplingData | null>(null);
  useEffect(() => {
    fetch('coupling.json').then((r) => r.json()).then(setC).catch(() => setC(null));
  }, []);
  if (!c) return null;
  const ch = c.contraction;
  const w = c.whiteness;
  const nm = c.no_masking;
  return (
    <Panel
      title="Certified neural coupling · bounded UDE augmentation"
      right={<span className="tag" style={{ color: ch.certified ? C.iso : C.detect }}>{ch.certified ? 'contraction certified' : 'uncertified'}</span>}
    >
      <div className="row row--3">
        <div className="stack couple-cell">
          <span className="label">Contraction preserved</span>
          <div className="mono" style={{ fontSize: 13, color: C.iso }}>L_g &lt; 1 on every channel</div>
          {ch.channel.map((name, i) => (
            <div key={name} className="between" style={{ fontSize: 11.5 }}>
              <span className="faint">{name.toUpperCase()} · L {ch.lipschitz_state[i].toFixed(2)}</span>
              <span className="mono">{Math.round(ch.retained_rate_frac[i] * 100)}% rate kept</span>
            </div>
          ))}
        </div>
        <div className="stack couple-cell">
          <span className="label">Whiten the model gap</span>
          <div className="between" style={{ fontSize: 12 }}><span className="faint">CHT residual RMS</span><span className="mono">{w.cht_rms_before} → {w.cht_rms_after}°C</span></div>
          <div className="between" style={{ fontSize: 12 }}><span className="faint">residual bias</span><span className="mono">{w.cht_bias_before} → {w.cht_bias_after}°C</span></div>
          <div className="between" style={{ fontSize: 12 }}><span className="faint">detector ‖z‖²</span><span className="mono" style={{ color: C.iso }}>{w.chi2_before} → {w.chi2_after}</span></div>
          <div className="faint" style={{ fontSize: 10.5 }}>back under the CUSUM drift floor of {w.cusum_drift}</div>
        </div>
        <div className="stack couple-cell">
          <span className="label">Cannot hide a fault</span>
          <div className="between" style={{ fontSize: 12 }}><span className="faint">authority bound</span><span className="mono">±{nm.bound_cht_c}°C</span></div>
          <div className="between" style={{ fontSize: 12 }}><span className="faint">max correction</span><span className="mono">{nm.max_correction_c}°C</span></div>
          <div className="between" style={{ fontSize: 12 }}><span className="faint">fault residual peak</span><span className="mono">{nm.fault_peak_cht_c}°C</span></div>
          <div className="mono" style={{ fontSize: 13, color: C.iso }}>{Math.round(nm.fault_preserved_frac * 100)}% of the fault preserved</div>
        </div>
      </div>
      <p className="faint" style={{ fontSize: 11, marginTop: 12, marginBottom: 0, lineHeight: 1.5 }}>{c.note}</p>
    </Panel>
  );
}
