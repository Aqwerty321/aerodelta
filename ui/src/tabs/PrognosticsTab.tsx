import { useEffect, useState } from 'react';
import type { TabProps } from './OverviewTab';
import type { HLine, Marker } from '../components/LineChart';
import { C } from '../lib/charts';
import { mmss } from '../lib/format';
import Panel from '../components/Panel';
import LineChart from '../components/LineChart';
import Metric from '../components/Metric';
import Gauge from '../components/Gauge';

interface Uncertainty {
  conformal: { margin_s: number; coverage: number; gamma_coverage: number; target_coverage: number; n_cal: number; n_test: number };
  unknown: { cos_thresh: number; note: string };
  note: string;
}

export default function PrognosticsTab({ data, cur, frame }: TabProps) {
  const s = data.series;
  const m = data.meta;
  const rul = m.rul;
  const t0 = s.t[0];
  const eligible = m.eligible && !!rul && !rul.suppressed;
  const go = rul?.mission_margin === 1;

  const [unc, setUnc] = useState<Uncertainty | null>(null);
  useEffect(() => {
    fetch('uncertainty.json').then((r) => r.json()).then(setUnc).catch(() => setUnc(null));
  }, []);

  const etaMarks: Marker[] = [];
  if (m.eval_t != null) etaMarks.push({ t: m.eval_t, color: C.evalC, label: 'CHECKPOINT' });
  if (rul?.predicted_eol != null) etaMarks.push({ t: rul.predicted_eol, color: C.redline, label: 'PRED EoL', dash: '2 3' });
  const hlines: HLine[] = m.h_fail != null ? [{ y: m.h_fail, color: '#565d65', label: 'END OF LIFE' }] : [];

  return (
    <div className="page scroll-y">
      <div className="row row--sidebar">
        <div className="stack">
          <Panel
            title="Physical health index · estimated vs true"
            right={
              <div className="chart__legend">
                <span className="legend-item"><span className="legend-swatch" style={{ background: C.etaTrue }} /> true</span>
                <span className="legend-item"><span className="legend-swatch" style={{ background: C.etaHat }} /> estimated</span>
              </div>
            }
          >
            <LineChart
              t={s.t}
              cur={frame}
              height={244}
              domain={[0.3, 1.05]}
              series={[
                { key: 'true', label: 'true', color: C.etaTrue, values: s.health_true, width: 1.6 },
                { key: 'hat', label: 'est', color: C.etaHat, values: s.health_idx, width: 1.4, dash: '4 3' },
              ]}
              hlines={hlines}
              markers={etaMarks}
            />
          </Panel>

          <div className="grid grid--metrics">
            <Metric label="Health idx now" value={cur.health_idx} decimals={2} />
            {eligible ? (
              <>
                <Metric label="RUL p50" value={rul!.rul_p50 ?? 0} unit="s" sub={`[${Math.round(rul!.rul_p10 ?? 0)}, ${Math.round(rul!.rul_p90 ?? 0)}]`} />
                <Metric label="Degradation" value={(rul!.rate ?? 0) * 1e4} decimals={1} unit="e-4/s" />
                <div className="panel metric">
                  <div className="metric__top"><span className="label">Predicted EoL</span></div>
                  <div className="metric__val"><span className="metric__num">{rul!.predicted_eol != null ? mmss(rul!.predicted_eol - t0) : '--:--'}</span></div>
                  <span className="metric__sub">threshold {m.h_fail}</span>
                </div>
              </>
            ) : (
              <div className="panel metric" style={{ gridColumn: 'span 2' }}>
                <div className="metric__top"><span className="label">Prognosis</span></div>
                <div className="metric__val"><span className="metric__num" style={{ fontSize: 18 }}>Event fault</span></div>
                <span className="metric__sub">intermittent — no wear trend; RUL not applicable</span>
              </div>
            )}
          </div>
        </div>

        <div className="stack">
          <Panel title="Remaining useful life">
            <div className="stack" style={{ alignItems: 'center', gap: 10, padding: '4px 0' }}>
              <div style={{ textAlign: 'center' }}>
                <div className="value" style={{ fontSize: 40, color: eligible ? 'var(--text)' : 'var(--text-3)' }}>
                  {eligible ? mmss(rul!.rul_p50 ?? 0) : 'N/A'}
                </div>
                <div className="label" style={{ marginTop: 4 }}>
                  {eligible ? 'median · Gamma first-passage' : 'event fault'}
                </div>
              </div>
              {eligible && (
                <div className="mono faint" style={{ fontSize: 12 }}>
                  90% band [{mmss(rul!.rul_p10 ?? 0)} — {mmss(rul!.rul_p90 ?? 0)}]
                </div>
              )}
              {eligible && unc && (
                <div className="stack" style={{ gap: 2, alignItems: 'center', marginTop: 2 }}>
                  <div className="mono" style={{ fontSize: 12, color: C.iso }}>
                    conformal ±{unc.conformal.margin_s}s · {Math.round(unc.conformal.coverage * 100)}% verified
                  </div>
                  <div className="faint" style={{ fontSize: 10.5 }}>
                    split-conformal on held-out run-to-failure (raw band {Math.round(unc.conformal.gamma_coverage * 100)}%)
                  </div>
                </div>
              )}
            </div>
          </Panel>

          <Panel title="Mission decision">
            <div className="stack" style={{ gap: 12 }}>
              <DecisionCard label="Continue mission" ok={eligible ? go : cur.phase === 'nominal'} note={eligible ? (go ? 'fits in health margin' : 'exceeds health margin') : cur.phase === 'nominal' ? 'nominal' : 'inspect required'} />
              <DecisionCard label="Return to base" ok note="within safe margin" />
              <div className="between" style={{ marginTop: 2 }}>
                <span className="label">Reserve policy</span>
                <span className="mono faint" style={{ fontSize: 11 }}>+300 s</span>
              </div>
            </div>
          </Panel>

          <Panel title="Engine health">
            <div style={{ display: 'flex', justifyContent: 'center', padding: '4px 0 2px' }}>
              <Gauge value={cur.health} tone={cur.health > 60 ? C.iso : cur.health > 30 ? C.detect : C.redline} suffix="index" size={130} />
            </div>
          </Panel>
        </div>
      </div>
    </div>
  );
}

function DecisionCard({ label, ok, note }: { label: string; ok?: boolean; note: string }) {
  const color = ok ? C.iso : C.redline;
  return (
    <div className="between" style={{ padding: '11px 13px', border: '1px solid var(--line)', borderRadius: 'var(--radius-sm)', background: 'var(--surface)' }}>
      <div className="stack" style={{ gap: 3 }}>
        <span style={{ fontSize: 13.5, color: 'var(--text)' }}>{label}</span>
        <span className="faint" style={{ fontSize: 11 }}>{note}</span>
      </div>
      <span className="pill" style={{ color, borderColor: 'var(--line-strong)' }}>
        <span className="dot" style={{ background: color }} />
        {ok ? 'GO' : 'NO-GO'}
      </span>
    </div>
  );
}
