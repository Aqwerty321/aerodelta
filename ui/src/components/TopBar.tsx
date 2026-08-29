import type { Cur } from '../lib/useRun';
import type { UAVProfile } from '../lib/types';
import { fmt, phaseTone, toneVar } from '../lib/format';
import { StatusPill } from './Status';

export default function TopBar({ cur, profile, onOpenProfile }: { cur: Cur; profile: UAVProfile | null; onOpenProfile: () => void }) {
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
      <button className={'uavbtn' + (profile ? ' uavbtn--custom' : '')} onClick={onOpenProfile} title="Configure UAV profile">
        <span className="uavbtn__k">UAV</span>
        <span className="uavbtn__v">{profile ? profile.name : 'MALE · Rotax-912-class'}</span>
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6" />
        </svg>
      </button>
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
