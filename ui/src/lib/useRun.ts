import { useCallback, useEffect, useRef, useState } from 'react';
import type { Phase, RunData, RunSeries, ScenarioInfo, UAVProfile } from './types';
import { clamp } from './format';

export interface Cur {
  i: number;
  t: number;
  throttle: number;
  altitude_ft: number;
  domObs: number;
  domMirror: number;
  domResid: number;
  cht_obs: number;
  egt: number;
  oil_temp: number;
  oil_press: number;
  rpm: number;
  z_norm: number;
  cusum: number;
  health_true: number;
  health_idx: number;
  health: number;
  phase: Phase;
  statusLabel: string;
  advisory: string;
}

export type Mode = 'replay' | 'live';
export type LiveStatus = 'idle' | 'connecting' | 'streaming' | 'ended' | 'error';

const API_WS = 'ws://127.0.0.1:8008';
const API_HTTP = 'http://127.0.0.1:8008';
const SERIES_KEYS: (keyof RunSeries)[] = [
  't', 'throttle', 'altitude_ft', 'cht_obs', 'cht_mirror', 'egt_obs', 'egt_mirror',
  'oil_obs', 'oil_mirror', 'oil_press', 'rpm', 'z_norm', 'cusum', 'health_true', 'health_idx',
];

const ADVISORY: Record<string, Record<Phase, string>> = {
  default: { nominal: 'CONTINUE MISSION', anomaly: 'MONITOR · REDUCE POWER', isolated: 'RETURN TO BASE', critical: 'RETURN TO BASE' },
  injector_restriction: { nominal: 'CONTINUE MISSION', anomaly: 'MONITOR', isolated: 'REDUCE POWER · INSPECT', critical: 'RETURN TO BASE' },
  cylinder_misfire: { nominal: 'CONTINUE MISSION', anomaly: 'MONITOR', isolated: 'INSPECT IGNITION', critical: 'RETURN TO BASE' },
  sensor_drift: { nominal: 'CONTINUE MISSION', anomaly: 'MONITOR SENSOR', isolated: 'FLAG SENSOR · ENGINE NOMINAL', critical: 'FLAG SENSOR · ENGINE NOMINAL' },
  novel_fault: { nominal: 'CONTINUE MISSION', anomaly: 'MONITOR', isolated: 'UNKNOWN FAULT · INSPECT', critical: 'UNKNOWN FAULT · RETURN TO BASE' },
};

function derive(data: RunData, i: number): Cur {
  const s = data.series;
  const m = data.meta;
  const t = s.t[i];
  let phase: Phase = 'nominal';
  if (m.redline_t != null && t >= m.redline_t) phase = 'critical';
  else if (m.iso_t != null && t >= m.iso_t) phase = 'isolated';
  else if (m.detect_t != null && t >= m.detect_t) phase = 'anomaly';

  const d = m.dominant;
  const obs = d === 'egt' ? s.egt_obs[i] : d === 'oil' ? s.oil_obs[i] : s.cht_obs[i];
  const mir = d === 'egt' ? s.egt_mirror[i] : d === 'oil' ? s.oil_mirror[i] : s.cht_mirror[i];
  const hi = s.health_idx[i];
  const health = Math.round(clamp((hi - 0.4) / 0.6, 0, 1) * 100);
  const statusLabel =
    phase === 'nominal' ? 'NOMINAL'
      : m.fault === 'sensor_drift' ? `SENSOR DRIFT · CHT-${(m.sensor_channel ?? 0) + 1}`
      : phase === 'anomaly' ? 'ANOMALY DETECTED'
      : m.label.toUpperCase();
  const advisory = (ADVISORY[m.fault] ?? ADVISORY.default)[phase];

  return {
    i, t,
    throttle: s.throttle[i],
    altitude_ft: s.altitude_ft[i],
    domObs: obs,
    domMirror: mir,
    domResid: obs - mir,
    cht_obs: s.cht_obs[i],
    egt: s.egt_obs[i],
    oil_temp: s.oil_obs[i],
    oil_press: s.oil_press[i],
    rpm: s.rpm[i],
    z_norm: s.z_norm[i],
    cusum: s.cusum[i],
    health_true: s.health_true[i],
    health_idx: hi,
    health,
    phase,
    statusLabel,
    advisory,
  };
}

export const SPEEDS = [1, 5, 20, 60];

export function useRun() {
  const [index, setIndex] = useState<ScenarioInfo[] | null>(null);
  const [fault, setFault] = useState('cooling_degradation');
  const [mode, setMode] = useState<Mode>('replay');
  const [speed, setSpeed] = useState(20);
  const [profile, setProfile] = useState<UAVProfile | null>(null);

  // replay state
  const [data, setData] = useState<RunData | null>(null);
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(true);
  const raf = useRef(0);
  const last = useRef(0);
  const acc = useRef(0);

  // live state
  const [liveStatus, setLiveStatus] = useState<LiveStatus>('idle');
  const [liveTick, setLiveTick] = useState(0);
  const liveRef = useRef<RunData | null>(null);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    fetch('run_index.json')
      .then((r) => r.json())
      .then((idx) => {
        setIndex(idx.scenarios);
        if (idx.default) setFault(idx.default);
      })
      .catch(() => {});
  }, []);

  // ---- replay: load static JSON, or a server run when a UAV profile is active ----
  useEffect(() => {
    if (mode !== 'replay') return;
    setData(null);
    setFrame(0);
    const load = profile
      ? fetch(`${API_HTTP}/api/run`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ fault, profile }),
        }).then((r) => r.json())
      : fetch(`run_${fault}.json`).then((r) => r.json());
    load
      .then((d: RunData) => {
        setData(d);
        setFrame(0);
        setPlaying(true);
      })
      .catch(() => {});
  }, [fault, mode, profile]);

  // ---- replay: playback clock ----
  const replayN = data?.meta.n ?? 0;
  useEffect(() => {
    if (mode !== 'replay' || !data || !playing) return;
    last.current = performance.now();
    acc.current = 0;
    const tick = (now: number) => {
      const dtReal = (now - last.current) / 1000;
      last.current = now;
      acc.current += dtReal * speed;
      if (acc.current >= 1) {
        const adv = Math.floor(acc.current);
        acc.current -= adv;
        setFrame((f) => {
          const nf = f + adv;
          if (nf >= replayN - 1) {
            setPlaying(false);
            return replayN - 1;
          }
          return nf;
        });
      }
      raf.current = requestAnimationFrame(tick);
    };
    raf.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf.current);
  }, [mode, data, playing, speed, replayN]);

  // ---- live: WebSocket stream ----
  const [liveEpoch, setLiveEpoch] = useState(0);
  useEffect(() => {
    if (mode !== 'live') return;
    liveRef.current = null;
    setLiveTick(0);
    setLiveStatus('connecting');
    let ws: WebSocket;
    try {
      const pq = profile ? `&profile=${encodeURIComponent(JSON.stringify(profile))}` : '';
      ws = new WebSocket(`${API_WS}/api/stream/${fault}?speed=${speed}${pq}`);
    } catch {
      setLiveStatus('error');
      return;
    }
    wsRef.current = ws;
    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      if (msg.type === 'meta') {
        const series = Object.fromEntries(SERIES_KEYS.map((k) => [k, [] as number[]])) as unknown as RunSeries;
        liveRef.current = { meta: msg.meta, series };
        setLiveStatus('streaming');
      } else if (msg.type === 'frame' && liveRef.current) {
        const s = liveRef.current.series as unknown as Record<string, number[]>;
        for (const k of SERIES_KEYS) s[k].push(msg.frame[k]);
        setLiveTick(msg.i);
      } else if (msg.type === 'end') {
        setLiveStatus('ended');
      }
    };
    ws.onerror = () => {
      setLiveStatus('error');
      if (!liveRef.current) setMode('replay'); // server offline -> graceful fallback
    };
    ws.onclose = () => setLiveStatus((s) => (s === 'streaming' ? 'ended' : s));
    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [mode, fault, speed, liveEpoch, profile]);

  const restart = useCallback(() => {
    if (mode === 'live') {
      setLiveEpoch((e) => e + 1);
    } else {
      setFrame(0);
      setPlaying(true);
    }
  }, [mode]);

  const toggle = useCallback(() => {
    if (mode === 'live') return;
    setFrame((f) => (f >= (replayN ? replayN - 1 : 0) ? 0 : f));
    setPlaying((p) => !p);
  }, [mode, replayN]);

  const liveData = liveRef.current;
  const activeData = mode === 'live' ? liveData : data;
  const n = mode === 'live' ? liveData?.series.t.length ?? 0 : replayN;
  const activeFrame = mode === 'live' ? Math.max(0, (liveData?.series.t.length ?? 1) - 1) : frame;
  const cur = activeData && n > 0 ? derive(activeData, clamp(activeFrame, 0, n - 1)) : null;

  return {
    data: activeData,
    index,
    fault,
    setFault,
    mode,
    setMode,
    profile,
    setProfile,
    liveStatus,
    liveTick,
    frame: activeFrame,
    setFrame,
    playing: mode === 'live' ? liveStatus === 'streaming' : playing,
    setPlaying,
    speed,
    setSpeed,
    cur,
    restart,
    toggle,
    n,
  };
}
