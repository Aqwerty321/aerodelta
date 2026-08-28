import { useEffect, useRef, useState } from 'react';

const GRID = '#1a1e22';
const AXIS = '#565d65';
const MONO = "'IBM Plex Mono', ui-monospace, monospace";
const ACCENT = '#8fb2c6';

export interface ChartSeries {
  key: string;
  label: string;
  color: string;
  values: number[];
  width?: number;
  dash?: string;
  fade?: boolean; // dim the "future" portion past the playhead (default true)
}

export interface Marker {
  t: number;
  color: string;
  label: string;
  dash?: string;
}

export interface HLine {
  y: number;
  color: string;
  label?: string;
  dash?: string;
}

interface Props {
  t: number[];
  series: ChartSeries[];
  height?: number;
  cur: number;
  markers?: Marker[];
  hlines?: HLine[];
  domain?: [number, number];
  unit?: string;
  yTicks?: number;
}

function useWidth() {
  const ref = useRef<HTMLDivElement>(null);
  const [w, setW] = useState(600);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const ro = new ResizeObserver((e) => setW(e[0].contentRect.width));
    ro.observe(el);
    setW(el.clientWidth);
    return () => ro.disconnect();
  }, []);
  return [ref, w] as const;
}

export default function LineChart({
  t,
  series,
  height = 220,
  cur,
  markers = [],
  hlines = [],
  domain,
  unit,
  yTicks = 4,
}: Props) {
  const [ref, W] = useWidth();
  const n = t.length;
  const mL = 46;
  const mR = 14;
  const mT = 14;
  const mB = 20;
  const plotW = Math.max(W - mL - mR, 10);
  const plotH = height - mT - mB;

  let yMin: number;
  let yMax: number;
  if (domain) {
    [yMin, yMax] = domain;
  } else {
    const all = series.flatMap((s) => s.values).concat(hlines.map((h) => h.y));
    yMin = Math.min(...all);
    yMax = Math.max(...all);
    const pad = (yMax - yMin) * 0.08 || 1;
    yMin -= pad;
    yMax += pad;
  }
  const t0 = t[0];
  const t1 = t[n - 1];
  const x = (i: number) => mL + (i / (n - 1)) * plotW;
  const xt = (tt: number) => mL + ((tt - t0) / (t1 - t0)) * plotW;
  const y = (v: number) => mT + (1 - (v - yMin) / (yMax - yMin)) * plotH;

  const pts = (vals: number[], a: number, b: number) => {
    let s = '';
    for (let i = a; i <= b && i < n; i++) s += `${x(i).toFixed(1)},${y(vals[i]).toFixed(1)} `;
    return s.trim();
  };

  const ticks = Array.from({ length: yTicks + 1 }, (_, k) => yMin + (k / yTicks) * (yMax - yMin));
  const ci = Math.max(0, Math.min(cur, n - 1));

  return (
    <div ref={ref} style={{ width: '100%' }}>
      <svg className="chart" width={W} height={height} viewBox={`0 0 ${W} ${height}`}>
        {ticks.map((tv, k) => (
          <g key={k}>
            <line x1={mL} x2={W - mR} y1={y(tv)} y2={y(tv)} stroke={GRID} strokeWidth={1} />
            <text x={mL - 8} y={y(tv) + 3} textAnchor="end" fontSize={9.5} fontFamily={MONO} fill={AXIS}>
              {Math.abs(tv) >= 100 ? tv.toFixed(0) : tv.toFixed(1)}
            </text>
          </g>
        ))}
        {unit && (
          <text x={mL - 8} y={mT - 3} textAnchor="end" fontSize={8.5} fontFamily={MONO} fill={AXIS}>
            {unit}
          </text>
        )}

        {hlines.map((h, k) => (
          <g key={'h' + k}>
            <line x1={mL} x2={W - mR} y1={y(h.y)} y2={y(h.y)} stroke={h.color} strokeWidth={1} strokeDasharray={h.dash ?? '4 4'} opacity={0.7} />
            {h.label && (
              <text x={W - mR} y={y(h.y) - 4} textAnchor="end" fontSize={9} fontFamily={MONO} fill={h.color} opacity={0.85}>
                {h.label}
              </text>
            )}
          </g>
        ))}

        {markers.filter((mk) => mk.t >= t0 && mk.t <= t1).map((mk, k) => (
          <g key={'m' + k}>
            <line x1={xt(mk.t)} x2={xt(mk.t)} y1={mT} y2={mT + plotH} stroke={mk.color} strokeWidth={1} strokeDasharray={mk.dash ?? '3 3'} opacity={0.6} />
            <text x={xt(mk.t) + 4} y={mT + 9 + (k % 2) * 11} fontSize={8.5} fontFamily={MONO} fill={mk.color} opacity={0.92}>
              {mk.label}
            </text>
          </g>
        ))}

        {series.map((s) => (
          <g key={s.key}>
            {s.fade === false ? (
              <polyline points={pts(s.values, 0, n - 1)} fill="none" stroke={s.color} strokeWidth={s.width ?? 1.5} strokeDasharray={s.dash} opacity={0.9} strokeLinejoin="round" strokeLinecap="round" />
            ) : (
              <>
                <polyline points={pts(s.values, 0, ci)} fill="none" stroke={s.color} strokeWidth={s.width ?? 1.5} strokeDasharray={s.dash} strokeLinejoin="round" strokeLinecap="round" />
                <polyline points={pts(s.values, ci, n - 1)} fill="none" stroke={s.color} strokeWidth={s.width ?? 1.5} strokeDasharray={s.dash} opacity={0.16} strokeLinejoin="round" strokeLinecap="round" />
              </>
            )}
            <circle cx={x(ci)} cy={y(s.values[ci])} r={2.6} fill={s.color} />
          </g>
        ))}

        <line x1={x(ci)} x2={x(ci)} y1={mT} y2={mT + plotH} stroke={ACCENT} strokeWidth={1} opacity={0.55} />
      </svg>
    </div>
  );
}
