import type { Phase, Tone } from './types';

export const fmt = (v: number, d = 0) =>
  v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });

export function mmss(s: number): string {
  const sign = s < 0 ? '-' : '';
  s = Math.abs(Math.round(s));
  const m = Math.floor(s / 60);
  const sec = s % 60;
  return `${sign}${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`;
}

export const phaseTone = (p: Phase): Tone =>
  p === 'nominal' ? 'ok' : p === 'anomaly' ? 'caution' : 'alert';

export const toneVar = (t: Tone): string =>
  t === 'ok' ? 'var(--ok)'
    : t === 'caution' ? 'var(--caution)'
    : t === 'alert' ? 'var(--alert)'
    : t === 'info' ? 'var(--info)'
    : 'var(--text-3)';

export const toneBg = (t: Tone): string =>
  t === 'ok' ? 'var(--ok-bg)'
    : t === 'caution' ? 'var(--caution-bg)'
    : t === 'alert' ? 'var(--alert-bg)'
    : 'transparent';

export const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v));
