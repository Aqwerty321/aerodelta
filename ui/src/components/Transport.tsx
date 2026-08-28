import { useRef } from 'react';
import type { LiveStatus, Mode } from '../lib/useRun';
import { SPEEDS } from '../lib/useRun';
import { mmss } from '../lib/format';

interface EvMark {
  t: number;
  color: string;
}

interface Props {
  t: number[];
  frame: number;
  n: number;
  playing: boolean;
  speed: number;
  mode: Mode;
  setMode: (m: Mode) => void;
  liveStatus: LiveStatus;
  onToggle: () => void;
  onScrub: (frame: number) => void;
  onSpeed: (s: number) => void;
  onRestart: () => void;
  marks?: EvMark[];
}

const LIVE_LABEL: Record<LiveStatus, string> = {
  idle: '…',
  connecting: 'CONNECTING',
  streaming: 'LIVE',
  ended: 'ENDED',
  error: 'OFFLINE',
};

export default function Transport({ t, frame, n, playing, speed, mode, setMode, liveStatus, onToggle, onScrub, onSpeed, onRestart, marks = [] }: Props) {
  const trackRef = useRef<HTMLDivElement>(null);
  const dragging = useRef(false);
  const live = mode === 'live';

  const frac = n > 1 ? frame / (n - 1) : 0;
  const t0 = t[0];
  const t1 = t[n - 1];

  const setFromClientX = (clientX: number) => {
    if (live) return;
    const el = trackRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const f = Math.max(0, Math.min(1, (clientX - rect.left) / rect.width));
    onScrub(Math.round(f * (n - 1)));
  };

  const liveColor =
    liveStatus === 'streaming' ? 'var(--ok)' : liveStatus === 'error' ? 'var(--alert)' : 'var(--caution)';

  return (
    <div className="transport">
      <div className="seg">
        <button className={'seg__btn' + (!live ? ' seg__btn--on' : '')} onClick={() => setMode('replay')}>Replay</button>
        <button className={'seg__btn' + (live ? ' seg__btn--on' : '')} onClick={() => setMode('live')}>Live</button>
      </div>

      <button className="tbtn" onClick={onRestart} title={live ? 'Reconnect' : 'Restart'}>
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M3 12a9 9 0 1 0 3-6.7" />
          <path d="M3 4v4h4" />
        </svg>
      </button>

      {live ? (
        <span className="pill" style={{ color: liveColor, borderColor: 'var(--line-strong)', minWidth: 96, justifyContent: 'center' }}>
          <span className="dot dot--live" style={{ background: liveColor }} />
          {LIVE_LABEL[liveStatus]}
        </span>
      ) : (
        <button className="tbtn tbtn--primary" onClick={onToggle} title={playing ? 'Pause' : 'Play'}>
          {playing ? (
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
              <rect x="6" y="5" width="4" height="14" rx="1" />
              <rect x="14" y="5" width="4" height="14" rx="1" />
            </svg>
          ) : (
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
              <path d="M7 5l12 7-12 7z" />
            </svg>
          )}
        </button>
      )}

      <div
        className="scrub"
        ref={trackRef}
        style={{ cursor: live ? 'default' : 'pointer', opacity: live ? 0.85 : 1 }}
        onPointerDown={(e) => {
          if (live) return;
          dragging.current = true;
          (e.target as HTMLElement).setPointerCapture(e.pointerId);
          setFromClientX(e.clientX);
        }}
        onPointerMove={(e) => dragging.current && setFromClientX(e.clientX)}
        onPointerUp={(e) => {
          dragging.current = false;
          if (!live) (e.target as HTMLElement).releasePointerCapture(e.pointerId);
        }}
      >
        <div className="scrub__track" />
        <div className="scrub__fill" style={{ width: `${frac * 100}%`, background: live ? liveColor : 'var(--accent-dim)' }} />
        {marks.map((m, k) => (
          <div key={k} className="scrub__mark" style={{ left: `${((m.t - t0) / (t1 - t0)) * 100}%`, background: m.color }} />
        ))}
        <div className="scrub__head" style={{ left: `${frac * 100}%` }} />
      </div>

      <div className="clock">
        {mmss((t[frame] ?? t0) - t0)} <span className="faint">/ {mmss(t1 - t0)}</span>
      </div>

      <div className="speeds">
        {SPEEDS.map((s) => (
          <button key={s} className={'speed' + (s === speed ? ' speed--on' : '')} onClick={() => onSpeed(s)}>
            {s}×
          </button>
        ))}
      </div>
    </div>
  );
}
