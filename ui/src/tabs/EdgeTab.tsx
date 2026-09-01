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

interface CanData {
  dbc: { file: string; messages: number; hash: string; hash_ok: boolean };
  wire: { frames: number; samples: number; rate_hz: number; throughput_fps: number; elapsed_s: number };
  integrity: { seq_gaps: number; dropouts: number; qual_flags: number };
  roundtrip_max_err: { cht_c: number; egt_c: number; oil_c: number; rpm: number };
  quantization: { cht_c: number; egt_c: number; oil_c: number; rpm: number };
  detection: { direct_s: number; via_can_s: number; redline_s: number; lead_direct_s: number; lead_via_can_s: number; delta_samples: number };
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
  const [can, setCan] = useState<CanData | null>(null);
  useEffect(() => {
    fetch('latency.json').then((r) => r.json()).then(setD).catch(() => setD(null));
    fetch('canbus.json').then((r) => r.json()).then(setCan).catch(() => setCan(null));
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

      {can && <CanIngest can={can} />}
    </div>
  );
}

function CanIngest({ can }: { can: CanData }) {
  const rt = can.roundtrip_max_err;
  const q = can.quantization;
  const det = can.detection;
  return (
    <div style={{ marginTop: 14 }}>
      <Panel
        title="CAN ingestion · HIL-lite over python-can virtual + cantools"
        right={<span className="tag" style={{ color: can.dbc.hash_ok ? OK : '#caa05c' }}>{can.dbc.hash_ok ? 'DBC hash verified' : 'hash mismatch'}</span>}
      >
        <div className="row row--3">
          <div className="stack couple-cell">
            <span className="label">Wire</span>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">{can.dbc.file} · {can.dbc.messages} msgs</span><span className="mono">{can.dbc.hash}</span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">frames replayed</span><span className="mono">{can.wire.frames.toLocaleString()} @ {can.wire.rate_hz} Hz</span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">throughput</span><span className="mono" style={{ color: STEEL }}>{(can.wire.throughput_fps / 1000).toFixed(0)}k frames/s</span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">seq gaps · dropouts</span><span className="mono">{can.integrity.seq_gaps} · {can.integrity.dropouts}</span></div>
          </div>
          <div className="stack couple-cell">
            <span className="label">Round-trip fidelity</span>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">CHT error</span><span className="mono">≤ {rt.cht_c}°C <span className="faint">/ {q.cht_c} step</span></span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">EGT error</span><span className="mono">≤ {rt.egt_c}°C <span className="faint">/ {q.egt_c} step</span></span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">OIL error</span><span className="mono">≤ {rt.oil_c}°C <span className="faint">/ {q.oil_c} step</span></span></div>
            <div className="mono" style={{ fontSize: 12.5, color: OK }}>lossless to quantization</div>
          </div>
          <div className="stack couple-cell">
            <span className="label">Detection through the bus</span>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">direct feed</span><span className="mono">{det.direct_s}s</span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">via CAN</span><span className="mono">{det.via_can_s}s <span className="faint">(+{det.delta_samples} smp)</span></span></div>
            <div className="between" style={{ fontSize: 12 }}><span className="dim">lead time</span><span className="mono" style={{ color: OK }}>{det.lead_direct_s}s → {det.lead_via_can_s}s</span></div>
            <div className="faint" style={{ fontSize: 10.5 }}>lead time preserved across the wire</div>
          </div>
        </div>
        <p className="faint" style={{ fontSize: 11, marginTop: 12, marginBottom: 0, lineHeight: 1.5 }}>{can.note}</p>
      </Panel>
    </div>
  );
}
