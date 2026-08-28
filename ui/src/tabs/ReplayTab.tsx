import { useMemo } from 'react';
import type { TabProps } from './OverviewTab';
import { C, domChannel, evMarks } from '../lib/charts';
import { mmss } from '../lib/format';
import Panel from '../components/Panel';
import LineChart from '../components/LineChart';
import { StatusDot } from '../components/Status';

export default function ReplayTab({ data, frame }: TabProps) {
  const s = data.series;
  const m = data.meta;
  const t0 = s.t[0];
  const dom = domChannel(data);
  const d = m.dominant;
  const resid = useMemo(() => dom.obs.map((v, i) => +(v - dom.mirror[i]).toFixed(2)), [dom]);

  const rows = [
    { t: m.detect_t, label: 'Anomaly detected', tone: C.detect },
    { t: m.iso_t, label: `Isolated · ${m.label.toLowerCase()}`, tone: C.iso },
    { t: m.eval_t, label: 'RUL checkpoint', tone: C.evalC },
    { t: m.redline_t, label: 'Redline exceedance', tone: C.redline },
  ].filter((r) => r.t != null);

  const rul = m.rul;
  const rulTxt = m.eligible && rul && !rul.suppressed ? `${mmss(rul.rul_p50 ?? 0)}` : 'event';

  return (
    <div className="page scroll-y">
      <div className="row row--sidebar">
        <div className="stack">
          <div className="row row--2">
            <Panel title={`${dom.label} · obs vs twin`}>
              <LineChart
                t={s.t} cur={frame} height={166} unit={dom.unit}
                series={[
                  { key: 'o', label: 'obs', color: dom.color, values: dom.obs, width: 1.5 },
                  { key: 'm', label: 'twin', color: C.mirror, values: dom.mirror, width: 1.5 },
                ]}
                hlines={d === 'cht' ? [{ y: dom.redline, color: C.redline, label: 'RL' }] : []}
                markers={evMarks(m)}
              />
            </Panel>
            <Panel title="Innovation ‖z‖">
              <LineChart
                t={s.t} cur={frame} height={166}
                series={[{ key: 'z', label: 'z', color: C.z, values: s.z_norm, width: 1.4 }]}
                hlines={[{ y: 3, color: '#565d65', label: '3σ' }]}
                markers={evMarks(m)}
              />
            </Panel>
          </div>
          <div className="row row--2">
            <Panel title="CUSUM">
              <LineChart
                t={s.t} cur={frame} height={166}
                series={[{ key: 'g', label: 'g', color: C.cusum, values: s.cusum, width: 1.4 }]}
                hlines={[{ y: m.cusum_fire, color: '#565d65', label: 'FIRE' }]}
                markers={evMarks(m)}
              />
            </Panel>
            <Panel title="Health index">
              <LineChart
                t={s.t} cur={frame} height={166} domain={[0.3, 1.05]}
                series={[
                  { key: 't', label: 'true', color: C.etaTrue, values: s.health_true, width: 1.5 },
                  { key: 'h', label: 'est', color: C.etaHat, values: s.health_idx, width: 1.3, dash: '4 3' },
                ]}
                hlines={m.h_fail != null ? [{ y: m.h_fail, color: '#565d65', label: 'EoL' }] : []}
              />
            </Panel>
          </div>
          <Panel title={`${dom.label} residual · observed − twin`}>
            <LineChart
              t={s.t} cur={frame} height={140} unit="Δ"
              series={[{ key: 'r', label: 'r', color: C.detect, values: resid, width: 1.4 }]}
              hlines={[{ y: 0, color: '#3a4048' }]}
              markers={evMarks(m)}
            />
          </Panel>
        </div>

        <div className="stack">
          <Panel title="Run manifest">
            <div className="stack" style={{ gap: 9 }}>
              <ManifestRow k="Scenario" v={m.label} />
              <ManifestRow k="Mission" v="Cruise · 18,000 ft" />
              <ManifestRow k="Frames" v={`${m.n} @ 1 Hz`} />
              <ManifestRow k="Twin" v="Grey-box · dual-path" />
              <ManifestRow k="Detector" v="Innovation + CUSUM" />
              <ManifestRow k="Prognosis" v={m.eligible ? 'Gamma FPT' : 'event (n/a)'} />
            </div>
          </Panel>
          <Panel title="Event timeline">
            <div>
              {rows.map((r, i) => (
                <div className="evrow" key={i}>
                  <StatusDot tone="neutral" />
                  <span className="evrow__t" style={{ color: r.tone }}>{mmss((r.t as number) - t0)}</span>
                  <span className="evrow__txt">{r.label}</span>
                </div>
              ))}
            </div>
          </Panel>
          <Panel title="Outcome">
            <div className="stack" style={{ gap: 8 }}>
              <div className="between"><span className="dim">Lead time</span><span className="value" style={{ color: C.iso }}>{m.lead_time != null ? `${Math.round(m.lead_time)}s` : '—'}</span></div>
              <div className="between"><span className="dim">Diagnosis</span><span className="value">{m.fault.split('_')[0]}</span></div>
              <div className="between"><span className="dim">RUL p50</span><span className="value">{rulTxt}</span></div>
            </div>
          </Panel>
        </div>
      </div>
    </div>
  );
}

function ManifestRow({ k, v }: { k: string; v: string }) {
  return (
    <div className="between">
      <span className="label">{k}</span>
      <span className="mono" style={{ fontSize: 12, color: 'var(--text-2)' }}>{v}</span>
    </div>
  );
}
