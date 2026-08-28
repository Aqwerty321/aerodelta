import { useEffect, useRef, useState } from 'react';
import type { TabProps } from './OverviewTab';
import Panel from '../components/Panel';
import Metric from '../components/Metric';
import Empty from '../components/Empty';

interface Level {
  eta: number;
  tmax: number;
  field: number[][];
}
interface ThermalData {
  grid: number;
  tmin_c: number;
  tmax_c: number;
  levels: Level[];
  test_rel_l2: number;
  note: string;
}

// inferno-ish colormap stops
const STOPS: [number, number, number][] = [
  [0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99],
  [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164],
];
function inferno(t: number): [number, number, number] {
  t = Math.max(0, Math.min(1, t));
  const x = t * (STOPS.length - 1);
  const i = Math.floor(x);
  const f = x - i;
  const a = STOPS[i];
  const b = STOPS[Math.min(i + 1, STOPS.length - 1)];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
}

function Field({ level, tmin, tmax }: { level: Level; tmin: number; tmax: number }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current!;
    const ctx = canvas.getContext('2d')!;
    const g = level.field.length;
    const off = document.createElement('canvas');
    off.width = g;
    off.height = g;
    const octx = off.getContext('2d')!;
    const img = octx.createImageData(g, g);
    for (let i = 0; i < g; i++) {
      for (let j = 0; j < g; j++) {
        const norm = (level.field[i][j] - tmin) / (tmax - tmin + 1e-9);
        const [r, gr, b] = inferno(norm);
        const idx = (i * g + j) * 4;
        img.data[idx] = r; img.data[idx + 1] = gr; img.data[idx + 2] = b; img.data[idx + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);
    const draw = () => {
      const W = canvas.clientWidth;
      const H = canvas.clientHeight;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = W * dpr; canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.clearRect(0, 0, W, H);
      ctx.drawImage(off, 0, 0, W, H);
    };
    draw();
    window.addEventListener('resize', draw);
    return () => window.removeEventListener('resize', draw);
  }, [level, tmin, tmax]);
  return <canvas ref={ref} style={{ width: '100%', height: 340, borderRadius: 8, display: 'block' }} />;
}

function ColorBar({ tmin, tmax }: { tmin: number; tmax: number }) {
  const grad = `linear-gradient(to top, ${STOPS.map((s, i) => `rgb(${s[0]},${s[1]},${s[2]}) ${(i / (STOPS.length - 1)) * 100}%`).join(', ')})`;
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}>
      <span className="mono faint" style={{ fontSize: 10 }}>{tmax.toFixed(0)}°C</span>
      <div style={{ width: 12, height: 300, borderRadius: 3, background: grad, border: '1px solid var(--line)' }} />
      <span className="mono faint" style={{ fontSize: 10 }}>{tmin.toFixed(0)}°C</span>
    </div>
  );
}

export default function ThermalTab({ cur }: TabProps) {
  const [d, setD] = useState<ThermalData | null>(null);
  useEffect(() => {
    fetch('thermal_field.json').then((r) => r.json()).then(setD).catch(() => setD(null));
  }, []);

  if (!d) return <Empty title="Loading thermal field…" hint="uv run scripts/train_fno.py" />;

  // pick the level whose eta is closest to the current cooling health
  const target = cur.health_idx;
  let li = 0;
  let best = 1e9;
  d.levels.forEach((l, k) => {
    const e = Math.abs(l.eta - target);
    if (e < best) { best = e; li = k; }
  });
  const level = d.levels[li];

  return (
    <div className="page scroll-y">
      <div className="grid grid--metrics" style={{ marginBottom: 14 }}>
        <Metric label="Peak temp" value={level.tmax} unit="°C" decimals={0} tone={level.tmax > 150 ? 'alert' : level.tmax > 125 ? 'caution' : 'ok'} />
        <Metric label="Cooling η" value={level.eta} decimals={2} sub="resolved field input" />
        <Metric label="FNO test rel-L2" value={d.test_rel_l2 * 100} decimals={2} unit="%" />
        <Metric label="Grid" value={d.grid * d.grid} sub={`${d.grid}×${d.grid} operator`} />
      </div>

      <div className="row row--sidebar">
        <Panel
          title="Cylinder-head thermal field · Fourier Neural Operator surrogate"
          right={<span className="tag">field → field · PhysicsNeMo-portable</span>}
        >
          <div style={{ display: 'flex', gap: 14 }}>
            <div style={{ flex: 1 }}>
              <Field level={level} tmin={d.tmin_c} tmax={d.tmax_c} />
            </div>
            <ColorBar tmin={d.tmin_c} tmax={d.tmax_c} />
          </div>
        </Panel>

        <div className="stack">
          <Panel title="What this is">
            <p className="faint" style={{ fontSize: 12, lineHeight: 1.55 }}>
              A Fourier Neural Operator learns the map from the cooling-effectiveness field
              η(x,y) to the steady temperature field of the cylinder head — the one subsystem
              where the physics is genuinely a <b style={{ color: 'var(--text-2)' }}>field</b>, not a lumped state.
              As cooling degrades, a localized <b style={{ color: 'var(--text-2)' }}>hot-spot</b> resolves in place of a
              single scalar CHT. Trained on a finite-difference PDE solver; inference is instant.
            </p>
          </Panel>
          <Panel title="Degradation ladder">
            <div className="stack" style={{ gap: 7 }}>
              {d.levels.filter((_, k) => k % 2 === 0).map((l, k) => (
                <div className="between" key={k}>
                  <span className="mono faint" style={{ fontSize: 11 }}>η = {l.eta.toFixed(2)}</span>
                  <span className="value" style={{ fontSize: 12, color: l.tmax > 150 ? 'var(--alert)' : l.tmax > 125 ? 'var(--caution)' : 'var(--ok)' }}>
                    {l.tmax.toFixed(0)}°C peak
                  </span>
                </div>
              ))}
            </div>
          </Panel>
        </div>
      </div>
    </div>
  );
}
