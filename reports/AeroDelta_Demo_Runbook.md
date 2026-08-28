# AeroΔ — Demo Run-of-Show

*A judge-facing walkthrough of the **live** system (SIH26054 · DRDO). Every number below is produced by the running twin — nothing is mocked. Advisory-only research demonstrator on a generic reference engine.*

---

## 0 · Before the room

```bash
# one terminal — the live streaming API (optional; enables the "Live" toggle)
uv run uvicorn server.app:app --host 127.0.0.1 --port 8008

# one terminal — the dashboard
npm --prefix ui run dev            # http://127.0.0.1:5173
```

Open the dashboard full-screen (16:9). Leave it on **Overview**, scenario **Cooling degradation**, transport **Replay**, speed **1×**, playhead at **t = 0**. That's the cold-open frame.

**The single sentence to open with:**
> "This is one physics engine, run twice — a healthy mirror and a noise-sized observer. Everything you'll see is the *same object* answering four questions: is it drifting, why, how long, and can the mission continue."

---

## 1 · The 3-minute standard demo

Five beats. Each beat = one click, one line, one number to point at.

| # | Tab | Do this | Say this | Point at |
|---|-----|---------|----------|----------|
| **1. Sync** | Overview | Press **play** (or scrub to ~09:00). | "Green cruise. The healthy twin overlays the telemetry; the whitened innovation is flat. Climb and hot-day are *expected inputs*, not alarms." | Advisory reads **CONTINUE MISSION**; observed ≈ healthy-twin line. |
| **2. Detect** | Diagnostics | Click **03 Diagnostics**. Let it run past the amber marker. | "Cooling silently degrades. CUSUM crosses **before** the static red-line — that gap is the whole point." | **Lead time 427 s** (detect → redline); CUSUM fires left of REDLINE. |
| **3. Diagnose** | Diagnostics | Point at the signature bars. | "The fault isn't a SHAP bar — it's a *named physical coefficient*. Signature projection isolates cooling; the others stay at zero." | **Cooling +3.0** vs injector/lube/misfire ≈ **±0.1**. |
| **4. Prognose** | Prognostics | Click **04 Prognostics**. | "Monotone Gamma degradation gives an analytic first-passage RUL band — and the mission margin flips Continue → RTB." | **RUL p50 ≈ 669 s [652, 685]**; Continue = **NO-GO**, RTB = **GO**. |
| **5. Field** | Thermal | Click **07 Thermal**. | "Where the physics is a genuine *field*, we resolve it. A Fourier Neural Operator turns 'cooling degraded' into a located hot-spot — trained on a PDE solver, inference is instant." | Peak **162 °C → 185 °C** as η drops; **test rel-L2 2.44 %**. |

**Close (one line):**
> "One provably-stable object — detect, explain, predict, and now spatially resolve — running in microseconds on a laptop, with an audit trail behind every alert."

---

## 2 · The 90-second lightning version

If the clock is tight, collapse to three clicks:

1. **Overview → play → Diagnostics.** "CUSUM fires **427 s before** the red-line." *(detection + lead-time)*
2. **Prognostics.** "Analytic RUL band; **Continue flips to RTB**." *(the decision)*
3. **Thermal.** "And where physics is a field, the FNO resolves the **hot-spot** — rel-L2 **2.4 %**." *(the technical flourish)*

Everything else is answered on questions.

---

## 3 · The 5-minute deep-dive (if they lean in)

Add two beats after the standard five:

| # | Tab | Do this | Say this | Point at |
|---|-----|---------|----------|----------|
| **6. Trust** | Validation | Click **06 Validation**. | "This isn't one lucky run. Four faults × three severities × three seeds — a clean confusion matrix on held-out severities." | **Macro-F1 1.000**, per-fault detection latency bars, honest synthetic caveat. |
| **7. Redundancy** | *(top bar)* Switch scenario to **Sensor drift**, go to **02 Twin** | "One CHT sensor drifts +12 °C. Four-cylinder median rejects it — we flag the *sensor*, and the engine stays **nominal**. No false fault." | Diagnosis **SENSOR DRIFT · CHT-k**; engine health unchanged; flagged cylinder in red. |
| **8. Edge** | Edge | Click **08 Edge**. | "And it runs *on the aircraft*. One full twin step — physics plus the dual-path Kalman — is ~7 µs on a single CPU thread, thousands of times real-time, exported to an ~11 KB ONNX core. No GPU." | Per-sample **≈ 7 µs**, **~6,800× real-time**, ONNX **11 KB**, FP32 parity ~5e-5. |

Then return to the **Replay ↔ Live** toggle:
> "Same pipeline, two sources — a deterministic replay for reproducibility, or a live WebSocket stream off the running twin. The dashboard doesn't know the difference."

---

## 4 · Numbers you can be asked to defend (all live)

| Scenario | Detect | Isolate | Lead / RUL | Notes |
|---|---|---|---|---|
| Cooling degradation | ~539 s | ~577 s (cooling **+3.0**) | lead **427 s** · RUL p50 **669 s** [652, 685] | redline ~966 s; EoL pred **1428** vs true **1400** |
| Injector restriction | ~755 s | egt signature | RUL **577 s** | flow-coefficient inversion |
| Lubrication loss | ~562 s | oil signature | RUL **959 s** | oil-temp / pressure path |
| Cylinder misfire | ~500 s | egt (−) signature | RUL **suppressed** | event fault — RUL n/a by design |
| Sensor drift | ~937 s | **sensor**, ch-1 | engine **nominal** | median rejects; analytical redundancy |

- **Validation:** macro-F1 **1.000**, accuracy **1.000** (4 faults × severities [0.6, 0.8, 1.0] × seeds [1, 2, 3]).
- **Robustness:** false-alarm rate **0.000** across 30 healthy missions; ROC-AUC **1.000**; detection holds to **1× design noise** before the whitening σ saturates.
- **Edge:** full twin step **≈ 7 µs / sample** on one CPU thread (**~6,800× real-time**); observer recurrence exports to an **~11 KB ONNX** core, FP32 parity **~5e-5** on onnxruntime — no GPU.
- **Thermal FNO:** test rel-L2 **0.0244**; 32×32 operator; peak **158.8 °C (η 1.0) → 185.0 °C (η 0.5)**.

> Honesty line to keep ready: *"The confusion matrix is 1.000 because the synthetic signatures are orthogonal by construction — the honest claim is separability of the physics, not a real-world accuracy number. RUL coverage is measured under synthetic exchangeability; calendar-hour calibration is an explicit roadmap item."*

---

## 5 · Do / Don't

**Do** — lead every answer by pointing back at the *same running engine*. Keep the healthy-mirror line on screen; it's the whole story.

**Don't** — open the Validation tab first (it reads as a benchmark, not a system). Don't promise calendar-hour RUL. Don't call the FNO "AI" — call it a **neural operator / PDE surrogate**; it's trained against a solver and reports its own error.
