export interface Diagnosis {
  fault: string;
  scores: Record<string, number>;
  residual_norm: number;
  evidence: boolean;
  cosine?: number;
}

export interface Rul {
  suppressed?: boolean;
  H_now?: number;
  rate?: number;
  rul_p10?: number;
  rul_p50?: number;
  rul_p90?: number;
  mission_margin?: number;
  t_eval?: number;
  predicted_eol?: number;
}

export type Channel = 'cht' | 'egt' | 'oil';

export interface RunMeta {
  fault: string;
  label: string;
  dominant: Channel;
  h_fail: number | null;
  eligible: boolean;
  dt: number;
  n: number;
  redline: number;
  n_cyl?: number;
  detect_t: number | null;
  iso_t: number | null;
  redline_t: number | null;
  eval_t: number | null;
  lead_time: number | null;
  cusum_fire: number;
  sensor_channel: number;
  diagnosis: Diagnosis;
  rul: Rul | null;
  profile?: UAVProfile | null;
}

export interface RunSeries {
  t: number[];
  throttle: number[];
  altitude_ft: number[];
  cht_obs: number[];
  cht_mirror: number[];
  cht1: number[];
  cht2: number[];
  cht3: number[];
  cht4: number[];
  cht_cyl?: number[][];
  egt_obs: number[];
  egt_mirror: number[];
  oil_obs: number[];
  oil_mirror: number[];
  oil_press: number[];
  rpm: number[];
  z_norm: number[];
  cusum: number[];
  health_true: number[];
  health_idx: number[];
}

export interface RunData {
  meta: RunMeta;
  series: RunSeries;
}

export interface ScenarioInfo {
  id: string;
  label: string;
  dominant: Channel;
  detect_t: number | null;
  lead_time: number | null;
  eligible: boolean;
  rul_p50: number | null;
}

export interface UAVProfile {
  id: string;
  name: string;
  p_max_kw: number;
  omega_max: number;
  n_cyl: number;
  tau_cht: number;
  tau_egt: number;
  tau_oil: number;
  cht_cruise: number;
  egt_cruise: number;
  oil_cruise: number;
  cV: number;
  redline_cht: number;
  cruise_alt_ft: number;
}

export interface RunIndex {
  scenarios: ScenarioInfo[];
  default: string;
}

export type Phase = 'nominal' | 'anomaly' | 'isolated' | 'critical';
export type Tone = 'ok' | 'caution' | 'alert' | 'info' | 'neutral';
