# AeroΔ — Engine Mean-Value Physics Specification

*Generic four-cylinder, four-stroke, spark-ignition aero-piston engine (Rotax-912-class reference ranges). This is a parameterized research model, **not** a replica of any DRDO propulsion system. It defines (a) the nonlinear **plant** that generates telemetry and (b) the linearized diagonal-stable **twin** used for detection/diagnosis.*

---

## 1. Conventions

- Continuous time $t$ in seconds; simulator step $\Delta t = 0.05\,\text{s}$ (20 Hz); health inference at 1 Hz.
- SI units internally; sensor frames may report engineering units (RPM, °C, bar, L/h).
- Health parameters $\theta = (\eta_c,\, c_{\text{inj},k},\, \mu_f,\, \eta_{\text{comb},k})$, **nominal $= 1$**; a fault drives one or more below 1.

## 2. Variables

### 2.1 Plant states $x$ (nonlinear simulator)

| State | Symbol | Unit | Nominal | τ |
|---|---|---|---|---|
| Crankshaft speed | $\omega$ | rad/s | 250–610 | ~0.3 s (mech) |
| Intake manifold pressure | $p_m$ | kPa | 30–98 | ~0.08 s (fast) |
| Exhaust gas temp | $T_{egt}$ | °C | 650–860 | **~2 s** |
| Cylinder-head temp | $T_{cht}$ | °C | 85–125 | **~20 s** |
| Oil temperature | $T_{oil}$ | °C | 80–115 | **~90 s** |

Oil pressure $p_{oil}$ is an algebraic output (§4.6), not an integrated state.

### 2.2 Inputs $u$

| Input | Symbol | Unit | Range |
|---|---|---|---|
| Throttle | $\phi$ | – | 0–1 |
| Altitude | $h$ | m | 0–7600 |
| Ambient temp offset (hot-day) | $\Delta T_{amb}$ | K | −10…+25 |
| Airspeed (cooling proxy) | $V$ | m/s | 25–60 |
| Mission phase | – | enum | idle/climb/cruise/endurance/descent |

Propeller load is a function of $\omega$ (fixed-pitch), so it is not an independent input.

### 2.3 Outputs $y$ (measurement frame)

$y = (\text{RPM},\,T_{cht,k},\,T_{egt,k},\,T_{oil},\,p_{oil},\,\dot m_{fuel},\,V_{bus},\,\text{knock/vib feature})$ with per-cylinder $k\in\{1..4\}$ for CHT/EGT.

## 3. Atmosphere (ISA, troposphere)

$$
T_{amb}(h) = 288.15 - 6.5\times10^{-3}\,h + \Delta T_{amb},\qquad
p_{amb}(h) = 101.325\left(\frac{T_{amb}(h)-\Delta T_{amb}}{288.15}\right)^{5.256}\ \text{kPa}
$$

Air density $\rho = p_{amb}/(R\,T_{amb})$, $R = 287\,\text{J/kg·K}$.

## 4. Plant model (nonlinear — generates telemetry)

### 4.1 Manifold filling (fast)

$$
\dot p_m = \frac{R\,T_{amb}}{V_{man}}\big(\dot m_{thr}(\phi,p_{amb},p_m) - \dot m_{cyl}(\omega,p_m)\big)
$$

$$
\dot m_{thr} = C_d A_{thr}(\phi)\,p_{amb}\sqrt{\tfrac{2}{R T_{amb}}}\;\Psi\!\left(\tfrac{p_m}{p_{amb}}\right),\qquad
\dot m_{cyl} = \eta_{vol}\,\frac{V_d}{4\pi}\,\omega\,\frac{p_m}{R T_{amb}}
$$

with $A_{thr}(\phi)=A_0(0.05+0.95\phi)$ and $\Psi$ the compressible orifice function (clipped subsonic).

### 4.2 Fuelling and mixture

Port-injection targets stoichiometric with per-cylinder trim; delivered fuel scales with injector health $c_{\text{inj},k}$:

$$
\dot m_{fuel,k} = c_{\text{inj},k}\,\frac{\dot m_{cyl}}{4\,\lambda_{tgt}\,\text{AFR}_s},\qquad \text{AFR}_s = 14.7
$$

Cylinder equivalence ratio $\lambda_k = \dot m_{air,k}/(\text{AFR}_s\,\dot m_{fuel,k})$ (lean if injector restricted).

### 4.3 Indicated torque

$$
T_{ind} = \sum_{k=1}^{4} \eta_{\text{comb},k}\,\eta_\lambda(\lambda_k)\,Q_{LHV}\,\dot m_{fuel,k}\,\big/\,\omega
$$

$Q_{LHV}=43.5\,\text{MJ/kg}$; $\eta_\lambda$ peaks near $\lambda=1$ and falls off lean/rich. A **misfire** on cylinder $k$ sets $\eta_{\text{comb},k}\!\to\!$ low intermittently.

### 4.4 Crankshaft dynamics

$$
J\,\dot\omega = T_{ind} - \underbrace{k_{prop}\,\omega^2}_{T_{load}} - \underbrace{\big(b_0 + b_1\mu_f\,\nu(T_{oil})\,\omega\big)}_{T_{fric}}
$$

Friction rises when oil is cold/thin or lubrication degrades ($\mu_f<1$ ⇒ *more* friction; parameter is an inverse-health multiplier on the friction term).

### 4.5 Thermal sub-system (the diagnostic core)

$$
C_{cht}\,\dot T_{cht} = \kappa_{h}\,P_{shaft} - h_{cool}\,\eta_c\,\big(1+c_V V\big)\,(T_{cht}-T_{amb})
$$
$$
C_{egt}\,\dot T_{egt} = \dot m_{exh}c_{p,e}(T_{exh}(\lambda,\eta_{comb})-T_{egt})
$$
$$
C_{oil}\,\dot T_{oil} = q_{fric}\,\mu_f\,T_{fric}\omega - h_{oil}\,(T_{oil}-T_{amb})
$$

$P_{shaft}=T_{ind}\omega$. **Cooling degradation** = $\eta_c<1$ ⇒ smaller heat-rejection coefficient ⇒ higher $T_{cht}$ steady state.

### 4.6 Oil pressure (algebraic)

$$
p_{oil} = p_0\,\frac{\omega}{\omega_{ref}}\,\frac{\nu(T_{oil})}{\nu(T_{ref})}\,\frac{1}{\ell_{oil}},\qquad \nu(T)=\nu_{40}\,e^{-\beta_\nu (T-40)}
$$

Lubrication leak/loss raises $\ell_{oil}$ ⇒ lower $p_{oil}$.

## 5. Steady-state maps (twin targets)

Setting derivatives to zero gives the healthy targets the twin tracks:

$$
T_{cht}^{ss}(u,\theta)=T_{amb}+\frac{\kappa_h P_{shaft}(u)}{h_{cool}\,\eta_c\,(1+c_V V)},\quad
T_{egt}^{ss}=T_{exh}(\lambda,\eta_{comb}),\quad
T_{oil}^{ss}=T_{amb}+\frac{q_{fric}\mu_f T_{fric}\omega}{h_{oil}}
$$

## 6. Twin model (linearized, diagonal-stable state-space)

The three thermal channels are already first-order and stable. The twin state is $x_T=(T_{egt},T_{cht},T_{oil})^\top$ (optionally $+\,\omega$):

$$
\dot x_T = A\,x_T + B\,u_{ss} + f_\theta(\cdot),\qquad
A=\operatorname{diag}\!\Big(-\tfrac1{\tau_{egt}},-\tfrac1{\tau_{cht}},-\tfrac1{\tau_{oil}}\Big)
$$

where $B\,u_{ss}$ encodes $A\text{-weighted}$ steady targets, i.e. row $i$ drives $x_i$ toward $x_i^{ss}(u,\theta)$ so that $\dot x_i=-\tfrac1{\tau_i}(x_i-x_i^{ss})$. Exact discrete update:

$$
x_T[k{+}1]=e^{A\Delta t}x_T[k]+(I-e^{A\Delta t})\,x^{ss}(u,\theta),\qquad e^{A\Delta t}=\operatorname{diag}(e^{-\Delta t/\tau_i})
$$

Measurement selection $C$ maps $(T_{egt},T_{cht},T_{oil},\omega)$ + algebraic $p_{oil},\dot m_{fuel}$ to the sensor frame. **The linear-first twin is exactly this block; the bounded coupling $f_\theta$ is added only if innovations fail whiteness on fast transients.**

## 7. Fault entry points (physical, not additive noise)

| Fault | Parameter | Effect on steady state / dynamics | Primary signature channel |
|---|---|---|---|
| Cooling degradation | $\eta_c\downarrow$ | $T_{cht}^{ss}\uparrow$ | CHT (slow, τ≈20 s) |
| Injector restriction | $c_{\text{inj},k}\downarrow$ | $\lambda_k$ lean ⇒ $T_{egt,k}\uparrow$, torque$\downarrow$ | EGT of cyl $k$ (fast) + RPM |
| Lubrication loss | $\mu_f\uparrow$ / $\ell_{oil}\uparrow$ | $T_{oil}\uparrow$, $p_{oil}\downarrow$ | oil temp/pressure (very slow) |
| Cylinder misfire | $\eta_{\text{comb},k}\downarrow$ (intermittent) | torque pulses, $T_{egt,k}\downarrow$, speed irregularity | vib/knock feature + EGT + ω ripple |

Each fault is a **direction** $s_i = C\,\partial x^{ss}/\partial\theta_i$ — the signatures the diagnosis projects onto.

## 8. Parameter table (generic Rotax-912-class reference)

| Param | Symbol | Value | Note |
|---|---|---|---|
| Displacement | $V_d$ | 1.211 L | 4-cyl |
| Inertia (engine+prop, reduced) | $J$ | 0.45 kg·m² | |
| Rated shaft power | $P_{max}$ | 73.5 kW @ 5800 rpm | reference |
| Prop load coeff | $k_{prop}$ | tuned so $T=T_{load}$ at rated | fixed-pitch |
| CHT capacitance / coeff | $C_{cht},h_{cool}$ | set $\tau_{cht}=20$ s | |
| EGT time constant | $\tau_{egt}$ | 2 s | |
| Oil time constant | $\tau_{oil}$ | 90 s | |
| CHT redline | – | 135 °C | reference limit |
| EGT redline | – | 880 °C | reference limit |
| Oil temp range | – | 50–130 °C | reference |
| Oil pressure range | – | 0.8–5 bar | reference |
| Fuel flow (cruise) | $\dot m_{fuel}$ | 15–25 L/h | |
| Reduction ratio | – | 2.43 : 1 | engine→prop |

## 9. Numerical notes

- Simulator: explicit RK4 at 20 Hz for the nonlinear plant; manifold state may use a smaller sub-step or quasi-static approximation if stiff.
- Twin: exact diagonal update (unconditionally stable) — no solver tuning.
- Health inference cadence 1 Hz; observer covariance propagated with the discrete model.

## 10. G1 "physics-credible" tests (must pass before any PHM claim)

1. Climb to 6,000 m at fixed throttle → manifold pressure and power fall with density; CHT rises then settles.
2. Throttle step 0.4→0.8 → EGT responds in ~seconds, CHT in ~tens of seconds, oil slowest (τ ordering visible).
3. Hot-day (+20 K) → all thermal steady states shift up **without** any fault flag from the twin.
4. Idle → oil pressure near minimum, rises with RPM and falls with oil temperature per §4.6.
