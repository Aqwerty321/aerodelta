import { useMemo } from 'react';
import type { TabProps } from './OverviewTab';
import { C, domChannel, evMarks } from '../lib/charts';
import Panel from '../components/Panel';
import LineChart from '../components/LineChart';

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
    </div>
  );
}
