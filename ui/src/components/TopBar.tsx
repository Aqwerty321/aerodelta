import type { Cur } from '../lib/useRun';
import { fmt, phaseTone, toneVar } from '../lib/format';
import { StatusPill } from './Status';

export default function TopBar({ cur }: { cur: Cur }) {
  const tone = phaseTone(cur.phase);
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brand__mark">
          Aero<b>Δ</b>
        </span>
        <span className="brand__sub label">SIH26054 · DRDO</span>
      </div>
      <div className="divider-v" />
      <div className="kv" style={{ alignItems: 'flex-start' }}>
        <span className="kv__k">Engine</span>
        <span className="kv__v">ROTAX-CLASS · 4CYL</span>
      </div>
      <div className="kv" style={{ alignItems: 'flex-start' }}>
        <span className="kv__k">Mission</span>
        <span className="kv__v">MSN-021 · ENDURANCE</span>
      </div>

      <div className="topbar__spacer" />

      <div className="kv">
        <span className="kv__k">Altitude</span>
        <span className="kv__v">{fmt(cur.altitude_ft)} ft</span>
      </div>
      <div className="kv">
        <span className="kv__k">Throttle</span>
        <span className="kv__v">{fmt(cur.throttle)} %</span>
      </div>
      <div className="divider-v" />
      <StatusPill tone={tone} label={cur.statusLabel} live />
      <div className="kv">
        <span className="kv__k">Health</span>
        <span className="kv__v" style={{ color: toneVar(tone) }}>
          {fmt(cur.health)}%
        </span>
      </div>
    </header>
  );
}
