# AeroΔ — System Report (SIH26054 · DRDO)

*A contraction-certified grey-box digital twin for aero-piston MALE-UAV engines. Advisory-only research demonstrator on a generic reference engine — not a DRDO-specific model. Every number here is produced by the running system; nothing is mocked.*

---

## 1 · Thesis

A MALE UAV loiters 20+ hours on one piston engine. When cooling silently degrades or a cylinder starts to misfire at 18,000 ft, the operator needs one answer: **continue, return, or abort — now.** Static red-lines fire too late; a black-box net can't be trusted the moment the mission leaves its training envelope.

**AeroΔ builds one physics engine — provably stable — and runs it twice.** From that single object it does four jobs: **synchronise, detect, diagnose, prognose** — with physical units and an audit trail behind every alert.

```mermaid
flowchart LR
  U["Mission inputs<br/>throttle · altitude · OAT · load"] --> MIR["Healthy Mirror (K=0)<br/>what a good engine would read"]
  U --> OBS["Noise-sized Observer<br/>tracks benign nuisance only"]
  Y["Live / replayed CAN telemetry"] --> R["Residual + whitened innovation"]
  MIR --> R
  OBS --> R
  R --> D["① detect · ② diagnose · ③ prognose"]
  D --> A["Advisory: Continue / RTB / Inspect<br/>+ physical evidence + RUL band"]
```

---

## 2 · What is delivered

| Layer | Delivered |
|---|---|
| **Physics + estimation** | `aerodelta/` — mean-value plant, dual-path twin (healthy mirror + noise-sized Kalman), CUSUM detect, signature-projection + parameter-inversion diagnosis, Gamma first-passage RUL |
| **Five scenarios** | cooling degradation · injector restriction · lubrication loss · cylinder misfire · sensor drift |
| **Validation & evidence** | confusion matrix, detection-latency, false-alarm rate, ROC, latency-vs-severity, sensor-noise sweep |
| **Edge proof** | per-sample latency benchmark + ONNX export of the observer recurrence (bit-parity, CPU) |
| **Thermal field** | Fourier-Neural-Operator surrogate of the 2-D cylinder-head heat PDE |
| **Dashboard** | 8-tab industrial React/TS GCS: Overview · Twin · Diagnostics · Prognostics · Replay · Validation · Thermal · Edge |
| **Live API** | FastAPI REST + WebSocket streaming (`server/`) — Replay (offline JSON) or Live toggle |

---

## 3 · Results (all from the running system)

### 3.1 Detect → isolate → prognose, per fault

| Scenario | Detect | Isolate | RUL / lead | Note |
|---|---|---|---|---|
| Cooling degradation | ~539 s | cooling **+3.0** vs others ≈0 | lead **427 s** · RUL p50 **669 s** [652, 685] | EoL pred **1428** vs true **1400** |
| Injector restriction | ~755 s | egt signature | RUL **577 s** | flow-coefficient inversion |
| Lubrication loss | ~562 s | oil signature | RUL **959 s** | oil temp / pressure path |
| Cylinder misfire | ~500 s | egt (−) signature | RUL **suppressed** | event fault — RUL n/a by design |
| Sensor drift | ~937 s | **sensor**, ch-1 | engine **nominal** | 4-cylinder median rejects the drift |

![vertical slice](figures/vertical_slice.png)

### 3.2 Validation — it generalises

Confusion matrix across **4 faults × 3 severities × 3 seeds**: **macro-F1 1.000**, accuracy **1.000**. Perfect separation reflects orthogonal thermal signatures in this synthetic model — an honest claim of *separability*, not real-world accuracy.

![validation](figures/validation.png)

### 3.3 Robustness — does the advisory earn trust

- **False-alarm rate 0.000** across 30 healthy missions (peak CUSUM p95 **31.9** < h_fire **40**).
- **ROC-AUC 1.000** — every fault run clears the threshold by orders of magnitude.
- **100% detection down to severity 0.4**; latency shortens with severity (injector slowest, 747 → 313 s).
- **Sensor-noise envelope:** zero false-alarms out to **1× the design noise**; beyond 2× the fixed whitening σ saturates and would need re-estimation — an honest limit, shown rather than hidden.

![robustness](figures/robustness.png)

### 3.4 Edge — it runs on the aircraft

- One full `twin.step()` (nonlinear physics + dual-path Kalman) ≈ **7 µs/sample** on a **single CPU thread** → **~6,800× real-time** at the 20 Hz sample rate (~1,360× vs a 100 Hz CAN link).
- The stateful observer recurrence exports to an **~11 KB ONNX** core that runs **bit-close (FP32, max error ~5e-5)** on onnxruntime — **no GPU, no network**.

![latency](figures/latency.png)

### 3.5 Thermal field — where the physics is genuinely spatial

A Fourier Neural Operator learns the cooling-effectiveness → cylinder-head temperature field, resolving a localized **hot-spot** as cooling degrades: peak **159 °C (η 1.0) → 185 °C (η 0.5)**, **test rel-L2 2.4 %**, 32×32 operator. Trained on a finite-difference PDE solver; inference is instant. Portable to NVIDIA PhysicsNeMo for field-scale upgrades, but CPU-only to run.

![thermal](figures/thermal_field.png)

---

## 4 · Why it is hard to beat

- **Provably stable twin** — diagonal-dissipative core with bounded coupling (`L_f < min 1/τ`) ⇒ contraction / ISS: the twin *cannot* diverge.
- **Dual-path decoupling** — open-loop mirror for evidence + noise-sized observer for detection, with **gain-freeze** so the filter can't hide a growing fault (defeats "observer eats the fault").
- **Physics-parameter diagnosis** — a fault is a shift in a *named physical coefficient* with units, isolated by signature projection → sparse inversion (no SHAP bar chart).
- **First-passage-time RUL** — monotone Gamma degradation → analytic RUL interval, gated to degradation-class faults; uncertainty is explicit.
- **Few moving parts** — one trained object replaces sim + UKF + isolation-forest + autoencoder + trees + particle-filter.

Full derivation and the design-decision record: [Architecture & Decision](AeroDelta_Architecture_and_Decision.md).

---

## 5 · Run it

```bash
make install          # uv sync + npm install
make data             # regenerate run / validation / robustness / edge JSON (fast)
make thermal          # train + export the FNO thermal field (~5 min, CPU)

make api               # terminal 1 → 127.0.0.1:8008  (live streaming)
make dev               # terminal 2 → 127.0.0.1:5173  (dashboard)

make verify            # CLI vertical slice + UI typecheck
```

The walkthrough script (3-min / 90-sec / 5-min variants): [Demo Run-of-Show](AeroDelta_Demo_Runbook.md).

---

## 6 · Honest caveats

- All faults are **synthetic**; the twin trains on healthy missions only and faults are injected to *evaluate*. The macro-F1 1.000 and ROC-AUC 1.000 measure **signature separability under synthetic exchangeability**, not real-engine accuracy.
- **RUL** coverage holds only under that exchangeability; the Arrhenius activation energy is unidentifiable, so RUL is reported as a **relative trend + interval**, never calendar hours.
- The detector's whitening σ is tuned to the design noise; unmodeled noise ≥2× needs re-estimation (Section 3.3).
- The prototype is **advisory-only** and never actuates the engine. Every alert links to the sensor trace, the moved physical parameter, the model version, and a replay id.

---

## 7 · Document map

| Document | Contents |
|---|---|
| [Architecture & Decision](AeroDelta_Architecture_and_Decision.md) | Full design, contraction proof, decision record |
| [Engine Physics Spec](AeroDelta_Engine_Physics_Spec.md) | Mean-value plant + linearized twin |
| [Signals & FMEA](AeroDelta_Signals_and_FMEA.md) | DBC / signals / fault modes |
| [6-Slide Pitch + Q&A](AeroDelta_Pitch_6slide.md) | Jury-facing narrative |
| [Demo Run-of-Show](AeroDelta_Demo_Runbook.md) | Timed live walkthrough |
| This report | Consolidated delivered-system summary |
