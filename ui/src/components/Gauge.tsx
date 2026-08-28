import AnimatedNumber from './AnimatedNumber';

interface Props {
  value: number; // 0..100
  size?: number;
  tone?: string;
  label?: string;
  suffix?: string;
}

export default function Gauge({ value, size = 148, tone = '#8fb2c6', label, suffix }: Props) {
  const r = size / 2 - 11;
  const cx = size / 2;
  const cy = size / 2;
  const start = 135;
  const end = 405; // 270° sweep, gap at bottom
  const frac = Math.max(0, Math.min(1, value / 100));
  const ang = start + (end - start) * frac;

  const pol = (a: number): [number, number] => {
    const rad = (a * Math.PI) / 180;
    return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
  };
  const arc = (a0: number, a1: number) => {
    const [x0, y0] = pol(a0);
    const [x1, y1] = pol(a1);
    const large = a1 - a0 > 180 ? 1 : 0;
    return `M${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${large} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`;
  };

  return (
    <div className="gauge">
      <div style={{ position: 'relative', width: size, height: size }}>
        <svg width={size} height={size}>
          <path d={arc(start, end)} fill="none" stroke="#23282e" strokeWidth={7} strokeLinecap="round" />
          <path d={arc(start, ang)} fill="none" stroke={tone} strokeWidth={7} strokeLinecap="round" />
        </svg>
        <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 2 }}>
          <AnimatedNumber className="gauge__num" value={value} style={{ color: tone }} />
          {suffix && <span className="label">{suffix}</span>}
        </div>
      </div>
      {label && <span className="label">{label}</span>}
    </div>
  );
}
