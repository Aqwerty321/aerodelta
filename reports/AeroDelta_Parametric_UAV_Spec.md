# AeroΔ — Parametric UAV Adaptation (Design Spec)

*How AeroΔ becomes airframe-agnostic: one certified estimator on a physical parameter manifold. Slider-driven, live-adaptable, honest about its limits. Companion to [Architecture & Decision](AeroDelta_Architecture_and_Decision.md).*

---

## 0 · Thesis

The twin is grey-box physics, not a fitted net. A black-box would need a **new labelled fault dataset per airframe**; AeroΔ needs a **parameter vector**. So "support any UAV" = handing it a point on a parameter manifold — the payoff of the architecture, not a bolt-on.

Everything that defines "this engine" already lives in one dataclass — `EngineParams` in [aerodelta/plant.py](aerodelta/plant.py) — and the twin reads it. Re-targeting is calibration, and calibration is closed-form.

---

## 1 · The parameter manifold

Raw knobs, grouped:

| Group | Parameters | Physical meaning |
|---|---|---|
| Powertrain | `P_max`, `omega_max`, `N_cyl` | engine size, RPM band, cylinder count |
| Thermal inertia | `τ_cht`, `τ_egt`, `τ_oil` | air- vs liquid-cooled, head mass, oil volume |
| Cooling authority | `cV`, cruise temps | ram-air cooling, operating points |
| Envelope | cruise altitude, airspeed, OAT | MALE / tactical / HALE band |
| Limits | CHT redline, `h_fail` | certified engine limits |

The *meaningful* degrees of freedom are a handful of **dimensionless groups** (Buckingham-Pi):

$$\Pi_{1}=\frac{P_{\max}}{\rho V^{3}A}\ \text{(power loading)},\quad \Pi_{2}=\frac{\tau_{cht}}{\tau_{egt}},\ \Pi_{3}=\frac{\tau_{oil}}{\tau_{cht}}\ \text{(inertia ratios)},\quad \Pi_{4}=c_V V\ \text{(cooling authority)}$$

A UAV **class** is a point in Π-space; presets are named points; the feasible region is a manifold (enforce $\tau_{oil}>\tau_{cht}>\tau_{egt}>0$, cruise temps < redline, sane power loading). Sliders move **inside** that manifold — you can't dial a thermodynamically impossible engine.

---

## 2 · Why it's instant

**Closed-form recalibration.** `EngineParams.__post_init__` sets the cooling gains from one reference cruise point by algebra:

$$g_{cht} = \frac{\big(T_{cht}^{\text{cruise}} - T_{amb}^{*}\big)\,(1 + c_V V^{*})}{\text{throttle}^{*}}$$

Move a slider → gains recompute in O(1) → the twin's steady-state map updates on the same frame. No data, no fit.

**Contraction survives the whole envelope.** The twin is $x_{k+1}=a\odot x_k+(1-a)\odot s(u)$ with $a_i=e^{-\Delta t/\tau_i}\in(0,1)$ for any $\tau_i>0$ — a contraction with spectral radius $\rho=\max_i a_i<1$ at **every** setting. Bounded coupling stays safe while $L_f<\min_i 1/\tau_i$. **No per-UAV re-proof.** The UI surfaces this as a live *contraction-headroom* readout that stays green as you drag.

---

## 3 · Three tiers of adaptability

| Tier | What | Status |
|---|---|---|
| **1 · Profiles & presets** | Named `EngineParams` + envelope; preset chips; portable JSON | **Slice 1 (this build)** |
| **2 · Live sliders** | Adjust while running; twin re-syncs; instant physics readouts | **Slice 1 (this build)** |
| **3 · Auto-calibration** | Fit `τ`,gains from a healthy segment; sliders become the prior | Slice 3 |
| Sensor topology | `C`/`Σ` assembled from a declared channel suite; graceful dropout | Slice 2 |
| Mission envelope | Altitude/airspeed bands as parameters | Slice 2 |

### Auto-calibration (Tier 3) — first-class system-ID
- **Observability is per-channel:** `τ_cht` is identifiable only from CHT *transients*; a constant cruise carries no information about it. Report *which* parameters the flight actually excited.
- **Persistence-of-excitation gate:** only update a parameter the input spectrum actually probes (same discipline as gain-freeze).
- **Confidence is a covariance:** carry $\Sigma_\theta$ from the Fisher information; a well-flown airframe tightens it. It propagates forward — an unfamiliar UAV gets **wider RUL bands** until data accumulates. Reuses `invert_eta_c` / `invert_c_inj` / `invert_mu_health` in [aerodelta/diagnose.py](aerodelta/diagnose.py).

---

## 4 · Guardrails (the one dangerous failure mode)

A slider sets the **model**, not reality. The danger: an operator miscalibrates and the model error masks or fabricates a fault. Fences:

- **Live calibration residual** — assumed parameters vs online-estimated parameters; divergence raises a **MISCALIBRATED** flag, distinct from a fault flag.
- **Feasible-manifold clamping** — sliders constrained to physically valid sets.
- **Safety limits are never sliders in disguise** — redline / `h_fail` are certified OEM inputs, shown as fixed references; the model's *expectation* can move, the *limit* cannot.
- **Rate-limited + audited** live changes (reuse the gain-freeze audit trail).

---

## 5 · Strategic payoff

- **Certify the math once, onboard airframes by config.** The estimator is fixed and provably stable across the envelope; a new UAV is a parameter file, not a re-certification.
- **Profile as a living per-tail record.** The auto-cal posterior drifts over an airframe's life (a broken-in engine ≠ a factory-fresh one) — itself a maintenance signal.

---

## 6 · Slice 1 — what this build delivers

**Scope:** Tier 1 + live sliders for every parameter that genuinely propagates through the physics.

- **Profiles** (`aerodelta/profiles.py`): `DEFAULT_PROFILE` (MALE · Rotax-912-class) + presets **Tactical · 2-stroke** and **HALE · heavy-fuel**; `params_from_profile()` (builds a calibrated `EngineParams`), `clamp_profile()` (feasibility), `profile_diagnostics()`.
- **Pipeline**: `run_scenario(..., profile=None)` and `build_payload(fault, profile)` thread the profile + its redline through the whole twin.
- **API**: `GET /api/profiles` (presets), `POST /api/run` (run a scenario on a posted profile).
- **UI**: a **UAV drawer** (slide-over from the top bar) — preset chips, grouped sliders (power, thermal `τ`, cooling, temps, redline), **instant client-side readouts** (contraction-headroom gauge, spectral radius, settling time, redline headroom, cooling authority), **Apply** (re-runs the active scenario on the profile → whole dashboard adapts), **Reset**, and **Export/Import JSON**.

**Interactive knobs (all re-run the physics):** `P_max`, `τ_cht`, `τ_egt`, `τ_oil`, CHT/EGT/oil cruise temps, `cV`, CHT redline.

**Deferred to later slices (honest boundary):** cylinder-count in the simulated sensor suite and mission-altitude envelope are shown as profile context but do not yet drive the sim (Slice 2); auto-calibration is Slice 3.

---

## 7 · Honest limits

- Parametric **within the piston-engine class** — a turbine/rotary/electric needs a different steady-state skeleton (swap the map, keep the estimator).
- Preset numbers are **representative, order-of-magnitude** reference values, not manufacturer data.
- Auto-cal is only as good as the **excitation**; safety limits remain certified inputs.
- Advisory-only throughout; live parameter changes are model calibration, never actuation.
