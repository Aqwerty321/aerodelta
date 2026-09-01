import { useEffect, useMemo, useState } from 'react';
import Panel from '../components/Panel';
import Metric from '../components/Metric';
import Empty from '../components/Empty';
import { mmss } from '../lib/format';

interface Rul { p50_s: number; lo_s: number; hi_s: number }
interface Tail {
  tail: string;
  platform: string;
  platform_id: string;
  flight_hours: number;
  fault: string;
  fault_label: string;
  unknown: boolean;
  dominant: string;
  status: 'critical' | 'isolated' | 'anomaly' | 'nominal';
  health: number;
  rul: Rul | null;
  lead_s: number | null;
  detect_s: number | null;
  redline_c: number;
  advisory: string;
  spark: number[];
  now_s: number;
}
interface FleetData {
  summary: {
    n_tails: number;
    status_counts: Record<string, number>;
    needs_attention: number;
    grounded: number;
    health_min: number;
    health_median: number;
    total_flight_hours: number;
    soonest_rul_s: number | null;
  };
  tails: Tail[];
  note: string;
}

const STATUS: Record<Tail['status'], { c: string; label: string }> = {
  critical: { c: '#d1685e', label: 'RETURN TO BASE' },
  isolated: { c: '#8fb2c6', label: 'ISOLATED' },
  anomaly: { c: '#caa05c', label: 'ANOMALY' },
  nominal: { c: '#6fae86', label: 'NOMINAL' },
};

function Spark({ data, color }: { data: number[]; color: string }) {
  const W = 200, H = 34;
  if (!data.length) return <svg width="100%" viewBox={`0 0 ${W} ${H}`} />;
  const lo = Math.min(...data), hi = Math.max(...data);
  const span = hi - lo || 1;
  const pts = data.map((v, i) => {
    const x = (i / (data.length - 1 || 1)) * W;
    const y = H - 3 - ((v - lo) / span) * (H - 6);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
  return (
    <svg width="100%" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" style={{ display: 'block' }}>
      <polyline points={pts} fill="none" stroke={color} strokeWidth={1.3} vectorEffect="non-scaling-stroke" />
    </svg>
  );
}

function TailCard({ t }: { t: Tail }) {
  const st = STATUS[t.status];
  return (
    <div className="couple-cell" style={{ gap: 9, borderColor: t.status === 'critical' ? 'rgba(209,104,94,0.5)' : 'var(--line)' }}>
      <div className="between">
        <div className="stack" style={{ gap: 1 }}>
          <span className="mono" style={{ fontSize: 15, color: 'var(--text)', letterSpacing: '0.02em' }}>{t.tail}</span>
          <span className="faint" style={{ fontSize: 11 }}>{t.platform}</span>
        </div>
        <span className="pill" style={{ color: st.c, borderColor: 'var(--line-strong)' }}>
          <span className="dot" style={{ background: st.c }} />
          {t.status === 'critical' ? 'CRITICAL' : st.label}
        </span>
      </div>

      <div className="between" style={{ fontSize: 11.5 }}>
        <span className="dim">{t.fault_label}{t.unknown ? ' · unknown' : ''}</span>
        <span className="mono faint">{t.flight_hours.toLocaleString()} fh</span>
      </div>

      <div className="stack" style={{ gap: 4 }}>
        <div className="between" style={{ fontSize: 11 }}>
          <span className="faint">wear health</span>
          <span className="mono" style={{ color: st.c }}>{t.health}%</span>
        </div>
        <div className="bar"><div className="bar__fill" style={{ width: `${t.health}%`, background: st.c }} /></div>
      </div>

      <div className="between" style={{ fontSize: 11.5, minHeight: 16 }}>
        <span className="dim">RUL</span>
        <span className="mono">{t.rul ? `${mmss(t.rul.p50_s)}  [${mmss(t.rul.lo_s)}–${mmss(t.rul.hi_s)}]` : t.status === 'nominal' ? 'no wear trend' : 'event · N/A'}</span>
      </div>

      <div style={{ borderTop: '1px solid var(--line-soft)', paddingTop: 7 }}>
        <div className="between" style={{ marginBottom: 3 }}>
          <span className="faint" style={{ fontSize: 10 }}>{t.dominant.toUpperCase()} residual thread</span>
          <span className="mono" style={{ fontSize: 10.5, color: st.c }}>{t.advisory}</span>
        </div>
        <Spark data={t.spark} color={st.c} />
      </div>
    </div>
  );
}

export default function FleetTab() {
  const [f, setF] = useState<FleetData | null>(null);
  useEffect(() => {
    fetch('fleet.json').then((r) => r.json()).then(setF).catch(() => setF(null));
  }, []);
  const platforms = useMemo(
    () => (f ? new Set(f.tails.map((t) => t.platform_id)).size : 0),
    [f],
  );
  if (!f) return <Empty title="Loading fleet…" hint="uv run scripts/export_fleet.py" />;
  const s = f.summary;

  return (
    <div className="page scroll-y">
      <div className="grid grid--metrics" style={{ marginBottom: 14 }}>
        <Metric label="Tails tracked" value={s.n_tails} sub={`${platforms} platforms`} />
        <Metric label="Need attention" value={s.needs_attention} tone={s.needs_attention ? 'alert' : 'ok'} sub={`${s.grounded} grounded`} />
        <Metric label="Fleet health" value={s.health_median} unit="% median" sub={`min ${s.health_min}%`} />
        <div className="panel metric">
          <div className="metric__top"><span className="label">Soonest RUL</span></div>
          <div className="metric__val"><span className="metric__num">{s.soonest_rul_s != null ? mmss(s.soonest_rul_s) : '—'}</span></div>
          <span className="metric__sub">next tail to end-of-life</span>
        </div>
        <Metric label="Airframe hours" value={s.total_flight_hours} unit="fh" sub="fleet total" />
      </div>

      <Panel
        title="Fleet digital thread · every tail on one certified twin"
        right={<span className="tag">sorted by risk</span>}
      >
        <div className="fleet-grid">
          {f.tails.map((t) => <TailCard key={t.tail} t={t} />)}
        </div>
        <p className="faint" style={{ fontSize: 11, marginTop: 13, marginBottom: 0, lineHeight: 1.5 }}>{f.note}</p>
      </Panel>
    </div>
  );
}
