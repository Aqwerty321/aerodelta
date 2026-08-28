# AeroΔ — The Differentiable Engine

### Architecture & Scope-Decision Report for SIH26054 (DRDO · Aero-Piston MALE-UAV Digital Twin)

> **Verdict in one line:** Don't bolt six estimators together and don't drag a GPU PDE stack into a problem that has no PDE. Build **one differentiable engine** and ask it four questions. That is the sharpest, fewest-moving-parts system that still out-classes every "dashboard-around-a-model" submission.

---

## 0. TL;DR for the impatient

| | |
|---|---|
| **Problem** | Real-time digital twin for health monitoring, fault prediction & mission-reliability of aero-piston engines in MALE UAVs. No real fault data, laptop/edge-class compute, advisory-only. |
| **The dossiers' answer** | Grey-box 0D sim **+** UKF **+** isolation forest **+** autoencoder **+** XGBoost/SHAP **+** particle filter. Defensible, but **six independent estimators + glue** — the opposite of "few moving parts." |
| **Your instinct** | PINO + NVIDIA PhysicsNeMo. |
| **My honest call** | **Right philosophy, wrong tool for the core.** PINO/PhysicsNeMo are **PDE / spatial-field** machinery. A buildable aero-piston twin is a **lumped-parameter ODE** system — there is no field to learn an operator over. Using PINO here is *infra for the sake of infra* + a GPU dependency you don't want in the critical path. |
| **What wins** | A **contraction-certified grey-box state-space engine** (diagonal-stable $A$ + physical $B,C$), run **dual-path** (healthy mirror + noise-sized observer), **linear-first with a bounded neural coupling added only on demand**, trained on **healthy** data only. **Synchronize = mirror it. Detect = whitened innovation + CUSUM. Diagnose = signature projection → sparse θ-inversion. Prognose = Gamma first-passage-time + mission margin.** One object, provably stable. |
| **Where PhysicsNeMo *does* earn its place** | Exactly one subsystem is a genuine PDE — **cylinder-wall → coolant heat transfer**. An FNO thermal surrogate (via PhysicsNeMo) is an *optional, GPU-gated, post-MVP* flourish, never in the critical path. |

> *Core architecture **locked via a five-advisor council debate**: linear-first, dual-path decoupling, and Gamma first-passage-time RUL are the converged outcome (§2).*

---

## 1. What the problem actually asks (decoded)

Both parsed dossiers ([AeroSentinel](../parsed/SIH26054_DRDO_AeroSentinel_Technical_Dossier.md), [AeroTwin-PHM](../parsed/SIH26054_DRDO_AeroTwin_Implementation_and_Pitch_Blueprint.md)) agree on the sponsor's real intent, and they're correct about it:

> A continuously **synchronized** virtual engine predicts what each sensor *should* read under the current mission condition. Persistent, uncertainty-normalized **deviations** reveal degradation before static alarms; explainable **diagnosis** identifies root cause; a probabilistic **RUL** converts engine health into mission-completion risk. Advisory only. Never actuates.

Strip it to verbs and the entire problem is four questions asked of a virtual engine:

```mermaid
flowchart LR
  Q["A virtual healthy engine<br/>conditioned on the current mission"]
  Q --> S["SYNCHRONIZE<br/>what should the sensors read now?"]
  Q --> D["DETECT<br/>is the deviation real, not just climb/hot-day?"]
  Q --> G["DIAGNOSE<br/>which physical mechanism moved, and how much?"]
  Q --> P["PROGNOSE<br/>does the rest of the mission fit inside the health margin?"]
```

The jury's hidden questions (verbatim from the dossiers) are the acceptance test:
*"Where is the twin? Where is the physics? How is it real-time? How do you know the diagnosis is correct? How do you validate RUL without fleet failures? Can it run on a UAV?"*

**Design consequence:** every one of those questions should be answerable by pointing at *the same object*. That is the whole thesis of AeroΔ.

---

## 2. The core bet — one engine object, four jobs

### 2.1 The model — contraction-certified grey-box state-space (linear-first)

A **dissipative, stable-by-construction** mean-value engine in continuous time, with a **bounded** neural coupling added *only on demand*:

$$
\dot x \;=\; \underbrace{A(\alpha)\,x + B\,u}_{\text{linear physics core}} \;+\; \underbrace{f_\theta(x,u)}_{\text{bounded · on-demand}},\qquad
y = C x + \nu,\;\; \nu\sim\mathcal N(0,R)
$$

**Diagonal asymptotic stability:** $A_{ii}=-\operatorname{softplus}(\alpha_i)=-1/\tau_i$, priors seeded to physical time constants $\tau_{\text{egt}}\!\approx\!2\,\text{s},\ \tau_{\text{cht}}\!\approx\!20\,\text{s},\ \tau_{\text{oil}}\!\approx\!90\,\text{s}$. Because $A$ is diagonal, the update is an **exact, unconditionally-stable, microsecond** discretization:

$$
x_{k+1}=e^{A\Delta t}x_k+\bar B u_k+\Delta t\,f_\theta(x_k,u_k),\qquad e^{A\Delta t}=\operatorname{diag}\!\big(e^{-\Delta t/\tau_i}\big)
$$

**Stability certificate (jury weapon):** if the coupling's Lipschitz constant $L_f<\min_i 1/\tau_i$ (enforced by $\tanh$ + spectral normalization), the system is a **contraction / input-to-state stable — the twin provably cannot diverge.** Physical health parameters $\theta_h$ (nominal $=\mathbf 1$) enter $A,B,f_\theta$ as multipliers.

| Symbol | Meaning | Examples |
|---|---|---|
| $x_k$ | hidden engine state | crank speed $\omega$, manifold pressure $p_m$, per-cyl CHT, EGT, oil temp $T_{oil}$, oil pressure $p_{oil}$ |
| $u_k$ | mission / environment input | throttle, altitude→ambient $p,T$, airspeed (cooling), commanded load, phase |
| $\theta_h$ | **physical health parameters** (nominal $=\mathbf 1$) | cooling effectiveness $\eta_c$, injector coeff $c_{\text{inj},k}$, friction/oil factor $\mu$, per-cyl combustion eff $\eta_{\text{comb},k}$ |
| $A(\alpha),B,C$ | physics core: stable state matrix, input map, sensor selection | $A_{ii}=-1/\tau_i$; $B$ from throttle/altitude coupling; $C$ picks measured channels |
| $f_\theta$ | tiny **bounded** MLP (tanh + spectral norm), on-demand | learns only residual physics the linear core misses; **healthy-only, then frozen**; $L_f<\min_i 1/\tau_i$ |
| $h$ | measurement map | state → expected sensor frame |

Two council-locked choices that kill the classic objections:

1. **Linear-first, neural-on-demand.** Ship the linear physics core first; add $f_\theta$ **only where the innovation fails a whiteness test** (typically fast throttle transients). We *earn* the neural part with evidence instead of assuming it — and keep the contraction certificate.
2. **$f_\theta$ is frozen after healthy-only training.** A fault therefore **cannot** be silently absorbed as "normal" — it must surface in the residual and in $\theta_h$. This is the identifiability guarantee.

### 2.2 Dual-path decoupling — how the observer can't hide the fault

The single biggest failure mode the council caught: a well-tuned observer **tracks the faulty engine**, drives the innovation to zero, and masks slow faults. The fix is two paths built from the **same matrices**:

```mermaid
flowchart LR
  U["u(t): throttle · alt · OAT · load"] --> MIR["Open-Loop Healthy Mirror<br/>x_m(k+1)=exp(AΔt)·x_m + B̄·u   (K=0)"]
  U --> OBS["Noise-Sized Kalman Observer<br/>x̂(k+1)=exp(AΔt)·x̂ + B̄·u + K·e(k)"]
  Y["y_obs(t)"] --> RES["DISPLAY residual  r = y_obs − C·x_m<br/>always-visible GCS + FMEA evidence"]
  MIR --> RES
  Y --> INN["WHITENED innovation  z = S^(-1/2)·e<br/>e = y_obs − C·x̂,   S = C·P·Cᵀ + R"]
  OBS --> INN
  INN --> CUS["CUSUM / GLR persistence test (hysteresis)"]
  CUS -->|"fires"| FRZ["Gain-Freeze Gate  K→0<br/>reversible · audited · latched to event"]
  FRZ -.restore K on clear / ack.-> OBS
```

- **Mirror ($K{=}0$)** — pure physics from controls → the *uncorrupted* residual for the dashboard and fault evidence. Stable (bounded by $\tau$), never chases the fault, visible for the whole mission.
- **Observer (noise-sized $K$)** — rejects benign nuisances (atmospheric offset, in-spec sensor bias) → a **whitened** innovation for statistically-optimal detection.
- **Gain-freeze** — on a confirmed anomaly, $K\to0$ so the observer cannot null the growing fault; **reversible, audited, hysteretic** so it never chatters or blinds a second fault.
- **Nuisance-bias** — a rate-limited per-channel bias (far slower than fault dynamics) absorbs slow drift: this *is* the PS's required "sensor-drift analytical redundancy."

### 2.3 Four jobs, one object

```mermaid
flowchart TD
  TWIN["ONE ENGINE OBJECT<br/>contraction-certified grey-box state-space<br/>dual-path: healthy mirror + noise-sized observer"]
  TWIN -->|"mirror integrates (K=0)"| J1["① SYNCHRONIZE<br/>expected healthy ŷ(t) + innovation covariance S(t)"]
  J1 -->|"whitened innovation + CUSUM/GLR"| J2["② DETECT<br/>z=S^(-1/2)·e ; persistence, no separate anomaly model"]
  J2 -->|"signature projection → sparse θ-inversion"| J3["③ DIAGNOSE<br/>physical health params θ_h + severity (units, self-explaining)"]
  J3 -->|"degradation process + scenario rollouts"| J4["④ PROGNOSE<br/>Gamma FPT interval + P(RUL &gt; t_remaining + reserve)"]
```

**① Synchronize.** The mirror integrates the physics from $u$ → expected healthy $\hat y(t)$; the observer supplies the innovation covariance $S_k=CP_kC^\top+R$ for honest normalization.

**② Detect.** Whitened innovation and a two-sided CUSUM with hysteresis — no isolation forest, no autoencoder:

$$
e_k=y_k-C\hat x_k,\quad z_k=S_k^{-1/2}e_k,\quad
g_k=\max\!\big(0,\;g_{k-1}+\lVert z_k\rVert_2^2-\kappa\big)\;\Rightarrow\;\text{fire } g_k>h_{\text{fire}},\ \text{clear } g_k<h_{\text{clear}}
$$

Condition-awareness is structural: the mirror is driven by $u$, so climb / hot-day / throttle steps are *expected* and stay white.

**③ Diagnose.** Start **linear**: each fault is a precomputed direction in innovation space, $s_i=C\,\partial x_\infty/\partial\theta_i$; isolate by projection $\hat i=\arg\max_i \langle \bar z,\,s_i\rangle/\lVert s_i\rVert$. Refine with a **sparse inverse**:

$$
\hat\theta_h=\arg\min_{\theta_h}\;\big\lVert y_{t-w:t}-\hat y_{t-w:t}(u,\theta_h)\big\rVert_{S^{-1}}^{2}+\lambda\lVert\theta_h-\mathbf 1\rVert_1
$$

The answer is a physical parameter with **units** (“injector-2 coeff ↓12 %”), not a black-box class — SHAP demoted to an optional name head.

**④ Prognose.** The inverted health index $H(t)=g(\hat\theta_h)$ feeds a **monotone degradation process** to a physical failure threshold $H_{\min}$:

- **Phase 1 (now):** a strictly-monotone **Gamma process** (irreversible wear) → first-passage-time interval $[\text{RUL}_{p10},\text{RUL}_{p90}]$ (numerically evaluated). *(A Wiener/drift model gives the closed-form Inverse-Gaussian if small non-monotonicity is acceptable — choose deliberately.)*
- **Phase 2:** stress-conditioned wear-ODE + **scenario rollouts** (Continue vs RTB) wrapped in **split-conformal** bands → mission-completion risk $P(\text{FPT}>t_{\text{rem}}+t_{\text{res}})$.
- **Guards:** suppress RUL on non-persistent or **abrupt** anomalies (a clogged injector is an *event*, not wear); conformal coverage is honest **only under synthetic exchangeability** — real coverage is a calibration roadmap item, and absolute hours are reported as *relative trend + sensitivity*, never unidentifiable Arrhenius calendar-time.

### 2.4 Why this "cleans the floor"

```mermaid
flowchart TB
  subgraph A["Dossier PHM stack — 6 estimators + glue, each a separate failure mode"]
    direction LR
    a1["0D sim"] --> a2["UKF"] --> a3["Isolation Forest"] --> a4["Autoencoder"] --> a5["XGBoost + SHAP"] --> a6["Particle Filter"]
  end
  subgraph B["AeroΔ — 1 certified engine object + dual-path"]
    direction LR
    b1["Grey-box state-space (linear-first)"] --> b2["mirror · innovation · θ-inversion · Gamma-FPT"]
  end
```

The pitch line writes itself:

> *"We didn't wire six models together. We built one engine — provably stable — and ran it twice: a healthy mirror to see the deviation, and a noise-sized observer to test it. Diagnosis inverts it into physical parameters with units; prognosis extrapolates their wear to a first-passage failure time. Every alert points at a physical quantity — not a score."*

---

## 3. Your PINO / PhysicsNeMo instinct — validated, right-sized, and placed

You were reaching for the right *idea* (bake physics into the learner). Here is the honest engineering reconciliation, grounded in what these tools actually are (verified against the NVIDIA PhysicsNeMo repo and the original PINO paper):

| Fact | Source | Implication for us |
|---|---|---|
| **PINO learns the solution operator of a family of *parametric PDEs*** via FNO. | Li et al., *Physics-Informed Neural Operator for Learning **Partial Differential Equations***, arXiv 2111.03794. | It is, by definition, a **PDE** tool. Our core twin is an **ODE** (lumped, 0D). No spatial field → nothing for an operator to map. |
| **PhysicsNeMo's physics core (`physicsnemo.sym`) computes *spatial* PDE residuals** (Navier–Stokes, Darcy…); its wins are CFD, weather, aerodynamics, structural/EM. GPU/CUDA-first. | NVIDIA/physicsnemo README (v2.2.0). | Heavyweight **GPU dependency** and PDE machinery for a system that runs on **laptop/edge CPU**. In the critical path this is *infra for infra's sake* — exactly what you said to avoid. |
| Both dossiers **already rejected end-to-end PINN** for the MVP: *"training and identifiability risk; not necessary."* | Parsed dossiers §02. | Confirms the instinct to be careful. AeroΔ sidesteps it by using a **structured, discretized, healthy-only** state-space model, not a fragile continuous PINN/PINO. |

**So:** reject PINO/PhysicsNeMo **as the core**; keep the physics-ML spirit as the **discrete neural state-space twin**.

**But there is exactly one place a neural operator is genuinely justified *and* jaw-dropping** — cooling degradation is fundamentally a **spatial heat-transfer** phenomenon. That subsystem *is* a real PDE:

```mermaid
flowchart LR
  subgraph OPT["OPTIONAL · GPU-gated · post-MVP — the one place PhysicsNeMo earns its keep"]
    PDE["1D/2D transient heat PDE<br/>cylinder wall → coolant, HTC field η_c(s)"] --> FNO["Fourier Neural Operator surrogate<br/>(NVIDIA PhysicsNeMo)"]
    FNO --> FIELD["spatially-resolved thermal field<br/>localized hot-spot, not a scalar"]
    FIELD --> TW["supplies a physically-honest CHT/EGT<br/>boundary condition back into AeroΔ"]
  end
```

This turns "cooling degradation" from a scalar $\eta_c$ into a **spatially-resolved hot-spot** and lets you say, truthfully, *"NVIDIA PhysicsNeMo, used where the physics is actually a field."* If a GPU is present → real wow. If not → the scalar $\eta_c$ inside AeroΔ already covers the fault. **Never in the critical path.**

---

## 4. Keep / Reject ledger (against the dossiers' scope)

### ✅ Keep — cheap, high-trust, core credibility

| Item | Why it stays |
|---|---|
| Grey-box **mean-value engine physics** | It *becomes* the differentiable skeleton $f_\text{phys}$. Answers "where is the physics?" |
| **Condition-aware residuals** | Native to the twin (conditioned on $u$). Answers "won't climb look like a fault?" |
| **Physical health-parameter estimation** | Promoted to the *primary* diagnosis mechanism via $\theta_h$-inversion. |
| **Uncertainty-aware RUL as an interval + mission margin** | Kept, but produced by a tiny drift filter on $\theta_h$. |
| **SocketCAN / vcan + DBC + deterministic replay** | The credibility spine; cheap; juries love reproducible "packet→advisory." |
| **Advisory-only, evidence-linked alerts, held-out validation ladder, ADRs** | Non-negotiable trust; cheap; matches DRDO safety posture. |
| **Docker Compose one-command, local-first, ONNX edge export** | Feasibility & demo reliability. |
| **Four deep faults**: cooling, lubrication, injector, misfire | Right MVP depth. |

### ✂️ Reject / collapse — this is where "few moving parts" is won

| Dropped / demoted | Replaced by | Net effect |
|---|---|---|
| Hand-built **UKF** as a separate component | The twin's own ensemble covariance (+ optional EKF step *for free* via autodiff) | −1 bespoke estimator |
| **Isolation forest + autoencoder** | The physics-normalized residual $z(t)$ **is** the detector | −2 components + their false-alarm tuning |
| **XGBoost/CatBoost + SHAP** as *primary* diagnosis | $\theta_h$-inversion (self-explaining); trees demoted to optional name-mapping head | removes SHAP from the core claim |
| **Particle-filter RUL** library | Kalman/Wiener drift filter on low-D $\theta_h$ | −1 heavy component, same uncertainty |
| **3D engine schematic** (R3F) in MVP | 2D evidence-first dashboard (dossiers also defer 3D) | −1 time sink |
| **TimescaleDB** on day 1 | PostgreSQL (or SQLite+Parquet) first; add Timescale only if query volume demands | −1 infra piece early |
| **FMI/Modelica, federated learning, cloud, Kafka, K8s, LLM** | Rejected for MVP (dossiers agree) | keeps the floor clean |
| **PINO / FNO / PhysicsNeMo as the core** | Discrete physics-structured neural state-space twin | removes GPU dependency + PDE machinery from the critical path; PhysicsNeMo reserved for the optional thermal module |

---

## 5. System architecture (edge / ground)

```mermaid
flowchart LR
  subgraph EDGE["EDGE · UAV or test rig · CPU"]
    ECU["ECU / FADEC<br/>or plant simulator"] --> GW["CAN Gateway<br/>decode · timestamp · quality flags"]
    GW --> VF["Vibration window features"]
    GW --> REF["Twin reference forward pass<br/>ONNX · healthy θ=1"]
    REF --> RES["Normalized residual z(t)"]
    VF --> RES
    RES --> LOC["Local anomaly + store-forward buffer<br/>(survives link loss)"]
  end

  subgraph GROUND["GROUND STATION · CPU · GPU optional"]
    RES --> INV["θ-inversion<br/>physical fault isolation + severity"]
    INV --> DIAG["Fault name mapping (optional head)"]
    INV --> RUL["Drift filter → p(RUL) + mission margin"]
    DIAG --> EV["Event & advisory policy<br/>persistence · acknowledge · audit"]
    RUL --> EV
    EV --> API["FastAPI + WebSocket"]
    API --> UI["Evidence-first dashboard + deterministic replay"]
    EV --> STORE[("PostgreSQL + Parquet<br/>runs · events · replay")]
  end
```

**Runtime dataflow:**

```mermaid
sequenceDiagram
  participant CAN as CAN / vcan
  participant GW as Gateway
  participant TW as Differentiable Twin (ensemble)
  participant AN as Residual / Anomaly
  participant IN as θ-Inversion
  participant PR as RUL Drift Filter
  participant UI as Dashboard
  CAN->>GW: telemetry frame (t, signals)
  GW->>GW: decode DBC · timestamp · quality
  GW->>TW: y(t), u(t)
  TW->>AN: ŷ(t), S(t)
  AN->>AN: z = S^-1/2 (y - ŷ); persistence window
  alt residual persists beyond χ² threshold
    AN->>IN: window y, u
    IN->>PR: θ_h(t), severity
    PR->>UI: p(RUL), mission margin, advisory + linked evidence
  else healthy
    AN->>UI: green state + bounded residual trace
  end
```

**Model internals (one step of the state-space cell):**

```mermaid
flowchart LR
  U["u(k): throttle · alt · OAT · load · phase"] --> FP["f_phys(x,u,θ)<br/>torque bal · manifold · thermal · oil"]
  X["x(k): ω · p_m · CHT · EGT · T_oil · p_oil"] --> FP
  X --> GP["g_φ(x,u): small NN residual closure (frozen after healthy training)"]
  FP --> SUM["x(k+1) = x(k) + Δt·(f_phys + g_φ)"]
  GP --> SUM
  SUM --> H["h(x): expected sensors ŷ(k+1)"]
  H --> ENS["deep ensemble K=3–5 → mean ŷ, covariance S"]
```

---

## 6. Minimal stack (few moving parts, laptop-first)

| Layer | Choice | Note |
|---|---|---|
| Language | **Python 3.11+** | one language for physics, model, API |
| Core model | **PyTorch** (physics-structured state-space + ensemble) | CPU-fine for inference; export **ONNX** for edge |
| Diagnosis | autodiff **θ-inversion** (few Gauss–Newton steps, warm-started) | no extra library |
| RUL | **Gamma-process first-passage-time** on $H(\theta_h)$; wear-ODE+conformal later | numpy/scipy |
| Optional name head | scikit-learn / XGBoost on $\theta_h$ trajectories | *optional* |
| Telemetry | **SocketCAN/vcan · python-can · cantools/DBC** | reproducible ECU-style ingestion |
| API | **FastAPI + WebSocket + Pydantic** | typed contracts |
| Store | **PostgreSQL** (+Parquet for replay); Timescale later | start simple |
| UI | **React + TypeScript + Vite + ECharts** | evidence-first, 2D |
| Packaging | **Docker Compose + Makefile** | one-command demo |
| **Optional GPU** | **NVIDIA PhysicsNeMo** FNO thermal surrogate | post-MVP, gated, not critical-path |

Latency budget is comfortable: state dim ~10–20, **exact diagonal update** ($e^{-\Delta t/\tau}$), optional bounded closure, warm-started inversion → **1 Hz health inference in well under 10 ms on a laptop/M-series CPU**; export to ONNX-FP32 for the edge (FP16 is a GPU-only lever — ORT CPU has no native fp16 ops).

---

## 7. Data & validation strategy (the honesty that wins juries)

- **Train the twin on *healthy* synthetic missions only**, sampled across the envelope (altitude × throttle × ambient × phase) with realistic noise. No fault data needed to *train* — faults appear as residuals + $\theta_h$ shifts.
- **Inject faults only for evaluation** (held-out missions **and** held-out severities) and to fit the optional name head.
- **Validation ladder (each gate before the next claim):**
  1. **Twin fidelity** — per-signal MAE/RMSE + residual whiteness (no diagnosis claim until the healthy twin is unbiased).
  2. **Detection** — lead-time distribution vs static thresholds; **false-alarm rate across climb/throttle/hot-day** (proves condition-awareness).
  3. **Diagnosis** — confusion matrix + calibration on held-out severities; **unknown-fault rejection** when $\theta_h$-inversion residual stays high with no sparse explanation.
  4. **Prognosis** — interval coverage + mission-margin calibration.
- **Every alert links to**: sensor trace, normalized residual, the moved $\theta_h$ parameter, model version, and a **deterministic replay id**. Advisory-only; human acknowledge; full audit trail.

---

## 8. Build order — thin vertical slices

```mermaid
flowchart LR
  P1["① Spine<br/>vcan · DBC · replay · healthy simulator"] --> P2["② Linear core<br/>diagonal-stable A,B,C + dual-path Kalman"]
  P2 --> P3["③ Detect<br/>whitened innovation + CUSUM (hysteresis)"]
  P3 --> P4["④ Diagnose<br/>signature projection → sparse θ-inversion"]
  P4 --> P5["⑤ Prognose<br/>Gamma FPT interval + mission margin"]
  P5 --> P6["⑥ Demo<br/>evidence dashboard · validation ladder"]
  P6 -.on demand.-> PN["＋ neural coupling f_θ<br/>only if innovations fail whiteness"]
  P6 -.optional if GPU.-> P7["＋ PhysicsNeMo FNO thermal module"]
```

Build the **spine end-to-end first** (packet → healthy twin → residual → dashboard → replay), *then* deepen. A green-to-red replay of a single injector fault, with the injector coefficient visibly dropping and the mission-margin probability collapsing, is the whole demo — and it's reachable early.

---

## 9. Risk register (senior honesty)

| Risk | Mitigation |
|---|---|
| Neural closure "explains away" a fault | Keep skeleton dominant; **freeze $g_\phi$** after healthy training; regularize small. |
| State-space / neural-ODE training instability | Use **discrete** structured form + teacher-forcing + multiple-shooting on short windows (not continuous adjoint PINN). |
| $\theta_h$ identifiability (two faults look alike) | $\ell_1$ sparsity + physically distinct signatures (thermal vs speed vs oil channels); report **ambiguity** instead of forcing a class. |
| Over-claiming fidelity of a generic engine | Label everything **generic reference** (Rotax-class ranges); never claim the DRDO engine; FMU/calibration is a roadmap item. |
| PhysicsNeMo scope-creep eating the sprint | Hard gate: module is **post-MVP + GPU-only**; MVP must pass all gates without it. |
| **Observer masks the fault** (innovation → 0) | **Dual-path**: open-loop mirror for the residual + noise-sized $K$; **gain-freeze** $K\!\to\!0$ on detect (reversible, audited, hysteretic). |
| Conformal RUL over-claimed | Coverage is honest **only under synthetic exchangeability**; report relative trend + sensitivity; real calibration is a roadmap item. |
| Gamma vs Wiener conflated | Strict-monotone **Gamma** for irreversible wear (numeric FPT); **Wiener** only when the closed-form Inverse-Gaussian is worth allowing small non-monotonicity. |

---

## 10. The one-slide summary

> **AeroΔ = one differentiable engine.** Integrate it to synchronize, difference it to detect, invert it to diagnose (into physical parameters with units), extrapolate it to prognose the rest of the mission. Six estimators become one trained artifact plus three queries. PhysicsNeMo is held in reserve for the single subsystem that is truly a field — cooling heat transfer — and only if a GPU shows up. Fewer moving parts, more physics, more explainable, and a demo that a DRDO jury can trace from CAN packet to advisory.

---

*Sources parsed locally with `uv` from the two SIH26054 dossiers; external facts verified against the NVIDIA PhysicsNeMo repository (v2.2.0) and Li et al., arXiv:2111.03794 (PINO). This document is an engineering design record; all engine figures are generic reference values, not DRDO specifications.*
