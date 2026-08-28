# **AEROTWIN-PHM** 

Hybrid digital twin for aero-piston engine health, fault prediction and mission reliability 

**SMART INDIA HACKATHON 2026** 

## **Implementation, Validation and Jury Pitch Blueprint** 

_Problem Statement SIH26054 | DRDO | Software | Robotics and Drones_ 

|**Problem statement**|AI-Enabled Real-Time Digital Twin System for Health Monitoring,<br>Fault Prediction and Mission Reliability Enhancement of Aero<br>Piston Engines used in MALE UAVs|
|---|---|
|**Recommended product name**|AeroTwin-PHM|
|**Core architecture decision**|Hybrid grey-box healthy-engine mirror + residual diagnostics +<br>uncertainty-aware RUL|
|**Prototype safety boundary**|Read-only and advisory-only; no automatic control command<br>generation|
|**Blueprint date**|26 August 2026 | Version 1.0|



##### **Executive build decision** 

Do not build a dashboard around a generic LSTM. Build a synchronized healthy-engine reference, estimate physically meaningful degradation states, diagnose faults from residual evidence, and report RUL as an interval with explicit uncertainty. 

_Public reference data and manuals are used only to create a safe research benchmark. This document does not claim access to DRDO engine specifications, ECU maps, mission data or flight-certified limits._ 

AeroTwin-PHM | SIH 26054 implementation blueprint 

1 

### **Executive Decision** 

AeroTwin-PHM should be implemented as a hybrid, multi-fidelity digital twin rather than a purely data-driven predictor. The real-time twin predicts what a healthy aero-piston engine should be doing under the same throttle, altitude, ambient temperature and mission load. The system then analyzes the difference between observed and expected behavior, identifies the most plausible fault mechanism, estimates degradation and Remaining Useful Life (RUL), and converts that evidence into a mission and maintenance advisory. 



<!-- Start of picture text -->
AeroTwin-PHM: reference architecture<br>DATA SOURCES EDGE GATEWAY DATA QUALITY TWIN core RESIDUAL ENGINE DIAGNOSIS<br>PrOGNOSTICS DECISION SUPPORT STORE + REPLAY APL+ HMI<br>MVP deployment Docker Compose on a local Ground Control Station; ONNX Runtime at the edge; no public cloud required.<br><!-- End of picture text -->

**_Figure 1. Recommended reference architecture. The digital twin is the healthy baseline; AI operates on physically contextualized residuals rather than raw sensor values alone._** 

#### **What must be demonstrably working** 

|**Capability**|**Minimum credible prototype evidence**|**What not to submit**|
|---|---|---|
|**Continuous synchronization**|Live or replayed CAN telemetry updates the<br>virtual engine state with timestamps, quality<br>flags and model version.|A CSV uploaded after the mission with no live<br>state alignment.|
|**Physics-informed twin**|The model explains RPM, CHT, EGT, oil, fuel<br>and load changes across altitude,<br>temperature and throttle regimes.|Fixed thresholds or a neural network with no<br>engine behavior model.|
|**Fault diagnosis**|At least four faults are injected through<br>physical degradation parameters and<br>detected before hard limits are crossed.|Adding arbitrary offsets to sensor columns<br>and calling them faults.|
|**RUL and reliability**|RUL is shown as a calibrated interval and is<br>connected to mission profile and uncertainty.|A single confident number learned from<br>unrelated turbofan data.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

2 

|**Capability**|**Minimum credible prototype evidence**|**What not to submit**|
|---|---|---|
|**Replay and audit**|The operator can replay the event, inspect<br>evidence and identify the exact twin and ML<br>model versions.|A live animation that cannot reproduce the<br>alert.|
|**Deployment**|The stack runs locally through Docker<br>Compose and can export a compact inference<br>model for edge execution.|A cloud-only prototype requiring internet<br>access.|



##### **One-sentence product thesis** 

Threshold alarms tell the operator when a limit has already been crossed. AeroTwin-PHM tells the operator what is deviating from a healthy engine, why it is happening, how fast it is worsening, and whether the remaining mission is still supportable. 

#### **Recommended MVP scope** 

- A generic four-cylinder aero-piston reference engine, not a claimed replica of a DRDO engine. 

- Eight mission and environment variables: throttle, RPM, altitude, airspeed, ambient temperature, manifold/load proxy, battery load and mission phase. 

- Required monitored outputs: per-cylinder CHT and EGT, oil pressure and temperature, fuel flow, vibration features, electrical health and injection timing proxy. 

- Four deep faults for the first release: cooling degradation, lubrication degradation, injector imbalance and misfire/combustion instability. 

- Two stretch faults: sensor drift/freeze/dropout and abnormal vibration/bearing or mount degradation. 

- SocketCAN-based live transport, local storage, 1x/5x/20x replay, evidence-linked diagnosis and RUL intervals. 

#### **Non-negotiable boundaries** 

- The prototype is advisory-only. It must never write to ECU, FADEC or flight-control channels. 

- All public engine limits are labeled reference values, not DRDO limits. 

- NASA C-MAPSS is a turbofan benchmark and cannot validate aero-piston thermodynamics or fault signatures. 

- No metric is advertised as achieved until it is measured on a held-out mission/run split. 

- The dashboard must display uncertainty and an unknown/insufficient-evidence state instead of forcing every event into a known fault class. 

### **How to Use This Blueprint** 

This document is organized so that the same technical decisions can drive the code repository, the six-slide SIH idea deck, the internal hackathon demonstration and the Grand Finale pitch. The recommended reading paths are: 

|**Reader**|**Read first**|**Decision enabled**|
|---|---|---|
|**Team lead**|Chapters 1-5, 17-23|Scope, ownership, schedule, pitch and risk<br>control|
|**Engine/physics member**|Chapters 6-9 and Appendix A|Reference model, fault injection and FMEA|



AeroTwin-PHM | SIH 26054 implementation blueprint 

3 

|**Reader**|**Read first**|**Decision enabled**|
|---|---|---|
|**ML members**|Chapters 10-13 and 17|Residual features, diagnosis, RUL, uncertainty<br>and evaluation|
|**Backend/edge member**|Chapters 5, 14-16 and Appendices B-C|CAN, services, API, storage, replay and<br>deployment|
|**Frontend/demo member**|Chapters 16, 19-20|GCS workflow, live demo and jury story|
|**Mentor/reviewer**|Executive Decision, Chapters 3, 17, 22 and<br>references|Scientific defensibility and claim review|



#### **Document map** 

|**Part**|**Purpose**|
|---|---|
|**1-3**|Problem translation, success criteria and literature-derived design<br>principles|
|**4-8**|System architecture, telemetry, engine model and synchronization|
|**9-13**|Fault library, residual diagnostics, explainability, RUL and data<br>strategy|
|**14-16**|Technology stack, services, APIs, database, dashboard and replay|
|**17-18**|Validation plan and build workflow|
|**19-21**|Demo, pitch deck, speaking scripts and jury questions|
|**22-23**|Risks, deployment roadmap and readiness progression|
|**Appendices**|CAN contract, APIs, tests, roles, six-slide content, claims ledger and<br>bibliography|



### **1. Problem Translation and Requirement Traceability** 

The official SIH entry asks for a continuously synchronized virtual representation of an aero-piston engine using live telemetry, physics-based models, operational history and AI-driven analytics. It explicitly calls for CAN/SocketCAN, health monitoring, anomaly and failure prediction, RUL, mission/environment simulation, historical replay, visualization and a roadmap toward GCS, test-rig and fleet deployment. [R1] 

SIH evaluates novelty, complexity, clarity, feasibility, practicability, sustainability, scale of impact, user experience and future progression. The architecture therefore needs to be technically deep while remaining executable, testable and easy to demonstrate. [R2] 

AeroTwin-PHM | SIH 26054 implementation blueprint 

4 

|**ID**|**Official intent**|**Design response**|**Acceptance evidence**|
|---|---|---|---|
|**R-01**|Virtual engine synchronized with live<br>data|CAN gateway + clock alignment +<br>state-estimator update|Live twin lag and synchronization log|
|**R-02**|RPM, CHT, EGT, oil, fuel, vibration,<br>electrical and injection monitoring|Canonical signal schema + health<br>indices|Signal dashboard and quality flags|
|**R-03**|Misfire, injector, lubrication, sensor,<br>combustion, overheating and<br>vibration faults|FMEA-driven fault injection and<br>residual classifier|Per-fault replay and confusion matrix|
|**R-04**|RUL and trend prediction|Degradation-state estimator +<br>probabilistic RUL|Interval coverage and trajectory plots|
|**R-05**|High-altitude, endurance, hot-weather<br>and throttle-transition simulation|Mission scenario engine + atmosphere<br>model|Scenario replay and no-false-alert<br>tests|
|**R-06**|Historical replay|Immutable event store and<br>deterministic replay|1x/5x/20x reproduction of an alert|
|**R-07**|Operator and maintenance HMI|React GCS dashboard + evidence<br>panels|Health, alert, efficiency and advisory<br>views|
|**R-08**|Edge/local/cloud-ready|Edge inference package + local GCS<br>services|Docker Compose and ONNX export|
|**R-09**|Future fleet monitoring|Model registry, engine identity and<br>optional federated update path|Roadmap, not required in MVP|
|**R-10**|Technical documentation and<br>deployment roadmap|This blueprint + repository docs + test<br>reports|Traceability from requirement to<br>evidence|



##### **Portal wording that needs confirmation** 

The official entry lists "Coding degradation" among the required faults. In an aero-piston context, the likely intended term is "cooling degradation". This blueprint implements cooling-system efficiency loss but keeps the wording as an open clarification item for the DRDO interaction. 

#### **1.1 What the sponsor is actually testing** 

- Can the team move from reactive limits to predictive, condition-aware monitoring? 

- Can it distinguish a true fault from a normal change in altitude, load, heat or throttle? 

- Can it defend the physical meaning of generated data and fault signatures? 

- Can it estimate not only a class label but severity, trend, remaining life and mission consequence? 

- Can it produce a modular indigenous framework that can later ingest real ECU/test-rig data without being rewritten? 

AeroTwin-PHM | SIH 26054 implementation blueprint 

5 

### **2. Success Definition and Product Strategy** 

The winning prototype is not the one with the largest neural network. It is the one that closes a complete and credible loop: mission conditions change, the healthy twin adapts, a physical degradation develops, residual evidence emerges, the system diagnoses and quantifies risk, and the operator can reproduce the decision through replay. 

#### **2.1 North-star outcome** 

##### **North-star demonstration** 

During a high-altitude endurance scenario, inject a progressive cooling-efficiency loss. The observed CHT drifts away from the twin prediction while the model correctly explains normal altitude and throttle effects. AeroTwin-PHM raises a persistent anomaly before the hard reference limit, identifies the probable cooling fault, reports an uncertainty-aware RUL interval, compares continuation with a reduced-load/return-to-base profile, and stores the complete evidence trail for replay. 

#### **2.2 Product principles** 

|**Principle**|**Implementation consequence**|
|---|---|
|**Residual quality first**|Model normal behavior well before optimizing the classifier. Current<br>multi-fidelity aircraft research reports that residual feature quality<br>contributed far more than classifier choice. [R10]|
|**Physics changes, not fake offsets**|Fault injection must alter latent physical parameters and propagate<br>through connected sensor channels.|
|**Uncertainty is part of the answer**|RUL is a range with calibrated coverage, not an unexplained point<br>prediction. [R14]|
|**Unknown is a valid class**|When evidence is weak or out-of-distribution, request inspection<br>instead of inventing confidence.|
|**Replay every decision**|An alert without data, model and configuration provenance is not<br>defensible.|
|**Local-first and read-only**|The MVP remains useful without internet and cannot command the<br>engine.|
|**Benchmark honestly**|Mission/run-level separation and repeated seeds prevent correlated<br>windows from leaking into train and test. [R15]|



#### **2.3 Must-have, should-have and future scope** 

||**Priority**|**Capabilities**|
|---|---|---|
|||vcan0 live telemetry; healthy grey-box twin; four physical faults;<br>i|
|**Must have**||residual anomaly detection; fault evidence; RUL interval; local<br>dashboard; deterministic replay; held-out validation.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

6 

||**Priority**|**Capabilities**|
|---|---|---|
|**Should have**||UKF health-parameter estimation; TCN/1D-CNN diagnosis; mission<br>completion scenarios; ONNX edge export; synthetic-to-real<br>calibration hooks; role-based views.|
|||Test-rig hardware-in-the-loop; real ECU DBC; fleet personalization;|
|**Future**||federated learning; digital thread across maintenance; certified<br>assurance and cybersecurity hardening.|
|||Closed-loop engine control, flight-control integration, autonomous|
|**Explicitly out of MVP**||shutdown, public-cloud dependency, claims of flight certification<br>or DRDO-engine fidelity.|



### **3. Research Synthesis and Architecture Rationale** 

The recommended design was selected by triangulating the official SIH requirements with recent aircraft digital-twin, piston-engine diagnostics, uncertainty-aware prognostics and evaluation-methodology literature. The table below separates ideas that directly shape the MVP from ideas that belong to the post-shortlist roadmap. 

|**Evidence**|**Relevant finding**|**Blueprint decision**|
|---|---|---|
|**Wei et al., 2026 [R10]**|Multi-fidelity aircraft twin, FMEA-based physical<br>fault injection, paired healthy mirrors, residual<br>diagnosis and interpretable reports.|Use a high-fidelity/low-fidelity twin pair and<br>make residual evidence the central diagnostic<br>object.|
|**UAV rotary engine online twin, 2023 [R11]**|Healthy system models can act as online<br>references for engine anomaly detection under<br>limited flight data.|Calibrate the twin on nominal data and monitor<br>divergence instead of requiring many real fault<br>examples.|
|**Piston-engine diagnostic review, 2025 [R12]**|No single sensing modality covers all piston-<br>engine faults; vibration, temperature, pressure,<br>combustion and model-based evidence are<br>complementary.|Use sensor fusion and fault-specific evidence<br>rather than a single global score.|
|**Physics-informed RUL, 2024 [R13]**|Physical constraints can regularize RUL models<br>and reduce implausible trajectories.|Enforce non-increasing RUL and condition it on<br>degradation state and operating severity.|
|**Conformal RUL, 2026 [R14]**|Uncalibrated uncertainty can be severely<br>overconfident; conformal calibration can restore<br>coverage.|Display calibrated intervals and track both<br>coverage and interval width.|
|**Leakage-safe PHM benchmark, 2026 [R15]**|Window-level random splits can produce<br>optimistic performance due to correlated<br>segments.|Split by complete engine/mission/recording<br>before windowing and report repeated seeds.|
|**DRDO propulsion roadmap [R4-R5]**|Compact aero engines, digital-twin methods and<br>AI/ML virtual sensors are active strategic<br>directions.|Emphasize indigenous modularity, virtual<br>sensing, GCS/test-rig integration and operational<br>reliability.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

7 

#### **3.1 Why a hybrid grey-box twin** 

A purely physics-based model is interpretable but may be inaccurate because many engine constants, maps and installation effects are unknown. A purely data-driven model can fit available data but is vulnerable to regime shift and has weak physical credibility when real failure data are scarce. The grey-box approach uses simplified thermodynamic and thermal state equations for structure, estimates a small set of hidden health parameters, and lets machine learning model remaining residual patterns. 



<!-- Start of picture text -->
The diagnostic core: compare the engine with its synchronized healthy mirror<br>The twin explains altitude, load and throttle effects before Al is asked to identify a fault<br>OBSERVED TELEMETRY DIGITAL TWIN RESIDUALS DIAGNOSIS<br>Rem, trotte, aude, Healthy reference conditioned 0 = (0 -y hati) Anomaly persistence<br>Sispee, ambient, CHT, EGT, on the Same mission. 1030 Resim normalization Foul lace + seventy<br>Observed patireserves raw evidence for audit and fallback. Why it wins fewer false alarms during normal climb, heat and throttle transients<br><!-- End of picture text -->

**_Figure 2. Residual-first diagnosis. The same operating inputs drive both the physical engine and the healthy mirror, so normal mission transients are removed before classification._** 

#### **3.2 Why not make an LLM the diagnostic engine** 

A language model can translate structured evidence into an operator-friendly report, but it should not create fault probabilities or invent sensor evidence. The authoritative outputs must come from the twin, statistical detector, classifier, FMEA rules and prognostics model. Any natural-language report should be template-constrained, cite the exact residuals and expose the model version. 

##### **Optional LLM boundary** 

Safe use: summarize already-computed evidence into plain language. Unsafe use: infer a fault directly from free-form telemetry, generate maintenance actions without constraints, or hide uncertainty behind fluent prose. 

### **4. End-to-End Architecture** 

The system is divided into a deterministic data plane, a synchronized twin plane, an analytics plane and an operator plane. Every output is traceable to raw frames, feature transforms, twin version, model version and configuration. 

|**Service**|**Responsibility**|
|---|---|
|**mission-sim**|Generates flight phase, atmosphere, load and healthy/faulted engine<br>telemetry; replays NASA ACES mission context.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

8 

|**Service**|**Responsibility**|
|---|---|
|**can-gateway**|Receives SocketCAN frames, validates sequence and timestamps,<br>decodes DBC, attaches quality flags and publishes canonical telemetry.|
|**signal-quality**|Checks units, ranges, rate, stuck values, dropouts, impossible jumps<br>and cross-signal consistency.|
|**twin-core**|Runs atmosphere, power, cylinder thermal, oil, vibration and electrical<br>states; estimates selected hidden health parameters.|
|**residual-engine**|Computes observed-minus-expected residuals, operating-regime<br>normalization, uncertainty weighting and temporal features.|
|**diagnosis**|Combines deterministic guards, multivariate anomaly scoring, compact<br>temporal classification, unknown gate and FMEA evidence.|
|**prognostics**|Tracks health index and degradation rate; produces RUL intervals and<br>mission-profile-conditioned risk.|
|**advisory**|Maps fault, severity, confidence, mission state and uncertainty to<br>constrained operator and maintenance recommendations.|
|**event-store**|Persists telemetry, twin states, residuals, predictions,<br>acknowledgements and model/configuration metadata.|
|**replay**|Reconstructs a mission deterministically at 1x, 5x or 20x and compares<br>models on the same event stream.|
|**api-hmi**|Provides FastAPI REST/WebSocket interfaces and the React<br>operator/maintenance dashboard.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

9 

#### **4.1 Edge, GCS and fleet separation** 



<!-- Start of picture text -->
Deployment topology: edge, Ground Control Station and fleet learning<br>UAV / TEST RIG EDGE GROUND CONTROL STATION FLEET / LAB<br>Read-only gateway High-fdelty twin + UKE Model registry<br>qualty checks + buffering diagnosis + RUL + mission risk and audit<br>Low-fdelity twin Future federated<br><!-- End of picture text -->

**_Figure 3. Deployment topology. Immediate safety and buffering stay at the edge; richer diagnosis, replay and decision support run at the GCS; fleet learning is a future controlled workflow._** 

|**Tier**|**Functions**|**Failure behavior**|
|---|---|---|
|**Edge**|CAN acquisition, quality checks, short buffer,<br>basic limits, low-fidelity twin residual and<br>compact ONNX anomaly model.|Continue local monitoring and store-forward<br>when the GCS link is unavailable.|
|**Ground Control Station**|High-fidelity twin, UKF, diagnosis, RUL,<br>mission scenarios, database, replay,<br>dashboard and report.|Display stale-state age; never extrapolate<br>silently after telemetry loss.|
|**Fleet/lab**|Offline retraining, model registry, simulation<br>campaigns, calibration approval and future<br>federated aggregation.|No unapproved model is pushed to an<br>operational instance.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

10 

#### **4.2 Runtime cadence** 



<!-- Start of picture text -->
Runtime cadence and latency budget<br>CAN telemetry 20:50 Hz |]<br>Physics twin 20h |<br>UKF state estimate 10H: ——<br>Anomaly score tot |]<br>Fault classifer hz 2030 swincon<br>Dashboard refresn s10Hz |]<br>Target: p95 edge alert latency below 500 ms for anomaly events; RUL updates may be slower.<br><!-- End of picture text -->

**_Figure 4. Recommended service update rates. Raw vibration may be sampled faster, but the real-time bus should publish compact order and envelope features._** 

Use monotonic clocks for internal processing, preserve source timestamps, and compute a per-message age. A prediction is invalid when the required input set is stale, missing or outside the calibrated operating envelope. 

### **5. Operating Concept, Modes and Safety Boundary** 

#### **5.1 System modes** 

|**Mode**|**Behavior**|
|---|---|
|**INIT**|Load DBC, engine profile, twin and ML versions; run self-tests.|
|**SYNCING**|Collect a clean window, align clocks and converge state estimator.|
|**NOMINAL**|Twin synchronized; health indices and anomaly monitoring active.|
|**DEGRADED**|Persistent anomaly with evidence; diagnosis and RUL active.|
|**CRITICAL**|Reference safety guard crossed or mission risk exceeds configured<br>threshold.|
|**DATA-INVALID**|Telemetry quality is insufficient; predictions suppressed and stale-<br>state warning displayed.|
|**REPLAY**|Historical event stream re-executed deterministically; no live advisory.|
|**MAINTENANCE**|Post-flight inspection, report, model review and acknowledgement<br>workflow.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

11 

#### **5.2 Advisory hierarchy** 

**1.** Data integrity guard: Is the input fresh, complete, plausible and synchronized? 

**2.** Reference safety guard: Has a hard configured limit or rate-of-change condition been crossed? 

**3.** Twin consistency: Does observed behavior differ materially from the healthy expectation? 

**4.** Diagnosis: Which fault or unknown condition best explains the residual pattern? 

**5.** Prognosis: Is there a persistent degradation trend and what is the calibrated RUL interval? 

**6.** Mission decision support: How do continuation, reduced-load and return-to-base scenarios change risk? 

**7.** Maintenance recommendation: Which inspection is justified by the evidence and what should be checked first? 

#### **5.3 Safety and assurance rules** 

|**Rule**|**Required behavior**|
|---|---|
|**Read-only interface**|The prototype subscribes to data; it does not transmit engine or flight-<br>control commands.|
|**Deterministic fallback**|Conventional reference guards remain available when the twin or ML<br>layer is unavailable.|
|**Fail visibly**|Stale data, model failure or out-of-distribution input creates a visible<br>DATA-INVALID/UNKNOWN state.|
|**Human authority**|The operator owns the mission decision; the system provides evidence<br>and scenario comparison.|
|**Version traceability**|Every alert records DBC, twin, classifier, RUL model and configuration<br>hashes.|
|**No hidden cloud**|The complete SIH demonstration runs on a local network without<br>external API dependencies.|



##### **Prototype disclaimer** 

AeroTwin-PHM is a research and decision-support demonstrator. It is not flight-certified, is not a substitute for approved engine limitations or maintenance manuals, and must not be presented as controlling an aircraft. 

### **6. Telemetry, Signal Contract and Data Quality** 

The telemetry contract is more important than the first machine-learning model. Every service must consume the same canonical names, units, timestamps, source identities and quality states. CAN frames are decoded once at the gateway; downstream analytics never depend on raw byte offsets. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

12 

#### **6.1 Canonical signal set** 

|**Signal**|**Unit**|**Rate**|**Purpose**|**Priority**|
|---|---|---|---|---|
|**mission_time**|s|20-50 Hz|Monotonic mission clock|Required|
|**utc_time**|ISO-8601|1-10 Hz|External correlation; not used<br>for control timing|Required|
|**mission_phase**|enum|event|ground, takeoff, climb, cruise,<br>loiter, descent, recovery|Required|
|**throttle_cmd**|%|20-50 Hz|Command or normalized load<br>input|Required|
|**engine_rpm**|rpm|20-50 Hz|Crankshaft/engine speed|Required|
|**altitude_msl**|m|10-20 Hz|Environment and mission<br>conditioning|Required|
|**airspeed**|m/s|10-20 Hz|Cooling-flow and flight-regime<br>proxy|Required|
|**ambient_temp**|deg C|5-10 Hz|Measured or atmosphere-<br>model input|Required|
|**manifold_pressure**|kPa|10-20 Hz|Load/airflow proxy; simulate<br>if unavailable|Preferred|
|**cht_cyl_1..N**|deg C|5-10 Hz|Per-cylinder head<br>temperature|Required|
|**egt_cyl_1..N**|deg C|5-10 Hz|Per-cylinder exhaust<br>temperature|Required|
|**oil_pressure**|bar|10-20 Hz|Lubrication state|Required|
|**oil_temperature**|deg C|5-10 Hz|Thermal/lubrication state|Required|
|**fuel_flow**|kg/h|5-10 Hz|Total fuel flow; per-cylinder<br>split is latent|Required|
|**injection_timing**|deg or ms|10-20 Hz|Timing proxy from ECU or<br>simulator|Required|
|**vib_rms**|g or relative|5-10 Hz|Windowed vibration energy|Required|
|**vib_order_1x..4x**|relative|5-10 Hz|Order-domain features<br>synchronized to RPM|Preferred|
|**battery_voltage**|V|5-10 Hz|Electrical health|Required|
|**alternator_current**|A|5-10 Hz|Charging/load state|Required|



AeroTwin-PHM | SIH 26054 implementation blueprint 

13 

|**Signal**|**Unit**|**Rate**|**Purpose**|**Priority**|
|---|---|---|---|---|
|**sensor_quality_***|bit mask|same as signal|valid, stale, range, jump,<br>stuck, dropout|Required|



#### **6.2 Message envelope** 

**Canonical telemetry event** `{ "schema_version": "1.0", "engine_id": "REF-ENG-01", "mission_id": "SIM-2026-08-001", "source": "can-gateway", "source_timestamp_ns": 123456789000, "ingest_timestamp_ns": 123456790120, "sequence": 8042, "signals": { "engine_rpm": {"value": 4320.0, "unit": "rpm", "quality": "VALID"}, "cht_cyl_1": {"value": 112.4, "unit": "degC", "quality": "VALID"} }, "dbc_hash": "sha256:...", "gateway_version": "0.3.0" }` 

The source and ingest timestamps permit transport-latency measurement. The sequence number reveals drops and reordering. The DBC hash ensures that a replay uses the same signal interpretation as the original mission. 

#### **6.3 Reference CAN allocation for the simulator** 

|**CAN ID**|**Frame**|**Period**|**Contents**|
|---|---|---|---|
|**0x100**|ENG_SPEED_LOAD|20 ms|RPM, throttle, manifold/load<br>proxy|
|**0x110**|CYL_TEMP_12|100 ms|CHT1, CHT2, EGT1, EGT2|
|**0x111**|CYL_TEMP_34|100 ms|CHT3, CHT4, EGT3, EGT4|
|**0x120**|OIL_FUEL|50 ms|Oil pressure, oil temperature, fuel<br>flow|
|**0x130**|VIB_FEATURES|100 ms|RMS, 1x, 2x and broadband<br>energy|
|**0x140**|ELEC_HEALTH|100 ms|Battery voltage, alternator<br>current, ripple|
|**0x150**|ENV_MISSION|100 ms|Altitude, airspeed, ambient<br>temperature, mission phase|



AeroTwin-PHM | SIH 26054 implementation blueprint 

14 

|**CAN ID**|**Frame**|**Period**|**Contents**|
|---|---|---|---|
|**0x160**|INJECTION_TIMING|50 ms|Per-cylinder timing/duration<br>proxy|
|**0x1F0**|QUALITY_STATUS|100 ms|Sensor validity, stale and<br>simulator fault flags|



##### **Important** 

These IDs and scaling rules are synthetic reference contracts for the SIH simulator. They must be replaced by the approved ECU/FADEC DBC or test-rig interface when sponsor data become available. 

#### **6.4 Data-quality state machine** 

|**Quality state**|**Trigger**|**Analytics behavior**|
|---|---|---|
|**VALID**|Fresh, in range and cross-signal consistent|Use normally.|
|**SUSPECT**|Single transient, jump or mild cross-signal<br>inconsistency|Retain with reduced weight; show amber<br>marker.|
|**STALE**|Age exceeds signal-specific timeout|Do not update dependent twin states; age<br>displayed.|
|**MISSING**|Frame/dropout beyond recovery window|Use model prediction for visualization only;<br>suppress diagnosis if evidence is incomplete.|
|**STUCK**|Variance below threshold while operating<br>regime changes|Treat as sensor fault candidate; never<br>interpret as stable engine health.|
|**OUT_OF_RANGE**|Physical or configured range violation|Raise reference guard and sensor/data alert.|
|**OOD**|Operating regime outside calibration<br>envelope|Display low trust; route to<br>unknown/inspection state.|



#### **6.5 Missing-data policy** 

- Short gaps below two expected periods: forward-predict the twin state; do not fabricate observed values. 

- Longer gaps: freeze fault probability updates that depend on the missing channel and increase uncertainty. 

- Never interpolate across a mission-phase change, fault onset label or large throttle transition during model training. 

- Store both the original stream and any imputed analytical view. Validation must score the original quality conditions. 

- A data-quality fault and an engine fault can coexist; preserve separate confidence values. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

15 

#### **6.6 Event topics** 

|**MQTT topic**|**Payload**|
|---|---|
|**aerotwin/{engine}/telemetry/raw**|Decoded telemetry with quality flags|
|**aerotwin/{engine}/twin/state**|Expected sensor values, hidden states and covariance|
|**aerotwin/{engine}/residuals**|Standardized residual vector and temporal features|
|**aerotwin/{engine}/diagnosis**|Anomaly, class probabilities, severity and evidence|
|**aerotwin/{engine}/prognostics**|Health index, RUL interval and mission risk|
|**aerotwin/{engine}/alerts**|Persistent operator-facing events only|
|**aerotwin/{engine}/control**|Disabled in MVP; reserved but not implemented|



### **7. Grey-Box Aero-Piston Engine Model** 

The reference model should be simple enough to implement and calibrate before submission, but structured enough to explain multi-sensor fault propagation. Use a generic four-cylinder, four-stroke, spark-ignition aero-piston engine with configurable displacement, induction, cooling, propeller load and electrical system. Public Rotax and NASA Altus material may inform safe benchmark ranges, but the model must be labeled generic and not a replica of any DRDO propulsion system. [R6-R8] 

#### **7.1 Model boundary and states** 

||**State**|**Meaning**|
|---|---|---|
|**omega**||Engine angular speed / RPM|
|**T_ch[i]**||Per-cylinder head temperature|
|**T_egt[i]**||Per-cylinder exhaust temperature lag state|
|**T_oil**||Bulk oil temperature|
|**P_oil**||Oil pressure or pressure-state proxy|
|**SOC_batt**||Battery state of charge|
|**V_bus**||Electrical bus voltage|
|**h_cool[i]**||Cylinder cooling-effectiveness health parameter|
|**eta_inj[i]**||Cylinder injector/fuel-delivery effectiveness|



AeroTwin-PHM | SIH 26054 implementation blueprint 

16 

||**State**|**Meaning**|
|---|---|---|
|**eta_comb[i]**||Combustion effectiveness / misfire state|
|**lambda_oil**||Lubrication leak/friction degradation state|
|**b_sensor[j]**||Selected sensor bias/drift states|



#### **7.2 Atmosphere and mission inputs** 

**Piecewise International Standard Atmosphere approximation** `T_air(h) = T0 - L * h p(h) = p0 * (T_air / T0)^(g / (R * L)) rho(h) = p(h) / (R * T_air) cooling_flow = f(airspeed, rho, propwash, cowling_factor)` 

Use a piecewise atmosphere implementation or a tested library for altitudes beyond the first tropospheric segment. Ambient temperature offsets and hot-day scenarios must be explicit inputs, not hidden inside the engine model. 

#### **7.3 Airflow, fuel and power** 

**Low-order power and shaft dynamics** 

```
m_dot_air = eta_v(rpm, load) * V_d * rho_manifold * rpm / (2 * 60)
m_dot_fuel[i] = fuel_command[i] * eta_inj[i]
phi[i] = (m_dot_fuel[i] / m_dot_air[i]) / stoichiometric_ratio
P_indicated = sum_i(eta_comb[i] * m_dot_fuel[i] * LHV)
P_brake = P_indicated - P_friction(T_oil, lambda_oil) - P_accessory
J * d(omega)/dt = tau_engine - tau_prop(omega, airspeed)
```

The MVP does not need a cycle-resolved combustion model. It needs a calibrated low-order response that reproduces correct directional behavior across throttle, RPM, air density, mixture, friction and propeller load. 

#### **7.4 Per-cylinder CHT and EGT** 

**Cylinder thermal states** 

```
C_ch[i] * dT_ch[i]/dt = alpha_ch[i] * P_cyl[i] - h_eff[i] * A_ch[i] * (T_ch[i] - T_air)
h_eff[i] = h_nom[i] * h_cool[i] * f(airspeed, rho, rpm)
tau_egt[i] * dT_egt[i]/dt = T_egt_target(load, phi[i], timing[i], eta_comb[i]) - T_egt[i]
```

CHT is a slower thermal state and is highly useful for cooling and sustained-load degradation. EGT responds faster to mixture, combustion and timing changes. Diagnosis should emphasize relative cylinder spread and residual trends, not only absolute values. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

17 

#### **7.5 Oil and lubrication subsystem** 

###### **Low-order oil temperature, pressure and friction relationships** 

```
C_oil * dT_oil/dt = Q_friction + Q_cylinder_to_oil - eta_cooler * h_oil * (T_oil - T_air)
mu(T_oil) = mu_ref * exp(-beta_mu * (T_oil - T_ref))
P_oil = k_pump * rpm * mu(T_oil) * oil_volume_factor / (leak_factor + baseline_clearance)
P_friction = P_friction_nominal * f(mu, temperature, lambda_oil)
```

The equations are not intended to reproduce a proprietary lubrication circuit. They enforce the expected coupling: increasing leak or loss of oil volume reduces pressure; rising oil temperature reduces viscosity; inadequate lubrication increases friction and may raise temperature and vibration. 

#### **7.6 Vibration and electrical health** 

###### **Feature-level vibration and electrical model** 

```
vibration_rms = base(load, rpm) + A_1x + A_2x + broadband + noise
A_order[k] = fault_gain[k] * severity * operating_gain(rpm, load)
dSOC/dt = (I_alternator - I_load) / battery_capacity
V_bus = V_regulated - internal_resistance * I_net + alternator_ripple
```

The simulator should not stream multi-kHz raw vibration through every service. Generate raw waveforms only for offline feature tests; publish RMS, crest factor, kurtosis, envelope-band energy and RPM-synchronous order amplitudes to the real-time twin. 

#### **7.7 Engine maps and calibration tables** 

|**Map**|**Axes**|**Output/use**|
|---|---|---|
|**Volumetric efficiency**|RPM x manifold pressure/load|Airflow correction|
|**Brake torque**|RPM x throttle/load|Healthy torque expectation|
|**Fuel flow**|RPM x load x altitude|Healthy consumption and mixture proxy|
|**CHT target/gain**|Load x cooling flow x ambient|Cylinder thermal calibration|
|**EGT target**|Load x equivalence ratio x timing|Combustion/injector evidence|
|**Propeller load**|RPM x airspeed/pitch proxy|Shaft dynamics|
|**Electrical load**|Mission phase x payload state|Alternator/battery baseline|



#### **7.8 Parameter calibration sequence** 

**1.** Calibrate atmosphere and mission variables independently. 

**2.** Fit steady-state torque/fuel maps using healthy simulator sweeps. 

**3.** Fit shaft transient inertia and propeller-load coefficients from throttle steps. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

18 

**4.** Fit CHT and EGT time constants and gains separately for each cylinder. 

**5.** Fit oil thermal and pressure relationships from warm-up and load sweeps. 

**6.** Fit healthy vibration and electrical baselines by RPM/load/mission phase. 

**7.** Freeze a nominal model version before generating faulted validation data. 

**8.** Validate across unseen mission profiles rather than reusing calibration sweeps. 

##### **Calibration objective** 

A good healthy twin has small, approximately zero-mean residuals across operating regimes. It is not enough to match one cruise point while drifting during climb, hot-day operation or throttle transitions. 

### **8. Synchronization, State Estimation and Multi-Fidelity Twins** 

The twin must remain synchronized even when not every internal state is directly measured. Use a reduced Unscented Kalman Filter (UKF) or Extended Kalman Filter (EKF) to estimate thermal states, slow health parameters and sensor biases. Do not put every coefficient into the filter; unobservable parameters create unstable and meaningless estimates. 

#### **8.1 State-space form** 

**Twin state, predicted measurement and uncertainty-normalized residual** `x[k+1] = f(x[k], u[k], theta[k]) + w[k] y_hat[k] = h(x[k], u[k], theta[k]) + v[k] r[k] = y_observed[k] - y_hat[k] S_r[k] = H * P[k] * H^T + R_sensor z[k] = S_r[k]^(-1/2) * r[k]` 

Here x contains fast physical states, theta contains selected slow health parameters, w represents model uncertainty, v represents measurement uncertainty, r is the raw residual and z is the whitened residual used by the detector. 

#### **8.2 Parameters suitable for online estimation** 

|**Parameter**|**Reason**|**Constraint**|
|---|---|---|
|**Overall cooling efficiency**|Slowly changing and strongly observed through<br>CHT under load|Bounded; rate-limited; cylinder-specific only<br>after enough excitation|
|**Oil-system leakage/friction factor**|Observed through oil pressure, temperature,<br>load and RPM|Non-negative; cannot jump without event<br>evidence|
|**Injector effectiveness per cylinder**|Observed through EGT/CHT spread, fuel and<br>torque residuals|Bounded near nominal; regularize cylinders<br>together|
|**Combustion efficiency/misfire rate**|Observed through RPM/torque, EGT and<br>vibration|Fast event state plus slow trend|
|**Selected sensor bias**|Needed to separate sensor drift from engine<br>fault|Estimate only one or two biases at a time; freeze<br>when unobservable|



AeroTwin-PHM | SIH 26054 implementation blueprint 

19 

#### **8.3 Multi-fidelity arrangement** 

|**Twin**|**Purpose**|**Implementation**|
|---|---|---|
|**High-fidelity offline/ground twin**|Scenario generation, paired healthy mirror,<br>calibration and post-flight analysis|Full grey-box equations, per-cylinder states,<br>smaller step, richer fault propagation|
|**Low-fidelity online twin**|Low-latency residuals at edge/GCS|Reduced state model or GRU/TCN surrogate<br>trained only on healthy twin behavior|
|**Conventional guards**|Deterministic fallback and safety reference|Approved/configured limits, rate checks and<br>cross-signal rules|



The 2026 multi-fidelity aircraft study supports this structure: a paired high-fidelity nominal mirror provides strong residuals, while a learned low-fidelity surrogate can accelerate online residual computation with a modest performance trade-off. [R10] 

#### **8.4 Synchronization rules** 

- Resample only after preserving original timestamps and quality flags. 

- Use the latest complete input vector within a bounded age, not a mixture of stale and fresh values without marking it. 

- Reset or reinitialize the filter after long gaps, engine restart or configuration change. 

- Track innovation statistics; persistent innovation bias is either model mismatch, a fault or a sensor problem. 

- Use mission phase and operating regime as explicit context for residual normalization. 

- Do not adapt the healthy model to a suspected fault so aggressively that the anomaly disappears. Freeze or slow health adaptation after an alert gate opens. 

#### **8.5 Residual feature vector** 

|**Feature family**|**Examples**|
|---|---|
|**Instantaneous**|Whitened CHT/EGT/oil/fuel/RPM/electrical residuals|
|**Spread and symmetry**|max-min cylinder CHT, EGT imbalance, paired-cylinder differences|
|**Temporal**|EWMA, slope, CUSUM, persistence, time above evidence threshold|
|**Cross-signal**|CHT rise without expected load, oil pressure loss at constant RPM,<br>voltage drop with current demand|
|**Vibration**|RMS residual, order amplitudes, crest factor, kurtosis, envelope energy|
|**Context**|Altitude, throttle rate, mission phase, ambient offset, data-quality<br>mask|
|**Estimator**|Innovation normalized squared, health-parameter estimates and<br>covariance|



AeroTwin-PHM | SIH 26054 implementation blueprint 

20 

### **9. FMEA-Driven Fault Library and Physical Injection** 

Fault scenarios must be generated by modifying latent engine or sensor mechanisms and allowing their consequences to propagate through the model. The fault label, onset, severity trajectory and affected parameters must be stored independently of the noisy sensor stream. 

|**Fault**|**Injected mechanism**|**Primary evidence**|**Confounders**|**Advisory direction**|
|---|---|---|---|---|
|**Cooling degradation**|h_cool[i] declines|CHT residual rises under load;<br>cylinder spread may increase;<br>EGT may remain plausible|Hot day, climb, low airspeed|Inspect airflow/cowling/coolant<br>path; reduce sustained load|
|**Injector restriction/imbalance**|eta_inj[i] declines or becomes<br>intermittent|Per-cylinder EGT/CHT pattern,<br>torque/RPM residual, fuel<br>distribution imbalance|Timing error, ignition fault,<br>sensor bias|Inspect injector/fuel path;<br>compare cylinder evidence|
|**Misfire/combustion instability**|eta_comb[i] pulses or drops|RPM/torque disturbance, EGT<br>drop or instability, vibration<br>order/broadband rise|Propeller disturbance, noisy<br>RPM sensor|Confirm cylinder evidence;<br>inspect ignition and fuel|
|**Lubrication degradation**|leak factor rises, oil volume falls,<br>friction increases|Oil pressure residual down, oil<br>temperature and<br>friction/vibration trend up|Hot oil, pressure sensor drift|Reduce load; inspect oil<br>quantity, leak and pump/circuit|
|**Sensor drift/freeze/dropout**|bias ramp, stuck value, dropout<br>mask|Single-channel inconsistency<br>without correlated physical<br>response|True isolated subsystem fault|Check sensor/wiring; suppress<br>dependent diagnosis|
|**Abnormal vibration**|order/broadband gains rise|Vibration residual and order<br>pattern, possibly<br>temperature/friction coupling|Mission/payload vibration,<br>propeller regime|Inspect mounting, propeller,<br>bearing and rotating assembly|
|**Alternator degradation**|current capacity falls, ripple<br>rises|Voltage residual down under<br>load, battery discharge, ripple<br>feature increase|Payload load step, battery aging|Shed non-critical load; inspect<br>charging system|



#### **9.1 Severity profiles** 

**Fault onset and progression profiles** `step:      s(t) = s0 * I(t >= t_fault) ramp:      s(t) = clip((t - t_fault) / tau, 0, s_max) exponential: s(t) = s_max * (1 - exp(-(t - t_fault)/tau)) intermittent: s(t) = Bernoulli(p(t)) * amplitude cyclic:    s(t) = offset + amplitude * sin(2*pi*f*t)` 

Use slow ramp/exponential profiles for degradation, intermittent profiles for misfire and connector faults, and explicit sensor-only profiles for drift/freeze/dropout. The held-out test set should contain onset rates and severities not seen during training. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

21 

#### **9.2 Required scenario matrix** 

|**ID**|**Scenario**|**Purpose**|
|---|---|---|
|**S1**|Nominal cruise|Healthy baseline and low false-alarm rate|
|**S2**|High-altitude climb|Density and cooling change without a fault|
|**S3**|Hot-day loiter|High ambient and sustained load|
|**S4**|Rapid throttle transitions|Transient response and synchronization|
|**S5**|Cooling degradation during climb|Thermal fault under a difficult normal<br>transient|
|**S6**|Injector restriction during cruise|Per-cylinder imbalance and torque evidence|
|**S7**|Intermittent misfire|Short events, vibration and combustion<br>evidence|
|**S8**|Progressive oil leak in endurance mission|RUL and mission risk use case|
|**S9**|CHT sensor drift with healthy engine|Separate sensor from cooling fault|
|**S10**|Telemetry dropout|DATA-INVALID behavior and store-forward<br>recovery|
|**S11**|Combined hot day + mild cooling loss|Compound environment/fault separation|
|**S12**|Unknown fault|Unseen parameter combination to test<br>unknown gate|



AeroTwin-PHM | SIH 26054 implementation blueprint 

22 

#### **9.3 Example: progressive cooling loss** 



<!-- Start of picture text -->
Illustrative synthetic fault trace: progressive cooling degradation<br>4400] — rom Ta jected<br>E 4200<br>J]<br>4000<br>130<br>—— CHT cylinder 1 ~~ CHT cylinder 2<br>120<br>g<br>$<br>110<br>= 25<br>40 ENN rp<br>eh 2.0<br>£35 sy” H<br>2 ah 1558<br>3.0 or ]<br>2s INNA pre ENS © 10<br>1.0<br>—— Anomaly score<br>eexLparitant aback thenennld oi _ . SOREEIOTSEITING TOURER ore<br>Zos<br>00<br>3 EY 100 150 200 250 300<br>Mission time (s)<br>ustrative only SIH clams must be based on held-out mission runs, not this synthetic figure.<br><!-- End of picture text -->

**_Figure 5. Illustrative synthetic trace. The anomaly score rises from residual evidence as one cylinder becomes hotter than the synchronized healthy expectation. This image is not a reported experiment result._** 

#### **9.4 Fault generation metadata** 

**Ground-truth event record** `fault_event: fault_id: "cooling_efficiency_loss_cyl1" onset_s: 130.0 profile: "ramp" duration_s: 120.0 severity_start: 0.0 severity_end: 0.35 latent_parameter: "h_cool[1]" seed: 4217 scenario_id: "S5" visibility: "hidden_from_online_services" expected_effects: - "positive CHT1 residual" - "increased cylinder CHT spread" - "limited direct EGT effect"` 

The online services must never receive the hidden ground-truth block. It is used only by the simulator, benchmark harness and evaluation report. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

23 

### **10. Anomaly Detection Pipeline** 

Anomaly detection answers a narrower question than diagnosis: is the observed engine behavior inconsistent with the synchronized healthy expectation for long enough and strongly enough to require investigation? The detector should combine deterministic safety guards, residual statistics and an unsupervised model trained only on nominal data. 

#### **10.1 Three-layer detector** 

|**Layer**|**Method**|**Output**|
|---|---|---|
|**Layer 0: data integrity**|Stale, missing, stuck, unit, range and sequence<br>checks|Suppress invalid analytics and raise a data<br>alert.|
|**Layer 1: deterministic guards**|Configured hard limits, rate-of-change and<br>cross-signal rules|Fast fallback and reference safety evidence.|
|**Layer 2: residual anomaly**|Whitened residuals, EWMA/CUSUM,<br>Mahalanobis distance and nominal one-class<br>model|Detect weak multivariate deviations before a<br>hard limit.|



#### **10.2 Residual normalization** 

###### **Uncertainty-aware residual score** 

```
r_j(t) = y_j(t) - y_hat_j(t)
z_j(t) = r_j(t) / sqrt(sigma_twin_j^2 + sigma_sensor_j^2 + epsilon)
d_M^2(t) = z(t)^T * Sigma_regime^(-1) * z(t)
EWMA(t) = alpha * score(t) + (1-alpha) * EWMA(t-1)
CUSUM_pos(t) = max(0, CUSUM_pos(t-1) + score(t) - k)
```

The regime covariance is fitted separately for coarse operating regions such as ground, climb, cruise/loiter and descent, or learned through continuous context conditioning. This prevents normal high-load variance from being treated as equally suspicious as the same residual during stable cruise. 

#### **10.3 Recommended baseline sequence** 

**1.** Start with per-signal standardized residual limits and persistence; this creates an interpretable baseline. 

**2.** Add multivariate Mahalanobis distance on healthy residuals. Use robust covariance if outliers remain. 

**3.** Add Isolation Forest or one-class SVM only as a comparison; do not make it the sole detector. 

**4.** Optionally train a compact autoencoder on nominal residual windows, but require error attribution by signal. 

**5.** Fuse the scores with a calibrated logistic or monotonic rule and retain the individual evidence channels. 

**6.** Tune the alert threshold against false alarms per hour, not only AUROC. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

24 

#### **10.4 Persistence and hysteresis** 

###### **Alert state machine** 

```
OPEN alert if score > T_open for N_open of M samples
KEEP alert while score > T_hold or diagnosis confidence remains high
CLOSE alert if score < T_close for N_close consecutive samples
with T_close < T_hold <= T_open
```

Persistence prevents a single noisy sample from becoming a mission event. Hysteresis prevents rapid opening and closing near the threshold. Store the pre-trigger buffer so the operator can inspect the lead-up to every alert. 

#### **10.5 Anomaly output contract** 

###### **Detector event** 

```
{
  "anomaly_score": 0.81,
  "status": "PERSISTENT",
  "reference_guard": false,
  "top_residuals": [
    {"signal": "cht_cyl_1", "z": 4.3, "trend": "rising"},
    {"signal": "cht_spread", "z": 3.1, "trend": "rising"}
  ],
  "regime": "CLIMB_HOT_DAY",
  "data_quality": "VALID",
  "ood_score": 0.12,
  "window_start_s": 118.0,
  "window_end_s": 148.0
}
```

##### **Do not optimize AUROC alone** 

A detector can achieve a high AUROC yet be unusable if it produces frequent operational false alarms. Report precision-recall performance, false alerts per nominal mission hour, median detection delay and performance by mission regime. 

### **11. Fault Diagnosis, Severity and Explainability** 

Diagnosis begins only after data integrity and anomaly persistence are established. Its output is a ranked hypothesis set with severity, confidence, evidence and alternatives. The system must preserve an UNKNOWN class when no trained fault is sufficiently supported. 

#### **11.1 Model ladder** 

|**Stage**|**Input/model**|**Role**|
|---|---|---|
|**FMEA rule baseline**|Hand-authored causal rules over residual signs,<br>trends and signal relationships|Best interpretability; establishes whether the<br>fault library is physically coherent.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

25 

|**Stage**|**Input/model**|**Role**|
|---|---|---|
|**XGBoost baseline**|Window statistics from residuals, health<br>estimates, context and quality flags|Strong small-data benchmark and feature<br>importance.|
|**Compact TCN / 1D-CNN**|20-30 second multichannel residual sequence|Captures temporal onset and intermittent faults;<br>exportable to ONNX.|
|**Multi-task head**|Fault class, severity and sensor-vs-engine flag|Shared features with separate calibrated<br>outputs.|
|**Open-set gate**|Energy/distance/entropy plus OOD score|Rejects unsupported faults instead of forcing a<br>known class.|



#### **11.2 Recommended TCN input and output** 

||**Element**|**Recommendation**|
|---|---|---|
|**Window**||20-30 seconds, sampled at 5-10 Hz after synchronized feature<br>construction|
|**Channels**||Whitened residuals, slopes, CUSUM, cylinder spread, vibration<br>features, health estimates, mission context and quality masks|
|**Architecture**||3-5 causal dilated temporal-convolution blocks, depthwise separable<br>convolutions if edge size matters|
|**Outputs**||Fault-class logits, continuous severity, sensor/physical flag and<br>optional onset estimate|
|**Loss**||Class-balanced focal or weighted cross-entropy + Huber severity loss +<br>calibration regularizer|
|**Export**||ONNX with fixed channel order, normalization metadata and test<br>vectors|



#### **11.3 Evidence fusion** 

###### **Constrained evidence fusion** 

```
P_final(fault) proportional to P_TCN(fault) * L_FMEA(evidence | fault) * L_context(context |
fault)
```

```
severity = calibrated_regression(residual_window, hidden_health_states)
confidence = calibration(P_final, OOD, data_quality, evidence_completeness)
```

In implementation, use log probabilities and bounded weights. Do not let a single brittle rule set a diagnosis to 100 percent. The FMEA layer should strengthen or weaken a model hypothesis based on expected causal evidence and explicitly list contradictory signals. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

26 

#### **11.4 Example causal evidence** 

||**Hypothesis**|**Evidence pattern**|
|---|---|---|
|**Cooling loss**||CHT residual positive and persistent; residual grows with load; EGT is<br>not proportionally abnormal; cooling-efficiency estimate declines.|
|**Injector restriction**||One cylinder shows fuel/mixture-related EGT pattern, CHT imbalance<br>and torque/RPM residual; injection effectiveness estimate declines.|
|**Misfire**||Short RPM/torque disturbance, EGT instability/drop and vibration<br>increase are time-aligned.|
|**Lubrication issue**||Oil pressure residual declines while oil temperature/friction/vibration<br>evidence increases at comparable RPM.|
|**Sensor drift**||A single sensor diverges without physically correlated signals;<br>stuck/jump statistics or estimated bias support the hypothesis.|



#### **11.5 Explainability payload** 

**Evidence-linked diagnosis** `{ "primary_hypothesis": "COOLING_DEGRADATION_CYL1", "probability": 0.86, "severity": 0.34, "alternatives": [ {"fault": "CHT_SENSOR_DRIFT", "probability": 0.08}, {"fault": "INJECTOR_IMBALANCE", "probability": 0.04} ], "supporting_evidence": [ "CHT1 residual +4.3 sigma for 42 s", "CHT cylinder spread +3.1 sigma and rising", "Twin already accounts for altitude, throttle and ambient temperature" ], "contradictory_evidence": [ "No material EGT1 residual" ], "data_quality": "VALID", "ood": false, "model_version": "diag-tcn-0.4.0" }` 

#### **11.6 Probability calibration and threshold selection** 

- Use a held-out calibration set, not the training or final test set. 

- Compare temperature scaling, isotonic regression and classwise thresholds. 

- Report Expected Calibration Error and reliability diagrams in addition to Macro-F1. 

- Select thresholds based on the cost of false alarm, missed fault and unknown rejection. 

- Verify calibration separately under unseen mission profiles and sensor-noise conditions. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

27 

### **12. RUL, Degradation Tracking and Mission Reliability** 

The system should not display RUL merely because a classifier predicts a fault. RUL becomes valid only when a persistent degradation state is observable, the failure/end-of-useful-life criterion is defined, and uncertainty can be estimated. For abrupt faults such as an isolated misfire, the appropriate output may be recurrence risk or immediate inspection rather than a fabricated lifetime. 

#### **12.1 MVP prognostics architecture** 

**1.** Construct a bounded health index from estimated physical health parameters and residual evidence. 

**2.** Fit a monotonic degradation state model to simulated run-to-threshold trajectories. 

**3.** Use a particle filter, Bayesian state-space model or compact temporal regressor to forecast threshold crossing. 

**4.** Generate a point estimate and empirical uncertainty distribution through particles/ensembles. 

**5.** Conformalize the interval on held-out degradation runs to achieve target marginal coverage. 

**6.** Recompute RUL under alternative mission load profiles, not only the current operating point. 

#### **12.2 Health index** 

###### **Interpretable degradation state** 

```
HI(t) = clip(sum_k w_k * q_k(t), 0, 1)
q_k(t) in {cooling_loss, injector_loss, lubrication_loss, vibration_damage, electrical_loss}
d(t+1) = clip(d(t) + g(load, temperature, altitude, severity) * dt + process_noise, 0, 1)
failure when d(t) >= d_critical for the fault-specific end-of-useful-life criterion
```

Keep fault-specific degradation states whenever possible. A single universal health number is useful for the dashboard but can hide the mechanism and produce a misleading RUL. 

#### **12.3 RUL interval and conformal calibration** 

###### **Uncertainty-aware RUL** 

```
RUL_point = E[t_cross - t_now | telemetry, twin_state, mission_profile]
raw_interval = quantiles of forecasted threshold-crossing times
calibrated_interval = [lower - q_cal, upper + q_cal]
coverage = fraction of true RUL values inside the interval
```

Recent PHM research shows that raw neural uncertainty can be substantially overconfident and that post-hoc conformal calibration can correct coverage. The trade-off is wider intervals, which is preferable to a narrow but unreliable estimate. [R14] 

#### **12.4 Mission completion risk** 

###### **Scenario-conditioned reliability** 

```
P_complete(profile) = P(T_failure > T_profile + reserve | current_state, uncertainty)
risk_score = 1 - P_complete(profile)
profiles = {continue, reduce_power, shorten_loiter, return_to_base}
```

AeroTwin-PHM | SIH 26054 implementation blueprint 

28 

The mission module should compare a few transparent scenarios rather than optimize a flight plan autonomously. It replays expected load and environment through the degradation forecast and reports how the probability of completing the selected profile changes. 

#### **12.5 When to suppress RUL** 

|**Condition**|**Display behavior**|
|---|---|
|**No persistent degradation**|Show "No RUL estimate - no degradation trend established".|
|**Abrupt fault with no progression model**|Show immediate risk/inspection advice, not hours remaining.|
|**Insufficient or stale signals**|Suppress RUL and show missing evidence.|
|**Out-of-distribution regime**|Widen interval or suppress; display low-trust state.|
|**Uncalibrated fault type**|Show severity/trend only and request engineering review.|
|**Interval too wide to support a decision**|State that the estimate is not decision-useful.|



#### **12.6 Role of C-MAPSS and N-CMAPSS** 

##### **Dataset boundary** 

NASA C-MAPSS and N-CMAPSS represent turbofan degradation. They are useful for testing generic RUL code, uncertainty calibration and experiment infrastructure, but they do not validate aero-piston CHT, EGT, oil, injector, misfire or lubrication behavior. Any SIH slide must state this distinction. [R9] 

### **13. Data Strategy and Experiment Corpus** 

No single public dataset satisfies the complete problem. The defensible strategy is a layered corpus: open mission context, a documented grey-box simulator, public reference ranges, generic PHM benchmarks for isolated pipeline tests, and a clear path to calibrate on sponsor test-rig data later. 

|**Source**|**Use**|**Value**|**Limitation**|
|---|---|---|---|
|**Grey-box engine simulator**|Primary development and fault-<br>labeled dataset|Complete control of mission,<br>environment, faults and ground truth|Model-reality gap|
|**NASA ACES Altus II [R6-R7]**|Real UAV mission context and<br>mechanical/aircraft replay|Authentic mission dynamics and<br>engine-speed/fuel context|Not a fault dataset; limited engine<br>channels|
|**Public aero-engine operating manuals**<br>**[R8]**|Reference ranges and qualitative<br>behavior|Physically plausible scale and<br>terminology|Not the target engine; never copy<br>limits as DRDO limits|
|**C-MAPSS/N-CMAPSS [R9]**|Generic RUL software benchmark|Mature run-to-failure experiments|Turbofan, not piston|



AeroTwin-PHM | SIH 26054 implementation blueprint 

29 

|**Source**|**Use**|**Value**|**Limitation**|
|---|---|---|---|
|**CWRU/Paderborn vibration data**|Feature extraction and leakage-safe<br>benchmark exercise|Public rotating-machine vibration<br>faults|Different machine and sensor<br>installation|
|**Future engine test rig**|Calibration and final validation|Real sensor relationships and<br>degradation|Unavailable during initial SIH build|



#### **13.1 NASA ACES integration** 

NASA publishes Altus II aircraft and mechanical data including aircraft at **t** i ude, engine speed, tail commands and fuel levels in MATLAB files from the 2002 ACES campaign. Use these data to drive or validate mission-state transitions, RPM/load profiles and replay behavior. Do not attach synthetic fault labels to the NASA recordings and call them real faults. [R7] 

- Convert MAT files into a canonical mission table while preserving the original variables and timestamps. 

- Map available channels to the AeroTwin mission context; leave unavailable engine-health channels explicitly absent. 

- Run the healthy simulator under the extracted mission profile to produce reference synthetic engine-health channels. 

- Label the resulting hybrid replay as "NASA mission context + simulated engine health", not as measured fault data. 

#### **13.2 Design of experiments for simulation** 

|**Factor**|**Sampling plan**|
|---|---|
|**Altitude**|Low, medium, high; continuous randomization within safe reference<br>envelope|
|**Ambient offset**|Cold, standard and hot-day profiles|
|**Throttle profile**|Steady points, ramps, steps and mission-derived traces|
|**Airspeed/cooling flow**|Correlated with flight state but randomized for robustness|
|**Engine variability**|Displacement/map/thermal coefficients within plausible tolerances|
|**Sensor noise**|Gaussian + quantization + bias + colored noise + dropouts|
|**Fault**|Type, cylinder/subsystem, onset, progression, severity and<br>combinations|
|**Mission phase**|Ground, takeoff, climb, cruise, loiter, descent and recovery|



#### **13.3 Domain randomization without destroying physics** 

Randomize uncertain coefficients around a coherent engine instance, not independently at every timestep. Each simulated engine receives a fixed parameter set for an entire run; mission conditions and faults then evolve over time. This creates engine-to-engine variability and tests whether the model generalizes beyond one synthetic calibration. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

30 

###### **Hierarchical simulation design** 

```
engine_instance theta_i ~ bounded prior around reference parameters
mission inputs u_i(t) ~ scenario generator
fault parameters phi_i(t) ~ FMEA-constrained progression
sensor observation y_i(t) = h(x_i(t), theta_i, phi_i(t)) + structured_noise
```

#### **13.4 Split before windowing** 

All windows derived from one engine instance or mission recording must remain in a single partition. A random window split leaks highly correlated neighboring segments and can make fault diagnosis look nearly perfect without demonstrating generalization. The 2026 leakage-safe benchmark makes this risk explicit. [R15] 

||**Partition**|**Recommended composition**|
|---|---|---|
|**Training**||60-70 percent of engine instances and mission scenarios; known faults<br>and severities|
|**Validation**||15-20 percent of complete runs; threshold selection, calibration and<br>early stopping|
|**Calibration**||Optional separate subset for probability and conformal interval<br>calibration|
|**Test A**||Unseen runs from known engine-parameter distribution|
|**Test B**||Unseen engine instances and mission profiles|
|**Test C**||Unseen severity/onset rates and one unknown fault combination|



#### **13.5 Corpus size for the SIH sprint** 

|**Artifact**|**Target**|
|---|---|
|**Healthy calibration sweeps**|At least 50-100 complete scenario runs across regime factors|
|**Faulted training runs**|At least 50 complete runs per core fault, balanced across onset and<br>severity|
|**Held-out test runs**|At least 20 complete runs per core fault plus 50 nominal runs|
|**Unknown/OOD runs**|At least 30 runs with unseen combinations, noise or engine<br>parameters|
|**Reproducibility**|Three or more training seeds for the final model comparison|
|**Raw storage**|Parquet by mission/run; model-ready windows generated from<br>immutable source tables|



AeroTwin-PHM | SIH 26054 implementation blueprint 

31 

#### **13.6 Data directory structure** 

**Reproducible corpus layout** `data/ external/ nasa_aces/                 # untouched downloaded files cmapss/                    # generic RUL benchmark only reference/ engine_profile.yaml mission_scenarios.yaml dbc/aerotwin_ref.dbc raw/ run_id=.../telemetry.parquet run_id=.../ground_truth.parquet run_id=.../metadata.json processed/ residual_features/version=.../ splits/ split_v1.json              # run IDs, never window IDs reports/ data_quality/ benchmark/` 

##### **Data statement for the pitch** 

Our MVP is trained and validated on a documented, FMEA-constrained simulator and public mission context. The architecture isolates calibration so DRDO test-rig or ECU data can replace the reference profiles without changing the ingestion, twin, analytics or HMI contracts. 

### **14. Technology Stack and Repository Architecture** 

The stack is selected for a 25-day SIH submission sprint, offline demonstration, transparent engineering and later migration to embedded/GCS environments. Prefer a small number of well-understood services over a fashionable distributed platform. 

|**Layer**|**Recommended choice**|**Why**|**Boundary/alternative**|
|---|---|---|---|
|**Core language**|Python 3.11+|Fast scientific iteration, mature<br>CAN/ML/API ecosystem|C++ modules only for proven<br>performance bottlenecks|
|**API and streaming**|FastAPI, Pydantic, WebSocket|Typed contracts and simple real-time<br>UI integration|gRPC after interfaces stabilize|
|**CAN**|Linux SocketCAN, python-can,<br>cantools|Real CAN semantics, vcan0 demo and<br>DBC decoding [R18]|Vendor ECU adapter later|
|**Numerics/twin**|NumPy, SciPy, custom state models,<br>FilterPy or custom UKF|Transparent equations and estimators|Modelica/Simulink co-simulation later|
|**Data frames**|Polars or Pandas, PyArrow/Parquet|Fast reproducible feature pipelines|Spark is unnecessary for the MVP|



AeroTwin-PHM | SIH 26054 implementation blueprint 

32 

|**Layer**|**Recommended choice**|**Why**|**Boundary/alternative**|
|---|---|---|---|
|**Classical ML**|scikit-learn, XGBoost|Strong baselines, calibration and<br>explainability|LightGBM if team already uses it|
|**Temporal ML**|PyTorch compact TCN/1D-CNN|Sequence learning, easy<br>experimentation and ONNX export|Do not begin with a large Transformer|
|**Edge inference**|ONNX Runtime|Cross-platform compact deployment<br>[R19]|TensorRT/OpenVINO only after<br>hardware choice|
|**Message bus**|Eclipse Mosquitto MQTT|Lightweight pub/sub, QoS and local<br>deployment [R20]|No Kafka for the SIH MVP|
|**Time-series store**|PostgreSQL + TimescaleDB|SQL, hypertables, metadata and<br>replay queries|Plain PostgreSQL is acceptable initially|
|**Frontend**|React, TypeScript, Vite, ECharts or<br>Plotly|Responsive GCS dashboard and charts|Three.js only where it adds<br>information|
|**Packaging**|Docker Compose|One-command local deployment and<br>fixed dependencies|No Kubernetes during the sprint|
|**Quality**|pytest, Ruff, mypy, pre-commit,<br>GitHub Actions/local CI|Repeatable tests and interface<br>discipline|Hardware-in-loop CI after shortlist|
|**Experiment tracking**|MLflow and DVC optional|Model/data lineage if time permits|A structured manifest is mandatory<br>even without tools|



##### **Architecture restraint** 

Do not add Kafka, Kubernetes, a public cloud, a graph database or a large language model merely to look advanced. Every component must improve latency, reliability, explainability, replay or the quality of the jury demonstration. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

33 

#### **14.1 Monorepo structure** 

**Recommended repository layout** `aerotwin-phm/ apps/ can_gateway/ mission_sim/ twin_core/ diagnosis_service/ prognostics_service/ api_gateway/ web_gcs/ packages/ schemas/                 # Pydantic and JSON schemas engine_model/            # equations, maps and calibration features/                # residual and vibration features fmea/                    # fault definitions and evidence rules evaluation/              # splits, metrics and reports configs/ engine_profiles/ scenarios/ models/ alerts/ data/                      # ignored except public metadata/small samples tests/ unit/ integration/ replay/ performance/ deploy/ docker-compose.yml mosquitto/ postgres/ docs/ architecture/ verification/ pitch/ Makefile pyproject.toml README.md` 

#### **14.2 Configuration discipline** 

- Every mission run stores the engine profile, scenario, DBC, fault configuration and random seed. 

- Every prediction stores the twin and ML model manifests, normalization version and feature schema hash. 

- Configuration is YAML/JSON validated by typed schemas; no hidden notebook constants. 

- Use environment variables only for runtime endpoints and secrets, not model physics. 

- Keep reference limits in an engine-profile file so they cannot be mistaken for universal values. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

34 

#### **14.3 Model manifest** 

###### **Inference model manifest** 

```
model_name: diag_tcn
version: 0.4.0
artifact_sha256: "..."
feature_schema: residual-v3
channel_order:
  - z_cht_1
  - z_cht_2
  - z_egt_1
  - z_oil_pressure
  - vib_order_1x_residual
window_seconds: 30
sample_rate_hz: 10
trained_on_split: split_v3
calibration: temperature_scaling_v1
known_faults:
  - cooling_degradation
  - injector_restriction
  - misfire
  - lubrication_degradation
unknown_gate:
  method: energy_plus_ood
  threshold: "selected on validation set"
```

### **15. Service Interfaces, Database and Security Controls** 

The service contracts should be stable before the models are sophisticated. A team member must be able to replace the simulator with a real CAN adapter or replace the diagnosis model without changing the dashboard data model. 

#### **15.1 REST and WebSocket API** 

|**Endpoint**|**Purpose**|
|---|---|
|**GET /v1/engines**|List configured engine/twin instances|
|**GET /v1/engines/{id}/status**|Latest synchronization, health, fault and data-quality state|
|**GET /v1/engines/{id}/signals**|Current observed, expected and residual signals|
|**GET /v1/engines/{id}/alerts**|Mission alert timeline and acknowledgements|
|**POST /v1/simulations**|Start an approved reference scenario and optional fault profile|
|**POST /v1/replays**|Create a deterministic replay session from a mission/event range|
|**GET /v1/replays/{id}/report**|Download replay/diagnostic report|
|**POST /v1/alerts/{id}/ack**|Operator acknowledgement with note|



AeroTwin-PHM | SIH 26054 implementation blueprint 

35 

|**Endpoint**|**Purpose**|
|---|---|
|**GET /v1/models**|Model versions and validation status|
|**WS /v1/stream/{engine_id}**|Live status, traces, alerts and replay frames|



#### **15.2 Core database tables** 

||**Table**|**Key contents**|
|---|---|---|
|**mission**||mission_id, engine_id, profile, scenario, start/end, source, status|
|**telemetry**||time, mission_id, signal, observed value, unit, quality, source sequence|
|**twin_state**||time, mission_id, expected values, hidden states, covariance, twin<br>version|
|**residual_feature**||time/window, feature schema, residual vector, context and quality<br>mask|
|**diagnosis**||time/window, anomaly, ranked faults, severity, evidence, confidence,<br>model version|
|**prognostics**||time, health states, RUL point/interval, mission profile and completion<br>probability|
|**alert**||open/close time, type, priority, evidence snapshot, acknowledgement<br>and operator note|
|**model_registry**||artifact hash, schema, training split, metrics, approval state and<br>created time|
|**replay_session**||source mission, time range, speed, model overrides and comparison<br>result|
|**audit_event**||actor/service, action, object, timestamp and previous/new state|



#### **15.3 Time-series retention** 

|**Data class**|**MVP retention**|**Downsampling**|
|---|---|---|
|**Decoded telemetry**|All SIH missions|Optional 1 Hz summary after demo; keep raw<br>source files|
|**Raw vibration**|Selected windows around events|Keep derived real-time features for full<br>mission|



AeroTwin-PHM | SIH 26054 implementation blueprint 

36 

|**Data class**|**MVP retention**|**Downsampling**|
|---|---|---|
|**Twin states/residuals**|All mission runs used for evaluation|No destructive downsampling before report<br>generation|
|**Predictions/alerts**|Permanent for project lifecycle|Never overwrite; append corrected model<br>comparison|
|**Training artifacts**|Versioned manifests and final datasets|Hash immutable source and split files|



#### **15.4 Security posture for the prototype** 

||**Control**|**Implementation**|
|---|---|---|
|**Network isolation**||Run on an isolated local network; no inbound internet requirement.|
|**Read-only CAN**||Gateway interface cannot transmit on operational control identifiers;<br>simulator control uses a separate test topic.|
|**Authentication**||Local role accounts or signed session token for operator, maintenance<br>and administrator views.|
|**Transport**||MQTT authentication and TLS where supported; separate broker users<br>and topic ACLs.|
|**Least privilege**||Each container receives only required topics, database role and file<br>mounts.|
|**Secrets**||Environment/secret file outside repository; no passwords or tokens in<br>screenshots.|
|**Audit**||Record login, simulation start, model change, alert acknowledgement<br>and report export.|
|**Artifact integrity**||Hash DBC, engine profile, model and configuration; reject an artifact<br>when the manifest hash mismatches.|
|**Input hardening**||Bound message size, validate schemas, reject NaN/inf and protect<br>replay upload paths.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

37 

#### **15.5 Docker Compose services** 

###### **Deployment composition** 

```
services:
  mosquitto:        # local MQTT broker
  postgres:         # PostgreSQL/TimescaleDB
  mission-sim:      # emits reference CAN frames to vcan0
  can-gateway:      # decodes DBC and publishes canonical telemetry
  twin-core:        # healthy mirror + UKF + residuals
  analytics:        # anomaly, diagnosis, RUL and advisory
  api-gateway:      # REST and WebSocket
  web-gcs:          # static React build served locally
```

For the first vertical slice, twin-core and analytics may run in one Python process. Split them only after the data contracts and replay tests are stable. 

### **16. Ground Control Station Dashboard and Replay** 

The interface must help an operator answer five questions in seconds: Is the data valid? Is the engine behaving as expected? What is the likely fault? How uncertain is the prediction? What mission or maintenance action is justified by the evidence? 



<!-- Start of picture text -->
AeroTwin-PHM | MALE UAV Propulsion Health LIVE<br>ENGINE HEALTH RUL INTERVAL MISSION RISK Top FAULT CONFIDENCE<br>78/100 2.8-4.1h Moderate Cooling loss 0.86<br>Observed vs healthy-twin residuals 3 Evidence-linked diagnosis<br>H Likely cooling efficiency loss<br>f © CHT residual rising<br>EStgsidual ¥ ® EGT remains plausible<br>: © Alitudefioad explained by twin<br>H<br>® Persistence: 42 s<br>Mission decision support Replay controls and audit<br>Continue profile ~~ P(completion) 0.63 [<] [play] [>] 1x 5x 20x<br>Reduce power / RTB P(completion) 0.91 Model: diag-tcn-v0.4 | Twin: greybox-v0.8<br>Advisory: reduce sustained load and schedule cooling-system inspection. Every alert stores sensor evidence, model version and operator acknowledgement.<br><!-- End of picture text -->

**_Figure 6. Reference operator dashboard. The visual design prioritizes engine health, evidence and mission decision support over decorative 3D graphics._** 

AeroTwin-PHM | SIH 26054 implementation blueprint 

38 

#### **16.1 Required views** 

|**View**|**Purpose**|
|---|---|
|**Operator overview**|Engine health, synchronization, data age, primary alert, RUL interval<br>and mission scenario comparison|
|**Signal and twin**|Observed vs expected traces, residuals, quality flags and mission<br>context|
|**Fault evidence**|Ranked hypotheses, severity, confidence, supporting/contradictory<br>evidence and unknown gate|
|**Cylinder balance**|Per-cylinder CHT/EGT, spread, injector/combustion health estimates<br>and trends|
|**Lubrication/vibration**|Oil state, friction proxy, vibration orders, envelope features and alert<br>history|
|**Mission replay**|Timeline scrubber, event markers, 1x/5x/20x controls and model<br>comparison|
|**Maintenance report**|Fault chronology, evidence snapshot, inspection priority,<br>acknowledgement and export|
|**Engineering diagnostics**|Estimator covariance, innovations, OOD score, versions and service<br>health|



#### **16.2 Alert design** 

|**Priority**|**Meaning**|**Interface behavior**|
|---|---|---|
|**Information**|Nominal state change or model note|Timeline only; no alarm sound.|
|**Advisory**|Weak but persistent deviation or<br>maintenance trend|Amber banner; evidence and monitoring<br>recommendation.|
|**Warning**|Probable fault or materially reduced mission<br>margin|Prominent card, acknowledgement and<br>scenario comparison.|
|**Critical**|Reference guard crossed or severe mission<br>risk|Red state, explicit evidence, immediate<br>operator acknowledgement.|
|**Data invalid**|Missing/stale/OOD evidence|Gray/blue state; suppress unsupported<br>diagnosis/RUL.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

39 

##### **Interface rule** 

Never use red for a model probability alone. Red is reserved for a critical operational state or configured reference guard. Model uncertainty and contradictory evidence remain visible even during a high-priority alert. 

#### **16.3 Replay requirements** 

- Replay consumes the same canonical telemetry topic as the live path, with a replay session identifier. 

- The operator can pause, step and change speed without changing event timestamps used by analytics. 

- A baseline model and a candidate model can run side by side on the same stream. 

- Every replay report states whether results are original mission outputs or recomputed outputs. 

- The UI exposes pre-trigger context, fault onset ground truth only in engineering benchmark mode, and alert opening/closing times. 

#### **16.4 Mission report structure** 

**1.** Mission and engine profile summary 

**2.** Data completeness and synchronization quality 

**3.** Engine health timeline and major operating regimes 

**4.** Alert timeline with observed/twin/residual evidence 

**5.** Fault diagnosis, alternatives, severity and confidence 

**6.** RUL interval and scenario-conditioned mission completion risk 

**7.** Maintenance advisory and required human review 

**8.** Model, twin, DBC and configuration provenance 

### **17. Verification, Validation and Evidence Plan** 

The team should organize validation as a ladder. Each layer must pass before a higher-level claim is made. A classifier score is meaningless when the CAN pipeline drops frames, and an RUL interval is meaningless when the healthy twin is biased. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

40 



<!-- Start of picture text -->
Validation ladder: earn the right to make each claim<br>PIPELINE TWIN DETECTION DIAGNOSIS PROGNOSIS MISSION<br>Frames, timing, units [>| Healthy regimes Early warning Fault + severity RUL interval Decision value<br>Leakage rule: split by complete engine, mission or recording before windowing; never share one recording across train and test.<br><!-- End of picture text -->

**_Figure 7. Validation ladder. Split by complete mission/engine/recording before windowing and preserve a separate calibration set where possible._** 

#### **17.1 Metrics by subsystem** 

|**Subsystem**|**Required metrics**|
|---|---|
|**Telemetry**|Frame loss, sequence errors, age, p50/p95/p99 latency, stale duration,<br>decode failures|
|**Healthy twin**|MAE/RMSE by signal and regime, residual mean/variance, residual<br>autocorrelation, coverage of predicted uncertainty|
|**State estimator**|Innovation normalized squared, convergence time, covariance<br>consistency, parameter estimation error in simulation|
|**Anomaly detection**|PR-AUC, precision/recall at selected threshold, false alerts per nominal<br>hour, median and p95 detection delay|
|**Diagnosis**|Macro-F1, per-fault recall, confusion matrix, severity MAE, open-set<br>rejection, Expected Calibration Error|
|**RUL**|MAE/RMSE, relative error, alpha-lambda style score if used, interval<br>coverage, mean interval width, monotonicity violations|
|**Mission risk**|Brier score, calibration curve and scenario-ranking correctness|
|**Edge/runtime**|CPU, RAM, model size, p95 inference latency, startup time and offline<br>endurance|



AeroTwin-PHM | SIH 26054 implementation blueprint 

41 

||**Subsystem**|**Required metrics**|
|---|---|---|
|**HMI**||Task completion time, alert comprehension, acknowledgement errors<br>and replay success|



#### **17.2 Acceptance targets for the SIH prototype** 

|**Area**|**Target - not an achieved claim until measured**|
|---|---|
|**Live telemetry**|Less than 0.1 percent frame loss in local vcan0 test; sequence/drop<br>events visible|
|**Alert latency**|p95 below 500 ms from processed anomaly evidence to UI alert on the<br>demo machine|
|**Nominal false alarms**|Below 1 persistent false alert per simulated nominal mission hour on<br>the held-out suite|
|**Core-fault diagnosis**|Macro-F1 above 0.85 on held-out simulated runs; publish per-fault<br>recall|
|**Unknown rejection**|At least one unseen fault/noise scenario is rejected as UNKNOWN<br>rather than confidently misclassified|
|**RUL interval**|Target 90 percent marginal coverage; acceptable observed coverage<br>band stated before testing|
|**Replay**|Same input and model version reproduce the event decision within<br>numerical tolerance|
|**Offline deployment**|Complete demo runs without internet access|



##### **Claims discipline** 

Place the word TARGET next to every unmeasured number in the idea deck. Replace it with ACHIEVED only after the benchmark report is generated from the frozen held-out split. 

#### **17.3 Required ablation study** 

|**ID**|**Experiment**|**Question**|
|---|---|---|
|**A0**|Threshold-only monitoring|Shows the reactive baseline the PS aims to<br>improve.|
|**A1**|Raw-sensor XGBoost|Measures what a simple data model learns<br>without the twin.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

42 

|**ID**|**Experiment**|**Question**|
|---|---|---|
|**A2**|Physics residuals + rules|Measures value of the healthy mirror without<br>deep learning.|
|**A3**|Residuals + XGBoost|Strong small-data hybrid baseline.|
|**A4**|Residuals + TCN/1D-CNN|Tests temporal model value.|
|**A5**|A4 without context/quality masks|Measures robustness contribution of regime<br>and quality information.|
|**A6**|RUL point model vs calibrated interval|Demonstrates uncertainty correction and<br>decision impact.|



#### **17.4 Test suite** 

|**Test class**|**Coverage**|
|---|---|
|**Unit**|Equations, units, maps, DBC scaling, quality checks, feature windows,<br>calibration transforms|
|**Property**|Energy/temperature/pressure trends obey directional constraints; RUL<br>is non-increasing under fixed degradation|
|**Golden replay**|Frozen mission stream produces expected alerts and hashes|
|**Integration**|vcan0 -> gateway -> MQTT -> twin -> analytics -> WebSocket -> UI|
|**Fault campaign**|Every core fault across altitude, ambient and throttle scenarios|
|**Data abuse**|Dropout, reorder, duplicated frame, NaN, stuck sensor, clock jump and<br>invalid unit|
|**Performance**|Sustained 50 Hz telemetry, vibration feature rate, database load and<br>UI refresh|
|**Recovery**|Broker restart, service restart, GCS link loss and replay resume|
|**Usability**|A reviewer identifies the fault, evidence and recommended inspection<br>without developer coaching|



#### **17.5 Statistical reporting** 

- Report mean and standard deviation across at least three model seeds for final comparisons. 

- Bootstrap confidence intervals at the mission/run level, not the window level. 

- Publish the exact split file, random seeds and configuration manifests. 

- Stratify performance by mission phase, ambient condition, fault severity and engine instance. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

43 

- Include failure cases and false alerts in the demo backup material. 

- Avoid a single aggregate accuracy number; class imbalance and nominal windows can hide missed faults. 

#### **17.6 Verification report template** 

||**Section**|**Required evidence**|
|---|---|---|
|**Build identity**||Git commit, container hashes, engine profile, DBC and model<br>manifests|
|**Data**||Source, run IDs, split, quality summary and exclusions|
|**Experiment**||Hypothesis, baseline, configuration, seeds and acceptance target|
|**Results**||Metrics with confidence intervals, plots and regime breakdown|
|**Failures**||False alarms, missed detections, OOD cases and root cause|
|**Decision**||Accept, reject or revise; next action and owner|



AeroTwin-PHM | SIH 26054 implementation blueprint 

44 

### **18. Implementation Workflow and Submission Sprint** 

The fastest path is a vertical slice followed by depth. The team should see live CAN frames, a synchronized expected signal and a browser trace within the first four days. Do not spend the first week training models or designing a 3D engine. 



<!-- Start of picture text -->
Submission sprint to 20 September 2026<br>Vertical slice: simulator -> CAN -> dashboard|]<br>Grey-box twin and healthy calibration |]<br>Fault injection and FMEA labels HE<br>Replay, reports and edge export |]<br>Sixcside idea deck, video and pitch drills [<br>Hard gate: by Day 4 the team must demonstrate a live vcanO telemetry loop and one synchronized healthy-twin signal.<br>2600 15 85ep 1550p 20 5ep<br>3 5 To 15 20 3<br>Days from 26 August 2026<br><!-- End of picture text -->

**_Figure 8. Recommended sprint from 26 August to the official 20 September 2026 idea-submission deadline. The exact college internal deadline may be earlier and should be treated as the real gate. [R1-R2]_** 

#### **18.1 Phase plan** 

||**Dates**<br>|**Phase**<br>|**Exit evidence**<br>|
|---|---|---|---|
|**26-29 Aug**<br>||Vertical slice<br>|Reference schema, vcan0, one frame,<br>gateway, one healthy expected signal,<br>WebSocket trace and Docker Compose<br>|
|**30 Aug-4 Sep**||Twin and faults|Atmosphere, power, CHT/EGT/oil model, four<br>fault mechanisms, scenario files and<br>deterministic replay|
|**5-10 Sep**||Analytics|Residual normalization, persistence, XGBoost<br>baseline, TCN candidate, FMEA evidence and<br>initial RUL|
|**11-15 Sep**||Product|Dashboard, mission comparison, reports,<br>edge export and model/version audit|
|**16-18 Sep**||Validation|Frozen run split, ablations, calibration,<br>performance tests and failure analysis|



AeroTwin-PHM | SIH 26054 implementation blueprint 

45 

||**Dates**||**Phase**|**Exit evidence**|
|---|---|---|---|---|
|**19-20 Sep**||Submission||Six-slide deck, final video, repository tag,<br>demo backup and pitch rehearsals|
|||||Test-rig calibration, JSBSim integration,<br>l|
|**Post-shortlist**||Deepening||hardware CAN adapter, HIL and fleet<br>architecture|



#### **18.2 Day-4 vertical slice definition** 

**1.** Create vcan0 and transmit RPM/CHT/oil reference frames from mission-sim. 

**2.** Decode frames through cantools using the synthetic DBC and publish canonical telemetry. 

**3.** Run one low-order CHT expected-value equation under throttle and ambient inputs. 

**4.** Compute and publish the CHT residual with quality and timestamp metadata. 

**5.** Display observed, expected and residual traces in the browser. 

**6.** Stop the gateway and prove the UI shows stale data rather than continuing silently. 

**7.** Record the stream and replay it through the same path. 

#### **18.3 Development loop** 

**One-command workflow** `make bootstrap       # create virtual environment and local configs make vcan           # create vcan0 make up             # start broker, database, services and UI make demo-nominal   # healthy high-altitude mission make demo-fault     # approved cooling degradation scenario make test           # unit + integration + replay tests make benchmark      # frozen split and report generation make package        # repository tag, manifests and offline bundle` 

#### **18.4 Pull-request checklist** 

- [ ] Interfaces or schemas are versioned and backward compatibility is considered. 

- [ ] Unit tests cover equations, units or feature transformations changed by the request. 

- [ ] No training or test split is generated from windows. 

- [ ] Configuration values are not hidden in notebooks. 

- [ ] A deterministic seed is stored for simulations and training. 

- [ ] New claims are linked to benchmark evidence or labeled as targets. 

- [ ] Replay and offline operation still work. 

- [ ] No service gained write access to control channels. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

46 

#### **18.5 Definition of done by subsystem** 

|**Subsystem**|**Done means**|
|---|---|
|**Gateway**|Passes loss/reorder/stale tests; DBC hash stored; raw and canonical<br>streams replayable.|
|**Twin**|Meets healthy error targets across held-out regimes; residual bias<br>documented; model version frozen.|
|**Fault simulator**|Faults change latent parameters; ground truth hidden from online<br>services; scenarios reproducible.|
|**Diagnosis**|Beats threshold/raw baseline on frozen split; calibrated; unknown case<br>demonstrated.|
|**RUL**|Failure criterion defined; interval coverage measured; suppression<br>rules implemented.|
|**HMI**|Operator can identify data validity, fault evidence, uncertainty and<br>next action in a timed usability test.|
|**Deployment**|Offline bundle starts with one command; demo has a recorded backup<br>and health checks.|
|**Documentation**|Requirement traceability, architecture, setup, benchmark and pitch<br>assets updated.|



##### **Stop rule** 

If the team cannot demonstrate a synchronized healthy residual by Day 4, pause all advanced ML work. The twin-data loop is the project; everything else depends on it. 

### **19. Jury Demonstration Playbook** 

The demo should be one continuous operational story, not a tour of disconnected screens. Begin with a healthy mission and prove synchronization. Introduce a fault through the simulator. Let the twin detect, explain and forecast it. End with a mission decision and deterministic replay. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

47 



<!-- Start of picture text -->
Eight-minute jury demo: one continuous operational story<br>[© Healthy mission o Climb + heat (- Inject fault (] Detect early<br>Live CAN + twin No false alert Cooling / injector Before hard limit<br>y<br>Oo Explain oO Predict (] Decide 0 Replay<br>Evidence + FMEA RUL interval Continue vs RTB Audit + report<br>Start with the live twin, make one fault visibly emerge, and close the loop with a mission decision. Slides come second.<br><!-- End of picture text -->

**_Figure 9. Recommended eight-minute demonstration sequence._** 

#### **19.1 Eight-minute live sequence** 

|**Time**|**Scene**|**What the jury must see**|
|---|---|---|
|**0:00-0:35**|Healthy mission|Open the live dashboard. Show engine ID,<br>mission phase, green data-quality state and<br>observed/expected traces. State that frames are<br>arriving through SocketCAN.|
|**0:35-1:15**|Normal climb|Increase altitude and throttle. Show CHT/EGT<br>and the twin moving together. Emphasize that a<br>threshold-only system sees large changes but the<br>residual remains healthy.|
|**1:15-1:45**|Inject fault|Trigger the approved progressive cooling-loss<br>scenario. Keep the ground-truth control panel<br>visible only briefly and label it simulator-only.|
|**1:45-2:45**|Early detection|Show CHT1 residual, cylinder spread, anomaly<br>persistence and alert opening before the<br>configured reference limit is crossed.|
|**2:45-3:45**|Diagnosis|Open the evidence panel: primary cooling<br>hypothesis, alternatives, supporting and<br>contradictory evidence, severity and confidence.|
|**3:45-4:45**|Prognosis|Show health degradation and an RUL interval.<br>Explain why a range is more honest than one<br>number and show the confidence/coverage<br>label.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

48 

|**Time**|**Scene**|**What the jury must see**|
|---|---|---|
|**4:45-5:50**|Mission scenarios|Compare continue, reduce-power and return-to-<br>base profiles. Show the change in completion<br>probability and the advisory boundary.|
|**5:50-6:45**|Replay and audit|Open the event timeline, replay the pre-trigger<br>window at 5x, and show model/twin/DBC<br>versions.|
|||Show the frozen benchmark summary: baseline|
|**6:45-7:30**|Validation proof|comparison, false alarms/hour, Macro-F1, RUL<br>coverage and latency.|
|**7:30-8:00**|Close|State deployment path to engine test rig, real<br>ECU DBC and defence-grade GCS. End with the<br>one-sentence value proposition.|



#### **19.2 Demo controls** 

|**Control**|**Behavior**|**Safeguard**|
|---|---|---|
|**Mission profile**|Nominal, high-altitude climb, hot-day loiter or<br>endurance|Only approved deterministic scenario files|
|**Fault injection**|Select fault, onset, progression and severity|Separated from operational UI; clearly labeled<br>simulation ground truth|
|**Replay speed**|1x, 5x, 20x and pause/step|Analytics uses original event time, not wall-<br>clock speed|
|**Model comparison**|Frozen baseline vs candidate on same stream|Versions and hashes always visible|
|**Reset**|Create a new mission ID and reinitialize twin|Never erase the prior mission/event record|



#### **19.3 Demo hardening checklist** 

- [ ] Run the entire demo with Wi-Fi disabled. 

- [ ] Keep a local recorded mission that can drive the same replay path if live simulation fails. 

- [ ] Export the dashboard as a short backup video, but present the live system first. 

- [ ] Pin container images and verify the bundle on a second laptop. 

- [ ] Use one large display layout; hide engineering panels until asked. 

- [ ] Preload the database but create a new mission ID during the live demo. 

- [ ] Freeze the exact fault and model versions used in the pitch benchmark. 

- [ ] Rehearse recovery from broker, gateway and browser restart. 

- [ ] Keep a printed one-page architecture and benchmark sheet for a network or display failure. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

49 

#### **19.4 Failure recovery during judging** 

|**Failure**|**Recovery**|
|---|---|
|**UI freezes**|Refresh browser; services continue. Open service-health page and<br>resume live stream.|
|**Simulator stops**|Switch to recorded CAN replay and state this transparently.|
|**MQTT unavailable**|Use direct local fallback or restart broker; demonstrate buffered store-<br>forward if prepared.|
|**Model service fails**|Show deterministic guard and twin residual fallback; explain graceful<br>degradation.|
|**RUL unavailable**|State the suppression reason and show health trend; never display a<br>stale estimate as live.|
|**Unexpected prediction**|Open evidence/quality/OOD panels; use it as proof that uncertainty<br>and unknown states are visible.|



### **20. Pitch Strategy and Speaking Scripts** 

The pitch should position AeroTwin-PHM as a mission-reliability system, not merely predictive maintenance software. DRDO is asking for an indigenous intelligence layer that can connect engine behavior, fault progression and mission consequence. The strongest story is the contrast between a reactive threshold and a synchronized healthy mirror. 

#### **20.1 Opening hook** 

##### **Recommended first line** 

A threshold alarm tells a UAV operator that the engine has already crossed a limit. AeroTwin-PHM detects when the engine begins to diverge from its own healthy mission-specific behavior, explains the likely cause, and estimates whether the remaining mission is still supportable. 

#### **20.2 Ninety-second pitch** 

MALE UAV missions can last for hours under changing altitude, heat and load. Conventional monitoring is reactive: it watches limits, but it does not understand whether a rising temperature is a normal climb response or the beginning of degradation. Our solution, AeroTwin-PHM, creates a continuously synchronized healthy-engine mirror from live CAN telemetry, a grey-box aero-piston model and operational history. We compare observed and expected behavior to generate physically contextualized residuals. Those residuals drive early anomaly detection, fault diagnosis, severity tracking and an uncertainty-aware Remaining Useful Life estimate. In our demonstration, a progressive cooling fault is detected before the reference limit is crossed, explained through cylinder-level evidence, and evaluated under continue, reduced-load and return-to-base mission profiles. The complete system runs locally, supports replay and audit, and degrades safely to deterministic guards if AI is unavailable. Our architecture is modular: today it uses a documented reference simulator and public mission context; tomorrow the same interfaces accept a DRDO test-rig 

AeroTwin-PHM | SIH 26054 implementation blueprint 

50 

DBC, engine maps and fleet data. We are not building another dashboard. We are building the indigenous intelligence layer between engine telemetry and mission reliability. 

#### **20.3 Eight-minute pitch structure** 

|**Time**|**Section**<br>**Message**|
|---|---|
|**0:00-0:45**|Problem<br>Reactive limits cannot distinguish normal mission<br>transients from early degradation or estimate<br>remaining mission margin.|
|**0:45-1:35**|Insight<br>A synchronized healthy mirror converts raw<br>sensor changes into meaningful residual<br>evidence.|
|**1:35-2:20**|Architecture<br>Show CAN -> quality -> twin -> residual -><br>diagnosis -> RUL -> HMI; state safety boundary.|
|**2:20-5:50**|Live demo<br>Healthy climb, physical fault injection, early<br>detection, evidence, RUL and mission decision.|
|**5:50-6:45**|Validation<br>Show frozen split, baselines, false alarms,<br>diagnosis, coverage, latency and failures.|
|**6:45-7:25**|Feasibility<br>Local stack, team ownership, public data<br>boundary and path to test-rig calibration.|
|**7:25-8:00**|Impact and ask<br>Mission availability, predictive maintenance,<br>fleet learning and request for<br>engine-interface/data guidance.|
|**0.4 Six-slide SIH idea presi**<br>he official SIH idea template allows        i     i<br>pproach, feasibility, impact and res<br>**Slide**|**entation**<br>fi     a maximum of six slides including the title slide and asks for solution, technical<br>earch/references. [R3]<br>**Exact content**|
|**1. Title**|PS ID, exact title, theme/category, team ID/name, product name and<br>one-line value proposition.|
|**2. Proposed solution**|Reactive-threshold gap; AeroTwin-PHM loop; one architecture<br>diagram; four core capabilities.|
|**3. Technical approach**|Grey-box twin equations, residual-first pipeline, physical fault<br>injection, diagnosis/RUL and local stack.|
|**4. Feasibility and viability**|25-day vertical slice, data sources and limitations, offline deployment,<br>risks and mitigations.|
|**5. Impact and benefits**|Earlier warning, fewer false alarms, mission reliability, maintenance<br>evidence, modular GCS/test-rig/fleet path.|



#### **20.4 Six-slide SIH idea presentation** 

The official SIH idea template allows a maximum of six slides including the title slide and asks for solution, technical approach, feasibility, impact and research/references. [R3] 

AeroTwin-PHM | SIH 26054 implementation blueprint 

51 

|**Slide**|**Exact content**|
|---|---|
||Official PS traceability, recent digital-twin/residual paper, piston<br>i|
|**6. Research and references**|review, uncertainty and leakage-safe validation; QR/link to demo and<br>repo if permitted.|



#### **20.5 What to show as proof** 

||**Claim**|**Proof artifact**|
|---|---|---|
|**Real-time**||SocketCAN frame counter, end-to-end p95 latency and live trace|
|**Digital twin**||Observed vs expected under unseen altitude/throttle scenario and<br>residual statistics|
|**Predictive**||Detection before configured reference limit with lead time distribution|
|**Explainable**||Evidence payload with supporting and contradictory signals|
|**RUL**||Failure criterion, held-out trajectories and interval coverage|
|**Deployable**||Offline one-command Docker bundle and ONNX artifact|
|**Scalable**||Versioned data contracts and separate edge/GCS/fleet layers|
|**Novel**||Residual-first multi-fidelity twin plus mission-conditioned uncertainty<br>and replay|



#### **20.6 Closing line** 

##### **Recommended close** 

AeroTwin-PHM does not wait for an engine limit to be crossed. It continuously asks whether the engine is still behaving like the healthy engine required by the current mission - and gives the operator the evidence, uncertainty and time to act. 

### **21. Jury Questions and Defensible Answers** 

Each answer below is a recommended position, not a script to recite mechanically. The team should be able to open the relevant page, trace or report while answering. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

52 

|**Likely question**|**Defensible answer**|
|---|---|
|**How is this a digital twin rather than a dashboard?**|The healthy virtual engine is continuously driven by the same mission and<br>environment inputs as the observed engine, estimates hidden states, predicts<br>expected sensor behavior and is synchronized online. Diagnostics operate on<br>the divergence between the physical stream and this model.|
|**Where is the real engine data?**|The MVP uses a documented reference simulator and public mission context<br>because the portal provides no target-engine dataset. Interfaces, DBC, profiles<br>and calibration are isolated so approved test-rig/ECU data can replace the<br>reference layer without rewriting the platform.|
|**Why should synthetic faults be trusted?**|They are generated through FMEA-constrained physical parameters rather than<br>arbitrary sensor offsets, and every assumption is documented. We present<br>simulation as development evidence, not final field validation, and provide a<br>staged calibration plan.|
|**Why not train directly on raw telemetry?**|Raw values change with altitude, throttle, heat and mission phase. The twin<br>removes expected behavior first, improving physical interpretability and<br>reducing false alarms under regime change.|
|**What makes the solution novel?**|The combination of a multi-fidelity healthy mirror, uncertainty-normalized<br>residuals, open-set evidence-linked diagnosis, calibrated RUL intervals and<br>mission-profile reliability comparison in a local replayable GCS architecture.|
|**Why use a TCN/1D-CNN instead of an LSTM or Transformer?**|The selected model captures temporal onset with lower latency and simpler<br>edge export. We compare it against rules and XGBoost; architecture choice is<br>secondary to residual quality.|
|**How do you distinguish cooling loss from a hot day?**|Ambient temperature, altitude, airspeed and load drive the healthy twin. A hot<br>day raises both observed and expected CHT; cooling degradation creates a<br>persistent residual and often cylinder-specific imbalance beyond that<br>expectation.|
|**How do you separate sensor drift from a real fault?**|Sensor quality, estimated bias and cross-signal physical consistency are modeled<br>separately. A drifting CHT sensor without EGT, load, torque or neighboring-<br>cylinder evidence is ranked as a sensor fault and suppresses dependent<br>diagnosis.|
|**What exactly is RUL here?**|Time or operating exposure until a fault-specific defined end-of-useful-life<br>threshold under an assumed future mission profile. We report a calibrated<br>interval and suppress it when degradation is not observable.|
|**Why is C-MAPSS not your main dataset?**|C-MAPSS is turbofan data. We use it only to test generic prognostics code and<br>uncertainty workflows, not to validate piston-engine thermal, oil or combustion<br>behavior.|
|**What happens when AI fails?**|Reference guards, data-quality checks and the healthy twin remain available.<br>The interface enters a visible degraded/unknown state and never hides a model<br>failure.|
|**Does the system control the engine?**|No. The SIH prototype is read-only and advisory-only. Any future control<br>integration would require a separate safety and certification program.|
|**How is the system real-time?**|CAN ingestion, twin and anomaly services have explicit rates and latency<br>budgets. We report end-to-end p95 alert latency on the demo machine and<br>export the compact model to ONNX Runtime.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

53 

|**Likely question**|**Defensible answer**|
|---|---|
|**Can this run onboard?**|The edge tier contains decoding, quality checks, buffering, a reduced twin and<br>compact anomaly inference. Richer RUL, replay and reports run at the GCS. The<br>split can be adjusted after hardware profiling.|
|**How do you validate without leakage?**|We split by complete engine instance, mission or recording before windowing.<br>All segments from one run remain in one partition; final comparisons use<br>repeated seeds and run-level confidence intervals.|
|**How will it adapt to another engine?**|Replace the versioned engine profile, maps, limits, DBC and calibration data.<br>The signal contract, twin interface, residual pipeline, database, HMI and<br>evaluation harness remain unchanged.|
|**Why MQTT and not Kafka?**|MQTT is lighter, supports constrained edge/GCS pub-sub and runs locally. Kafka<br>adds operational complexity without improving this prototype.|
|**Why PostgreSQL/Timescale?**|It combines time-series queries with relational metadata, versions, alerts and<br>audit records, which simplifies replay and report generation.|
|**What is your strongest limitation?**|The current model is not calibrated on the target DRDO engine. We make that<br>visible, avoid overclaiming and prioritize a test-rig calibration and HIL phase<br>after selection.|
|**What assistance do you need from DRDO?**|An anonymized signal dictionary/DBC, representative healthy test-rig runs<br>across regimes, failure definitions, approved operating limits and guidance on<br>deployment hardware and GCS interfaces.|



#### **21.1 Questions the team should ask DRDO** 

- Is "coding degradation" in the portal intended to mean cooling degradation? 

- What engine architecture, cylinder count and cooling system should the reference profile assume? 

- Which ECU/FADEC/CAN signals and sampling rates are realistically available? 

- What is the sponsor definition of useful life and mission reliability for each priority fault? 

- Which faults should be prioritized for the prototype and which are considered safety-critical? 

- Will representative healthy or faulted test-rig data be provided after shortlisting? 

- What GCS operating system, compute envelope and cybersecurity constraints should guide deployment? 

- Are maintenance advisories expected to map to an existing manual or maintenance task code? 

### **22. Risk Register and Mitigation Strategy** 

|**Risk**|**P**|**I**|**Early warning**|**Mitigation**|
|---|---|---|---|---|
|**No target engine data**|High|High|Models cannot be calibrated or<br>defended|Use transparent reference<br>model; isolate calibration layer;<br>request test-rig data and publish<br>limitation|
|**Twin too inaccurate**|Medium|High|Residual bias across climb/hot-<br>day regimes|Reduce model scope; calibrate<br>healthy regimes first; use<br>surrogate residual only after<br>baseline passes|



AeroTwin-PHM | SIH 26054 implementation blueprint 

54 

|**Risk**|**P**|**I**|**Early warning**|**Mitigation**|
|---|---|---|---|---|
|**Faults look artificial**|Medium|High|Single-channel offsets and<br>perfect separation|FMEA physical injection,<br>confounders, noise, compound<br>scenarios and mentor review|
|**False alarm flood**|Medium|High|Alerts during normal<br>throttle/heat transitions|Regime-conditioned residuals,<br>persistence, hysteresis and<br>alerts/hour target|
|**RUL is not credible**|High|High|No failure criterion or wide<br>inconsistent outputs|Fault-specific EOL, suppression<br>rules, interval calibration and<br>mission assumptions|
|**Data leakage**|Medium|High|Very high accuracy with random<br>windows|Frozen run-level split, split<br>manifest, repeated seeds and<br>independent review|
|**Unknown faults forced into**<br>**known classes**|Medium|Medium|High confidence on novel<br>combinations|Open-set/OOD gate and<br>UNKNOWN workflow|
|**Edge latency too high**|Medium|Medium|UI lag or missed rates|Compact TCN, ONNX, lower-rate<br>features, profile before<br>optimization|
|**Team over-scopes**|High|High|Many services, no end-to-end<br>demo|Day-4 vertical slice, four core<br>faults, no<br>Kafka/Kubernetes/cloud/LLM<br>dependencies|
|**Mechanical expertise gap**|High|High|Weak answers on engine<br>physics|Recruit engine mentor, weekly<br>model review, parameter<br>glossary and FMEA walkthrough|
|**Demo infrastructure fails**|Medium|High|Broker/browser/simulator<br>problem|Offline replay, second laptop,<br>pinned containers, backup video<br>and recovery rehearsal|
|**Visual polish hides weak**<br>**validation**|Medium|High|Beautiful UI but no benchmark<br>evidence|Validation ladder and claim<br>ledger; open benchmark report<br>during demo|
|**Security concern**|Low|High|Write-capable CAN or exposed<br>broker|Read-only interface, ACLs,<br>isolated network, artifact<br>hashes and audit|
|**Deadline compressed**|High|High|Core residual loop late|Freeze submission scope, assign<br>owners, daily integration and<br>stop rule|
|**Public reference limits**<br>**misrepresented**|Medium|High|Jury assumes Rotax values are<br>target limits|Label every profile as public<br>reference; never call it DRDO<br>data|



#### **22.1 Weekly risk review** 

**1.** Review top five risks and their measurable early-warning indicators. **2.** Convert every new assumption into an owner, test and decision date. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

55 

**3.** Remove features that do not strengthen the official requirement traceability. 

**4.** Inspect one failure case from the benchmark and one failure case from the live system. 

**5.** Verify that the demo still runs offline from a clean machine. 

**6.** Review the claims ledger and downgrade any claim not backed by frozen evidence. 

### **23. Deployment Roadmap and Readiness Progression** 

The SIH prototype should be designed as the first stage of an evidence-building program. The roadmap below separates what can be claimed at submission from what requires sponsor data, test-rig access, hardware integration and assurance work. 

|**Stage**|**Scope**|**Exit evidence**|
|---|---|---|
|**Stage 0 - Submission demonstrator**|Reference grey-box engine, vcan0, four faults,<br>local GCS, replay, frozen benchmark|End-to-end feasibility and architecture evidence|
|**Stage 1 - Sponsor calibration**|Approved signal dictionary/DBC, healthy test-rig<br>runs, engine maps and operating limits|Calibrated twin residuals on target hardware|
|**Stage 2 - Faulted rig/HIL**|Controlled degradation/fault insertion, hardware<br>CAN, real edge compute|Fault diagnosis, detection lead time and runtime<br>evidence|
|**Stage 3 - Shadow flight evaluation**|Read-only flight telemetry, no operational<br>advisory authority|Generalization across missions and environments|
|**Stage 4 - Maintenance decision support**|Approved workflows, task codes, human factors<br>and fleet model governance|Operational maintenance value and auditability|
|**Stage 5 - Assured deployment**|Safety/cybersecurity case, configuration<br>management and certification as required|Controlled defence-grade fielding|



#### **23.1 Calibration package requested after shortlisting** 

|**Requested artifact**|**Why it matters**|**Minimum anonymized form**|
|---|---|---|
|**Signal dictionary/DBC**|Correct channel names, units, scaling and rates|IDs may be remapped; preserve semantics and<br>timing|
|**Healthy regime runs**|Calibrate maps and residual covariance|Ground, throttle steps,<br>altitude/temperature/load sweeps|
|**Engine metadata**|Select states and constraints|Architecture, cylinder count, displacement class,<br>cooling and induction type|
|**Operating limits**|Reference guards and EOL definitions|Approved normalized or masked limits if<br>sensitive|
|**Fault definitions**|Align FMEA and labels|Priority faults, detectable signatures and<br>maintenance outcomes|



AeroTwin-PHM | SIH 26054 implementation blueprint 

56 

|**Requested artifact**|**Why it matters**|**Minimum anonymized form**|
|---|---|---|
|**Compute/GCS constraints**|Edge partition and deployment|CPU/GPU/RAM, OS, network and update policy|



#### **23.2 Fleet learning without unsafe adaptation** 

- Separate per-engine calibration parameters from globally shared model parameters. 

- Collect approved post-flight labels and maintenance outcomes through a controlled review process. 

- Train offline or use federated aggregation only after governance, privacy and security review. 

- Require validation and approval before promoting any new model to an operational registry state. 

- Support rollback and side-by-side shadow evaluation on historical missions. 

- Never allow online self-learning to silently redefine healthy behavior during an active fault. 

#### **23.3 Final go/no-go decision** 

##### **Proceed with SIH26054 when all five are true** 

- 1) One team member or mentor can defend the engine equations and FMEA. 

- 2) A synchronized healthy residual is working by Day 4. 

- 3) Four faults are physically injected and replayable. 

- 4) Validation is frozen at the run level with clear targets and limitations. 

- 5) The demo closes the loop from telemetry to mission decision in under eight minutes. 

### **Appendix A. Reference SocketCAN and DBC Contract** 

The following contract is a simulator interface for development. It is deliberately generic and must not be described as an actual DRDO or production ECU DBC. 

#### **A.1 Linux virtual CAN setup** 

**Create and inspect vcan0** 

```
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
ip -details link show vcan0
candump -tz vcan0
```

AeroTwin-PHM | SIH 26054 implementation blueprint 

57 

#### **A.2 Minimal DBC excerpt** 

###### **Synthetic reference DBC** 

```
VERSION "AeroTwin Reference DBC 1.0"
NS_ :
    NS_DESC_
    CM_
    BA_DEF_
    BA_
    VAL_
BS_:
BU_: SIM GATEWAY
BO_ 256 ENG_SPEED_LOAD: 8 SIM
 SG_ EngineRPM       : 0|16@1+ (0.25,0) [0|16000] "rpm" GATEWAY
 SG_ ThrottleCmd     : 16|8@1+ (0.5,0) [0|100] "%" GATEWAY
 SG_ ManifoldPress   : 24|16@1+ (0.1,0) [0|150] "kPa" GATEWAY
 SG_ MissionPhase    : 40|8@1+ (1,0) [0|7] "enum" GATEWAY
 SG_ Sequence        : 48|16@1+ (1,0) [0|65535] "count" GATEWAY
BO_ 272 CYL_TEMP_12: 8 SIM
 SG_ CHT1            : 0|16@1+ (0.1,-50) [-50|250] "degC" GATEWAY
 SG_ CHT2            : 16|16@1+ (0.1,-50) [-50|250] "degC" GATEWAY
 SG_ EGT1            : 32|16@1+ (0.25,-50) [-50|1200] "degC" GATEWAY
 SG_ EGT2            : 48|16@1+ (0.25,-50) [-50|1200] "degC" GATEWAY
BO_ 288 OIL_FUEL: 8 SIM
 SG_ OilPressure     : 0|16@1+ (0.01,0) [0|15] "bar" GATEWAY
 SG_ OilTemperature  : 16|16@1+ (0.1,-50) [-50|250] "degC" GATEWAY
 SG_ FuelFlow        : 32|16@1+ (0.01,0) [0|100] "kg/h" GATEWAY
 SG_ QualityBits     : 48|16@1+ (1,0) [0|65535] "bitmask" GATEWAY
```

#### **A.3 Gateway acceptance checks** 

- [ ] Unknown CAN IDs are logged and rate-limited, not silently ignored. 

- [ ] Every decoded signal has a unit, scale, range and source frame. 

- [ ] Sequence wraparound is handled correctly. 

- [ ] Source timestamp and receive timestamp are both retained. 

- [ ] DBC hash is included in mission metadata and prediction events. 

- [ ] Gateway has no transmit permission on operational channels. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

58 

### **Appendix B. API and Data Schema Examples** 

#### **B.1 Engine status response** 

**GET /v1/engines/{id}/status** `{ "engine_id": "REF-ENG-01", "mission_id": "SIM-2026-08-001", "mode": "DEGRADED", "synchronization": { "state": "LOCKED", "telemetry_age_ms": 38, "twin_lag_ms": 24 }, "health": { "overall_index": 0.78, "cooling": 0.64, "lubrication": 0.93, "combustion": 0.89, "electrical": 0.97 }, "diagnosis": { "primary": "COOLING_DEGRADATION_CYL1", "probability": 0.86, "severity": 0.34, "unknown": false }, "prognostics": { "rul_hours": 3.4, "interval_90": [2.8, 4.1], "mission_completion_probability": 0.63 }, "versions": { "dbc": "ref-dbc-1.0", "twin": "greybox-0.8.0", "diagnosis": "diag-tcn-0.4.0", "rul": "rul-state-0.3.0" } }` 

AeroTwin-PHM | SIH 26054 implementation blueprint 

59 

#### **B.2 Alert record** 

**Persistent alert event** `alert_id: "ALT-000104" engine_id: "REF-ENG-01" mission_id: "SIM-2026-08-001" opened_at: "2026-09-12T10:42:18.451Z" closed_at: null priority: "WARNING" category: "ENGINE_HEALTH" summary: "Probable cooling degradation on cylinder 1" trigger: anomaly_score: 0.81 persistence_s: 42 reference_limit_crossed: false evidence_snapshot_id: "EV-6f2c..." operator_acknowledged: false versions: twin: "greybox-0.8.0" model: "diag-tcn-0.4.0"` 

#### **B.3 Database constraints** 

- Telemetry primary key includes mission, source time, signal and source sequence where needed. 

- Predictions are append-only; a recomputed replay creates a new session and does not overwrite original outputs. 

- Units and schema version are required, never inferred from column names. 

- Model registry approval states are DRAFT, VALIDATED, SHADOW, APPROVED and RETIRED. 

- A report references immutable evidence snapshot IDs rather than copying mutable dashboard state. 

### **Appendix C. Verification Test Catalogue** 

|**ID**|**Test**|**Pass evidence**|
|---|---|---|
|**T-001**|DBC scaling|Known byte payload decodes to expected<br>RPM/temperature within tolerance|
|**T-002**|Sequence loss|Drop one frame; gateway reports exact missing<br>count and quality state|
|**T-003**|Clock jump|Source time jumps backward; event rejected or<br>isolated without corrupting replay|
|**T-004**|Stuck CHT|Throttle changes while CHT remains constant;<br>sensor-stuck evidence raised|
|**T-005**|Nominal climb|Large absolute CHT increase but residual remains<br>within calibrated envelope|
|**T-006**|Hot-day loiter|Twin follows ambient effect without persistent<br>false alert|



AeroTwin-PHM | SIH 26054 implementation blueprint 

60 

|**ID**|**Test**|**Pass evidence**|
|---|---|---|
|**T-007**|Cooling ramp|Persistent detection before configured reference<br>limit; lead time measured|
|**T-008**|Injector restriction|Correct cylinder-level evidence and class ranking|
|**T-009**|Intermittent misfire|Temporal model captures intermittent event;<br>persistence policy does not erase all evidence|
|**T-010**|Oil leak|Pressure/temperature/friction relationships have<br>expected direction and RUL activates|
|**T-011**|Sensor drift vs cooling|Sensor fault outranks cooling when cross-signal<br>evidence is absent|
|**T-012**|Unknown compound fault|Open-set gate rejects or reduces confidence|
|**T-013**|Service restart|Buffer/replay resumes and state age remains<br>visible|
|**T-014**|Deterministic replay|Same versions and stream reproduce alerts<br>within tolerance|
|**T-015**|Model comparison|Baseline and candidate run on identical replay<br>without data leakage|
|**T-016**|Offline deployment|Full demo works after network interfaces other<br>than localhost are disabled|
|**T-017**|RUL suppression|No trend or invalid data produces no point<br>estimate|
|**T-018**|Conformal coverage|Held-out RUL interval coverage and width report<br>generated|
|**T-019**|Load test|50 Hz telemetry sustained with p95 alert/UI<br>latency below target|
|**T-020**|Human factors|Reviewer correctly identifies fault, uncertainty<br>and action from dashboard|



#### **C.1 Benchmark release checklist** 

- [ ] Frozen split file contains complete run IDs. 

- [ ] Raw simulator profiles and random seeds are archived. 

- [ ] Feature schema and normalization version are fixed. 

- [ ] Training, validation, calibration and test data are disjoint at run level. 

- [ ] At least three model seeds are evaluated for the final comparison. 

- [ ] False alerts are reviewed by mission regime. 

- [ ] Confusion matrix and per-fault recall are included. 

- [ ] RUL interval coverage and width are both reported. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

61 

- [ ] Runtime measurements are taken on the actual demo machine. 

- [ ] Failure cases and known limitations are included in the report. 

### **Appendix D. Six-Member Team Structure and RACI** 

|**Role**|**Primary ownership**|
|---|---|
|**Member 1 - Team lead / systems**|Requirement traceability, architecture, integration, sponsor<br>communication and pitch|
|**Member 2 - Engine physics / FMEA**|Grey-box equations, maps, fault mechanisms, calibration and technical<br>defense|
|**Member 3 - Simulator / CAN / edge**|Mission scenarios, SocketCAN, DBC, quality checks, buffering and edge<br>package|
|**Member 4 - Diagnosis ML**|Residual features, anomaly detection, XGBoost/TCN, calibration and<br>open-set gate|
|**Member 5 - Prognostics / validation**|Health index, RUL uncertainty, mission risk, splits, benchmarks and<br>reports|
|**Member 6 - Backend / frontend / demo**|Database, API, dashboard, replay, deployment bundle and demo<br>reliability|



#### **D.1 Mentor profile** 

- Mentor 1: aero-piston/IC-engine, UAV propulsion or engine test-rig specialist. 

- Mentor 2: controls, PHM, embedded systems, reliability or digital-twin specialist. 

- Schedule one structured model/FMEA review every week and record decisions. 

#### **D.2 RACI for critical artifacts** 

|**Artifact**|**Responsible**|**Accountable**|**Consulted**|**Informed**|
|---|---|---|---|---|
|**Canonical schema/DBC**|M3|M1|M2, M4, M5|M6|
|**Engine model**|M2|M1|M3, M5, mentor|M4, M6|
|**Fault library/FMEA**|M2|M1|M4, M5, mentor|All|
|**Diagnosis model**|M4|M1|M2, M5|M3, M6|
|**RUL/mission risk**|M5|M1|M2, M4|M3, M6|
|**Dashboard/replay**|M6|M1|M3, M4, M5|M2|
|**Benchmark report**|M5|M1|M2, M4|All|



AeroTwin-PHM | SIH 26054 implementation blueprint 

62 

|**Artifact**|**Responsible**|**Accountable**|**Consulted**|**Informed**|
|---|---|---|---|---|
|**Pitch/demo**|M1, M6|M1|All, mentors|All|



### **Appendix E. Six-Slide Idea Deck Copy** 

##### **Deck rule** 

Use the official SIH template, keep the maximum to six slides including the title, replace paragraphs with diagrams/short bullets, and export the final deck as PDF. [R3] 

#### **Slide 1 - Title** 

- PS ID: SIH26054 

- Title: AI-Enabled Real-Time Digital Twin System for Health Monitoring, Fault Prediction and Mission Reliability Enhancement of Aero Piston Engines used in MALE UAVs 

- Idea title: AeroTwin-PHM 

- One line: A synchronized healthy-engine mirror that detects degradation early, explains the fault and quantifies remaining mission margin. 

- Team ID and registered team name exactly as on the portal. 

#### **Slide 2 - Proposed Solution** 

- Problem: threshold monitoring is reactive and cannot separate normal mission transients from early degradation. 

- Solution loop: CAN telemetry -> quality -> healthy twin -> residuals -> diagnosis -> RUL -> mission advisory -> replay. 

- Core outputs: engine health, probable fault/severity, calibrated RUL interval and continue/reduce-load/RTB comparison. 

- Safety: read-only, local-first and deterministic fallback. 

#### **Slide 3 - Technical Approach** 

- Grey-box per-cylinder thermal, oil, power, vibration and electrical model with UKF health-state estimation. 

- FMEA-constrained physical fault injection for cooling, injector, misfire and lubrication degradation. 

- Uncertainty-normalized residuals, persistence/Mahalanobis baseline and compact TCN diagnosis with UNKNOWN gate. 

- Monotonic degradation model and conformalized RUL interval. 

- Stack: SocketCAN, Python/FastAPI, MQTT, TimescaleDB, PyTorch/ONNX and React; Docker Compose offline deployment. 

#### **Slide 4 - Feasibility and Viability** 

- Day-4 vertical slice: vcan0 -> DBC -> twin residual -> browser. 

- Data: documented simulator + NASA ACES mission context; C-MAPSS used only for generic RUL benchmark. 

- Validation: split by complete mission/run; threshold/raw/twin/TCN ablations; false alerts/hour, Macro-F1, RUL coverage and p95 latency. 

- Risks: no target data, physics gap and compressed schedule; mitigated through modular calibration, mentor review and frozen scope. 

#### **Slide 5 - Impact and Benefits** 

- Earlier degradation awareness before a hard limit is crossed. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

63 

- Lower false alarms by conditioning on altitude, load, temperature and mission phase. 

- Evidence-based maintenance and reproducible post-flight analysis. 

- Mission reliability comparison under continue, reduce-load and RTB scenarios. 

- Modular path from SIH simulator to engine test rig, GCS and fleet health infrastructure. 

#### **Slide 6 - Research and References** 

- Official SIH26054 requirements and SIH evaluation criteria. [R1-R2] 

- 2026 multi-fidelity aircraft twin and residual-quality-first evidence. [R10] 

- Online UAV rotary-engine healthy-twin anomaly detection. [R11] 

- 2025 piston-engine fault-diagnosis review. [R12] 

- Physics-informed and uncertainty-calibrated RUL. [R13-R14] 

- Leakage-safe recording-level PHM evaluation. [R15] 

- QR/link to demo, architecture and benchmark report only when public sharing is approved. 

### **Appendix F. Claims Ledger** 

|**Claim**|**Required evidence**|**Permitted wording**|
|---|---|---|
|**Continuously synchronized**|Twin and telemetry timestamps; lag distribution|Target until p95 lag is measured|
|**Real-time**|End-to-end p95 latency on demo hardware|Target below 500 ms for anomaly alert path|
|**Early fault detection**|Detection lead time before configured reference<br>guard|Report distribution, not one best example|
|**Fewer false alarms**|Nominal false alerts/hour vs threshold/raw<br>baseline|Must include climb/hot-day/throttle transients|
|**Accurate diagnosis**|Frozen run-level Macro-F1 and per-fault recall|Simulated-reference evidence only unless real<br>data provided|
|**Explainable**|Evidence and contradiction payload linked to<br>residuals/FMEA|Demonstrated capability, not human-factors<br>certification|
|**RUL**|Defined EOL, point error, calibrated coverage<br>and width|Suppress where invalid; no flight-certified claim|
|**Mission reliability**|Scenario-conditioned completion probability and<br>calibration|Decision-support simulation, not autonomous<br>planning|
|**Edge deployable**|ONNX model size, CPU/RAM and latency on<br>named device|Do not claim onboard deployment without<br>hardware result|
|**Defence-grade ready**|Architecture roadmap and controls|Future direction only; never claim<br>certified/fielded|



#### **F.1 Red-flag phrases to avoid** 

- "Validated on a MALE UAV engine" unless approved target-engine data were actually used. 

- "100 percent accurate" or any perfect metric without a defensible frozen benchmark. 

AeroTwin-PHM | SIH 26054 implementation blueprint 

64 

- "Predicts every engine failure" when only selected simulated faults are covered. 

- "Flight certified" or "defence grade" for an SIH prototype. 

- "Real data" when the source is a simulator or a hybrid NASA-context/synthetic-health replay. 

- "RUL of the engine" when the estimate applies only to one fault-specific degradation criterion. 

- "AI takes maintenance decisions" instead of human-authorized decision support. 

### **Appendix G. Technical Glossary** 

|**Term**|**Meaning**|
|---|---|
|**CAN**|Controller Area Network; message-oriented bus commonly used for<br>embedded/vehicle communication.|
|**DBC**|CAN database file describing frame IDs, bit layouts, scaling, units and<br>enumerations.|
|**CHT**|Cylinder Head Temperature.|
|**EGT**|Exhaust Gas Temperature.|
|**Digital twin**|A synchronized virtual representation that estimates current state and<br>predicts behavior of a physical asset.|
|**Grey-box model**|Model combining known physical structure with empirically calibrated<br>parameters or learned residual components.|
|**Residual**|Difference between observed signal and healthy-twin expected signal.|
|**UKF**|Unscented Kalman Filter; nonlinear state estimator using sigma points.|
|**FMEA**|Failure Modes and Effects Analysis; structured link from failure<br>mechanism to effects and evidence.|
|**PHM**|Prognostics and Health Management.|
|**RUL**|Remaining Useful Life until a defined end-of-useful-life criterion under<br>stated assumptions.|
|**OOD**|Out of distribution; inputs unlike the calibrated/training domain.|
|**Conformal prediction**|Calibration method that constructs prediction sets/intervals with<br>finite-sample marginal coverage under stated assumptions.|
|**GCS**|Ground Control Station.|
|**HIL**|Hardware in the Loop; real hardware connected to a controlled<br>simulation environment.|
|**ONNX**|Open Neural Network Exchange format for portable model inference.|



AeroTwin-PHM | SIH 26054 implementation blueprint 

65 

||**Term**|**Meaning**|
|---|---|---|
|**MQTT**||Lightweight publish/subscribe messaging protocol.|
|**Macro-F1**||Average of per-class F1 scores, giving each class equal weight.|
|**Brier score**||Mean squared error of probabilistic predictions; used for<br>calibration/accuracy of event probabilities.|



### **Appendix H. Research Sources and Papers Reviewed** 

The architecture uses official SIH/DRDO requirements, public aerospace datasets/manuals, recent digital-twin and PHM papers, and primary software documentation. Papers are not treated as proof of target-engine performance; each source is used only for the design decision stated below. 

|**Ref**|**Paper/source**|**Decision informed**|**Boundary**|
|---|---|---|---|
|**R10**|Wei et al. (2026)|Multi-fidelity residuals, FMEA physical<br>fault injection and residual-quality-<br>first architecture|General aviation simulation; not a<br>target aero-piston engine validation|
|**R11**|IEEE TAES UAV rotary-engine study<br>(2023)|Online healthy reference models for<br>anomaly monitoring with limited flight<br>data|Rotary-engine context and publication<br>access limits|
|**R12**|Omidali et al. (2025)|Piston-engine fault-diagnosis<br>modalities and isolation evidence|Review across reciprocating<br>equipment; implementation details<br>vary|
|**R13**|Nagaraj and Hickok (2024)|Physics-informed<br>constraints/augmentation for aircraft-<br>engine RUL|Uses C-MAPSS turbofan benchmark|
|**R14**|Wang, Vidal and Pozo (2026)|Monotonic degradation and<br>conformal uncertainty intervals|Bearing RUL, transferred as<br>methodology only|
|**R15**|Knap, Jachymczyk and Lalik (2026)|Run/recording-level leakage<br>prevention and reproducibility|Bearing datasets, but evaluation<br>lesson is general|
|**R16**|Kabashkin (2026)|Edge/GCS/fleet layers, lifecycle<br>governance and federated roadmap|Conceptual ecosystem framework|
|**R21**|Srinivasan et al. (2026)|Probabilistic fusion of aging and<br>sensor-based RUL|Evaluated on N-CMAPSS turbofan data|
|**R22**|Aero-engine diagnosability under<br>uncertainty (2025)|Model and sensor uncertainty must be<br>reflected in diagnostic trust|Gas-turbine context|
|**R23**|Xie et al. (2026)|Cross-hardware domain shift and<br>false-alarm sensitivity in vibration<br>diagnosis|Inter-shaft bearing benchmark, not<br>piston engine|



AeroTwin-PHM | SIH 26054 implementation blueprint 

66 

#### **Official requirements and public reference material** 

- **[R1]** Smart India Hackathon 2026, Problem Statement SIH26054, DRDO: AI-Enabled Real-Time Digital Twin System for Health Monitoring, Fault Prediction and Mission Reliability Enhancement of Aero Piston Engines used in MALE UAVs. Source _- Official requirements and current PS deadline/count source._ 

- **[R2]** Ministry of Education Innovation Cell / AICTE. Smart India Hackathon 2026 Guidelines. Source _- Evaluation criteria, team/process rules and shortlisting context._ 

- **[R3]** Smart India Hackathon 2026 Idea Presentation Format. Source _- Official six-slide structure for idea submission._ 

- **[R4]** Defence Research and Development Organisation. Propulsion Technologies. Source _- Current DRDO propulsion and digital-twin technology directions._ 

- **[R5]** DRDO Technology Development Fund. Virtual Sensors for Aero Gas Turbine Engine Health Monitoring. Source _- AI/ML virtual sensing and digital-twin direction; gas-turbine context._ 

- **[R6]** NASA. Altus II Unmanned Aerial Vehicle reference/fact material. Source _- Public MALE-like long-endurance UAV mission and piston-engine context._ 

- **[R7]** Blakeslee, R. J., Mach, D. M. and collaborators. ACES Aircraft and Mechanical Data, NASA GHRC DAAC. DOI 10.5067/ACES/MULTIPLE/DATA101. Source _- Public Altus II mission and mechanical data; not fault data._ 

- **[R8]** BRP-Rotax. Operators Manual for Rotax Engine Type 912 Series, Edition 4, Revision 1. Source _- Public reference ranges and engine terminology; not the target engine._ 

- **[R9]** NASA Prognostics Center of Excellence. PHM 2008 Challenge / C-MAPSS turbofan degradation data. Source _- Generic RUL benchmark only; not aero-piston validation._ 

#### **Research papers** 

- **[R10]** Wei, Z., Hu, Y., Chen, X., Zhang, Y., Liu, J. and Wang, W. (2026). An Intelligent Fault Diagnosis Method for General Aviation Aircraft Based on Multi-Fidelity Digital Twin and FMEA Knowledge Enhancement. arXiv:2604.22777. Source _- Residual quality, paired healthy mirrors, FMEA injection and multi-fidelity diagnosis._ 

- **[R11]** Fixed-Wing Unmanned Aerial Vehicle Rotary Engine Anomaly Detection via Online Digital Twin Methods. IEEE Transactions on Aerospace and Electronic Systems (2023). DOI 10.1109/TAES.2023.3329797. Source _- Healthy online reference models for UAV engine anomaly monitoring._ 

- **[R12]** Omidali, M., Khazaee, M., Jahromi, M. et al. (2025). Comprehensive review on fault diagnostics and isolation methods for piston engines regarding monitoring of reciprocating equipment. Journal of Thermal Analysis and Calorimetry, 150, 16911-16937. Source _- Piston-engine sensing and fault-isolation evidence._ 

- **[R13]** Nagaraj, S. and Hickok, T. (2024). Physics Informed Machine Learning methods for estimating the remaining useful lifetime of aircraft engines. arXiv:2406.15619. Source _- Physics-informed RUL methodology; C-MAPSS boundary retained._ 

- **[R14]** Wang, S., Vidal, Y. and Pozo, F. (2026). Uncertainty-Aware Bearing Remaining Useful Life Prediction Based on Conformal Prediction. PHM Society European Conference, 9(1). Source _- Monotonic RUL and calibrated uncertainty intervals._ 

- **[R15]** Knap, P., Jachymczyk, U. and Lalik, K. (2026). Leakage-Safe, Reproducible Benchmarking for Vibration-Based Fault Diagnosis. PHM Society European Conference, 9(1). Source _- Recording-level split and repeated-seed evaluation._ 

- **[R16]** Kabashkin, I. (2026). Aircraft Digital Twin Ecosystems for Lifecycle Planning and Management in Sustainable Aviation Transport Systems. Systems, 14(6), 678. Source _- Lifecycle architecture, governance and federated roadmap._ 

- **[R21]** Srinivasan, A., Andresen, J. C., Pashami, S. and Holst, A. (2026). Integrating Survival-Based Aging Models with Data-Driven RUL Prognostics. PHM Society European Conference, 9(1). Source _- Probabilistic fusion of wear and sensor evidence._ 

- **[R22]** Evaluation of Aero-engine Fault Diagnosability Under Multi-source Uncertainty. International Journal of Aeronautical and Space Sciences (2025). Source _- Diagnostic trust under model, actuator and sensor uncertainty._ 

- **[R23]** Xie, Y., Sun, J., Hu, C., Pan, H., Wang, C. and Zhu, J. (2026). End-to-End Deep Learning Pipeline for Multi-Sensor Aircraft Engine Vibration Fault Diagnosis. Aerospace, 13(7), 591. Source _- Domain shift, cross-bearing evaluation and false-alarm risk._ 

#### **Primary implementation documentation** 

- **[R17]** JSBSim Reference Manual - Propulsion and simulation concepts. Source _- Optional six-degree-of-freedom mission integration after the core twin works._ 

AeroTwin-PHM | SIH 26054 implementation blueprint 

67 

**[R18]** Linux Kernel Documentation - SocketCAN. Source _- Native CAN networking and virtual CAN interfaces._ 

**[R19]** ONNX Runtime - IoT and edge deployment documentation. Source _- Portable compact inference at the edge._ 

**[R20]** Eclipse Mosquitto Documentation. Source _- Local MQTT messaging and topic-based service separation._ 

#### **Reference interpretation rule** 

##### **What this bibliography proves - and what it does not** 

The sources justify the architecture, evaluation method and public reference assumptions. They do not prove that AeroTwinPHM already meets DRDO performance needs. That proof requires the frozen SIH benchmark and, later, calibration and validation on approved engine test-rig or flight data. 

_End of blueprint._ 

AeroTwin-PHM | SIH 26054 implementation blueprint 

68 

