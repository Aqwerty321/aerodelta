import type { Tone } from '../lib/types';
import { toneBg, toneVar } from '../lib/format';

/** Carbon-style status: shape + color + label (never colour alone). */
export function StatusPill({ tone, label, live }: { tone: Tone; label: string; live?: boolean }) {
  return (
    <span
      className="pill"
      style={{ color: toneVar(tone), borderColor: 'var(--line-strong)', background: toneBg(tone) }}
    >
      <span className={'dot' + (live ? ' dot--live' : '')} style={{ background: toneVar(tone) }} />
      {label}
    </span>
  );
}

export function StatusDot({ tone, live }: { tone: Tone; live?: boolean }) {
  return <span className={'dot' + (live ? ' dot--live' : '')} style={{ background: toneVar(tone) }} />;
}
