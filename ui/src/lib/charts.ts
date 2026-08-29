import type { RunData, RunMeta } from './types';
import type { Marker } from '../components/LineChart';

/** Literal colours (SVG attributes can't resolve CSS vars). Mirrors tokens. */
export const C = {
  obs: '#d1685e',
  mirror: '#8fb2c6',
  egt: '#caa05c',
  oil: '#7f9bbf',
  rpm: '#9aa1a8',
  z: '#8fb2c6',
  cusum: '#9a86c0',
  etaTrue: '#6fae86',
  etaHat: '#8fb2c6',
  detect: '#caa05c',
  iso: '#6fae86',
  redline: '#d1685e',
  evalC: '#7f9bbf',
};

export function evMarks(m: RunMeta): Marker[] {
  const a: Marker[] = [];
  if (m.detect_t != null) a.push({ t: m.detect_t, color: C.detect, label: 'DETECT' });
  if (m.iso_t != null) a.push({ t: m.iso_t, color: C.iso, label: 'ISOLATE' });
  if (m.redline_t != null) a.push({ t: m.redline_t, color: C.redline, label: 'REDLINE', dash: '2 3' });
  return a;
}

export function scrubMarks(m: RunMeta): { t: number; color: string }[] {
  const a: { t: number; color: string }[] = [];
  if (m.detect_t != null) a.push({ t: m.detect_t, color: C.detect });
  if (m.iso_t != null) a.push({ t: m.iso_t, color: C.iso });
  if (m.redline_t != null) a.push({ t: m.redline_t, color: C.redline });
  return a;
}

/** The channel where the isolated fault shows up — drives the "twin" charts. */
export function domChannel(data: RunData) {
  const s = data.series;
  const d = data.meta.dominant;
  if (d === 'egt') return { obs: s.egt_obs, mirror: s.egt_mirror, label: 'Exhaust gas temp', unit: '°C', redline: 880, color: C.egt };
  if (d === 'oil') return { obs: s.oil_obs, mirror: s.oil_mirror, label: 'Oil temperature', unit: '°C', redline: 130, color: C.oil };
  return { obs: s.cht_obs, mirror: s.cht_mirror, label: 'Cylinder head temp', unit: '°C', redline: data.meta.redline, color: C.obs };
}
