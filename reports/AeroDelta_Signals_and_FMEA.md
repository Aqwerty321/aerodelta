# AeroΔ — Signal Schema & Fault FMEA

*The stable contracts every downstream service depends on. Freeze these before the models get sophisticated: a member must be able to swap the simulator for a real CAN adapter, or swap the diagnosis model, without touching the data model.*

Artifacts:
- [config/engine.dbc](../config/engine.dbc) — CAN database (cantools-compatible)
- [config/signals.yaml](../config/signals.yaml) — canonical signal dictionary + quality rules
- [config/faults.yaml](../config/faults.yaml) — physical fault-injection parameters

---

## 1. CAN frame map

| ID | Message | Signals | Rate |
|---|---|---|---|
| 256 | `ENGINE_SPEED` | RPM, THROTTLE, MAP | 20 Hz |
| 257 | `CYL_HEAD_TEMP` | CHT1–4 | 20 Hz |
| 258 | `EXH_GAS_TEMP` | EGT1–4 | 20 Hz |
| 259 | `OIL_SYSTEM` | OIL_TEMP, OIL_PRESS | 20 Hz |
| 260 | `FUEL_ELEC` | FUEL_FLOW, BUS_VOLT, VIB_FEAT | 20 Hz |
| 261 | `ENVIRONMENT` | ALTITUDE, AIRSPEED, OAT | 5 Hz |
| 262 | `QUALITY` | SEQ, QUAL_FLAGS, DBC_HASH | 20 Hz |

**Integrity by construction:** `SEQ` exposes drops/reordering; `DBC_HASH` guarantees a replay uses the same signal interpretation as the original run; `QUAL_FLAGS` (stale / dropout / out-of-range / decode-fail) drive the edge fail-safe buffer. Stale after 250 ms, dropout after 500 ms.

## 2. Signal → twin mapping

Inputs conditioning the twin: `throttle, altitude, airspeed, oat`.
Residual channels (twin predicts): `rpm, map, cht[4], egt[4], oil_temp, oil_press, fuel_flow, vib_feat`.
Twin state order: `[T_egt, T_cht, T_oil, ω]` with `τ = [2, 20, 90, 0.3] s`.

## 3. FMEA — the diagnostic contract

| Fault | Physical mechanism | Health param | Signature (channel · dynamics) | Detection route | Severity metric | Advisory | RUL? |
|---|---|---|---|---|---|---|---|
| **Cooling degradation** | heat-rejection coefficient falls (fouling, baffle, coolant) | `η_c ↓` | **CHT ↑**, slow (τ≈20 s), load-dependent | innovation grows in CHT direction; CUSUM | Δη_c from θ-inversion | reduce power / RTB before CHT redline | **Yes** (wear) |
| **Injector restriction** | partial clog → lean cylinder | `c_inj,k ↓` | **EGT_k ↑** (lean), fast; RPM sag; fuel-flow trim | per-channel EGT innovation + RPM | Δc_inj,k | inspect injector k; monitor EGT | **Yes** |
| **Lubrication degradation** | oil loss / thinning / friction rise | `μ_f ↑`, `ℓ_oil ↑` | **oil temp ↑ + oil press ↓**, very slow (τ≈90 s) | oil-channel innovation | Δμ_f, Δp_oil | land / maintenance; risk of seizure | **Yes** |
| **Cylinder misfire** | intermittent combustion loss | `η_comb,k ↓` (intermittent) | **vib feature ↑ + EGT_k ↓ + ω ripple** | vib/order feature + EGT + speed irregularity | misfire rate | inspect ignition/injection k | **No** (event) |
| Sensor drift *(stretch)* | one sensor biases | `sensor_bias` | single-channel offset **with no coherent physical partner** | analytical redundancy: nuisance-bias absorbs it, θ stays nominal | bias magnitude | flag sensor, not engine | No |

**Key defensibility point:** a *true* cooling fault moves CHT **and** is consistent with the energy balance (power, airspeed); a *sensor* fault moves one channel with no physical partner. The dual-path residual + nuisance-bias separates the two — this is the "sensor-drift analytical redundancy" the problem statement asks for.

## 4. Isolation as signature projection

Each fault is a precomputed direction $s_i = C\,\partial x^{ss}/\partial\theta_i$ in innovation space:

- `cooling` → dominant in CHT rows
- `injector k` → dominant in EGT row $k$ (+ RPM)
- `lube` → oil temp/pressure rows
- `misfire k` → vib + EGT $k$ + speed-ripple feature

Diagnosis = project the mean whitened innovation $\bar z$ onto $\{s_i\}$, pick the max-alignment, then refine with sparse θ-inversion for magnitude. Ambiguous projections report **"insufficient evidence"** rather than forcing a class.

## 5. Acceptance for the vertical slice

Scenario `cooling_degradation` on a `cruise_climb_18000ft` mission must:
1. keep the twin unbiased in healthy phase (whitened innovation ~ N(0,1));
2. **fire CUSUM before CHT reaches the 135 °C redline**;
3. isolate `cooling_degradation` by signature projection;
4. show a **decreasing** health index (η_c) with a Gamma first-passage RUL band.
