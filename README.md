# AeroΔ — Contraction-Certified Grey-Box Digital Twin

**SIH26054 · DRDO · AI-enabled real-time digital twin for aero-piston MALE-UAV engines.**
Advisory-only research demonstrator on a *generic* Rotax-912-class reference engine — **not** a DRDO-specific model.

> **One engine object, four jobs.** A provably-stable grey-box twin, run dual-path.
> **Synchronize** = the healthy mirror. **Detect** = whitened innovation + CUSUM.
> **Diagnose** = signature projection → sparse θ-inversion (physical parameters, units).
> **Prognose** = Gamma first-passage-time RUL + mission margin.

**Start here:** [System Report](reports/AeroDelta_System_Report.md) — the consolidated, delivered-system summary with every result and figure. **Run it:** `make install && make data`, then `make api` + `make dev`.

---

## Vertical slice (working)

```bash
uv run scripts/run_vertical_slice.py
```

Simulates a cooling-degradation fault during an 18,000 ft cruise and runs the full
loop end-to-end. Latest result:

```
detect @ 539s | redline @ 966s | lead time 427s
isolated: cooling_degradation @ 577s   (cooling +3.0 vs injector/lube ~0)
RUL p50=669s  band=[652, 685]  predicted EoL @ 1428s   (true 1400s)  mission_margin=0
```

Output figure: [reports/figures/vertical_slice.png](reports/figures/vertical_slice.png)
— healthy mirror vs observed CHT, whitened innovation, CUSUM firing before the
static red-line, and estimated η_c tracking truth with a predicted end-of-life band.

## Documents

| Doc | What |
|---|---|
| [Architecture & decision](reports/AeroDelta_Architecture_and_Decision.md) | The full design record + council-locked decisions + mermaid/KaTeX |
| [Engine physics spec](reports/AeroDelta_Engine_Physics_Spec.md) | Mean-value plant + linearized diagonal-stable twin |
| [Signals & FMEA](reports/AeroDelta_Signals_and_FMEA.md) | CAN/DBC schema + fault library contract |
| [**Pitch deck** (6 slides)](reports/AeroDelta_Pitch_Deck.md) | Flagship jury deck — problem · tradeoffs · architecture · any-UAV kernel · proof · future |
| [Pitch (short + Q&A)](reports/AeroDelta_Pitch_6slide.md) | Earlier 6-slide variant + hidden-question answers |
| [Demo run-of-show](reports/AeroDelta_Demo_Runbook.md) | Timed live walkthrough (3-min / 90-sec / 5-min) |
| [System report](reports/AeroDelta_System_Report.md) | Consolidated delivered-system summary with every result |
| [Parametric UAV spec](reports/AeroDelta_Parametric_UAV_Spec.md) | Airframe-agnostic adaptation — manifold, tiers, slice plan |

## Layout

```
aerodelta/          # the package
  atmosphere.py     # ISA
  mission.py        # exogenous inputs u(t)
  plant.py          # nonlinear mean-value simulator + physical fault injection
  twin.py           # dual-path: healthy mirror + noise-sized Kalman observer
  detect.py         # CUSUM on the whitened residual (hysteresis)
  diagnose.py       # signature projection + η_c inversion
  prognose.py       # Gamma-process first-passage-time RUL
  pipeline.py       # end-to-end scenario runner
  thermal_field.py  # 2-D cylinder-head heat PDE (finite-difference solver)
  fno.py            # Fourier Neural Operator (field -> field surrogate)
config/             # engine.dbc · signals.yaml · faults.yaml  (stable contracts)
scripts/            # run_vertical_slice.py · validate.py · robustness.py · benchmark_edge.py · train_fno.py · export_run.py
reports/            # design docs + figures
tools/              # parse_pdfs.py (source-PDF -> markdown)
```

## Dashboard (`ui/`) + live API (`server/`)

Industrial monochrome, tab-based GCS dashboard (React + TS) with a **scenario selector**
for all four deep faults and **Replay** (offline JSON) or **Live** (WebSocket) playback.

```bash
# datasets for offline replay
uv run scripts/export_run.py            # -> ui/public/run_*.json + run_index.json
uv run scripts/validate.py              # -> ui/public/validation.json (confusion matrix)
uv run scripts/robustness.py            # -> ui/public/robustness.json (false-alarm / ROC / noise)
uv run scripts/benchmark_edge.py        # -> ui/public/latency.json (per-sample latency + ONNX)
uv run scripts/train_fno.py             # -> ui/public/thermal_field.json (FNO surrogate)

# the dashboard
npm --prefix ui install && npm --prefix ui run dev     # http://127.0.0.1:5173

# optional live streaming API (enables the "Live" toggle)
uv run uvicorn server.app:app --host 127.0.0.1 --port 8008
```

Tabs: **Overview · Twin · Diagnostics · Prognostics · Replay · Validation · Thermal · Edge**.
Charts are channel-aware (the "twin" view follows each fault's dominant signature — CHT /
EGT / oil). Prognostics shows a Gamma first-passage RUL for wear faults and "event · RUL n/a"
for misfire. **Validation** reports the fault-vs-fault confusion matrix and detection latency;
**Thermal** renders a Fourier-Neural-Operator surrogate of the 2-D cylinder-head heat field
that resolves a localized hot-spot as cooling degrades (test rel-L2 ≈ 2.4 %); **Edge** measures
the per-sample twin latency and exports the observer recurrence to a tiny ONNX core.

API: `GET /api/scenarios`, `GET /api/profiles`, `GET /api/run/{fault}`, `POST /api/run` (posted UAV profile), `POST /api/autocal` (identify a profile from a healthy flight), `WS /api/stream/{fault}?speed=N[&profile=…]`.

### Airframe-agnostic UAV profiles

Because the twin is grey-box physics, re-targeting it to a new UAV is turning labelled
knobs, not collecting a fault dataset. The **UAV** button (top bar) opens a slider drawer
with presets (**MALE · Rotax-912**, **Tactical · 2-stroke**, **HALE · heavy-fuel**), live
physics readouts (contraction margin, slowest-mode settling, redline headroom, cooling
authority), and Export/Import of a profile as JSON. **Apply** recomputes the whole twin on
that airframe server-side — detection latency, redline, and RUL all adapt. Calibration is
closed-form (`EngineParams.__post_init__`) and the contraction certificate holds across the
envelope. **Auto-calibrate** recovers the airframe's thermal time-constants from one healthy
flight (honest per-channel confidence — an un-excited channel keeps its prior), and **Live**
streaming carries the active profile over the WebSocket so the airframe adapts in real time too.
Design + tier plan: [Parametric UAV spec](reports/AeroDelta_Parametric_UAV_Spec.md).

## Status & next

- ✅ Design converged (linear-first, dual-path, Gamma-FPT). ✅ Four deep faults: detect → isolate → RUL, each verified. ✅ Industrial dashboard (8 tabs, scenario selector, Replay + Live WebSocket).
- ✅ Validation: macro-F1 1.000 across faults × severities × seeds; per-cylinder CHT with sensor-drift analytical redundancy (median rejection). ✅ Thermal: lightweight (CPU) FNO field surrogate, test rel-L2 ≈ 2.4 %.
- ✅ Robustness: zero false-alarms across 30 healthy missions, ROC-AUC 1.000, graceful detection-latency vs severity, and an honest sensor-noise envelope (holds to 1× design σ).
- ✅ Edge: full twin step ≈ 7 µs/sample on one CPU thread (~6,800× real-time), exported to an ~11 KB ONNX core that runs bit-close (FP32) on onnxruntime — no GPU.
- ✅ Any-UAV kernel: profiles + live sliders (MALE / tactical / HALE), closed-form recalibration with the contraction certificate intact, cylinder-count sensor topology + altitude envelope, and auto-calibration from a healthy flight — in Replay and Live.

*All engine figures are generic reference values. The prototype is advisory-only and never actuates the engine.*
