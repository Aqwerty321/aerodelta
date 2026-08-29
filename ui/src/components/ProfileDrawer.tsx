import { useEffect, useMemo, useRef, useState } from 'react';
import type { UAVProfile } from '../lib/types';

const API_HTTP = 'http://127.0.0.1:8008';

interface Slider {
  key: keyof UAVProfile;
  label: string;
  min: number;
  max: number;
  step: number;
  unit: string;
  group: string;
  fmt?: (v: number) => string;
}

const SLIDERS: Slider[] = [
  { key: 'p_max_kw', label: 'Max power', min: 3, max: 150, step: 0.5, unit: 'kW', group: 'Powertrain' },
  { key: 'tau_egt', label: 'EGT τ', min: 0.5, max: 10, step: 0.1, unit: 's', group: 'Thermal inertia' },
  { key: 'tau_cht', label: 'CHT τ', min: 3, max: 60, step: 0.5, unit: 's', group: 'Thermal inertia' },
  { key: 'tau_oil', label: 'Oil τ', min: 20, max: 200, step: 1, unit: 's', group: 'Thermal inertia' },
  { key: 'cht_cruise', label: 'CHT cruise', min: 60, max: 200, step: 1, unit: '°C', group: 'Operating point' },
  { key: 'egt_cruise', label: 'EGT cruise', min: 500, max: 950, step: 5, unit: '°C', group: 'Operating point' },
  { key: 'oil_cruise', label: 'Oil cruise', min: 60, max: 140, step: 1, unit: '°C', group: 'Operating point' },
  { key: 'cV', label: 'Cooling authority', min: 0.001, max: 0.02, step: 0.0005, unit: '', group: 'Cooling', fmt: (v) => v.toFixed(4) },
  { key: 'redline_cht', label: 'CHT redline', min: 110, max: 260, step: 1, unit: '°C', group: 'Limits' },
];

const GROUPS = ['Powertrain', 'Thermal inertia', 'Operating point', 'Cooling', 'Limits'];

interface Props {
  open: boolean;
  onClose: () => void;
  active: UAVProfile | null;
  onApply: (p: UAVProfile) => void;
  onReset: () => void;
}

export default function ProfileDrawer({ open, onClose, active, onApply, onReset }: Props) {
  const [presets, setPresets] = useState<UAVProfile[]>([]);
  const [draft, setDraft] = useState<UAVProfile | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetch(`${API_HTTP}/api/profiles`)
      .then((r) => r.json())
      .then((d) => {
        setPresets(d.presets);
        setDraft((cur) => cur ?? active ?? d.default);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (open) setDraft((cur) => active ?? cur ?? presets[0] ?? null);
  }, [open]); // eslint-disable-line react-hooks/exhaustive-deps

  const dia = useMemo(() => {
    if (!draft) return null;
    const dt = 0.05;
    const rho = Math.max(
      Math.exp(-dt / draft.tau_egt),
      Math.exp(-dt / draft.tau_cht),
      Math.exp(-dt / draft.tau_oil),
    );
    const tauMax = Math.max(draft.tau_egt, draft.tau_cht, draft.tau_oil);
    return { rho, settling: 4 * tauMax, headroom: draft.redline_cht - draft.cht_cruise, cooling: draft.cV * 52 };
  }, [draft]);

  if (!open) return null;
  if (!draft) {
    return (
      <>
        <div className="drawer__scrim drawer__scrim--on" onClick={onClose} />
        <aside className="drawer drawer--on">
          <div className="drawer__body"><span className="label">Loading profiles — start the API (make api)</span></div>
        </aside>
      </>
    );
  }

  const set = (k: keyof UAVProfile, v: number) => setDraft({ ...draft, [k]: v });
  const applied = active && JSON.stringify(active) === JSON.stringify(draft);

  const doExport = () => {
    const blob = new Blob([JSON.stringify(draft, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${draft.id || 'uav'}.profile.json`;
    a.click();
    URL.revokeObjectURL(url);
  };
  const doImport = (f: File) => {
    f.text().then((t) => {
      try {
        setDraft({ ...draft, ...JSON.parse(t) });
      } catch {
        /* ignore malformed */
      }
    });
  };

  return (
    <>
      <div className="drawer__scrim drawer__scrim--on" onClick={onClose} />
      <aside className="drawer drawer--on">
        <div className="drawer__head">
          <div>
            <span className="label">UAV profile</span>
            <div className="drawer__title">{draft.name}</div>
          </div>
          <button className="tbtn" onClick={onClose} aria-label="Close">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M6 6l12 12M18 6L6 18" />
            </svg>
          </button>
        </div>

        <div className="drawer__body scroll-y">
          <div className="drawer__presets">
            {presets.map((p) => (
              <button
                key={p.id}
                className={'seg__btn' + (draft.id === p.id ? ' seg__btn--on' : '')}
                onClick={() => setDraft({ ...p })}
              >
                {p.name.split(' · ')[0]}
              </button>
            ))}
          </div>

          {dia && (
            <div className="drawer__readouts">
              <div className="ro">
                <span className="ro__k">Stability</span>
                <span className="ro__v" style={{ color: 'var(--ok)', fontSize: 13 }}>CONTRACTION ✓</span>
                <span className="ro__s">ρ = {dia.rho.toFixed(4)} &lt; 1</span>
              </div>
              <div className="ro">
                <span className="ro__k">Slowest mode</span>
                <span className="ro__v">{dia.settling.toFixed(0)}<span className="ro__u">s</span></span>
                <span className="ro__s">4·τ settling</span>
              </div>
              <div className="ro">
                <span className="ro__k">Redline headroom</span>
                <span className="ro__v" style={{ color: dia.headroom < 20 ? 'var(--caution)' : 'var(--text)' }}>
                  {dia.headroom.toFixed(0)}<span className="ro__u">°C</span>
                </span>
                <span className="ro__s">cruise → limit</span>
              </div>
              <div className="ro">
                <span className="ro__k">Cooling authority</span>
                <span className="ro__v">{dia.cooling.toFixed(2)}</span>
                <span className="ro__s">c_V·V</span>
              </div>
            </div>
          )}

          {GROUPS.map((g) => (
            <div key={g} className="drawer__group">
              <span className="label drawer__grouplabel">{g}</span>
              {SLIDERS.filter((s) => s.group === g).map((s) => {
                const v = draft[s.key] as number;
                return (
                  <div key={s.key} className="sld">
                    <div className="sld__top">
                      <span className="sld__label">{s.label}</span>
                      <span className="sld__val mono">
                        {s.fmt ? s.fmt(v) : v}
                        {s.unit && <span className="sld__unit"> {s.unit}</span>}
                      </span>
                    </div>
                    <input
                      type="range"
                      min={s.min}
                      max={s.max}
                      step={s.step}
                      value={v}
                      onChange={(e) => set(s.key, parseFloat(e.target.value))}
                    />
                  </div>
                );
              })}
            </div>
          ))}

          <span className="faint drawer__note">
            Cylinder count and altitude envelope are profile context in this build; full sensor-topology
            and mission-envelope adaptation are the next slice.
          </span>
        </div>

        <div className="drawer__foot">
          <button className="btn btn--primary" onClick={() => onApply(draft)} disabled={!!applied}>
            {applied ? 'Applied' : 'Apply profile'}
          </button>
          <button className="btn" onClick={onReset}>Baseline</button>
          <div style={{ flex: 1 }} />
          <button className="btn btn--ghost" onClick={doExport} title="Export JSON">Export</button>
          <button className="btn btn--ghost" onClick={() => fileRef.current?.click()} title="Import JSON">Import</button>
          <input
            ref={fileRef}
            type="file"
            accept="application/json"
            style={{ display: 'none' }}
            onChange={(e) => e.target.files?.[0] && doImport(e.target.files[0])}
          />
        </div>
      </aside>
    </>
  );
}
