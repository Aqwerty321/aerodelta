# AeroΔ — The Differentiable Engine
### SIH26054 · DRDO · a certified digital-twin kernel for aero-piston MALE-UAV engines

*Six slides. One idea: don't model an engine — build a **provably-stable physics kernel** and re-target it to any airframe by turning labelled knobs. Advisory-only research demonstrator on a generic reference engine; every number below is produced by the running system.*

---

## ① The problem is a *decision*, at altitude, with no second engine

A MALE UAV loiters **20+ hours on a single piston engine**. At 18–40 kft the operator must answer one question when something drifts:

> **Continue · Return · Abort — now, and defensibly.**

Two "obvious" answers both fail the room:

- **Static red-lines** fire *after* a limit is already crossed. That's not prognosis, it's a post-mortem.
- **A black-box net on sensor logs** hallucinates the instant the mission leaves its training envelope — and a DRDO reviewer **cannot certify what cannot explain itself**, on data that **does not exist** (there is no fleet of run-to-failure UAVs).

The real deliverable is a **continuously-synchronised virtual engine** that says what the sensors *should* read right now, flags the deviation *early*, explains the *physical cause* with units, and quantifies whether the **rest of the mission fits inside the engine's health margin** — on edge hardware, offline, with an audit trail.

---

## ② The tradeoff space — why every naive answer loses

| | Static red-line | Black-box LSTM | Physics sim only | **AeroΔ (grey-box, dual-path)** |
|---|:--:|:--:|:--:|:--:|
| **Early warning** | ✗ post-limit | ~ (if in-distribution) | ✗ no residual logic | **✓ CUSUM before the limit** |
| **Explainable to a jury** | ✓ trivial | ✗ SHAP hand-waving | ✓ | **✓ a named physical coefficient** |
| **Fault data required** | none | **a lot (fatal)** | none | **none — trains healthy-only** |
| **Trust off-envelope** | ✓ | ✗ **hallucinates** | ✓ | **✓ inputs drive the mirror** |
| **Stability guarantee** | n/a | ✗ can diverge | ~ | **✓ contraction / ISS proof** |
| **Edge cost** | ~0 | GPU-hungry | heavy | **~7 µs/sample, 11 KB, CPU** |
| **New airframe** | re-tune limits | **new dataset per UAV** | re-derive | **turn labelled knobs** |

Every column that isn't AeroΔ has an ✗ that a defence reviewer will find. The whole design is the pursuit of a row with **no fatal ✗**.

---

## ③ The architecture — one engine object, run twice, four jobs

We don't wire six models together. We build **one mean-value physics engine — provably stable — and run it dual-path.**

```mermaid
flowchart LR
  U["Mission inputs<br/>throttle · alt · OAT · load"] --> MIR["Healthy Mirror (K=0)<br/>what a good engine reads"]
  U --> OBS["Noise-sized Observer<br/>rejects benign nuisance"]
  Y["CAN telemetry<br/>(live or replayed)"] --> R["Residual + whitened innovation"]
  MIR --> R
  OBS --> R
  R --> D["① detect  ② diagnose  ③ prognose"]
  D --> A["Advisory: Continue / RTB / Inspect<br/>+ physical evidence + RUL band"]
```

- **Synchronise** — the mirror integrates the physics from the *current* mission, so climb and hot-day are *expected*, not faults.
- **Detect** — a whitened-innovation **CUSUM** on the open-loop residual (the observer can't hide a slow ramp).
- **Diagnose** — invert the model to a **physical health parameter with units** ("cooling η ↓", "injector flow ↓12 %") by signature projection → sparse θ-inversion.
- **Prognose** — a **Gamma first-passage-time** RUL band + mission margin $P(\text{RUL} > t_{\text{rem}} + \text{reserve})$.

**Why it's certifiable.** The twin is $x_{k+1}=a\odot x_k+(1-a)\odot s(u)$ with $a_i=e^{-\Delta t/\tau_i}\in(0,1)$ — a contraction with spectral radius $\rho<1$; bounded neural coupling stays safe while $L_f<\min_i 1/\tau_i$. **"Our twin cannot diverge"** is a theorem, not a hope.

---

## ④ The crazy part — it isn't a model of *one* engine. It's a certified kernel on a *parameter manifold*

Because the twin is **physics, not a fitted net**, "support a new UAV" = **hand it a point on a manifold**, not run a data campaign. A whole airframe *class* collapses to a handful of dimensionless groups:

$$\Pi_1=\frac{P_{\max}}{\rho V^3 A},\quad \Pi_2=\frac{\tau_{cht}}{\tau_{egt}},\quad \Pi_3=\frac{\tau_{oil}}{\tau_{cht}},\quad \Pi_4=c_V V$$

```mermaid
flowchart LR
  SPEC["Spec sheet"] --> NN["Nearest preset<br/>(prior)"]
  NN --> CAL["Healthy-flight<br/>system-ID (PoE-gated)"]
  CAL --> PT["Per-tail profile<br/>theta + covariance"]
  PT --> K["ONE certified estimator<br/>(unchanged, still ISS)"]
  PT -. drifts over the airframe's life .-> PT
```

What that buys — **all live in the demo, all verified:**

- **Closed-form recalibration.** Drag a slider → cooling gains recompute in O(1) → the twin re-syncs on the same frame. **No retrain.**
- **Stability holds across the whole envelope.** Every airframe you dial in is *still* a certified contraction — a live headroom gauge stays green as you drag. **Certify the math once; onboard airframes by config.**
- **The physics shows through.** Detection latency *scales with thermal inertia*, measured live: **Tactical 2-stroke 530 s · MALE Rotax 551 s · HALE heavy-fuel 560 s.** Same fault, three airframes, honest differences.
- **It calibrates itself.** From one healthy flight the same inversion machinery recovers the airframe: **HALE oil τ 138 s vs 140 true (conf 0.999), CHT τ 33.9 vs 35 (conf 0.74)** — and *honestly refuses* the un-excited channel ("EGT: not excited, keep prior").
- **Any sensor suite, not just any engine.** Cylinder count is a knob: 4–6 sensors median-reject a drift (engine stays **NOMINAL**); at 2 the redundancy *honestly collapses* and the drift masquerades as cooling — graceful degradation, shown not hidden.

> A black-box needs a new labelled fault dataset per airframe. **AeroΔ needs a parameter vector.** That is the entire reason to choose grey-box.

---

## ⑤ The receipts — it works, it generalises, it runs on the aircraft

| Claim | Evidence (live) |
|---|---|
| **Detect → isolate → predict** | cooling: detect **@551 s**, isolate **cooling +3.0** vs others ≈0, lead **427 s**, RUL p50 **670 s [653, 687]**, EoL **1431** vs true **1400** |
| **It generalises** | 4 faults × 3 severities × 3 seeds → **macro-F1 1.000**, accuracy **1.000** |
| **It won't cry wolf** | **false-alarm 0.000** across 30 healthy missions; **ROC-AUC 1.000**; holds to **1× design noise** before the whitening σ saturates (shown, not hidden) |
| **It runs on the aircraft** | one full twin step **≈ 7 µs** on a single CPU thread → **~6,800× real-time**; exported to an **11 KB ONNX** core, bit-close (FP32 parity **5e-5**) on onnxruntime — **no GPU, no network** |
| **Where physics is a field** | FNO surrogate of the 2-D cylinder-head heat PDE resolves the hot-spot, **test rel-L2 2.4 %** |
| **You can drive it** | **8-tab industrial dashboard**, Replay + **Live WebSocket**, per-airframe **UAV drawer**, print/PDF export |

**Kept honest:** faults are synthetic; the twin trains **healthy-only** and faults are *detected as departures*. F1/AUC = **signature separability** under synthetic exchangeability, not a real-world accuracy number. RUL is a **relative trend + interval** (Arrhenius $E_a$ is unidentifiable — we never claim calendar hours). Advisory-only; the twin **never actuates**.

---

## ⑥ Future scope — from a demo to a fleet digital thread

```mermaid
flowchart LR
  MVP["Delivered now<br/>dual-path twin · 5 faults · validation · robustness · edge ONNX · FNO field · any-UAV kernel + auto-cal"]
  NEXT["Next<br/>HIL / real CAN · any sensor suite · neural coupling on-demand (cert intact) · PhysicsNeMo field-scale"]
  FLEET["Fleet digital thread<br/>per-tail living health record · maintenance work-orders · certify-once / onboard-by-config"]
  MVP --> NEXT --> FLEET
```

- **Per-tail personalisation.** The auto-cal posterior **drifts over an airframe's life** — a broken-in engine ≠ a factory-fresh one. That drift is *itself* a maintenance signal. One kernel adapts to a UAV *type* **and** to an individual *tail number*.
- **Earned complexity only.** Add bounded neural coupling **only where innovations fail whiteness** — with the contraction certificate intact. PhysicsNeMo enters exactly where the physics is a genuine field (the FNO thermal map), not for its own sake.
- **The acquisition unlock.** Certify the *estimator* once; every new airframe is a **parameter file, not a re-certification**. Confidence propagates: an unfamiliar UAV gets **wider RUL bands** until flight data tightens them — cautious while it learns, never confidently wrong.

> **The one-line pitch:** AeroΔ is a *certified, provably-stable estimator on a physical parameter manifold* — detect, explain, predict, and spatially resolve — that runs in microseconds on a laptop and re-targets to **any piston UAV by turning labelled knobs**.

---

## Appendix — the jury's hidden questions, answered in one breath

| If they ask… | Answer |
|---|---|
| **"Where's the twin?"** | A running state-space engine — expected-vs-observed live, innovation whitened by the observer covariance. |
| **"Where's the physics?"** | Mean-value torque balance, manifold filling, lumped thermal ODEs. Health is a *coefficient*, not a weight. |
| **"How is it real-time?"** | Diagonal exact update → **~7 µs/sample** measured; 11 KB ONNX on a CPU; no GPU. |
| **"Only works on your one engine?"** | No — it's a kernel on a parameter manifold; new UAVs are a point, and the **stability proof holds across the whole envelope**. Shown live: MALE / tactical / HALE. |
| **"How do you validate RUL with no fleet failures?"** | Analytic first-passage interval + held-out synthetic run-to-failure; calendar-hour calibration is an explicit roadmap item — we never claim what we can't identify. |
| **"Won't a hot day look like a fault?"** | No — the mirror is *driven by* altitude/throttle/OAT, so those are expected; only physics-inconsistent residuals survive whitening. |
| **"Why not an LSTM?"** | It needs fault data we don't have, extrapolates poorly, and can't explain itself — the exact failure modes a defence reviewer punishes. |

*Speaker note: lead every answer by pointing at the same object — the running engine. That single-object story, re-targetable to any airframe, is the pitch.*
