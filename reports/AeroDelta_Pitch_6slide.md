# AeroΔ — SIH26054 Six-Slide Pitch + Jury Q&A

*Problem Statement SIH26054 · DRDO · AI-enabled real-time digital twin for aero-piston MALE-UAV engines. Advisory-only research demonstrator; generic reference engine, not a DRDO-specific model.*

---

## Slide 1 — The problem is a *decision*, not a dashboard

A MALE UAV loiters for 20+ hours on a single piston engine. When a cylinder starts to misfire or the cooling silently degrades at 18,000 ft, the operator must answer one question: **continue, return, or abort — now.**

- Static red-line alarms fire **after** a limit is already crossed. Too late.
- A black-box LSTM on sensor logs **hallucinates** the moment the mission leaves its training envelope — and a jury/《DRDO》reviewer cannot trust what it cannot explain.

> **The real ask:** a continuously-synchronized virtual engine that says what the sensors *should* read right now, flags the deviation early, explains the physical cause, and quantifies whether the rest of the mission still fits inside the engine's health margin.

---

## Slide 2 — AeroΔ: one engine object, four jobs

We don't wire six models together. We build **one physics engine — provably stable — and run it twice.**

```mermaid
flowchart LR
  U["Mission inputs<br/>throttle · altitude · OAT · load"] --> MIR["Healthy Mirror (K=0)<br/>what a good engine would do"]
  U --> OBS["Noise-sized Observer<br/>tracks benign nuisance only"]
  Y["Live / replayed CAN telemetry"] --> R["Residual + whitened innovation"]
  MIR --> R
  OBS --> R
  R --> D["① detect ② diagnose ③ prognose"]
  D --> A["Advisory: Continue / RTB / Inspect<br/>+ physical evidence + RUL band"]
```

- **Synchronize** — the healthy mirror integrates the physics from the current mission.
- **Detect** — the whitened innovation + CUSUM flags persistent, *condition-aware* deviation (climb and hot-day are expected, not faults).
- **Diagnose** — invert the model into **physical health parameters with units** ("injector-2 flow ↓12 %").
- **Prognose** — extrapolate that wear to a **first-passage failure time**, and roll the mission forward: *Continue vs RTB*.

---

## Slide 3 — Why it's technically hard to beat

| Differentiator | What it means | Why a jury believes it |
|---|---|---|
| **Provably stable twin** | Diagonal-dissipative core; bounded coupling with `L_f < min 1/τ` ⇒ **contraction / ISS** | "Our twin *cannot* diverge" — a mathematical guarantee, not a hope |
| **Dual-path decoupling** | Open-loop mirror for evidence + noise-sized observer for detection; **gain-freeze** so the filter can't hide a growing fault | Defeats the classic "observer eats the fault" failure mode |
| **Physics-parameter diagnosis** | Fault = a shift in a named physical coefficient, isolated by signature projection → sparse inversion | Explanation has **units and a mechanism**, not a SHAP bar chart |
| **First-passage-time RUL** | Monotone Gamma degradation → analytic RUL interval; mission-margin `P(RUL > t_remaining + reserve)` | Reliability-textbook math; uncertainty is explicit, not a single confident number |
| **Few moving parts** | One trained object replaces sim + UKF + isolation-forest + autoencoder + trees + particle-filter | Fewer components → fewer failure modes → a demo that actually runs |

---

## Slide 4 — Feasible, honest, and it runs on a laptop

- **Data strategy that survives scrutiny:** the twin trains on **healthy synthetic missions only** — no fabricated fault data. Faults are *detected as departures*, and injected only to **evaluate** (held-out missions and severities).
- **Real-time on modest hardware:** diagonal exact update (`e^{−Δt/τ}`) → microsecond inference; **ONNX-FP32 on integrated graphics / Apple M-series**. GPU is a *training* convenience (RTX-class), not a deployment requirement.
- **Deployable & reproducible:** SocketCAN/vcan ingestion, deterministic replay, one-command Docker Compose. Edge does decode + residual + fail-safe buffering; ground does diagnosis + RUL.
- **Safety posture DRDO expects:** advisory-only, never actuates; every alert links to sensor trace, the moved physical parameter, model version, and a replay id — a full audit trail.

---

## Slide 5 — The demo that lands (it's built, not mocked)

A **7-tab industrial dashboard** driving one deterministic replay — or a live WebSocket stream off the same twin. Five clicks:

1. **Overview — green cruise.** The healthy mirror overlays the telemetry; the whitened innovation sits flat. Advisory: *Continue mission*.
2. **Diagnostics — detect + explain.** Cooling degrades; CUSUM fires **427 s before** the static red-line; signature projection lights **cooling +3.0** while the other faults stay at ~0.
3. **Prognostics — the decision.** Analytic Gamma RUL band **≈ 669 s [652, 685]**; mission margin flips **Continue → RTB**.
4. **Thermal — resolve the field.** A Fourier Neural Operator turns "cooling degraded" into a located hot-spot, **162 °C → 185 °C**, at **2.4 % test error** — instant inference.
5. **Validation — it generalizes.** Confusion matrix across 4 faults × 3 severities × 3 seeds: **macro-F1 1.000**, with the honest synthetic caveat stated on-screen.

> Headline metric: **lead-time** — we flag it *seconds before* the threshold system — reported as a distribution across the mission × severity matrix, not a single lucky run.

---

## Slide 6 — Roadmap: from demo to digital thread

```mermaid
flowchart LR
  MVP["Delivered (now)<br/>dual-path twin · 5 scenarios · validation F1 1.000 · FNO thermal field · dashboard + live API"]
  GF["Next<br/>neural coupling on demand · ONNX edge benchmark · HIL / real CAN · unknown-fault rejection"]
  PROD["Deployment<br/>authorized fleet health · maintenance work-orders · digital thread"]
  MVP --> GF --> PROD
```

- The **thermal field is already delivered** — a lightweight (CPU, ~190 MB) Fourier Neural Operator surrogate of the cylinder-head heat PDE, **2.4 % test error**, resolving "cooling degradation" into a spatial hot-spot. It is **portable to NVIDIA PhysicsNeMo** for field-scale upgrades, but does not require a GPU to run.
- Add the **bounded neural coupling** only where innovations fail whiteness — earned, with the stability certificate intact.
- Scale to a fleet digital thread; the physical health parameters become the maintenance currency.

---

## Jury Q&A — the hidden questions, answered in one breath each

| If they ask… | Answer |
|---|---|
| **"Where is the twin?"** | The healthy mirror is a running state-space engine; we show expected-vs-observed live, with the innovation whitened by the observer covariance. |
| **"Where is the physics?"** | The core is a mean-value engine: torque balance, manifold filling, and lumped thermal ODEs. Health is a physical coefficient, not a weight. |
| **"How is it real-time?"** | Measured: one full twin step (physics + dual-path Kalman) is **≈ 7 µs on a single CPU thread** — ~6,800× faster than the sample rate; the observer recurrence exports to an **~11 KB ONNX** core that runs bit-close (FP32) on onnxruntime, no GPU. |
| **"How do you know the diagnosis is right?"** | Controlled fault injection + confusion matrix on **held-out severities**, and the explanation is a physical parameter with a signature we can point to. |
| **"How do you validate RUL without fleet failures?"** | Transparent monotone degradation with an analytic first-passage interval; coverage measured on held-out synthetic run-to-failure; real calibration is an explicit roadmap item — we never claim calendar-hours we can't identify. |
| **"Won't climb or a hot day look like a fault?"** | No — the mirror is *driven by* altitude/throttle/OAT, so those are expected; only physics-inconsistent residuals survive the whitening. |
| **"Can it run on a UAV?"** | Edge does decode + residual + fail-safe on integrated graphics; ONNX-FP32, no GPU, no internet. |
| **"Why not just an LSTM/Transformer?"** | It needs fault data we don't have, extrapolates poorly, and can't explain itself — the exact failure modes a defense reviewer punishes. |

*Speaker note: lead every answer by pointing at the same object — the running engine. That single-object story is the pitch.*
