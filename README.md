<div align="center">

# AeroΔ

### Contraction-Certified Grey-Box Digital Twin for Aero-Piston MALE-UAV Engines

**SIH26054 · DRDO — real-time engine health, fault prediction & mission-reliability**

![Problem](https://img.shields.io/badge/SIH-26054-0b5fa5)
![Org](https://img.shields.io/badge/DRDO-Robotics%20%26%20Drones-1f6f43)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-CPU-ee4c2c?logo=pytorch&logoColor=white)
![ONNX](https://img.shields.io/badge/ONNX%20Runtime-11%20KB%20core-005ceb?logo=onnx&logoColor=white)
![React](https://img.shields.io/badge/React%20%2B%20TS-console-61dafb?logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-WebSocket-009688?logo=fastapi&logoColor=white)
![Scope](https://img.shields.io/badge/scope-advisory--only-a9791f)
![License](https://img.shields.io/badge/license-MIT-green)

*A provably-stable physics twin runs beside the real engine. It watches the gap between them,*
*and turns that gap into a timely, explainable recommendation for the crew —*
*often hundreds of seconds before a fixed red-line would ever trip.*

<br/>

<img src="docs/screenshots/aerodelta-overview.png" alt="AeroΔ operator console: cooling degradation isolated, verdict Return to Base" width="100%"/>

<sub><b>Cooling-loss run:</b> the twin flags the drift, isolates cooling degradation, and advises <i>Return to Base</i> long before the red-line.</sub>

<br/>

Built for **Smart India Hackathon 2026** · Problem statement **SIH26054** (DRDO, Robotics &amp; Drones) · by [Aaditya Soni](https://github.com/Aqwerty321)

</div>

---

> [!IMPORTANT]
> **One engine object, four jobs.** A grey-box twin, run **dual-path**, with a stability proof.
> **① Synchronize** — the healthy mirror. **② Detect** — whitened innovation + CUSUM.
> **③ Diagnose** — signature projection → physical θ-inversion (parameters, in real units).
> **④ Prognose** — Gamma first-passage-time RUL + mission margin.
> All figures below come from **physics-based simulation** on a *generic* Rotax-912-class
> reference engine — this is an **advisory-only** research demonstrator, **not** a DRDO model,
> and it **never actuates** the engine. The live hardware demo is the second SIH round.

**Jump to:** [Why it's hard](#1--the-problem) · [The core idea](#2--the-core-idea--one-object-four-jobs) · [Architecture](#3--system-architecture) · [The live loop](#4--the-live-loop) · [The four jobs (with math)](#5--inside-the-four-jobs) · [Why you can trust it](#6--safety-rails) · [Thermal field + FNO](#7--the-thermal-field--fno) · [Any-UAV kernel](#8--any-uav-kernel) · [Edge](#9--edge-deployment) · [Evidence](#10--evidence) · [Repo map](#11--repo-map) · [Quickstart](#12--quickstart) · [Screenshots](#13--dashboard-tour) · [API](#14--api-reference) · [Docs](#15--documents) · [Honesty](#16--honesty--scope) · [Author](#author)

---

## At a glance

| | |
|---|---|
| **What** | A digital twin that predicts a *healthy* engine second-by-second, watches the residual, and warns early. |
| **Why grey-box** | Mostly trusted engine physics + a tiny, **bounded, certified** learned part. Provably can't drift off or hide a fault. |
| **Why no dataset** | No run-to-failure data exists for this class of engine. The twin learns from **healthy flights only**. |
| **Headline mechanism** | Detect the **onset of drift** (residual leaves the noise floor), not the absolute limit → **≈427 s** of warning in the cooling-loss run. |
| **Footprint** | Full twin step **≈7 µs/sample** on one CPU core, exported to an **≈11 KB** ONNX core — no GPU. |
| **Portability** | Re-target to any airframe by turning **labelled physical knobs**, not by collecting new fault data. |
| **Honesty** | Every number is simulation-derived, reproducible from the model, and shipped with **calibrated uncertainty**. |

---

## 1 · The Problem

A MALE (Medium-Altitude, Long-Endurance) UAV flies **20+ hours** on a **single small piston engine**.
There is **no co-pilot** and **no second engine**. If that engine fails unnoticed, the aircraft is lost.

```mermaid
mindmap
  root(("Why this is hard"))
    No data
      no run-to-failure logs exist
      can't train a supervised fault classifier
      pure black-box AI has nothing to learn from
    Real-time + edge
      must run on a tiny onboard computer
      no GPU, little power, little memory
    Must be trusted
      an AI that "acts" on a flight engine must be certifiable
      a wrong alarm is as bad as a missed one
    Early enough to matter
      a fixed red-line trips only after the limit is crossed
      by then it is often too late to act
    Every airframe differs
      power, cooling, cylinders, altitude envelope
      retraining per airframe does not scale
```

The trap: a **pure black-box** model needs failure data that doesn't exist, and can't be certified for flight.
A **pure look-up red-line** only fires *after* a limit is already crossed — zero warning. AeroΔ threads the needle.

---

## 2 · The Core Idea — one object, four jobs

Run a **healthy digital twin** of the engine, conditioned on the *same inputs the real engine sees*
(throttle, altitude, airspeed, air temperature). The **residual** — measured minus predicted — is
near-zero sensor noise on a healthy engine. A fault is then the **only** thing that can move it.

```mermaid
flowchart LR
  U["Flight inputs u(t)<br/>throttle · altitude · airspeed · ΔT"] --> TWIN
  ENG["Real engine<br/>(measured y)"] --> RES
  subgraph TWIN["Grey-box twin (contraction-certified)"]
    P["mean-value physics"] --> M["healthy prediction x̂"]
  end
  TWIN --> RES{{"residual r = y − x̂<br/>≈ noise when healthy"}}
  RES --> J1["① Synchronize"]
  RES --> J2["② Detect"]
  RES --> J3["③ Diagnose"]
  RES --> J4["④ Prognose"]
  J1 & J2 & J3 & J4 --> OUT["Advisory verdict<br/>continue · return · land"]
```

Four jobs, **one shared object** (the twin), so every answer is consistent with the same physics:

| # | Job | Question it answers | Method |
|---|-----|---------------------|--------|
| ① | **Synchronize** | "What should a *healthy* engine read right now?" | open-loop mean-value mirror (never chases the fault) |
| ② | **Detect** | "Is the gap real, or just noise?" | whitened innovation + CUSUM persistence test |
| ③ | **Diagnose** | "*Which* part is failing, and how badly?" | signature projection → physical θ-inversion |
| ④ | **Prognose** | "*How long* until the limit?" | Gamma first-passage-time RUL + mission margin |

---

## 3 · System Architecture

Everything, grouped by role. Solid arrows are the live signal path; dotted arrows are the on-demand / deploy paths.

```mermaid
flowchart TB
  subgraph SENSE["① SENSE — the real engine bus"]
    direction LR
    S1["Engine sensors<br/>EGT · CHT×N · oil T/P · RPM · MAP · fuel"]
    S2["Flight condition<br/>throttle · altitude · airspeed · ΔT_amb"]
  end
  CAN["<b>CAN bus reader</b><br/>SocketCAN + DBC<br/>named, unit-correct signals"]
  subgraph TWIN["② MODEL — grey-box digital twin"]
    direction TB
    MIR["<b>Healthy mirror</b> (K = 0)<br/>pure physics · never chases the fault"]
    OBS["<b>Kalman observer</b> (noise-sized K)<br/>rejects benign nuisance · freezes on anomaly"]
    CPL["<b>Bounded neural coupling</b><br/>on-demand · certified · |g| ≤ bound"]
  end
  R{{"<b>Residual & whitened innovation</b><br/>r = y − mirror · z = innov / √S"}}
  subgraph JOBS["③ DECIDE — four jobs on one object"]
    direction TB
    J1["<b>Synchronize</b><br/>keep the mirror healthy"]
    J2["<b>Detect</b> · CUSUM<br/>persistence test"]
    J3["<b>Diagnose</b> · signature match<br/>+ physical θ-inversion"]
    J4["<b>Prognose</b> · Gamma-FPT<br/>RUL + mission margin"]
  end
  ADV["<b>Advice to crew</b><br/>continue · return · land<br/>(advisory only)"]
  subgraph EDGE["④ RUN — edge + ground"]
    direction LR
    E1["<b>ONNX core</b><br/>~7 µs · 11 KB · 1 CPU"]
    E2["<b>FastAPI + WebSocket</b>"]
    E3["<b>React + TypeScript</b><br/>operator console"]
  end
  S1 --> CAN
  S2 --> CAN
  CAN ==> MIR
  CAN ==> OBS
  MIR --> R
  OBS --> R
  CPL -. sharpens .-> MIR
  R ==> J1
  R ==> J2
  R ==> J3
  R ==> J4
  J1 ==> ADV
  J2 ==> ADV
  J3 ==> ADV
  J4 ==> ADV
  MIR -. compiled .-> E1
  ADV ==> E2 ==> E3
```

---

## 4 · The Live Loop

Every **50 ms** sample, the same loop runs. On healthy data it stays silent; a sustained drift lights it up.

```mermaid
sequenceDiagram
    autonumber
    participant BUS as CAN bus
    participant TWIN as Grey-box twin
    participant DET as Detector CUSUM
    participant DIA as Diagnoser
    participant PRO as Prognoser
    participant GCS as Operator console
    loop every 50 ms sample
        BUS->>TWIN: measured y(t) + inputs u(t)
        TWIN->>TWIN: mirror = physics(u), then z = (y - xhat)/sqrt(S)
        TWIN->>DET: whitened residual z
        DET->>DET: g = max(0, g + norm(z)^2 - kappa)
        alt g exceeds h_fire (sustained drift)
            DET->>TWIN: freeze gain (K to 0), cannot null the fault
            DET->>DIA: fault confirmed
            DIA->>DIA: project residual to signature + theta-inversion
            DIA->>PRO: health index H(t)
            PRO->>GCS: RUL band + mission margin + verdict
        else innovation still white
            DET-->>GCS: healthy, nominal
        end
    end
```

---

## 5 · Inside the Four Jobs

### ① Synchronize — the healthy mirror

The mirror is a **mean-value** engine model: steady-state maps passed through first-order thermal lags.
Atmosphere first (ISA troposphere):

$$T = T_0 - L\,h + \Delta T, \qquad p = p_0\!\left(\frac{T_0 - L h}{T_0}\right)^{5.256}, \qquad \rho = \frac{p}{R\,T}$$

with $T_0 = 288.15\ \mathrm{K}$, $L = 6.5\times10^{-3}\ \mathrm{K/m}$, $R = 287.05\ \mathrm{J\,kg^{-1}K^{-1}}$.
Each thermal channel is a discrete first-order pole toward its steady-state target $\bar x_s(u)$:

$$x_s[k] = a_s\,x_s[k-1] + (1 - a_s)\,\bar x_s(u), \qquad a_s = e^{-\Delta t / \tau_s}$$

Time constants: $\tau_\text{EGT}=2\,$s, $\tau_\text{CHT}=20\,$s, $\tau_\text{oil}=90\,$s. The steady-state maps
carry the health parameters $\theta = (\eta_c, c_\text{inj}, \mu_f, \eta_\text{comb})$ — nominal $1.0$:

$$T_\text{cht} = T_\text{amb} + \frac{g_\text{cht}\,\theta_\text{thr}}{\eta_c\,(1 + c_V V)}, \quad
  T_\text{egt} = E_0 + g_\text{egt}\,\theta_\text{thr}\,\ell(c_\text{inj}) - k_\text{mis}(1-\eta_\text{comb}), \quad
  T_\text{oil} = T_\text{amb} + g_\text{oil}\,\mu_f\,\theta_\text{thr}$$

The mirror always evaluates these at **nominal health** — so it predicts the *healthy* engine, and the fault
shows up entirely in the residual. Per-cylinder CHT sensors are combined by **median**, so one bad sensor can't move it.

### ② Detect — whitened innovation + CUSUM

A second path — a **noise-sized Kalman observer** — whitens the residual so detection is calibrated:

$$\hat x^- = a\hat x + (1-a)\bar x, \quad P^- = a^2 P + q, \quad S = P^- + r, \quad z = \frac{y - \hat x^-}{\sqrt S}$$

On a healthy engine $z \sim \mathcal N(0, 1)$ and $\lVert z \rVert^2 \sim \chi^2_3$. A **CUSUM** accumulates the excess:

$$g[k] = \max\!\big(0,\ g[k-1] + \lVert z[k]\rVert^2 - \kappa\big), \qquad \text{fire when } g > h_\text{fire}$$

with hysteresis (clear below $h_\text{clear}$) to stop chatter ($\kappa=4,\ h_\text{fire}=40,\ h_\text{clear}=8$).

> [!TIP]
> **This is where the 400+ seconds of warning comes from.** A small *persistent* bias — even below the
> per-sample noise — makes $g$ ramp and cross threshold at the **onset of drift**, not when the raw signal
> finally reaches the limit. We watch the residual, not the red-line.

```mermaid
flowchart LR
  A["t = 0 s<br/>healthy cruise<br/>residual ≈ white noise"] --> B["t ≈ 500 s<br/>fault onset<br/>tiny persistent bias"]
  B --> C["t ≈ 551 s<br/><b>CUSUM fires — DETECT</b><br/>~51 s after onset"]
  C --> D["◄── 427 s warning window ──►"]
  D --> E["t ≈ 979 s<br/>CHT hits 135 °C<br/><b>RED-LINE</b>"]
```

$$\boxed{\ \text{lead time} \;=\; t_\text{red-line} - t_\text{detect} \;\approx\; 979 - 551 \;=\; 427\ \text{s}\ }$$

*(A fixed red-line, by construction, has **zero** lead time. Exact values shift a little with seed and airframe.)*

### ③ Diagnose — signature projection + θ-inversion

Each fault is a **direction** in the standardized residual space $[\,T_\text{egt}, T_\text{cht}, T_\text{oil}\,]$.
We project the residual onto the unit signatures and take the best alignment — but only if it's *decisive*:

$$\hat f = \arg\max_f\ \langle z, \hat u_f\rangle, \qquad \cos = \frac{\langle z, \hat u_{\hat f}\rangle}{\lVert z\rVert}$$

| fault | signature $\hat u_f$ | physical tell |
|---|---|---|
| cooling degradation | $[\,0, +1, 0\,]$ | CHT rises (slow, $\tau\approx20$ s) |
| injector restriction | $[\,+1, 0, 0\,]$ | EGT rises (lean) + RPM sag |
| lubrication degradation | $[\,0, 0, +1\,]$ | oil temperature climbs |
| cylinder misfire | $[\,-1, 0, 0\,]$ | EGT drops (intermittent) |

> [!NOTE]
> If the residual is clearly present ($\lVert z\rVert \ge$ min-norm) but aligns with **no** known signature
> ($\cos < 0.8$), the verdict is **"unknown fault"** — *never* a forced wrong class. Honest by construction.

Severity is a **physical inversion**, in real units (not a score). For cooling:

$$\hat\eta_c = \frac{T^\text{mirror}_\text{cht} - T_\text{amb}}{T^\text{obs}_\text{cht} - T_\text{amb}} \in [0.2,\ 1.2]$$

### ④ Prognose — Gamma first-passage-time RUL

The health index $H(t)$ (e.g. estimated $\eta_c$) drifts toward a failure threshold $H_\text{fail}$.
We fit the recent drift and roll a **Gamma-increment** process forward by Monte-Carlo to a first-passage distribution:

$$\Delta H \sim \text{Gamma}(k, \theta), \qquad \text{RUL} = \inf\{\,t : H(t) \le H_\text{fail}\,\} \;\Rightarrow\; [\text{RUL}_{p10},\, \text{RUL}_{p50},\, \text{RUL}_{p90}]$$

```mermaid
flowchart LR
  H["Health index H(t)<br/>physical θ-inversion"] --> TR{"persistent<br/>downward trend?"}
  TR -- "no" --> EV["event, not wear<br/>RUL n/a (e.g. misfire)"]
  TR -- "yes" --> MC["Gamma-increment<br/>Monte-Carlo<br/>first passage to H_fail"]
  MC --> B["RUL band<br/>p10 · p50 · p90"]
  B --> CF["split-conformal<br/>calibrated coverage"]
  CF --> MM["mission margin<br/>P(RUL &gt; remaining + reserve)"]
```

RUL is **suppressed** unless a genuine, persistent downward trend exists — an abrupt anomaly is an *event*, not wear.
The band is wrapped in **split-conformal** calibration so its coverage is honest (measured **87.5 %** vs a **90 %** target).

---

## 6 · Safety Rails

Why an evaluator can trust an AI in the loop of a flight engine:

```mermaid
stateDiagram-v2
    [*] --> Healthy
    Healthy --> Watching: residual leaves noise floor
    Watching --> Healthy: g < h_clear (was just noise)
    Watching --> Fired: g > h_fire (sustained drift)
    Fired --> Frozen: gain K → 0 (cannot null the fault)
    Frozen --> Diagnosing: signature projection
    Diagnosing --> Prognosing: persistent wear trend
    Diagnosing --> Unknown: aligns with no signature
    Prognosing --> [*]: RUL + advice
    Unknown --> [*]: insufficient evidence
```

- **Contraction certificate.** The mirror is a proven contraction; errors *shrink*, never blow up. The bounded
  coupling is spectrally constrained so the augmented twin stays a contraction, certified numerically per channel:

  $$a_s + (1 - a_s)\,L_{g,s} < 1, \qquad L_{g,s} = \max_x\ \Big\lVert \tfrac{\partial g_s}{\partial x_\text{state}} \Big\rVert_1$$

- **Bounded, on-demand coupling.** The learned term $g(x,u)$ is a $\tanh$ scaled by a fixed `bound` (≈4/1.5/1 °C),
  so it can reshape the healthy baseline by at most a few degrees and **cannot absorb a fault** larger than that.
  A **whiteness gate** keeps it at *zero* while the innovation looks white — pure physics until physics falls short.
- **Gain-freeze.** On a confirmed anomaly the observer gain goes to zero, so it **cannot** quietly null the growing fault.
- **Unknown-fault gate.** No forced classes (see ③). **Advisory-only.** It informs the crew and never actuates the engine.

---

## 7 · The Thermal Field + FNO

The one genuinely-PDE subsystem: steady 2-D heat conduction over a cylinder-head cross-section with a
spatially-varying cooling-effectiveness field $\eta(x,y)$. A localized drop in $\eta$ (a fouled coolant
passage / baffle failure) produces a **resolved hot-spot**.

$$\nabla\!\cdot\!\big(\nabla T\big) + q(x,y) = \eta(x,y)\,h_c\,\big(T - T_\text{cool}\big)$$

A finite-difference (Jacobi) solver generates $(\eta \rightarrow T)$ pairs on a $32\times32$ grid; a **Fourier
Neural Operator** learns that *field-to-field* map so inference is instant (test rel-L2 **≈ 2.4 %**). This is the
**Thermal** dashboard tab.

<img src="docs/screenshots/aerodelta-thermal.png" alt="Thermal tab: FNO surrogate of the cylinder-head temperature field" width="100%"/>

```mermaid
flowchart LR
  ETA["cooling field η(x,y)<br/>32×32"] --> FD["finite-difference<br/>heat solver (truth)"]
  FD --> DS["(η → T) dataset"]
  DS --> FNO["Fourier Neural Operator<br/>field → field surrogate"]
  FNO --> HS["instant hot-spot map<br/>rel-L2 ≈ 2.4 %"]
```

---

## 8 · Any-UAV Kernel

Because the twin is grey-box physics, re-targeting to a new UAV is **turning labelled knobs**, not collecting a
fault dataset. `params_from_profile` builds a fully-calibrated `EngineParams` in **closed form**, and the
contraction certificate holds across the envelope.

```mermaid
mindmap
  root(("UAV profile<br/>= a point on the<br/>engine manifold"))
    MALE · Rotax-912
      73.5 kW · 4 cyl
      redline 135 °C · 18 kft
    Tactical · 2-stroke
      12 kW · 2 cyl
      runs hot · redline 210 °C
    HALE · heavy-fuel
      100 kW · 4 cyl
      big thermal mass · 40 kft
    Knobs
      P_max · ω_max · n_cyl
      τ_egt · τ_cht · τ_oil
      cruise temps · cV
      redline · cruise altitude
    Auto-calibrate
      recover τ from one healthy flight
      per-channel confidence
      un-excited channel keeps its prior
```

The **UAV** button in the dashboard opens a slider drawer with these presets, **live physics readouts**
(contraction margin, slowest-mode settling, redline headroom, cooling authority), JSON export/import, and
**Apply** — which recomputes the whole twin server-side so detection latency, redline and RUL all adapt.
Design + tier plan: [Parametric UAV spec](reports/AeroDelta_Parametric_UAV_Spec.md).

---

## 9 · Edge Deployment

The observer recurrence exports to a tiny **ONNX** core that runs bit-close (FP32) on `onnxruntime` — no GPU.

| metric | value | how measured |
|---|---|---|
| per-sample twin step | **≈ 7 µs** | `scripts/benchmark_edge.py`, one CPU thread |
| real-time factor | **≈ 6,800×** | 7 µs vs the 50 ms sample period |
| exported core size | **≈ 11 KB** | ONNX export of the observer recurrence |
| accelerator | **none** | pure CPU, FP32 |

<img src="docs/screenshots/aerodelta-edge.png" alt="Edge tab: per-sample latency histogram, median 7.4 µs" width="100%"/>

---

## 10 · Evidence

> [!WARNING]
> **All results are from physics-based simulation** and are reproducible from the model — there is no prototype
> yet. Numbers are reported with method + calibrated uncertainty. The live hardware demo is the **second SIH round**.

**Isolation & detection** — held-out sweep, 4 faults × 3 severities × 3 seeds = **36 runs** (`scripts/validate.py`):

| fault | precision | recall | F1 | detect latency p50 (s after onset) |
|---|---|---|---|---|
| cooling degradation | 1.00 | 1.00 | 1.00 | 49 |
| injector restriction | 1.00 | 1.00 | 1.00 | 233 |
| lubrication degradation | 1.00 | 1.00 | 1.00 | 64 |
| cylinder misfire | 1.00 | 1.00 | 1.00 | 0.5 |

Accuracy **1.000**, macro-F1 **1.000** across the sweep.

**Robustness** (`scripts/robustness.py`): **30** healthy missions → **0** false alarms, ROC-AUC **1.000**,
graceful detection-latency vs severity, honest sensor-noise envelope (holds to 1× design σ).

**Baselines** (`scripts/benchmark_baselines.py`) — *method behaviour on synthetic engines, not a field number*:

| method | lead time (s) | off-distribution generalization | off-dist false alarms |
|---|---|---|---|
| **AeroΔ** (re-parameterised, no retrain) | **427** | **0.93** | **0.0** |
| static red-line | 0 *(by definition)* | 0.40 | — |
| LSTM (trained on one airframe) | 379 | 0.62 | 0.5 |

**Calibration** (`scripts/conformal_rul.py`): split-conformal RUL band, **87.5 %** empirical coverage vs **90 %** target.
**Thermal** (`scripts/train_fno.py`): FNO field surrogate, test rel-L2 **≈ 2.4 %**.

### Reproduce the vertical slice

```bash
uv run scripts/run_vertical_slice.py
```

```text
detect @ ~539s | redline @ ~966s | lead time ~427s
isolated: cooling_degradation @ ~577s   (cooling +3.0 vs injector/lube ~0)
RUL p50≈669s  band≈[652, 685]  predicted EoL @ ~1428s  (true ~1400s)  mission_margin=0
```

Figure: [reports/figures/vertical_slice.png](reports/figures/vertical_slice.png) — healthy mirror vs observed
CHT, the whitened innovation, CUSUM firing before the static red-line, and estimated $\eta_c$ tracking truth
with a predicted end-of-life band.

---

## 11 · Repo Map

```text
aerodelta/            # the physics + estimation package
├─ atmosphere.py      # ISA troposphere (T, p, ρ, density ratio)
├─ mission.py         # exogenous inputs u(t): climb → cruise @ 18 kft
├─ plant.py           # nonlinear mean-value simulator + PHYSICAL fault injection
├─ twin.py            # dual-path: healthy mirror (K=0) + noise-sized Kalman observer
├─ detect.py          # CUSUM on the whitened innovation (hysteresis)
├─ diagnose.py        # signature projection + physical θ-inversion + unknown gate
├─ prognose.py        # Gamma-process first-passage-time RUL + mission margin
├─ coupling.py        # bounded, spectrally-constrained neural coupling (certified)
├─ thermal_field.py   # 2-D cylinder-head heat PDE (finite-difference solver)
├─ fno.py             # Fourier Neural Operator (field → field surrogate)
├─ profiles.py        # UAV parameter manifold + presets + closed-form recalibration
├─ autocal.py         # recover thermal time-constants from one healthy flight
├─ canbus.py          # virtual CAN bus replay (HIL-lite)
├─ pipeline.py        # end-to-end scenario runner (plant → twin → detect → diagnose → prognose)
└─ serialize.py       # run → dashboard JSON
config/               # engine.dbc · signals.yaml · faults.yaml   (stable contracts)
scripts/              # validate · robustness · benchmark_* · conformal_rul · train_* · export_* · can_replay
server/               # FastAPI app: REST + WebSocket streaming
ui/                   # React + TypeScript dashboard (8 tabs, Replay + Live)
reports/              # design docs, specs, pitch decks, figures
tools/                # PDF parsing + pptx builders + diagram renderer
docs/                 # dashboard screenshots + original SIH26054 dossiers and template
```

Module dependencies (dotted = optional / on-demand):

```mermaid
flowchart TB
  atmosphere --> plant
  atmosphere --> twin
  mission --> plant
  plant --> twin
  plant --> pipeline
  twin --> pipeline
  detect --> pipeline
  diagnose --> pipeline
  prognose --> pipeline
  coupling -.-> twin
  profiles --> pipeline
  thermal_field --> fno
  pipeline --> serialize
  pipeline --> server["server/app.py"]
  serialize --> ui["ui/ · React"]
  server --> ui
```

---

## 12 · Quickstart

One-command interface via the [Makefile](Makefile):

```bash
git clone https://github.com/Aqwerty321/aerodelta && cd aerodelta
make install      # uv sync + npm install
make data         # regenerate dashboard JSON (run · validation · robustness · edge · fleet)
make api          # live streaming API   → http://127.0.0.1:8008
make dev          # dashboard            → http://127.0.0.1:5173
make verify       # CLI vertical slice + typecheck/build the UI
```

Deeper runs:

```bash
make thermal      # train + export the FNO thermal field  (~5 min, CPU)
make coupling     # train + CERTIFY the bounded neural coupling
make benchmark    # AeroΔ vs static red-line vs LSTM baseline
make conformal    # split-conformal RUL band calibration
make can          # replay a scenario through a virtual CAN bus (HIL-lite)
make fleet        # regenerate the fleet digital-thread snapshot
```

Requirements: **Python 3.11+** (managed by [`uv`](https://docs.astral.sh/uv/)) and **Node** (for the UI).
Torch is pinned to the **CPU** wheel — no GPU anywhere.

---

## 13 · Dashboard Tour

Industrial, tab-based ground-control console (React + TS). **Scenario selector** for all four deep faults,
with **Replay** (offline JSON) or **Live** (WebSocket) playback.

```mermaid
flowchart LR
  subgraph gen["generate — uv run scripts/…"]
    A1[export_run] --> D1[run_*.json]
    A2[validate] --> D2[validation.json]
    A3[robustness] --> D3[robustness.json]
    A4[benchmark_edge] --> D4[latency.json]
    A5[train_fno] --> D5[thermal_field.json]
    A6[export_fleet] --> D6[fleet.json]
  end
  D1 --> UIP["ui/public/*.json"]
  D2 --> UIP
  D3 --> UIP
  D4 --> UIP
  D5 --> UIP
  D6 --> UIP
  UIP --> DASH["React dashboard — Replay"]
  SRV["server/app.py · FastAPI + WS"] --> DASHL["React dashboard — Live"]
```

| Tab | Shows |
|---|---|
| **Overview** | mission state, verdict, headline health |
| **Twin** | healthy mirror vs observed, channel-aware to each fault's dominant signature |
| **Diagnostics** | signature scores, isolated fault, physical severity |
| **Prognostics** | Gamma first-passage RUL band (wear) or "event · RUL n/a" (misfire) |
| **Replay** | scrub any exported run |
| **Validation** | fault-vs-fault confusion matrix + detection latency |
| **Thermal** | FNO surrogate of the 2-D cylinder-head heat field (hot-spot resolves as cooling degrades) |
| **Edge** | per-sample twin latency + ONNX core export |

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/aerodelta-live.png" alt="Overview, healthy cruise"/><br/><sub><b>Overview · healthy.</b> Twin synchronized, verdict <i>Continue Mission</i>.</sub></td>
    <td width="50%"><img src="docs/screenshots/aerodelta-diagnostics.png" alt="Diagnostics tab"/><br/><sub><b>Diagnostics.</b> Signature scores isolate cooling degradation; CUSUM fires before the red-line (427 s lead).</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/aerodelta-prognostics.png" alt="Prognostics tab"/><br/><sub><b>Prognostics.</b> Gamma first-passage RUL band with mission margin.</sub></td>
    <td><img src="docs/screenshots/aerodelta-misfire-prognostics.png" alt="Misfire prognostics"/><br/><sub><b>Misfire.</b> An abrupt event, not wear, so RUL is honestly reported as n/a.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/aerodelta-replay.png" alt="Replay tab"/><br/><sub><b>Replay.</b> Scrub any exported run with its event timeline and outcome.</sub></td>
    <td><img src="docs/screenshots/aerodelta-validation.png" alt="Validation tab"/><br/><sub><b>Validation.</b> 36 held-out runs, confusion matrix and detection latency.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/aerodelta-injector.png" alt="Injector restriction"/><br/><sub><b>Injector restriction.</b> EGT-led signature, slower to confirm.</sub></td>
    <td><img src="docs/screenshots/aerodelta-sensordrift.png" alt="Sensor drift"/><br/><sub><b>Sensor drift.</b> Median-combined CHT rejects a single drifting sensor.</sub></td>
  </tr>
</table>

---

## 14 · API Reference

FastAPI app in [`server/app.py`](server/app.py):

| method | route | purpose |
|---|---|---|
| `GET` | `/api/scenarios` | list the available fault scenarios |
| `GET` | `/api/profiles` | list UAV presets (MALE / tactical / HALE) |
| `GET` | `/api/run/{fault}` | full exported run for a fault |
| `POST` | `/api/run` | run a **posted UAV profile** end-to-end |
| `POST` | `/api/autocal` | identify a profile from a healthy flight |
| `WS` | `/api/stream/{fault}?speed=N[&profile=…]` | live-stream a run (carries the active airframe) |

---

## 15 · Documents

| Doc | What |
|---|---|
| [System report](reports/AeroDelta_System_Report.md) | Consolidated delivered-system summary with every result & figure — **start here** |
| [Architecture & decision](reports/AeroDelta_Architecture_and_Decision.md) | Full design record + locked decisions + mermaid/KaTeX |
| [Engine physics spec](reports/AeroDelta_Engine_Physics_Spec.md) | Mean-value plant + linearized diagonal-stable twin |
| [Signals & FMEA](reports/AeroDelta_Signals_and_FMEA.md) | CAN/DBC schema + fault-library contract |
| [Parametric UAV spec](reports/AeroDelta_Parametric_UAV_Spec.md) | Airframe-agnostic adaptation — manifold, tiers, slice plan |
| [Pitch deck (6 slides)](reports/AeroDelta_Pitch_Deck.md) | Jury deck — problem · tradeoffs · architecture · any-UAV · proof · future |
| [Demo run-of-show](reports/AeroDelta_Demo_Runbook.md) | Timed live walkthrough (3-min / 90-sec / 5-min) |

---

## 16 · Honesty & Scope

> [!CAUTION]
> AeroΔ is an **advisory-only research demonstrator** on a **generic** Rotax-912-class reference engine.
> All engine figures are **generic reference values**, and every result is from **physics-based simulation** —
> **not** DRDO data and **not** a field trial. The system **never actuates** the engine; it only informs the crew.
> Claims are deliberately scoped to what the method can defend on paper: clean fault separation, calibrated
> uncertainty, early-warning *mechanism*, and edge feasibility. The working hardware demo is the **second SIH round**.

---

## Author

**Aaditya Soni** · B.Tech Data Science &amp; AI, IIIT Naya Raipur
[GitHub](https://github.com/Aqwerty321) · [LinkedIn](https://www.linkedin.com/in/aaditya-soni-142b0a380) · [aadityasoni2020@gmail.com](mailto:aadityasoni2020@gmail.com)

Released under the [MIT License](LICENSE).

<div align="center">

**AeroΔ — see the fault coming, name it, and buy the crew time to act.**

</div>
