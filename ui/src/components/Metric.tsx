import type { Tone } from '../lib/types';
import { toneVar } from '../lib/format';
import AnimatedNumber from './AnimatedNumber';

interface Props {
  label: string;
  value: number;
  unit?: string;
  sub?: string;
  decimals?: number;
  tone?: Tone;
}

export default function Metric({ label, value, unit, sub, decimals = 0, tone }: Props) {
  return (
    <div className="panel metric">
      <div className="metric__top">
        <span className="label">{label}</span>
        {tone && <span className="dot" style={{ background: toneVar(tone) }} />}
      </div>
      <div className="metric__val">
        <AnimatedNumber
          className="metric__num"
          value={value}
          decimals={decimals}
          style={tone ? { color: toneVar(tone) } : undefined}
        />
        {unit && <span className="metric__unit">{unit}</span>}
      </div>
      {sub && <span className="metric__sub">{sub}</span>}
    </div>
  );
}
