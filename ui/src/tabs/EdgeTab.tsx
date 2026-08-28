import { useEffect, useState } from 'react';
import Panel from '../components/Panel';
import Metric from '../components/Metric';
import Empty from '../components/Empty';

interface LatencyData {
  samples: number;
  dt_s: number;
  sample_hz: number;
  full_step_us: { median: number; p99: number; mean: number };
  realtime_factor: number;
  realtime_factor_100hz: number;
  onnx: { size_kb: number; parity_max_abs: number; ort_us_median: number; opset: number; provider: string };
  hist: { edges: number[]; counts: number[] };
  hardware: string;
  note: string;
}

const STEEL = '#8fb2c6';
const OK = '#6fae86';
const MONO = "'IBM Plex Mono', ui-monospace, monospace";

function Histo({ hist, median }: { hist: LatencyData['hist']; median: number }) {
  const W = 520, H = 210, padL = 30, padB = 30, padT = 16, padR = 12;
  const { counts, edges } = hist;
  const maxC = Math.max(...counts, 1);
  const x0 = edges[0];
  const x1 = edges[edges.length - 1];
  const px = (v: number) => padL + ((v - x0) / (x1 - x0 || 1)) * (W - padL - padR);
  const bw = (W - padL - padR) / counts.length;
  const py = (c: number) => (H - padB) - (c / maxC) * (H - padB - padT);
  return (
    <svg width="100%" viewBox={`0 0 ${W} ${H}`} style={{ display: 'block' }}>
      <line x1={padL} y1={H - padB} x2={W - padR} y2={H - padB} stroke="#23282e" />
      {counts.map((c, i) => (
        <rect key={i} x={padL + i * bw + 0.5} y={py(c)} width={Math.max(bw - 1, 1)} height={(H - padB) - py(c)}
          fill="rgba(143,178,198,0.5)" />
      ))}
      <line x1={px(median)} y1={padT} x2={px(median)} y2={H - padB} stroke={OK} strokeWidth={1.4} />
      <text x={px(median) + 5} y={padT + 8} fontFamily={MONO} fontSize={9} fill={OK}>median {median.toFixed(1)} µs</text>
      {[x0, (x0 + x1) / 2, x1].map((v, i) => (
        <text key={i} x={px(v)} y={H - padB + 14} textAnchor="middle" fontFamily={MONO} fontSize={9} fill="#666d75">{v.toFixed(1)}</text>
      ))}
      <text x={(padL + W - padR) / 2} y={H - 2} textAnchor="middle" fontFamily={MONO} fontSize={9} fill="#666d75">µs / sample</text>
    </svg>
  );
}

function KV({ k, v, accent }: { k: string; v: string; accent?: boolean }) {
  return (
    <div className="between" style={{ padding: '8px 0', borderBottom: '1px solid var(--line-soft)' }}>
      <span className="dim" style={{ fontSize: 12.5 }}>{k}</span>
      <span className="mono" style={{ fontSize: 12.5, color: accent ? STEEL : 'var(--text)' }}>{v}</span>
    </div>
  );
}

export default function EdgeTab() {
  const [d, setD] = useState<LatencyData | null>(null);
  useEffect(() => {
    fetch('latency.json').then((r) => r.json()).then(setD).catch(() => setD(null));
  }, []);

  if (!d) return <Empty title="Loading edge metrics…" hint="uv run scripts/benchmark_edge.py" />;

  const parity = d.onnx.parity_max_abs.toExponential(1);

  return (
    <div className="page scroll-y">
      <div className="grid grid--metrics" style={{ marginBottom: 14 }}>
        <Metric label="Per-sample latency" value={d.full_step_us.median} decimals={1} unit="µs" tone="ok" sub={`p99 ${d.full_step_us.p99} µs`} />
        <Metric label="Real-time factor" value={d.realtime_factor} unit={`× @ ${d.sample_hz}Hz`} tone="ok" sub={`${d.realtime_factor_100hz}× vs 100 Hz CAN`} />
        <Metric label="ONNX core" value={d.onnx.size_kb} decimals={1} unit="KB" sub={`opset ${d.onnx.opset} · CPU`} />
        <Metric label="ONNX runtime" value={d.onnx.ort_us_median} decimals={2} unit="µs" sub={`FP32 parity ${parity}`} />
      </div>

      <div className="row row--sidebar">
        <Panel
          title="Per-sample latency · one full twin.step() on a single CPU thread"
          right={<span className="tag">{d.samples.toLocaleString()} samples</span>}
        >
          <Histo hist={d.hist} median={d.full_step_us.median} />
          <p className="faint" style={{ fontSize: 11.5, lineHeight: 1.5, marginTop: 4 }}>
            Each sample runs the nonlinear steady-state physics and the dual-path Kalman recurrence.
            At {d.full_step_us.median} µs median it clears the {d.sample_hz} Hz budget
            ({(d.dt_s * 1e6).toLocaleString()} µs) by <b style={{ color: 'var(--text)' }}>{d.realtime_factor.toLocaleString()}×</b>,
            and still leaves {d.realtime_factor_100hz.toLocaleString()}× headroom against a 100 Hz CAN link.
          </p>
        </Panel>

        <div className="stack">
          <Panel title="ONNX deployment core">
            <div>
              <KV k="Model size" v={`${d.onnx.size_kb} KB`} accent />
              <KV k="Opset" v={`${d.onnx.opset}`} />
              <KV k="Runtime" v="onnxruntime · CPU" />
              <KV k="ORT latency" v={`${d.onnx.ort_us_median} µs`} />
              <KV k="FP32 parity" v={parity} accent />
              <KV k="Hardware" v="1 thread · no GPU" />
            </div>
          </Panel>
          <Panel title="What ships to the edge">
            <p className="faint" style={{ fontSize: 12, lineHeight: 1.55 }}>
              The stateful hot path — the observer recurrence — exports to a {d.onnx.size_kb} KB ONNX
              graph that runs bit-close (FP32, max error {parity}) on onnxruntime with no GPU and no
              network. The steady-state physics is a cheap precompute from the mission inputs. Edge does
              decode → residual → fail-safe; the recommendation stays <b style={{ color: 'var(--text)' }}>advisory-only</b>.
            </p>
          </Panel>
        </div>
      </div>
    </div>
  );
}
