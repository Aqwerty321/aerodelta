import { useEffect, useState } from 'react';
import Panel from '../components/Panel';
import Metric from '../components/Metric';
import Empty from '../components/Empty';

interface PerFault {
  precision: number;
  recall: number;
  f1: number;
  lat_p10: number;
  lat_p50: number;
  lat_p90: number;
}

interface ValidationData {
  faults: string[];
  labels: string[];
  class_labels: string[];
  confusion: number[][];
  accuracy: number;
  macro_f1: number;
  per_fault: Record<string, PerFault>;
  grid: { severities: number[]; seeds: number; runs: number; onset_s: number };
}

interface RobustnessData {
  h_fire: number;
  healthy: { n: number; false_alarm_rate: number; peak_mean: number; peak_p95: number; peak_max: number };
  fault_peak_min: number;
  roc: { fpr: number[]; tpr: number[]; auc: number };
  severities: number[];
  latency: Record<string, { detect_rate: number[]; lat_med: (number | null)[]; lat_p10: (number | null)[]; lat_p90: (number | null)[] }>;
  noise: { scales: number[]; far: number[]; cool_detect: number[]; cool_lat: (number | null)[] };
  note: string;
}

interface BenchmarkData {
  lead: { aerodelta: { lead_s: number }; red_line: { lead_s: number }; lstm: { lead_s: number } };
  generalization: { in_dist: Record<string, number>; off_dist: Record<string, number> };
  false_alarm: { in_dist: Record<string, number>; off_dist: Record<string, number> };
  note: string;
}

const OK = '#6fae86';
const STEEL = '#8fb2c6';
const ALERT = '#d1685e';
const WARN = '#caa05c';
const MUTE = '#5b6673';
const MONO = "'IBM Plex Mono', ui-monospace, monospace";

const FCOL: Record<string, string> = {
  cooling_degradation: STEEL,
  injector_restriction: '#caa05c',
  lubrication_degradation: OK,
  cylinder_misfire: ALERT,
};

function VsBars({ items, max, unit, pct }: {
  items: [string, number, string][];
  max: number;
  unit?: string;
  pct?: boolean;
}) {
  return (
    <div className="stack" style={{ gap: 11 }}>
      {items.map(([name, val, color]) => (
        <div key={name} className="stack" style={{ gap: 4 }}>
          <div className="between">
            <span style={{ fontSize: 12.5, color: 'var(--text-2)' }}>{name}</span>
            <span className="mono" style={{ fontSize: 13, color }}>
              {pct ? `${Math.round(val * 100)}%` : `${val}${unit || ''}`}
            </span>
          </div>
          <div style={{ height: 7, background: 'var(--line)', borderRadius: 4, overflow: 'hidden' }}>
            <div style={{ width: `${Math.max((val / max) * 100, 1.5)}%`, height: '100%', background: color, borderRadius: 4 }} />
          </div>
        </div>
      ))}
    </div>
  );
}

function Confusion({ v }: { v: ValidationData }) {
  const rows = v.labels.length;
  const cols = v.class_labels.length;
  const cw = 76;
  const ch = 46;
  const mL = 74;
  const mT = 10;
  const mB = 30;
  const W = mL + cols * cw + 12;
  const H = mT + rows * ch + mB;
  const rowMax = v.confusion.map((r) => Math.max(...r, 1));

  return (
    <svg width="100%" viewBox={`0 0 ${W} ${H}`} style={{ display: 'block' }}>
      {v.confusion.map((row, i) =>
        row.map((val, j) => {
          const diag = i === j;
          const intensity = val / rowMax[i];
          const fill = val === 0 ? 'transparent' : diag
            ? `rgba(111,174,134,${0.15 + 0.65 * intensity})`
            : `rgba(209,104,94,${0.15 + 0.6 * intensity})`;
          return (
            <g key={`${i}-${j}`}>
              <rect x={mL + j * cw} y={mT + i * ch} width={cw - 4} height={ch - 4} rx={4}
                fill={fill} stroke="#23282e" strokeWidth={1} />
              <text x={mL + j * cw + (cw - 4) / 2} y={mT + i * ch + (ch - 4) / 2 + 4}
                textAnchor="middle" fontFamily={MONO} fontSize={13}
                fill={val === 0 ? '#3a4048' : '#e7eaec'}>
                {val}
              </text>
            </g>
          );
        }),
      )}
      {v.labels.map((l, i) => (
        <text key={'r' + i} x={mL - 10} y={mT + i * ch + (ch - 4) / 2 + 4} textAnchor="end"
          fontFamily={MONO} fontSize={11} fill="#9aa1a8">{l}</text>
      ))}
      {v.class_labels.map((l, j) => (
        <text key={'c' + j} x={mL + j * cw + (cw - 4) / 2} y={mT + rows * ch + 16} textAnchor="middle"
          fontFamily={MONO} fontSize={10.5} fill="#666d75">{l}</text>
      ))}
    </svg>
  );
}

function LatencyBars({ v }: { v: ValidationData }) {
  const max = Math.max(...v.faults.map((f) => v.per_fault[f].lat_p90), 60);
  return (
    <div className="stack" style={{ gap: 12 }}>
      {v.faults.map((f, i) => {
        const p = v.per_fault[f];
        return (
          <div key={f} className="stack" style={{ gap: 5 }}>
            <div className="between">
              <span style={{ fontSize: 12.5, color: 'var(--text-2)' }}>{v.labels[i]}</span>
              <span className="mono faint" style={{ fontSize: 11 }}>
                {p.lat_p50}s <span style={{ color: 'var(--text-4)' }}>[{p.lat_p10}–{p.lat_p90}]</span>
              </span>
            </div>
            <div style={{ position: 'relative', height: 8 }}>
              <div className="bar" style={{ position: 'absolute', inset: 0 }} />
              <div style={{ position: 'absolute', left: `${(p.lat_p10 / max) * 100}%`, width: `${((p.lat_p90 - p.lat_p10) / max) * 100}%`, top: 1, height: 6, background: 'var(--line-strong)', borderRadius: 3 }} />
              <div style={{ position: 'absolute', left: `${(p.lat_p50 / max) * 100}%`, width: 3, top: -1, height: 10, background: STEEL, borderRadius: 2, transform: 'translateX(-50%)' }} />
            </div>
          </div>
        );
      })}
      <span className="faint" style={{ fontSize: 10.5 }}>seconds after fault onset · p50 marker, p10–p90 band</span>
    </div>
  );
}

function Chip({ c, t }: { c: string; t: string }) {
  return (
    <span className="legend-item">
      <span className="legend-swatch" style={{ background: c, width: 12, height: 2 }} /> {t}
    </span>
  );
}

function RocChart({ roc }: { roc: RobustnessData['roc'] }) {
  const S = 210;
  const pad = 30;
  const inset = 3;
  const px = (x: number) => (pad + inset) + x * (S - 2 * pad - 2 * inset);
  const py = (y: number) => (S - pad - inset) - y * (S - 2 * pad - 2 * inset);
  const pts = roc.fpr.map((f, i) => `${px(f)},${py(roc.tpr[i])}`).join(' ');
  const area = `${px(0)},${py(0)} ${pts} ${px(1)},${py(0)}`;
  return (
    <svg width="100%" viewBox={`0 0 ${S} ${S}`} style={{ display: 'block', maxWidth: 280, margin: '0 auto' }}>
      <rect x={pad} y={pad} width={S - 2 * pad} height={S - 2 * pad} fill="none" stroke="#23282e" />
      <line x1={px(0)} y1={py(0)} x2={px(1)} y2={py(1)} stroke="#3a4048" strokeDasharray="3 3" />
      <polygon points={area} fill="rgba(143,178,198,0.13)" />
      <polyline points={pts} fill="none" stroke={STEEL} strokeWidth={2.2} strokeLinejoin="round" />
      <circle cx={px(0)} cy={py(1)} r={3.2} fill={STEEL} />
      <text x={S / 2} y={S - 7} textAnchor="middle" fontFamily={MONO} fontSize={9} fill="#666d75">false-positive rate</text>
      <text x={12} y={S / 2} textAnchor="middle" fontFamily={MONO} fontSize={9} fill="#666d75" transform={`rotate(-90 12 ${S / 2})`}>true-positive rate</text>
    </svg>
  );
}

function MiniLines({ xlabels, series, ymax, xlabel, ylabel, envelope }: {
  xlabels: (number | string)[];
  series: { color: string; values: (number | null)[] }[];
  ymax: number;
  xlabel?: string;
  ylabel?: string;
  envelope?: [number, number];
}) {
  const W = 320, H = 196, padL = 34, padB = 30, padT = 12, padR = 12;
  const n = xlabels.length;
  const px = (i: number) => padL + (n <= 1 ? 0 : (i / (n - 1)) * (W - padL - padR));
  const py = (y: number) => (H - padB) - (y / ymax) * (H - padB - padT);
  return (
    <svg width="100%" viewBox={`0 0 ${W} ${H}`} style={{ display: 'block', maxWidth: 440, margin: '0 auto' }}>
      {envelope && (
        <rect x={px(envelope[0])} y={padT} width={px(envelope[1]) - px(envelope[0])} height={H - padB - padT}
          fill="rgba(111,174,134,0.09)" />
      )}
      <line x1={padL} y1={H - padB} x2={W - padR} y2={H - padB} stroke="#23282e" />
      <line x1={padL} y1={padT} x2={padL} y2={H - padB} stroke="#23282e" />
      {series.map((s, si) => {
        const pts = s.values.map((y, i) => (y == null ? null : `${px(i)},${py(y)}`)).filter(Boolean).join(' ');
        return (
          <g key={si}>
            <polyline points={pts} fill="none" stroke={s.color} strokeWidth={1.6} />
            {s.values.map((y, i) => (y == null ? null : <circle key={i} cx={px(i)} cy={py(y)} r={2.1} fill={s.color} />))}
          </g>
        );
      })}
      {xlabels.map((l, i) => (
        <text key={i} x={px(i)} y={H - padB + 13} textAnchor="middle" fontFamily={MONO} fontSize={9} fill="#666d75">{l}</text>
      ))}
      {xlabel && <text x={(padL + W - padR) / 2} y={H - 3} textAnchor="middle" fontFamily={MONO} fontSize={9} fill="#666d75">{xlabel}</text>}
      {ylabel && <text x={11} y={padT + 3} fontFamily={MONO} fontSize={9} fill="#666d75">{ylabel}</text>}
    </svg>
  );
}

export default function ValidationTab() {
  const [v, setV] = useState<ValidationData | null>(null);
  const [rb, setRb] = useState<RobustnessData | null>(null);
  const [bench, setBench] = useState<BenchmarkData | null>(null);
  useEffect(() => {
    fetch('validation.json').then((r) => r.json()).then(setV).catch(() => setV(null));
    fetch('robustness.json').then((r) => r.json()).then(setRb).catch(() => setRb(null));
    fetch('benchmark.json').then((r) => r.json()).then(setBench).catch(() => setBench(null));
  }, []);

  if (!v) return <Empty title="Loading validation…" hint="uv run scripts/validate.py" />;

  const envIdx = rb ? rb.noise.far.map((x, i) => (x === 0 ? i : -1)).reduce((a, b) => Math.max(a, b), 0) : 0;
  const noiseEnv = rb ? rb.noise.scales[envIdx] : 0;

  return (
    <div className="page scroll-y">
      <div className="grid grid--metrics" style={{ marginBottom: 14 }}>
        <Metric label="Macro-F1" value={v.macro_f1} decimals={3} tone="ok" />
        <Metric label="Accuracy" value={v.accuracy} decimals={3} tone="ok" />
        <Metric label="Runs" value={v.grid.runs} sub={`${v.faults.length} faults × ${v.grid.severities.length} sev × ${v.grid.seeds} seeds`} />
        <Metric label="Severities" value={v.grid.severities.length} sub={v.grid.severities.join(' · ')} />
      </div>

      <div className="row row--sidebar">
        <Panel
          title="Isolation confusion matrix · held-out synthetic runs"
          right={<span className="tag">true → isolated</span>}
        >
          <Confusion v={v} />
          <div className="hstack" style={{ gap: 16, marginTop: 8 }}>
            <span className="legend-item"><span className="legend-swatch" style={{ background: OK, width: 10, height: 10, borderRadius: 3 }} /> correct</span>
            <span className="legend-item"><span className="legend-swatch" style={{ background: '#d1685e', width: 10, height: 10, borderRadius: 3 }} /> confusion</span>
          </div>
        </Panel>

        <div className="stack">
          <Panel title="Detection latency">
            <LatencyBars v={v} />
          </Panel>
          <Panel title="Method note">
            <p className="faint" style={{ fontSize: 12, lineHeight: 1.5 }}>
              Isolation via physical signature projection on held-out severities and seeds.
              Perfect separation reflects orthogonal thermal signatures in this synthetic model —
              a real-engine claim requires authorized calibration data. Coverage is honest only
              under synthetic exchangeability.
            </p>
          </Panel>
        </div>
      </div>

      {rb && (
        <>
          <div className="between" style={{ margin: '22px 2px 12px' }}>
            <span className="label">Robustness · does the advisory earn trust</span>
            <span className="tag">false-alarm · ROC · latency · noise</span>
          </div>

          <div className="grid grid--metrics" style={{ marginBottom: 14 }}>
            <Metric label="False-alarm rate" value={rb.healthy.false_alarm_rate} decimals={3} tone="ok" sub={`${rb.healthy.n} healthy missions`} />
            <Metric label="ROC AUC" value={rb.roc.auc} decimals={3} tone="ok" sub="fault vs healthy" />
            <Metric label="Healthy peak" value={rb.healthy.peak_p95} decimals={1} sub={`p95 · vs h_fire ${rb.h_fire}`} />
            <Metric label="Noise envelope" value={noiseEnv} decimals={1} unit="× σ" sub="false-alarm ≈ 0" />
          </div>

          <div className="row row--2">
            <Panel title="ROC · detection separability" right={<span className="tag">AUC {rb.roc.auc.toFixed(3)}</span>}>
              <RocChart roc={rb.roc} />
            </Panel>
            <Panel
              title="Detection latency vs severity"
              right={
                <div className="chart__legend">
                  <Chip c={STEEL} t="cooling" />
                  <Chip c={FCOL.injector_restriction} t="injector" />
                  <Chip c={OK} t="lube" />
                  <Chip c={ALERT} t="misfire" />
                </div>
              }
            >
              <MiniLines
                xlabels={rb.severities}
                ymax={Math.max(...Object.values(rb.latency).flatMap((d) => d.lat_med.filter((x): x is number => x != null)), 60)}
                series={Object.entries(rb.latency).map(([f, d]) => ({ color: FCOL[f] || STEEL, values: d.lat_med }))}
                xlabel="severity"
                ylabel="s"
              />
            </Panel>
          </div>

          <div className="row row--2" style={{ marginTop: 14 }}>
            <Panel
              title="Sensor-noise robustness"
              right={
                <div className="chart__legend">
                  <Chip c={OK} t="detect-rate" />
                  <Chip c={ALERT} t="false-alarm" />
                </div>
              }
            >
              <MiniLines
                xlabels={rb.noise.scales}
                ymax={1.05}
                series={[
                  { color: OK, values: rb.noise.cool_detect },
                  { color: ALERT, values: rb.noise.far },
                ]}
                xlabel="noise × design σ"
                ylabel="rate"
                envelope={[0, envIdx]}
              />
            </Panel>
            <Panel title="Reading this">
              <p className="faint" style={{ fontSize: 12, lineHeight: 1.55 }}>
                Healthy missions never trip the CUSUM — peak stays under h_fire {rb.h_fire}; every fault run
                clears it by orders of magnitude, so separability is total (AUC {rb.roc.auc.toFixed(3)}).
                Latency shortens with severity, and detection holds <b>zero false-alarms out to {noiseEnv}× the
                design noise</b>. Beyond that the fixed whitening σ saturates and would need re-estimation —
                an honest limit, shown rather than hidden.
              </p>
            </Panel>
          </div>
        </>
      )}

      {bench && (
        <>
          <div className="between" style={{ margin: '22px 2px 12px' }}>
            <span className="label">vs baselines · a fixed red-line and an LSTM</span>
            <span className="tag">same fault sweep</span>
          </div>
          <div className="row row--3">
            <Panel title="Lead time before red-line" right={<span className="tag">cooling</span>}>
              <VsBars unit="s" max={Math.max(bench.lead.aerodelta.lead_s, bench.lead.lstm.lead_s, 1)}
                items={[['AeroΔ', bench.lead.aerodelta.lead_s, STEEL],
                        ['red-line', bench.lead.red_line.lead_s, MUTE],
                        ['LSTM', bench.lead.lstm.lead_s, WARN]]} />
            </Panel>
            <Panel title="Detection F1 · new airframe" right={<span className="tag">in-dist both 1.00</span>}>
              <VsBars pct max={1}
                items={[['AeroΔ', bench.generalization.off_dist.aerodelta, STEEL],
                        ['LSTM', bench.generalization.off_dist.lstm, WARN]]} />
            </Panel>
            <Panel title="False alarms · new airframe" right={<span className="tag">healthy flights</span>}>
              <VsBars pct max={1}
                items={[['AeroΔ', bench.false_alarm.off_dist.aerodelta, STEEL],
                        ['LSTM', bench.false_alarm.off_dist.lstm, WARN]]} />
            </Panel>
          </div>
          <div style={{ marginTop: 14 }}>
            <Panel title="Reading this">
              <p className="faint" style={{ fontSize: 12, lineHeight: 1.55 }}>
                A fixed red-line has zero lead time; it fires only once a limit is crossed. A fair LSTM, given
                the same inputs and trained on the MALE airframe, matches AeroΔ in-distribution. Moved to a new
                airframe it has never seen, its detection F1 falls to {Math.round(bench.generalization.off_dist.lstm * 100)}%
                and it false-alarms on {Math.round(bench.false_alarm.off_dist.lstm * 100)}% of healthy flights.
                AeroΔ needs no fault data and holds, because it re-parameterises the physics rather than re-learning.
              </p>
            </Panel>
          </div>
        </>
      )}
    </div>
  );
}
