import type { TabProps } from './OverviewTab';
import { C, evMarks } from '../lib/charts';
import { mmss } from '../lib/format';
import Panel from '../components/Panel';
import LineChart from '../components/LineChart';
import Metric from '../components/Metric';

const FAULT_LABEL: Record<string, string> = {
  cooling_degradation: 'Cooling degradation',
  injector_restriction: 'Injector restriction',
  lubrication_degradation: 'Lubrication loss',
  cylinder_misfire: 'Cylinder misfire',
  sensor_drift: 'Sensor drift',
  unknown_fault: 'Unknown fault',
  insufficient_evidence: 'Insufficient evidence',
};

export default function DiagnosticsTab({ data, cur, frame }: TabProps) {
  const s = data.series;
  const dx = data.meta.diagnosis;
  const scores = dx.scores;
  const keys = Object.keys(scores);
  const maxAbs = Math.max(...keys.map((k) => Math.abs(scores[k])), 1);
  const t0 = s.t[0];
  const isolated = cur.phase === 'isolated' || cur.phase === 'critical';

  return (
    <div className="page scroll-y">
      <div className="row row--sidebar-l">
        <div className="stack">
          <Panel
            title="Fault isolation · physical signature projection"
            right={<span className="tag">ℓ1 sparse</span>}
          >
            <div className="stack" style={{ gap: 13 }}>
              <div className="between">
                <span className="label">Verdict</span>
                <span
                  className="pill"
                  style={{ color: isolated ? C.iso : 'var(--text-3)', borderColor: 'var(--line-strong)' }}
                >
                  <span className="dot" style={{ background: isolated ? C.iso : 'var(--text-3)' }} />
                  {isolated ? FAULT_LABEL[dx.fault] : 'Monitoring'}
                  {isolated && data.meta.iso_t != null ? ` · ${mmss(data.meta.iso_t - t0)}` : ''}
                </span>
              </div>
              {isolated && dx.fault === 'unknown_fault' && (
                <div className="faint" style={{ fontSize: 11, marginTop: -4 }}>
                  aligns with no known signature (cosine {dx.cosine?.toFixed(2) ?? '—'}) · flagged for inspection, not forced into a class
                </div>
              )}
              {keys.map((k) => {
                const v = scores[k];
                const frac = Math.max(0, v) / maxAbs;
                const top = k === dx.fault && isolated;
                return (
                  <div key={k} className="stack" style={{ gap: 5 }}>
                    <div className="between">
                      <span style={{ fontSize: 12.5, color: top ? 'var(--text)' : 'var(--text-2)' }}>
                        {FAULT_LABEL[k] ?? k}
                      </span>
                      <span className="mono faint" style={{ fontSize: 11 }}>
                        {v >= 0 ? '+' : ''}
                        {v.toFixed(1)}
                      </span>
                    </div>
                    <div className="bar">
                      <div
                        className="bar__fill"
                        style={{ width: `${Math.max(2, frac * 100)}%`, background: top ? C.iso : 'var(--line-strong)' }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </Panel>

          <div className="grid grid--metrics">
            <Metric label="Residual ‖z‖" value={cur.z_norm} decimals={1} />
            <Metric label={`${data.meta.dominant.toUpperCase()} residual`} value={cur.domResid} unit="Δ" decimals={1} />
            {data.meta.lead_time != null ? (
              <Metric label="Lead time" value={data.meta.lead_time} unit="s" sub="detect → redline" />
            ) : (
              <div className="panel metric">
                <div className="metric__top"><span className="label">Lead time</span></div>
                <div className="metric__val"><span className="metric__num">—</span></div>
                <span className="metric__sub">no CHT redline race</span>
              </div>
            )}
          </div>
        </div>

        <div className="stack">
          <Panel title="Whitened innovation ‖z‖ · detection statistic">
            <LineChart
              t={s.t}
              cur={frame}
              height={188}
              series={[{ key: 'z', label: 'z', color: C.z, values: s.z_norm, width: 1.5 }]}
              hlines={[{ y: 3, color: '#565d65', label: '3σ' }]}
              markers={evMarks(data.meta)}
            />
          </Panel>
          <Panel title="CUSUM persistence · fires before static red-line">
            <LineChart
              t={s.t}
              cur={frame}
              height={188}
              series={[{ key: 'g', label: 'cusum', color: C.cusum, values: s.cusum, width: 1.5 }]}
              hlines={[{ y: data.meta.cusum_fire, color: '#565d65', label: 'FIRE' }]}
              markers={evMarks(data.meta)}
            />
          </Panel>
        </div>
      </div>
    </div>
  );
}
