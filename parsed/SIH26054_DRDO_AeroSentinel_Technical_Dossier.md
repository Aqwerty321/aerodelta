**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **SMART INDIA HACKATHON 2026** 

Problem Statement 26054  |  DRDO  |  Software  |  Robotics and Drones 

# **AeroSentinel DT** 

### **Research-Backed Technical Design, Build, Validation & Pitch Dossier** 

AI-enabled real-time digital twin for health monitoring, fault prediction and mission reliability of aero-piston engines used in MALE UAVs 



<!-- Start of picture text -->
AeroSentinel DT - Operational Architecture<br>UAV / Test Rig Ground Digital Twin Core Operator & Engineering<br>telemetry. Grey-box Engine Twin State Synchronizer Si<br><!-- End of picture text -->

_Figure 0. Executive architecture selected for the SIH prototype._ 

###### **CORE PROPOSITION** 

A mission-aware grey-box engine twin predicts what each sensor should read under the current operating condition. Persistent, uncertainty-normalized deviations reveal degradation before static alarms; explainable diagnostics identify likely root cause; a probabilistic RUL model converts engine health into mission-completion risk. 

|**TEAM**|[Insert registered team name and team ID]|
|---|---|
|**VERSION**|1.0 - 26 August 2026|
|**SAFETY**|Research demonstrator; advisory only; not flight-certified and not connected to engine<br>actuation|



**CONFIDENTIALITY NOTE: use only public, simulated or explicitly authorized engine data.** 

PAGE 1 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

### **Executive decision** 

###### **ARCHITECTURE DECISION** 

Build a grey-box, mission-aware digital twin rather than a dashboard around a black-box predictor. The selected design combines a lightweight 0D/mean-value aero-piston engine model, online state and degradation estimation, condition-aware anomaly detection, explainable fault isolation, and probabilistic remaining useful life. 

The proposed system is named AeroSentinel DT. It is deliberately scoped as a research demonstrator for SIH: it consumes simulated or authorized ECU/FADEC-style telemetry, maintains a synchronized virtual engine, detects degradation before static thresholds, estimates likely root cause and severity, and converts subsystem health into an uncertainty-aware mission-completion advisory. It never actuates the engine and must not be presented as flight-certified. 

|**Decision**|**Selected approach**|**Why it wins**|
|---|---|---|
|Twin type|Hybrid grey-box: physics core + learned<br>residuals|Interpretable, data-efficient, and defensible when real fault data<br>are scarce.|
|Runtime split|Edge pre-processing and state<br>estimation; ground-side diagnosis, RUL,<br>replay and model management|Matches bandwidth and compute constraints while preserving<br>low-latency alerts.|
|State synchronization|Unscented Kalman Filter (UKF) with<br>health parameters in the augmented<br>state|Handles nonlinear thermal/fluid behavior and supplies<br>uncertainty for residual normalization.|
|Known-fault diagnosis|CatBoost/XGBoost on physics residual<br>and vibration features with SHAP<br>explanations|Strong tabular baseline, fast inference, and clear feature<br>contribution evidence.|
|Unknown anomaly<br>detection|Condition-specific isolation forest first;<br>compact autoencoder only after baseline|Avoids false alarms caused by altitude, throttle and mission-<br>phase changes.|
|RUL|Particle-filter degradation model with<br>median and 90% interval|Uncertainty is essential for safe mission decisions; a single<br>deterministic number is misleading.|
|Primary validation<br>data|Physics-based synthetic missions and<br>fault injection, supported by public IC-<br>engine/vibration evidence|No public dataset covers the complete MALE-UAV aero-piston<br>PS; claims remain traceable and honest.|
|Front end|Mission control dashboard plus optional<br>3D engine schematic|Puts health, evidence and mission consequences before<br>decorative animation.|



#### **What the team should build first** 

**1.** A healthy mission simulator that reproduces plausible RPM, fuel flow, CHT, EGT, oil, electrical and vibration trends across climb, cruise, endurance and descent. 

**2.** A virtual CAN bus and deterministic replay pipeline so the complete system works without proprietary hardware. 

**3.** Four high-quality degradation scenarios: partial injector restriction, cooling degradation, lubrication degradation, and cylinder misfire. 

**4.** A synchronized twin using an UKF, with observed-versus-expected traces and uncertainty-normalized residuals. 

**5.** One explainable fault classifier and one particle-filter RUL model, both evaluated on unseen mission profiles and fault severities. 

**6.** A live dashboard that shows mission context, engine state, residual evidence, diagnosis, RUL interval, missioncompletion probability and replay. 

PAGE 2 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

###### **DO NOT BUILD THIS** 

Do not submit a CSV uploader connected to an LSTM and a red/green dashboard. Do not claim NASA C- MAPSS is aero-piston validation. Do not hide synthetic data. Do not automate engine control. 

#### **Success definition** 

|**Dimension**|**Submission-ready target**|**Grand Finale target**|
|---|---|---|
|End-to-end system|One-click Docker start; vcan telemetry to<br>dashboard|Edge device or second machine; packet loss and<br>delayed-link demonstration|
|Fault coverage|Four faults implemented deeply; eight represented<br>in the design|Six or more faults demonstrated with compound<br>and sensor-fault cases|
|Detection|Stable anomaly detection before a static safety<br>threshold in controlled tests|Lead-time distribution reported across mission and<br>severity matrix|
|Diagnosis|Macro-F1 target >= 0.85 on synthetic held-out<br>cases; confusion matrix shown|Calibrated probabilities and unknown-fault<br>rejection|
|RUL|Monotonic health trend and interval coverage<br>measured|Mission-aware RUL and completion-risk calibration|
|Twin fidelity|Per-signal MAE/RMSE and residual whiteness<br>reported|Calibrated against an authorized engine log or test-<br>bench subset|
|Latency|1 Hz health inference under 250 ms on laptop-class<br>hardware|Edge pipeline under 100 ms excluding dashboard<br>rendering|
|Pitch|Reproducible live demo plus pre-recorded fallback|Hardware-in-the-loop or real telemetry replay|



_Targets in this table are internal engineering gates, not official DRDO acceptance thresholds._ 

PAGE 3 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **00 How to use this dossier** 

Build guide, design record, validation plan and pitch playbook 

This document is both a technical specification and an execution manual. The first half fixes what to build and why; the second half explains how to implement, validate and pitch it. Replace bracketed placeholders with verified team details before external submission. 

### **Document map** 

|**Part**||**Purpose**|
|---|---|---|
|01|Official problem-statement decomposition||
|02|Research synthesis and design implications||
|03|Product definition, scope and novelty||
|04|System architecture||
|05|Aero-piston engine and mission simulation||
|06|Telemetry, CAN and data engineering||
|07|Twin synchronization and state estimation||
|08|Fault and degradation library||
|09|AI/ML diagnostic pipeline||
|10|RUL and mission reliability||
|11|Data strategy and experiment design||
|12|Technology stack and repository||
|13|Dashboard and operator experience||
|14|End-to-end workflows||
|15|APIs, schemas and configuration||
|16|Implementation plan and team operating model||
|17|Verification and validation||
|18|Safety, security, risks and limitations||
|19|Pitch, live demo and jury Q&A||
|20|SIH submission packaging||
|A-G|Engineering appendices and references||



PAGE 4 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Three review gates** 

|**Gate**|**Question**|**Evidence required**|
|---|---|---|
|G1 - Physics credible|Does healthy behavior respond correctly to<br>altitude, throttle, cooling and mission phase?|Unit tests, reference curves, parameter table and expert<br>review.|
|G2 - PHM credible|Does the system detect and distinguish<br>degradation without learning mission conditions<br>as faults?|Held-out missions, operating-condition normalization,<br>baselines and ablations.|
|G3 - Decision<br>credible|Does the output help a human decide whether<br>to continue, return or maintain?|RUL interval, mission margin, explanation, replay and<br>advisory audit trail.|
|**CHANGE CONTRO**|**L**||
|Record every mate<br>explain not only w     i|rial architecture change in an Architecture<br>hat it built, but why alternatives were reject|Decision Record (ADR). A winning team can<br>i  ed.|



PAGE 5 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **01 Official problem-statement decomposition** Translate every DRDO requirement into a verifiable subsystem 

### **Problem statement** 

SIH26054 asks for an AI-enabled real-time digital twin for health monitoring, fault prediction and performance optimization of aero-piston engines used in Medium-Altitude Long-Endurance UAVs. The official description expects a continuously synchronized virtual representation built from engine sensor data, thermodynamic and performance models, degradation logic and AI/ML. It also names CAN/SocketCAN-style ingestion, edge/cloud/local deployment, RUL, mission simulation, replay, visualization and maintenance advisories. **[R1]** 

###### **INTERPRETATION** 

The sponsor is not asking only for predictive maintenance. It is asking for a digital thread from engine/mission inputs to synchronized virtual state, diagnosis, prognosis and operator action. 

#### **Requirement-to-component traceability** 

|**Official need**|**AeroSentinel subsystem**|**Acceptance evidence**|
|---|---|---|
|Continuous synchronization|Twin Core|UKF update at each telemetry step; twin lag and estimation error metrics|
|Thermodynamic and<br>performance modeling|Physics Simulator|Healthy mission curves and operating-envelope tests|
|ECU/FADEC and CAN<br>integration|Telemetry Gateway|SocketCAN/vcan demo, DBC, timestamp and quality flags|
|RPM, CHT, EGT, oil, fuel,<br>vibration, electrical and<br>injection|Signal Model|Versioned signal dictionary and sampled replay|
|Misfire and injector<br>abnormalities|Fault Library|Parameter injection, signature test and diagnosis evidence|
|Cooling/lubrication<br>degradation|Fault Library + Twin|Estimated health parameter, lead time and RUL|
|Sensor drift/failure|Data Quality + Analytical<br>Redundancy|Bias, stuck, dropout and noisy-sensor test cases|
|Combustion instability,<br>overheating, abnormal<br>vibration|Diagnostics|Residual pattern, vibration features, severity and advisory|
|RUL and trends|Prognostics Service|Median, interval, calibration and mission margin|
|High altitude, hot weather,<br>endurance, rapid throttle|Scenario Engine|Mission matrix and out-of-distribution tests|
|Replay and what-if simulation|Replay Service|Deterministic run ID, fault controls, side-by-side comparison|
|Dashboard and 3D<br>visualization|Operator UI|Health map, evidence, timeline, replay and acknowledgements|
|Hybrid/physics-informed/<br>XAI/edge-ready|Cross-cutting design|ADR, model card, explainability and deployment benchmark|



PAGE 6 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Eight fault families in scope** 

|**Fault family**|**Minimum SIH representation**|**Deep implementation?**|
|---|---|---|
|Cylinder misfire|Intermittent and persistent combustion loss; vibration and speed<br>irregularity|Yes|
|Injector abnormality|Partial restriction, imbalance, stuck-open proxy and timing deviation|Yes - restriction first|
|Cooling degradation|Reduced heat-transfer coefficient or cooling-air effectiveness|Yes|
|Lubrication degradation|Oil pump/leak/friction and viscosity-related pressure loss|Yes|
|Sensor drift/failure|Bias, gain, noise, stuck-at, dropout and delayed update|Yes - analytical redundancy|
|Combustion instability|Cycle-to-cycle efficiency variation and EGT/vibration dispersion|Represent and test|
|Overheating|Thermal exceedance as outcome or independent heat-load fault|Represent and test|
|Abnormal vibration|Order-amplitude growth, imbalance or bearing-like broadband energy|Represent and test|



_The portal text has appeared with the phrase "Coding degradation" in one rendering. Treat this as a likely typographical error for cooling degradation, but confirm the exact sponsor wording during mentor interaction._ 

#### **Inputs, outputs and non-functional needs** 

|**Class**|**Required content**|
|---|---|
|Runtime inputs|Timestamped engine telemetry, mission phase, altitude, ambient temperature/pressure,<br>throttle/load command, fault/maintenance context and data-quality flags.|
|Runtime outputs|Estimated hidden states, expected sensor values, normalized residuals, anomaly score, probable<br>fault, severity, explanation, subsystem health, RUL distribution, mission margin and advisory.|
|Engineering outputs|Scenario definition, configuration snapshot, model version, test report, event log, replay artifact and<br>benchmark report.|
|Performance|Deterministic replay; bounded inference latency; graceful behavior under missing/delayed data;<br>offline/local operation; deployable on modest edge hardware.|
|Assurance|No autonomous actuation, explicit uncertainty, human acknowledgement, auditable evidence and<br>clear separation between simulated and measured data.|



#### **Likely evaluator questions hidden inside the statement** 

- **"Where is the twin?"** Show state synchronization and expected-versus-observed behavior, not merely a classifier. 

- **"Where is the engine physics?"** Show altitude/load/thermal/oil interactions and parameterized fault mechanisms. 

- **"How is it real time?"** Show timestamps, update rate, latency, buffer policy and missing-packet behavior. 

- **"How do you know the diagnosis is correct?"** Show controlled fault injection, confusion matrix, explanations and ablation against threshold alarms. 

- **"How do you validate RUL without fleet failures?"** Show transparent degradation assumptions, uncertainty coverage, synthetic truth and a path to authorized calibration. 

- **"Can this run on a UAV?"** Show edge/ground partition, bandwidth budget, local fail-safe behavior and model footprint. 

PAGE 7 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **02 Research synthesis and design implications** 

What the literature supports - and what it does not 

### **Research questions used** 

- What distinguishes a digital twin from a telemetry dashboard or standalone simulator? 

- Which level of engine physics is credible yet buildable for a hackathon? 

- How should a twin separate genuine degradation from changing altitude, throttle and mission phase? 

- Which methods provide interpretable fault isolation and uncertainty-aware RUL? 

- How should computation be split between the aircraft edge and a ground station? 

- What evidence is possible when the exact MALE-UAV engine dataset is unavailable? 

#### **Evidence synthesis** 

|**Finding**|**What the evidence says**|**Architecture consequence**|**Refs**|
|---|---|---|---|
|Hybrid physics + data|Recent engine digital-twin work uses<br>physical subsystem structure together with<br>learned components or parameter<br>estimation rather than replacing all physics<br>with one network.|Keep a transparent grey-box core; add learned residuals only<br>where they improve measured error.|R5, R6|
|Distributed twin|Aero-engine fleet research supports<br>distributing estimators according to<br>resource, communication and model needs.|Run ingestion, quality, compact state estimation and urgent<br>alerts locally; move heavy analytics and fleet functions to<br>ground.|R7|
|Operating-condition<br>awareness|Aviation piston-engine anomaly research<br>explicitly clusters or conditions on flight<br>phases and working conditions before<br>anomaly scoring.|Mission phase and condition normalization are mandatory;<br>otherwise climb and rapid throttle become false faults.|R8, R9|
|Explainable tree<br>models|Recent aviation piston and aero-engine<br>studies use CatBoost/XGBoost with SHAP<br>for interpretable multi-class diagnosis.|Use explainable boosted trees as the primary known-fault<br>classifier before deep sequence models.|R10, R11|
|Misfire signatures|Experimental Rotax 912 research<br>demonstrates that time, frequency and<br>nonlinear vibration features can distinguish<br>cylinder misfire under different operating<br>conditions.|Simulate order-related vibration and evaluate per-condition<br>features, not only scalar RMS.|R12|
|Particle-filter RUL|Particle filtering remains useful for nonlinear<br>degradation and naturally produces an<br>uncertainty distribution. Recent system-level<br>UAV work evaluates data-driven PF<br>approaches.|Predict a distribution and mission margin; report interval<br>coverage, not only RMSE.|R13, R14|
|XAI for prognosis|Current aircraft-engine prognosis research<br>applies SHAP to expose which features drive<br>RUL predictions.|Show both diagnosis explanation and RUL sensitivity, while<br>warning that explanation is not causal proof.|R15, R16|
|Piston-engine<br>monitoring gap|Much PHM literature centers on turbofans;<br>recent papers explicitly note less attention to<br>aviation piston engines and real-life<br>condition complexity.|Do not transfer turbofan claims directly. Make the piston-<br>engine assumptions and validation gap visible.|R8, R17|
|Oil subsystem twins|Physics/data hybrid work in IC engines<br>shows subsystem-specific digital twins can<br>quantify oil-related behavior.|Model oil as its own health channel with temperature,<br>pressure and degradation parameters rather than a generic<br>anomaly score.|R18|
|Standards and<br>interoperability|FMI supports exchange and co-simulation of<br>dynamic models; SocketCAN provides a<br>standard Linux CAN interface.|Use SocketCAN now; design an FMI boundary for future<br>high-fidelity Modelica co-simulation after the MVP.|R19, R20|



PAGE 8 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **What the papers do not prove** 

###### **EVIDENCE BOUNDARY** 

No paper or public dataset reviewed provides an exact, complete and validated representation of the unspecified DRDO MALE-UAV aero-piston engine, all requested sensors, all eight fault families and missionlevel RUL. AeroSentinel must therefore be presented as a parameterized demonstrator and calibration framework, not as a certified model of a specific engine. 

- A high accuracy number from C-MAPSS does not establish accuracy for a piston engine. 

- A fault classifier trained on injected faults proves internal consistency, not field reliability. 

- SHAP explains model attribution, not physical causality. 

- A visually synchronized 3D model is not evidence of state-estimation accuracy. 

- A digital twin can support performance optimization, but advisory recommendations must remain within verified limits and human control. 

#### **Alternatives considered and rejected for the MVP** 

|**Alternative**|**Why it was tempting**|**Why it is rejected now**|**Revisit when**|
|---|---|---|---|
|Pure<br>LSTM/Transformer|Quick sequence benchmark<br>and familiar tooling|Needs large representative fault data, weak<br>extrapolation, limited engineering traceability|Authorized multi-engine<br>fleet data exists|
|Full CFD/1D<br>commercial engine<br>model|High physical fidelity|Too slow, parameter-intensive and difficult to<br>validate during SIH|Sponsor supplies engine<br>maps and tools|
|End-to-end PINN|Research novelty|Training and identifiability risk; not necessary to<br>prove the core workflow|Healthy grey-box baseline is<br>stable|
|Cloud-only<br>architecture|Easy development|Fails disconnected/degraded-link use cases and<br>raises security concerns|Only for fleet analytics<br>mirror|
|3D-first interface|Strong visual impact|Can consume time without improving diagnosis or<br>evidence|After dashboard and replay<br>are complete|
|Federated learning in<br>MVP|Matches official wish list|No meaningful multi-aircraft data partitions; would<br>become theatre|Several real or realistic<br>nodes exist|



#### **Selected research-to-product hypothesis** 

##### **Core hypothesis** 

```
Given the current mission condition u(t), the healthy physics model predicts y_hat(t) and
uncertainty S(t).
```

```
A degradation process changes hidden health parameters theta_h(t), creating persistent residuals
r(t).
```

```
Condition-aware residual features isolate the fault and estimate its severity.
```

```
A stochastic degradation model propagates theta_h(t) to an end-of-life threshold, yielding
p(RUL).
```

```
The mission engine compares p(RUL) with remaining mission time plus reserve and produces a human
advisory.
```

PAGE 9 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **03 Product definition, scope and novelty** Define exactly what AeroSentinel is before writing code 

### **Product statement** 

AeroSentinel DT is a local-first engine-health decision-support system for a parameterized multi-cylinder sparkignition aero-piston engine. It synchronizes a virtual model with live or replayed telemetry, identifies deviations that cannot be explained by mission conditions, estimates likely degradation and remaining safe operating margin, and lets an operator replay or compare mission scenarios. 

#### **Primary users and decisions** 

|**User**|**Question answered**|**Interface**|
|---|---|---|
|UAV mission<br>operator|Is the current anomaly likely real, how urgent is it, and is<br>mission completion still credible?|Live health panel, mission margin, alert<br>evidence and acknowledgement|
|Maintenance<br>engineer|Which subsystem and sensor evidence support the<br>diagnosis, and what inspection is recommended?|Fault explanation, trends, replay, event bundle<br>and maintenance note|
|Engine/controls<br>engineer|Does the model reproduce healthy behavior and how<br>sensitive is it to parameters?|Twin residuals, parameter estimates, calibration<br>and experiment reports|
|Fleet/PHM analyst|Are patterns recurring across engines, missions or<br>environments?|Post-MVP fleet view, model registry and<br>aggregate health trends|
|SIH evaluator|Is this a genuine, feasible and validated digital twin rather<br>than an AI dashboard?|Traceable demo from CAN packet to advisory<br>and reproducible test evidence|



#### **Scope boundaries** 

|**In scope for SIH**|**Out of scope / prohibited claim**|
|---|---|
|Generic parameterized four-stroke aero-piston model|Exact proprietary DRDO engine identification or certified engine<br>map|
|Live vcan/SocketCAN and recorded-log ingestion|Unapproved connection to an operational ECU/FADEC|
|Detection, diagnosis, severity and advisory|Autonomous throttle, mixture, ignition or maintenance actuation|
|Synthetic degradation truth and public-data subsystem checks|Field reliability or airworthiness certification|
|Local and two-node edge/ground demonstration|Production military cybersecurity accreditation|
|Mission-completion probability under stated assumptions|Guarantee that an aircraft can safely continue a mission|
|Optional 3D schematic for state communication|Claim that the visual mesh is a physical simulation|



#### **Novelty that is worth defending** 

|**Novel element**|**Why it matters**|**Proof in demo**|
|---|---|---|
|Mission-conditioned digital<br>residuals|Separates expected climb/hot-day behavior from<br>degradation|Same throttle step: healthy residual stays<br>bounded; fault residual persists|
|Health-parameter estimation|Gives physical meaning to degradation instead of<br>only a class label|Cooling effectiveness or injector coefficient<br>trends over time|



PAGE 10 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Novel element**|**Why it matters**|**Proof in demo**|
|---|---|---|
|Sensor-fault analytical<br>redundancy|Prevents a drifting sensor from being mistaken<br>for engine failure|Bias a CHT sensor while independent thermal<br>estimates remain consistent|
|Probabilistic mission margin|Turns RUL into an operator-relevant decision<br>with uncertainty|P(RUL > mission remaining + reserve) changes<br>during the fault|
|Evidence-linked explanation|Every advisory links to sensor, residual, model<br>version and scenario|Click alert to inspect traces, SHAP features and<br>event timeline|
|Deterministic replay and<br>what-if branch|Makes results reproducible and useful for<br>training/maintenance|Replay the same run; compare continue-mission<br>versus return scenario|



#### **MVP, Grand Finale and product roadmap** 

|**Capability**|**Submission MVP**|**Grand Finale**|**Post-SIH product**|
|---|---|---|---|
|Physics|0D healthy model with four deep<br>faults|Calibrated parameters and compound<br>faults|Sponsor-specific model/FMU|
|Telemetry|vcan + replay + DBC|Physical CAN adapter or hardware-<br>in-loop|Authorized ECU/FADEC integration|
|Twin|UKF states and health parameters|Residual corrector and stronger<br>uncertainty checks|Digital thread across engine lifecycle|
|Diagnosis|Condition-aware anomaly + boosted-<br>tree classifier|Unknown-fault rejection and sensor<br>isolation|Fleet learning and maintenance<br>feedback|
|RUL|Particle filter on subsystem health|Mission-profile-dependent<br>progression|Validated component degradation<br>models|
|UI|Live dashboard and replay|Two-node deployment and 3D<br>schematic|Fleet and maintenance work-order<br>integration|



#### **Value proposition in one sentence** 

###### **PITCH LINE** 

Threshold systems tell you that a limit has already been crossed. AeroSentinel predicts what the engine should be doing in this mission, detects the deviation early, explains the probable cause, and quantifies whether the remaining mission still fits inside the engine's uncertain health margin. 

PAGE 11 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **04 System architecture** 

A buildable hybrid twin with explicit edge and ground responsibilities 



<!-- Start of picture text -->
AeroSentinel DT - Operational Architecture<br>Edge-first health monitoring with a ground digital twin, explainable diagnostics and mission-aware prognosis<br>UAV / Test Rig Ground Digital Twin Core Operator & Engineering<br>ECU / FADEC Telemetry Gateway Time-Series Store Live Mission View<br>engine sensors DBC decods + ime syne sion + events heaith + confidence<br>auaity fags model provenance<br>cans\elemetrycansD Grey-box Engine Twin State Synchronizer evidenceFault Workbench+ SHAP<br>Edge Agent RU & Advisory<br>auaity + features<br>Sate novelty continue/ RTB / inspect<br>Heattn Analytics Prognostics<br>residual snomty subsystem H+ PE RUL<br>fi case SAP sion reasity<br>event puter Mission Replay<br>Toca cane report + audit val<br>No autonomous engine control in the prototype: recommendations are advisory, traceable and human-authorized.<br><!-- End of picture text -->

_Figure 1. Selected end-to-end architecture: physics, synchronization, diagnostics, prognosis and operator decision support._ 

### **Architectural layers** 

|**Layer**|**Core responsibility**|**Primary modules**|
|---|---|---|
|1. Scenario and plant|Generate or receive mission and engine behavior|Mission profile, atmosphere, piston-engine plant, fault<br>injection|
|2. Telemetry edge|Decode, timestamp, validate and summarize<br>signals|SocketCAN gateway, DBC decoder, quality monitor,<br>vibration feature extractor|
|3. Twin<br>synchronization|Estimate hidden state and expected sensor<br>response|UKF, parameter estimator, model runner, uncertainty<br>propagation|
|4. Health analytics|Detect novelty and isolate known faults|Residual engine, condition model, anomaly detector,<br>classifier, SHAP explainer|
|5. Prognostics|Forecast degradation and quantify mission<br>margin|Health index, particle filter, threshold policy, mission<br>reliability|
|6. Platform services|Persist, replay, version and expose results|TimescaleDB, run registry, replay service, API, model<br>registry|
|7. Operator<br>experience|Communicate state, evidence and decisions|Live dashboard, fault panel, replay, what-if, optional 3D<br>schematic|



#### **Runtime data path** 

**1.** A mission/scenario source publishes control and environmental inputs: throttle, altitude, outside-air temperature, pressure, airspeed/cooling proxy and mission phase. 

PAGE 12 

###### **AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

**2.** The plant simulator or authorized ECU stream produces timestamped sensor frames. The CAN gateway decodes frames against a versioned DBC and assigns quality flags. 

**3.** The UKF advances the physics state using mission inputs, then corrects the state using available measurements. It emits expected measurements, covariance and health-parameter estimates. 

**4.** The residual service computes uncertainty-normalized residuals and windowed statistics within the current operating condition. 

**5.** The anomaly detector decides whether behavior departs from healthy support. The classifier estimates known fault type and severity; the explainer records evidence. 

**6.** The prognostics service updates subsystem health and particles, forecasts end-of-life crossing, and calculates mission-completion probability. 

**7.** The event service applies persistence and safety policy, creates an advisory, and streams all evidence to the UI and replay store. 

#### **Edge-ground deployment choice** 



<!-- Start of picture text -->
Prototype-to-Deployment Topology<br>Prototype / College Lab Grand Finale / HIL Future Defence Deployment<br>JSBSim + custom engine model<br>can / SocketCAN real CAN adapteredge computeror ECU emulator onboardSecure lightweightGCS analyticsinference<br>Docker Compose focal GCS server fleet model registry<br>Laptop or workstation no Internet dependency authorized data governance<br>Portable interface boundary<br>DBC + versioned signal schema + REST/WebSocket<br>API + model manifest + replay package<br><!-- End of picture text -->

_Figure 2. Edge-ground partition selected for a degraded-link-capable demonstrator._ 

|**Runs on edge**|**Runs on ground station**|**Rationale**|
|---|---|---|
|CAN decode, signal quality, buffering|Long-term time-series storage|A link outage must not destroy recent engine<br>context.|
|Vibration window features|Full raw-vibration inspection on events|Continuous raw vibration is bandwidth-heavy.|
|Healthy model + UKF or compact<br>observer|Heavy reprocessing and calibration|Urgent residuals must remain available locally.|
|Persistence-gated anomaly score|Known-fault classification, SHAP, RUL|Diagnosis can tolerate slightly more compute than<br>threshold safety checks.|
|Local advisory cache and health<br>heartbeat|Mission replay, what-if and model<br>registry|Operators need continuity; engineering needs rich<br>history.|



PAGE 13 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Service boundaries** 

|**Service**|**Contract**|
|---|---|
|scenario-service|Mission definitions, environmental profile, fault schedule and deterministic seed.|
|plant-service|Healthy engine model, subsystem states and sensor generation.|
|can-gateway|SocketCAN/vcan adapter, DBC decoding, sequence numbers and quality flags.|
|twin-service|State propagation, UKF update, parameter estimation and expected outputs.|
|feature-service|Residual windows, vibration features, operating-condition and mission-phase features.|
|diagnostics-service|Anomaly score, fault probability, severity, unknown rejection and explanations.|
|prognostics-service|Health-index update, particle forecast, RUL interval and mission margin.|
|event-service|Persistence policy, advisories, acknowledgement and audit records.|
|api-service|REST control plane and WebSocket data plane for the dashboard.|
|ui|Mission overview, engine health, evidence, replay, experiments and admin/configuration.|



#### **Architecture decision records** 

|**ADR**|**Decision**|**Status**|
|---|---|---|
|ADR-001|Use a modular monolith in one repository for the MVP; preserve service interfaces so processes<br>can split later.|Accepted|
|ADR-002|Use SocketCAN/vcan as the canonical live-ingestion demonstration.|Accepted|
|ADR-003|Use an UKF before neural observers for twin synchronization.|Accepted|
|ADR-004|Use boosted trees + SHAP for known faults; deep anomaly models are optional.|Accepted|
|ADR-005|Use particle-filter RUL with explicit assumptions and interval coverage.|Accepted|
|ADR-006|Use FMI/OpenModelica only after the Python physics baseline passes tests.|Deferred|
|ADR-007|No autonomous engine actuation; all outputs advisory and human-acknowledged.|Accepted|



PAGE 14 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **05 Aero-piston engine and mission simulation** 

A transparent 0D plant that is simple enough to build and rich enough to fail credibly 

### **Modeling objective** 

The plant model is not intended to reproduce a classified or proprietary engine. Its purpose is to create internally consistent healthy and degraded behavior across operating conditions, support state estimation, and make fault mechanisms inspectable. Use a generic four-stroke, multi-cylinder, spark-ignition aero-piston engine with all parameters stored in configuration rather than hard-coded. 

###### **ACCURACY PRIORITY** 

Prioritize correct direction, coupling, time response and relative sensitivity before trying to match an unknown absolute engine. Every parameter must have a unit, plausible range, source or calibration note, and uncertainty. 

#### **Model boundary and assumptions** 

|**Area**|**MVP assumption**|**Extension**|
|---|---|---|
|Engine configuration|Generic 4-cylinder, four-stroke, spark-ignition, naturally aspirated<br>or configurable boost factor|Additional cylinder counts and supercharger<br>map|
|Combustion|Cycle-averaged indicated efficiency with per-cylinder multipliers|Crank-angle-resolved combustion or Wiebe<br>function|
|Air path|Quasi-steady volumetric-efficiency relationship|Mean-value intake manifold dynamics|
|Fuel|Commanded equivalence ratio or fuel flow with injector<br>coefficients|Closed-loop mixture and detailed injection<br>dynamics|
|Thermal|First-order per-cylinder CHT/EGT plus oil thermal state|Multi-node head/barrel/exhaust network|
|Lubrication|Pressure from pump effectiveness, speed, leakage and viscosity<br>proxy|Pump map and bearing-clearance model|
|Vibration|Order amplitudes + broadband noise linked to combustion balance|Torsional drivetrain and structural transfer<br>functions|
|Electrical|Alternator output and battery state-of-charge balance|Starter, detailed bus loads and regulator faults|
|Propeller/load|Demand torque from mission/load schedule|Propeller aerodynamic map and airframe<br>coupling|



#### **State, inputs, health parameters and measurements** 

|**Symbol group**|**Recommended contents**|
|---|---|
|Inputs u|Throttle/load command, altitude, outside-air temperature, ambient pressure, airspeed/cooling proxy,<br>mixture or commanded fuel, ignition/injection timing, mission phase.|
|Dynamic states x|RPM or shaft speed, manifold/airflow proxy, torque/power, CHT_i, EGT_i, oil temperature, oil pressure<br>state, battery SOC/voltage, vibration latent/order energy.|
|Health parameters theta_h|Injector flow coefficient_i, combustion efficiency_i, cooling effectiveness_i/global, oil-pump<br>effectiveness, leakage/friction coefficient, vibration imbalance, sensor bias/gain.|
|Measurements y|RPM, CHT_i, EGT_i, oil pressure/temperature, fuel flow, vibration RMS/order features, battery<br>voltage/current, alternator status and timing channels.|



PAGE 15 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Core state-space formulation** 

##### **Twin equations** 

```
x[k+1]       = f(x[k], u[k], theta_h[k], p_engine) + w[k]
theta_h[k+1] = g(theta_h[k], stress[k], fault[k])  + q[k]
y_hat[k]     = h(x[k], u[k], theta_h[k])
y[k]         = y_hat[k] + sensor_bias[k] + v[k]
r[k]         = y[k] - y_hat[k]
z[k]         = r[k] / sqrt(diag(S[k]) + epsilon)
```

Here w, q and v are process, degradation and measurement noise. S is the predicted residual covariance supplied by the estimator. The normalized residual z is preferable to a raw difference because it accounts for changing model and sensor uncertainty. 

#### **Atmosphere and altitude correction** 

##### **Simplified International Standard Atmosphere relationship** 

```
T(h)   = T0 - L*h
p(h)   = p0 * (T(h)/T0)^(g/(R*L))
rho(h) = p(h)/(R*T(h))
rho_ratio = rho(h)/rho0
air_mass_flow ~= C_air * VE(rpm, throttle) * displacement * rpm * rho(h)
```

Use the standard-atmosphere relationship only inside its valid range and allow ambient temperature offsets for hotday scenarios. For a naturally aspirated engine, available air and power generally fall with density; a boosted configuration requires a separate boost/pressure-ratio model. JSBSim FGPiston can provide a useful reference implementation and mission coupling, but all selected parameters must remain explicit and tested. **[R21]** 

#### **Power, fuel and torque** 

##### **Cycle-averaged power path** 

```
fuel_flow_cmd = air_mass_flow / AFR_cmd
fuel_i        = fuel_flow_cmd * injector_coeff_i / sum(injector_coeff)
P_indicated   = sum_i(eta_comb_i * LHV * fuel_i)
P_brake       = eta_mech * P_indicated - P_friction(oil_temp, health, rpm)
torque        = P_brake / max(omega, omega_min)
rpm_dot       = (torque - load_torque) / J_equiv
```

The MVP may use empirically shaped efficiency and volumetric-efficiency maps rather than high-fidelity thermodynamics. Enforce energy and sign sanity: fuel restriction cannot increase total fuel energy; increased friction should reduce brake power and raise heat; high altitude should not increase naturally aspirated power without compensation. 

#### **CHT and EGT dynamics** 

##### **First-order per-cylinder thermal model** 

```
Q_comb_i  = k_comb * fuel_i * eta_comb_i
EGT_eq_i  = f_EGT(fuel_i, AFR_i, timing_i, load, combustion_variability_i)
dEGT_i/dt = (EGT_eq_i - EGT_i) / tau_EGT
Q_cool_i  = h_cool_i * cooling_airflow(airspeed, fan, rho) * (CHT_i - T_amb)
dCHT_i/dt = (alpha_head*Q_comb_i - Q_cool_i - Q_oil_i) / C_head_i
```

Keep EGT faster than CHT. Injector restriction, mixture and timing may move EGT differently depending on assumptions, so document the regime used. Do not teach the classifier that one sign is universally true; train across plausible parameter ranges and use multi-sensor patterns. 

PAGE 16 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Oil and electrical subsystems** 

##### **Simplified lubrication and electrical model** 

```
mu_rel       = viscosity_proxy(oil_temp)
oil_pressure = k_pump * pump_health * rpm * mu_rel - k_leak*leak_coeff - k_loss
dT_oil/dt    = (Q_bearing + Q_piston + Q_head - Q_oil_cool) / C_oil
I_alt        = alternator_map(rpm, alternator_health)
dSOC/dt      = (I_alt - I_load) / battery_capacity
V_bus        = battery_ocv(SOC) - I_batt*R_internal
```

#### **Vibration synthesis** 

##### **Feature-oriented vibration model** 

```
a(t) = sum_n A_n(health, load, rpm) * sin(n*omega*t + phi_n)
     + A_misfire * envelope(cylinder_event, severity)
     + broadband_noise(sigma_vib)
features = {RMS, kurtosis, crest_factor, 0.5x, 1x, 2x, firing_order, band_energy, entropy}
```

The MVP does not need to stream a high-rate accelerometer indefinitely. Generate or ingest short windows, compute physically motivated features, and transmit those features plus event windows. Rotax 912 experimental work supports using frequency and nonlinear vibration properties for cylinder misfire identification. **[R12]** 

#### **Mission scenario library** 

|**Scenario**|**Profile**|**Purpose**|
|---|---|---|
|S01 Nominal endurance|Warm-up -> take-off -> climb -> long cruise -> descent|Baseline thermal stabilization and fuel trend|
|S02 High altitude|Climb to upper test altitude, throttle compensation, sustained<br>loiter|Density, cooling and power sensitivity|
|S03 Hot day|Ambient offset +15 to +25 C with endurance load|Thermal margin and false-alarm resistance|
|S04 Rapid throttle|Repeated ramps/steps at multiple altitudes|Transient estimator behavior and persistence<br>logic|
|S05 Injector degradation|Healthy start; gradual cylinder-2 flow loss|Early detection, isolation and mission margin|
|S06 Cooling degradation|Progressive cooling effectiveness loss during climb/cruise|CHT prediction and thermal RUL|
|S07 Lubrication<br>degradation|Pump effectiveness loss or leakage growth|Oil pressure/temp coupling and advisory|
|S08 Intermittent misfire|Random then persistent cylinder events|Vibration and multi-cylinder evidence|
|S09 Sensor drift|CHT/EGT bias, stuck-at, dropout and delayed frames|Analytical redundancy and data-quality path|
|S10 Compound fault|Hot day plus partial cooling loss and noisy sensor|Robustness and honest uncertainty|



#### **Plant-model verification before ML** 

- **Unit and dimensional checks:** Every equation and configured signal has a unit; energy, pressure and temperature outputs remain finite and bounded. 

- **Monotonicity and sensitivity:** At fixed condition, fuel-flow and power follow configured maps; lower cooling effectiveness raises stabilized CHT, and every selected health parameter creates a measurable pre-threshold signature. 

- **Time-constant checks:** EGT responds faster than CHT; oil temperature is slower; sensor delay can be separated from plant delay. 

- **Mission invariants:** Changing altitude affects density-linked channels even without a fault; the model must not label this as degradation. 

- **Determinism:** The same scenario seed and configuration reproduce the same run and event timestamps. 

PAGE 17 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **06 Telemetry, CAN and data engineering** 

Make every prediction traceable to a timestamped, quality-scored signal 

### **Signal-design principles** 

- Separate raw signal value, engineering unit, timestamp, source, validity and quality reason. 

- Preserve original CAN frame and decoded value for audit and decoder debugging. 

- Never forward-fill a missing critical signal without marking its age and imputed status. 

- Align windows by event time, not UI arrival time. 

- Record mission/scenario/configuration/model versions with every run. 

- Use per-cylinder arrays consistently; avoid CHT1 in one service and cylinder_0 in another. 

#### **Recommended sample rates** 

|**Signal group**|**Native / simulated rate**|**Analytics rate**|**Notes**|
|---|---|---|---|
|RPM, throttle, manifold/load|20-100 Hz|10-20 Hz|Needed for transients and order tracking|
|CHT, EGT|1-10 Hz|1-5 Hz|Thermal dynamics are slower; retain per-<br>cylinder values|
|Oil pressure|10-50 Hz|5-10 Hz|Fast pressure loss should not be downsampled<br>excessively|
|Oil temperature, fuel flow|1-10 Hz|1-5 Hz|Use anti-alias filtering before resampling|
|Battery/alternator|1-10 Hz|1-5 Hz|Detect voltage sag and charging loss|
|Vibration raw|2-20 kHz in short windows|Window features at 2-<br>10 Hz|Store event windows; do not stream<br>continuously in MVP|
|Altitude, OAT, pressure, airspeed|1-20 Hz|1-5 Hz|Mission-context inputs|
|Health/advisory outputs|1-5 Hz|1-5 Hz|Publish only when model state is valid|



_Rates are engineering recommendations for the demonstrator, not asserted properties of a specific ECU/FADEC._ 

#### **Virtual CAN map** 

|**CAN ID**|**Message**|**Rate**|**Payload concept**|
|---|---|---|---|
|0x100|ENGINE_FAST|20 Hz|RPM, throttle, load/manifold proxy, engine state|
|0x110|CHT_BANK|5 Hz|CHT cylinder 1-4, validity bits|
|0x111|EGT_BANK|5 Hz|EGT cylinder 1-4, validity bits|
|0x120|FLUIDS|10 Hz|Oil pressure, oil temperature, fuel flow|
|0x130|ELECTRICAL|5 Hz|Bus voltage/current, battery SOC proxy, alternator status|
|0x140|VIB_FEATURES_A|10 Hz|RMS, kurtosis, crest factor, 1x/2x energy|
|0x141|VIB_FEATURES_B|10 Hz|Firing-order energy, entropy, broadband band energy|
|0x150|TIMING|5 Hz|Injection/ignition timing and cylinder balance proxy|
|0x1F0|MISSION_ENV|5 Hz|Altitude, OAT, pressure, airspeed/cooling proxy, phase|
|0x1F1|DATA_QUALITY|2 Hz|Sequence health, time sync, missing frames, decoder version|



Linux SocketCAN exposes CAN networks through the socket interface and supports virtual CAN interfaces, making it appropriate for a reproducible SIH demonstration without engine hardware. **[R20]** 

PAGE 18 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Data-quality state machine** 

|**Quality**|**Condition**|**Runtime behavior**|
|---|---|---|
|GOOD|Fresh, decoded, within plausible range and sequence valid|Use for state update and analytics|
|SUSPECT|Outlier, timestamp jitter, range edge, or short sequence gap|Down-weight measurement; preserve evidence|
|STALE|Age exceeds signal-specific limit|Do not treat as current; estimator prediction-only|
|MISSING|No frame beyond dropout threshold|Exclude measurement; raise telemetry event if<br>critical|
|INVALID|Decoder/version mismatch, CRC/error flag or impossible<br>value|Reject and log raw frame|
|IMPUTED|Value reconstructed from model or interpolation|Never present as measured; carry source and<br>uncertainty|



#### **Canonical telemetry envelope** 

##### **JSON envelope after DBC decode** 

```
{
  "run_id": "RUN-2026-08-001",
  "event_time_ns": 1787696400123456789,
  "source": "vcan0",
  "message": "CHT_BANK",
  "sequence": 18422,
  "decoder_version": "aerosentinel-dbc-0.3.0",
  "signals": {
    "cht_c1_degC": {"value": 182.4, "quality": "GOOD", "age_ms": 0},
    "cht_c2_degC": {"value": 190.8, "quality": "GOOD", "age_ms": 0}
  }
}
```

#### **Ingestion and storage path** 

**1.** Read CAN frames through python-can or a small Rust/C++ gateway if Python latency becomes insufficient. 

**2.** Decode using a versioned DBC with cantools; attach raw frame, decoder version and sequence metadata. 

**3.** Validate units, ranges, rates and timestamp order. Emit quality events rather than silently cleaning data. 

**4.** Publish decoded frames to an internal typed stream. Use MQTT for a two-node demo or an in-process event bus for the single-laptop MVP. 

**5.** Resample into aligned analytics frames while preserving per-signal age and quality. 

**6.** Write telemetry and model outputs to TimescaleDB/PostgreSQL; write high-rate windows and bulk run artifacts to Parquet. 

**7.** Create an immutable run manifest containing scenario, random seed, engine config, DBC hash, code commit and model versions. 

PAGE 19 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Minimum database entities** 

|**Entity**|**Key fields**|
|---|---|
|runs|run_id, scenario_id, started_at, ended_at, seed, engine_config_hash, code_commit, status|
|telemetry|run_id, event_time, signal_id, value, unit, quality, age_ms, source|
|twin_state|run_id, event_time, state vector, health parameters, covariance summary, model version|
|diagnostics|run_id, event_time, anomaly score, fault probabilities, severity, explanation payload|
|prognostics|run_id, event_time, subsystem, RUL median, lower/upper interval, mission margin, method version|
|events|event_id, run_id, opened_at, closed_at, type, severity, evidence URI, acknowledgement|
|artifacts|run_id, type, URI/path, content hash, metadata|
|models|model_id, type, data version, metrics, checksum, approval status|



#### **Replay requirement** 

###### **DETERMINISTIC REPLAY** 

A replay is valid only when the same run manifest reproduces the same telemetry sequence, model versions, event order and outputs within stated numerical tolerance. This is essential for debugging, jury demonstration and maintenance evidence. 

PAGE 20 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **07 Twin synchronization and state estimation** Turn a simulator into a continuously corrected virtual engine 

### **Why an estimator is necessary** 

A simulator driven by the same throttle command as the real or simulated engine will drift because initial state, parameters, sensor noise and disturbances are imperfect. The digital twin therefore requires an observer that predicts the next state and corrects it when telemetry arrives. The selected MVP observer is an Unscented Kalman Filter because the model is nonlinear and the state dimension can remain moderate. 

#### **Augmented state** 

##### **Recommended UKF state for the MVP** 

```
x_aug = [
  rpm, power, manifold_or_airflow,
  CHT_1..CHT_N, EGT_1..EGT_N,
  oil_temp, oil_pressure_state, battery_SOC,
  injector_coeff_1..N, cooling_eff, pump_eff, friction_coeff,
  selected_sensor_biases
]
```

Do not estimate every parameter simultaneously. Start with observable parameters associated with the four deep faults. Freeze weakly identifiable parameters, apply bounds and slow random-walk dynamics, and test whether estimates recover known injected truth. 

#### **UKF update cycle** 

##### **Runtime pseudocode** 

```
for each aligned telemetry frame k:
    u_k, y_k, quality_k = frame
    ukf.predict(dt, u_k, mission_context)
    valid_idx = select_measurements(quality_k)
    ukf.update(y_k[valid_idx], measurement_model, R[valid_idx])
    y_hat, S = predict_measurements(ukf.state, ukf.covariance, u_k)
    residual = y_k - y_hat
    z = residual / sqrt(diag(S) + eps)
    publish(twin_state, y_hat, z, covariance, health_parameters)
```

#### **Measurement handling policy** 

|**Condition**|**Estimator action**|**Diagnostic action**|
|---|---|---|
|GOOD measurement|Normal update|Use residual and window features|
|SUSPECT measurement|Increase measurement covariance R|Use with caution; add quality feature|
|STALE/MISSING|Prediction-only for that channel|Do not interpret absence as a plant residual|
|INVALID|Reject|Open telemetry/data-quality event|
|Sensor bias suspected|Estimate bounded bias or compare analytical<br>redundancy|Prefer sensor-fault diagnosis over plant-fault<br>diagnosis|
|Estimator inconsistency|Reset from last known checkpoint or widened<br>covariance|Mark all health outputs low confidence|



PAGE 21 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Residual design** 

|**Residual**|**Definition**|**Use**|
|---|---|---|
|Raw residual|y - y_hat|Human-readable engineering difference|
|Normalized innovation|(y - y_hat)/sqrt(S)|Condition and uncertainty-aware anomaly input|
|CUSUM/EWMA|Accumulated or smoothed normalized residual|Early persistent drift detection|
|Cross-cylinder residual|channel_i - robust median(other cylinders)|Cylinder imbalance and sensor fault isolation|
|Energy-balance residual|Observed power/fuel/thermal relation minus<br>expected|Combustion or friction inconsistency|
|Rate residual|Observed derivative minus predicted derivative|Transient fault and sensor lag evidence|



#### **Observability and identifiability tests** 

- **Synthetic truth recovery:** Inject one slowly changing health parameter and verify that the filter estimates it within tolerance without corrupting unrelated parameters. 

- **Input excitation:** Ensure mission profiles include enough throttle, altitude and thermal variation to distinguish parameters; a flat cruise may not identify everything. 

- **Parameter correlation:** Inspect covariance/correlation; do not claim separate cooling and combustion estimates when their effects are indistinguishable. 

- **Sensor removal:** Repeat tests with one channel missing to understand which faults remain observable. 

- **Bias confusion:** Inject sensor bias and plant degradation separately and together; verify analytical redundancy reduces misclassification. 

- **Filter consistency:** Use normalized innovation squared and coverage checks to tune process and measurement noise. 

#### **Estimator health outputs** 

|**Output**|**Meaning**|**UI treatment**|
|---|---|---|
|twin_sync_score|Aggregate normalized innovation and freshness measure|Visible status: synchronized / degraded<br>/ invalid|
|state_confidence|Covariance-derived confidence summary|Tooltip and uncertainty bands|
|parameter_confidence|Uncertainty for each estimated health parameter|Do not show severity as certain when<br>broad|
|data_coverage|Fraction of expected critical signals currently valid|Separate from engine health|
|filter_mode|normal, prediction-only, recovering, invalid|Audit and alert suppression policy|
|model_mismatch_flag|Persistent multi-channel residual not explained by known<br>faults|Unknown anomaly / model review, not<br>forced classification|



PAGE 22 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **08 Fault and degradation library** 

Mechanisms, signatures, injections and acceptance tests 

### **Fault-library design** 

Every injected fault must be a versioned, parameterized mechanism - not an arbitrary offset added to a sensor. A fault definition contains onset time, progression shape, maximum severity, affected physical parameters, optional sensor effects, recoverability, end-of-life threshold and ground-truth label. 

##### **Fault-definition contract** 

```
fault = {
  id, family, affected_component, onset_s,
  progression: step | ramp | exponential | intermittent,
  severity_0, severity_max, rate, random_seed,
  affected_parameters, expected_signature,
  maintenance_action, end_of_life_rule
}
```

#### **Fault-mechanism and signature matrix** 

|**Fault**|**Injected mechanism**|**Expected multi-sensor signature**|**Evidence**|**Depth**|
|---|---|---|---|---|
|Partial injector<br>restriction|injector_coeff_i decreases|Cylinder fuel/thermal imbalance, power loss, residual<br>pattern; EGT direction depends on modeled mixture<br>regime|Fuel, EGT_i, CHT_i,<br>power/RPM, vibration|Deep|
|Stuck-open/leak proxy|injector_coeff_i or fuel delivery<br>increases|Rich-running proxy, fuel-flow increase, cylinder thermal<br>change, roughness|Fuel, EGT_i, CHT_i,<br>vibration|Represent|
|Cooling degradation|cooling_eff_i/global decreases|CHT rises beyond mission-conditioned expectation;<br>slower cooling after load reduction|CHT_i, OAT,<br>airspeed/cooling, load|Deep|
|Lubrication<br>degradation|pump_eff decreases,<br>leakage/friction increases|Oil pressure falls, oil temperature/friction rises, power<br>efficiency decreases|Oil P/T, power/fuel,<br>vibration|Deep|
|Cylinder misfire|eta_comb_i intermittent or<br>persistent loss|RPM irregularity, firing-order vibration, power loss,<br>cylinder thermal divergence|RPM, vibration, EGT_i,<br>CHT_i|Deep|
|Combustion instability|cycle efficiency variance<br>increases|Variance, entropy and spectral spreading without full<br>misfire|Vibration, RPM, EGT<br>variation|Represent|
|Overheating|excess heat load or cooling<br>collapse|CHT/oil thermal margin consumed; may be secondary<br>consequence|CHT, oil T, OAT, load|Represent|
|Abnormal vibration|order/broadband amplitude<br>growth|Growing RMS, kurtosis, crest factor or selected bands|Vibration, RPM/load|Represent|
|Sensor bias/gain|measurement transform changes|One channel disagrees with model and peer channels;<br>plant remains coherent|Affected sensor +<br>redundant estimates|Deep|
|Sensor stuck/dropout|constant or absent measurement|Freshness, derivative and sequence evidence dominate|Data-quality metadata|Deep|



#### **Deep fault 1 - partial injector restriction** 

##### **Mechanism** 

```
injector_coeff_i(t) = 1 - severity(t)
fuel_i(t) = fuel_cmd_i(t) * injector_coeff_i(t)
severity(t) = clip(rate * max(0, t - onset), 0, severity_max)
```

- **Detection hypothesis:** per-cylinder thermal residuals and balance features drift before total RPM or safety thresholds. 

PAGE 23 

###### **AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

- **Isolation hypothesis:** the affected cylinder shows a coherent EGT/CHT/firing-order pattern while other cylinders track the twin. 

- **Severity target:** recover injector coefficient within an uncertainty band rather than only classifying "injector fault". 

- **What-if:** compare current mission completion under present progression versus return-to-base load profile. 

#### **Deep fault 2 - cooling degradation** 

##### **Mechanism** 

```
h_cool_i(t) = h_cool_nominal_i * (1 - severity(t))
Q_cool_i(t) = h_cool_i(t) * cooling_airflow(t) * (CHT_i - T_amb)
```

- **Detection hypothesis:** mission-conditioned CHT residual remains positive and increases under load, while EGT/fuel evidence may remain broadly normal. 

- **Isolation hypothesis:** a sensor-bias test should not reproduce the predicted cooling and post-load decay behavior across related channels. 

- **RUL definition:** time until a configured thermal limit is reached under a stated future mission/load profile. 

- **Stress dependence:** degradation consequences accelerate in hot-day, high-load and reduced-cooling conditions. 

#### **Deep fault 3 - lubrication degradation** 

##### **Mechanism** 

```
pump_eff(t) = pump_eff_0 * (1 - severity_pump(t))
leak_coeff(t) = leak_0 * (1 + severity_leak(t))
friction_coeff(t) = friction_0 * (1 + severity_friction(t))
```

- **Detection hypothesis:** oil pressure residual, oil temperature slope and fuel-to-power efficiency provide earlier evidence than one threshold. 

- **Isolation hypothesis:** pump loss and sensor bias are distinguished using temperature, RPM dependency and independent model estimates. 

- **RUL definition:** time until minimum pressure, maximum oil temperature or friction-related performance limit is crossed. 

- **Advisory:** recommend inspection category and mission-load reduction; never command an engine change. 

#### **Deep fault 4 - cylinder misfire** 

##### **Mechanism** 

```
eta_comb_i(t) = eta_nominal_i * (1 - severity * event_mask(t))
event_mask(t) ~ Bernoulli(p_misfire) for intermittent mode
A_firing_order(t) += k_vib * severity * event_mask(t)
```

- **Detection hypothesis:** vibration/order features and crank-speed irregularity react immediately, while thermal channels evolve more slowly. 

- **Isolation hypothesis:** cylinder-specific EGT/CHT and firing-event features identify the affected cylinder. 

- **Severity:** use event probability, power loss and vibration response, not only a classifier probability. 

- **Research support:** experimental Rotax 912 work demonstrates misfire identification using linear and nonlinear frequency-component properties under different operating conditions. 

#### **Fault progression functions** 

|**Progression**|**Equation concept**|**Use**|
|---|---|---|
|Step|s(t)=s_max for t>=t0|Abrupt sensor failure or hard misfire|
|Linear ramp|s(t)=clip(k(t-t0),0,s_max)|Injector blockage or cooling loss demonstration|



PAGE 24 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Progression**|**Equation concept**|**Use**|
|---|---|---|
|Exponential|s(t)=s_max(1-exp(-k(t-t0)))|Saturating degradation|
|Stress-driven|ds/dt=k0*exp(alpha*stress(t))|Thermal or lubrication damage under mission load|
|Intermittent|event probability or duty cycle rises with time|Misfire/combustion instability|
|Compound|two mechanisms with separated onsets|Robustness and ambiguity testing|



#### **Fault acceptance template** 

|**Question**|**Required evidence**|
|---|---|
|Is the mechanism physical?|Equation/parameter path and expert-reviewed rationale|
|Is the signature plausible?|Expected direction and timing across multiple signals|
|Can it be detected early?|Detection lead time relative to a static threshold or end-of-life rule|
|Can it be isolated?|Confusion matrix and distinction from sensor/mission confounders|
|Can severity be estimated?|Parameter or severity error against synthetic truth|
|Can RUL be evaluated?|Known progression truth, interval coverage and mission-profile sensitivity|
|Can it be replayed?|Scenario/config seed reproduces identical mechanism and events|



PAGE 25 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **09 AI/ML diagnostic pipeline** 

Condition-aware, explainable and modest enough to validate 



<!-- Start of picture text -->
Condition-Aware Health Analytics Pipeline<br>ansscare:mission Content> redep Residual4 Detects Diagnose. Prognose7 save.<br>fight phase+ physics in vormatzed resets | known + smknown | tou probably nu anton Human rendae<br>GuardrailB unknown anomalies remain “unclassified until evidence supports known fault<br><!-- End of picture text -->

_Figure 3. Diagnostic and prognostic analytics pipeline._ 

### **Pipeline order** 

###### **NON-NEGOTIABLE ORDER** 

Determine operating condition -> synchronize twin -> compute residuals -> detect anomaly -> classify known fault -> estimate severity -> forecast RUL. Feeding raw mixed-condition telemetry directly to a classifier invites false confidence. 

#### **Feature families** 

|**Family**|**Examples**|
|---|---|
|Mission/condition|Altitude, density ratio, OAT, pressure, airspeed/cooling proxy, phase, throttle/load, rates of change|
|Raw engineering|RPM, per-cylinder CHT/EGT, oil P/T, fuel flow, electrical, timing and vibration features|
|Twin residual|Raw and normalized residuals, innovation energy, cross-cylinder residuals, residual derivatives|
|Window statistics|Mean, std, slope, EWMA, CUSUM, min/max, quantiles, persistence and missingness|
|Vibration|RMS, peak-to-peak, kurtosis, crest factor, entropy, 0.5x/1x/2x/firing-order/band energy|
|Efficiency/physics|Fuel-to-power proxy, thermal response ratio, oil-pressure-versus-RPM relationship, energy-balance<br>residual|
|Estimator|Estimated health parameters, covariance, twin-sync score, innovation consistency|
|Data quality|Age, dropout rate, invalid count, imputation flag, sequence jitter and time-sync status|



PAGE 26 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Operating-condition model** 

Use known mission phase when available. Otherwise derive a compact condition label from throttle/load, altitude/density, RPM and rates. A transparent rule-based phase classifier is sufficient for the MVP; K-means or Gaussian mixtures can be evaluated as an auxiliary grouping. Recent piston-engine anomaly work uses clustering guided by flight phase to manage multi-condition data. **[R8] [R9]** 

|**Condition**|**Example rule**|
|---|---|
|Warm-up/idle|Low load and stable low RPM after start|
|Take-off/high power|High throttle/load, positive climb transition|
|Climb|Positive altitude rate with sustained load|
|Cruise/loiter|Stable altitude and moderate load|
|Rapid transient|Large throttle or RPM derivative|
|Descent/low power|Negative altitude rate and reduced load|
|Unknown/OOD|Outside calibrated operating envelope or inconsistent inputs|



#### **Stage A - deterministic health rules** 

- Plausibility and hard safety limits remain independent of ML. 

- Persistence rules suppress one-sample spikes but retain rapid critical events. 

- Rules provide a baseline and fallback when the twin or ML is invalid. 

- Never present a hard-limit event as an ML discovery. 

#### **Stage B - novelty/anomaly detector** 

|**Model**|**Role**|**Recommendation**|
|---|---|---|
|Robust<br>z-score/EWMA/CUSUM|Transparent residual drift baseline|Mandatory|
|Isolation Forest|Fast multivariate novelty on condition-specific<br>features|Primary MVP unsupervised model|
|One-Class SVM|Alternative for compact data|Benchmark only; tuning sensitive|
|Compact autoencoder|Nonlinear healthy manifold|Grand Finale option after baseline; condition-<br>specific or conditioned|
|Sequence autoencoder/TCN|Temporal healthy reconstruction|Only with enough mission diversity and leakage-<br>safe evaluation|



#### **Stage C - known-fault classification** 

Use CatBoost or XGBoost on engineered residual and condition features. These models handle nonlinear tabular relationships, train quickly, run efficiently and support SHAP explanations. Recent 2026 work specifically reports Optuna-CatBoost-SHAP for multi-class aviation piston-engine diagnosis, while broader aero-engine work uses explainable boosted trees with multi-source features. **[R10] [R11]** 

|**Output**|**Policy**|
|---|---|
|Fault class|Healthy, injector, cooling, lubrication, misfire, sensor, combustion, overheating/vibration, unknown|
|Probability|Calibrate with temperature scaling or isotonic regression on validation data|
|Unknown rejection|If anomaly is high but maximum known-class probability is low or pattern is OOD, return unknown|



PAGE 27 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Output**|**Policy**|
|---|---|
|Severity|Separate regressor/parameter estimate; do not treat class probability as severity|
|Explanation|Top positive/negative features, linked traces and expected physical pattern|
|Confidence status|Valid only when twin sync and data coverage gates pass|



#### **Explainability design** 

|**Explanation layer**|**What it answers**|**Caution**|
|---|---|---|
|Physics residual|Which measurement deviated from expected<br>behavior?|Depends on model adequacy|
|Health parameter|Which physical effectiveness coefficient<br>changed?|May be weakly identifiable|
|SHAP local attribution|Which input features moved this model output?|Attribution is not causation|
|Counterfactual|What minimal feature/condition change would<br>lower the score?|Must respect physical feasibility|
|Timeline evidence|Did the signature persist and progress?|Window selection affects appearance|
|Model card|Where was the model trained and where should<br>it not be used?|Must be kept current|



#### **Training and evaluation protocol** 

**1.** Generate a versioned scenario matrix across engine parameters, mission profiles, environments, fault severities and random seeds. 

**2.** Split by complete mission/scenario group, not random rows, to prevent adjacent-window leakage. 

**3.** Hold out at least one altitude/load combination and one engine-parameter variant for generalization tests. 

**4.** Fit scalers and condition models only on training data. 

**5.** Tune on validation missions; touch the test set only after architecture and thresholds are frozen. 

**6.** Evaluate rules, raw-feature ML, residual-feature ML and the full hybrid model to prove each layer adds value. 

**7.** Calibrate probabilities and define an unknown-rejection threshold. 

**8.** Export a model card, training manifest, feature schema and checksum with every approved model. 

#### **Metrics** 

|**Task**|**Primary metrics**|**Required slice**|
|---|---|---|
|Anomaly detection|AUROC, AUPRC, false alarms/hour, detection lead<br>time|By mission phase, environment and severity|
|Fault classification|Macro-F1, balanced accuracy, per-class recall,<br>confusion matrix|Known faults, sensor faults and unknown|
|Calibration|Brier score, expected calibration error, reliability<br>diagram|All classes and high-confidence subset|
|Severity estimation|MAE/RMSE and coverage if interval produced|By fault family and condition|
|Explanation stability|Top-feature agreement under small perturbations|Representative events|
|Runtime|Latency p50/p95, CPU, memory and model size|Laptop and planned edge target|



PAGE 28 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Baseline ladder** 

|**Baseline**|**Purpose**|
|---|---|
|B0 Static thresholds|Prove whether the hybrid system provides earlier, more contextual warning|
|B1 Raw-signal rules|Measure benefit of mission context|
|B2 Raw-feature CatBoost|Measure benefit of the digital twin residuals|
|B3 Residual rules only|Measure benefit of multivariate ML|
|B4 Residual CatBoost<br>without condition|Measure benefit of condition awareness|
|B5 Full hybrid|Selected solution: condition + twin + anomaly + diagnosis + RUL|



PAGE 29 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **10 RUL and mission reliability** 

Forecast a distribution, not a decorative countdown 

### **RUL definition** 

Remaining useful life is defined per degradation mechanism and end-of-life rule under an assumed future mission profile. It is not a universal property of the engine. The UI must always show the subsystem, failure threshold, assumed future load/environment and uncertainty interval associated with an RUL estimate. 

###### **REQUIRED LABEL** 

Display: "Estimated time to configured limit under current/selected mission profile" - not "engine will fail in 42 minutes." 

#### **Subsystem health indices** 

|**Subsystem**|**Example health variable**|**End-of-life rule**|
|---|---|---|
|Injector/cylinder balance|Estimated injector coefficient or imbalance index|Coefficient below configured<br>controllability/performance limit|
|Cooling|Estimated cooling effectiveness and thermal margin|Predicted CHT reaches configured limit with<br>persistence|
|Lubrication|Pump effectiveness/leak/friction health and oil<br>margin|Oil pressure below or oil temperature above<br>configured limit|
|Misfire/combustion|Misfire probability and power-loss index|Sustained event rate or performance/safety<br>limit|
|Vibration|Order/band health index|Configured vibration severity or growth limit|
|Electrical|Charging/battery health index|Bus voltage/SOC cannot support mission<br>reserve|



#### **Particle-filter formulation** 

##### **RUL particle filter** 

```
health[k+1] = health[k] - degradation_rate(stress[k], health[k]) * dt + process_noise
observation[k] = health_estimate_from_twin[k] + measurement_noise
For each particle j:
  propagate health_j and rate_j under selected future mission
  weight by current observation likelihood
  normalize and resample when effective sample size is low
  simulate forward until health_j crosses its end-of-life threshold
RUL distribution = {crossing_time_j - current_time}
```

Particle-filter methods are appropriate when degradation is nonlinear and uncertainty matters. Recent system-level work also evaluates data-driven particle filtering on a UAV simulation dataset, while established prognostic literature applies particle filters to nonlinear remaining-life estimation. **[R13] [R14]** 

#### **Mission-completion probability** 

##### **Decision transformation** 

PAGE 30 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

```
required_time = mission_time_remaining + reserve_time
P_complete = P(RUL > required_time | current evidence, selected mission profile)
mission_margin = RUL_quantile_10 - required_time
```

Use a conservative quantile such as the 10th percentile for the displayed margin, subject to mentor review. A high median RUL with a wide lower tail should not be presented as reassuring. 

#### **Advisory policy example** 

|**Level**|**Example logic**|**Operator text**|
|---|---|---|
|INFO|Anomaly below alert threshold; mild trend only|Monitor: residual trend detected; no mission impact<br>estimated|
|CAUTION|Persistent anomaly; known fault probability and evidence<br>moderate|Inspect trend; consider reduced load and<br>maintenance review after mission|
|WARNING|High-confidence degradation; conservative mission margin small|Return/shorten mission should be evaluated by<br>authorized operator|
|CRITICAL|Hard safety limit or conservative margin negative|Immediate operator attention; follow approved<br>emergency procedure|
|UNKNOWN|High anomaly with low known-fault confidence|Behavior outside validated model; do not rely on<br>automated diagnosis|



_The demonstrator only recommends/communicates. Actual operational response must follow approved procedures and sponsor policy._ 

#### **RUL validation** 

|**Metric**|**Why**|
|---|---|
|MAE/RMSE of point estimate|Basic numerical error against synthetic crossing truth|
|Prediction interval coverage|Whether stated uncertainty contains truth at the claimed frequency|
|Interval width/sharpness|Avoid trivially wide intervals|
|Alpha-lambda or early-prediction<br>behavior|Assess usefulness over the degradation timeline|
|Monotonicity/trendability|Health estimate should generally evolve consistently under monotonic faults|
|Prognostic horizon|How early the estimate becomes acceptably accurate|
|Mission-decision Brier score|Calibration of completion probability|
|Profile sensitivity|RUL should change logically under more or less demanding future missions|



#### **RUL failure modes** 

- Fault not isolated: provide subsystem-agnostic margin or withhold RUL rather than forcing one mechanism. 

- Health parameter uncertainty too wide: show insufficient evidence and request more observation. 

- Future mission unknown: provide a scenario range, not one number. 

- Abrupt faults: RUL may be near zero or not meaningful; use direct safety logic. 

- Model mismatch/OOD: suppress confident RUL and label the result unvalidated. 

- Sensor degradation: update RUL only after resolving or marginalizing the sensor fault. 

PAGE 31 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **11 Data strategy and experiment design** 

Build evidence without pretending synthetic data are operational truth 



<!-- Start of picture text -->
Evidence Ladder for a Data-Scarce Defence Engine Problem<br>Future cfibration,TierHIL,4 -model Rig / authorizedadaptation ECUand datadeployment dvidence.<br>Tier 3 - Public turbofan PHM benchmarks<br>Use C-MAPSS | N-CMAPSS only to test RUL code and evaluation practice, never as piston validation.<br>Tier 2 - Public piston / IC-engine evidence<br>be for individual signatures: CHT/EGT trajectories, misfire vibration, load-conditioned fault<br>Tier 1 - Physics missions (primary integration truth)<br>Healthy + faultinjected aero-piston simulations; every parameter and onset is known<br>Every chart and metric must carry a provenance tag: SIM | PUB-PISTON | PUB-TURBOFAN | HIL/RIG | REAL-AUTH<br><!-- End of picture text -->

_Figure 4. Three-tier evidence strategy for a data-scarce aero-piston problem._ 

### **The data reality** 

No reviewed public dataset covers the complete problem: a MALE-UAV aero-piston engine, the requested multidomain sensors, eight fault families, realistic missions and ground-truth RUL. The defensible approach is an evidence ladder that separates simulation development, subsystem validation and any future authorized calibration. 

#### **Three-tier evidence ladder** 

|**Tier**|**Data**|**What it can prove**|**What it cannot prove**|
|---|---|---|---|
|T1 - Physics synthetic|AeroSentinel plant, mission profiles<br>and controlled fault truth|End-to-end correctness, controlled<br>sensitivity, algorithm comparison, RUL<br>truth and reproducibility|Field accuracy for a specific<br>engine|
|T2 - Public<br>subsystem/analogue|Aviation piston vibration/misfire<br>studies or accessible IC-engine<br>signals; public documentation and<br>maps|Feature plausibility, pipeline portability<br>and selected subsystem behavior|Complete engine-twin<br>performance|
|T3 - Authorized real<br>data|Sponsor/mentor-approved ECU,<br>test-bench or flight log subset|Calibration, domain-gap measurement<br>and external validity within the provided<br>envelope|Use outside authorized<br>operating envelope without<br>further validation|



PAGE 32 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Use of NASA C-MAPSS** 

###### **CORRECT USE** 

NASA C-MAPSS simulates a large commercial turbofan engine and is not direct aero-piston validation. It may be used only as a secondary benchmark to test generic RUL code, experiment tracking or explainability, with the domain mismatch stated prominently. 

NASA describes C-MAPSS as a simulation of a large commercial turbofan and its degradation datasets are built around turbofan operating conditions and component degradation. Do not map its sensor names or failure modes to piston-engine CHT, EGT, oil and misfire behavior. **[R22]** 

#### **Synthetic design of experiments** 

|**Factor**|**Recommended levels**|
|---|---|
|Engine parameter set|At least 5-10 Latin-hypercube variants for nominal efficiency, thermal constants, cooling, friction and<br>sensor noise|
|Mission profile|Endurance, high altitude, hot day, rapid throttle, loiter and descent combinations|
|Ambient|Altitude bands, ISA deviations, pressure/density and cooling-air proxy|
|Fault family|Healthy plus four deep faults; sensor faults and representative remaining families|
|Onset|Early, mid-mission and late; onset hidden from algorithms|
|Progression|Step, ramp, exponential, intermittent and stress-driven|
|Severity|Several maximum levels, including subtle cases that do not reach hard thresholds|
|Noise/quality|Sensor noise, bias, dropout, jitter, delayed frames and packet loss|
|Seed|Multiple seeds per cell for stochastic vibration and intermittent events|



#### **Minimum experiment matrix** 

|**Set**|**Purpose**|**Example size**|
|---|---|---|
|Healthy train|Learn condition-specific normal support|6 engine variants x 6 missions x 4<br>environments x 3 seeds = 432 runs|
|Fault train|Train known-fault classifier and severity models|4 faults x 4 severities x 4 onsets x 4 missions<br>x 3 seeds = 768 runs|
|Validation|Tune thresholds and hyperparameters on held-out combinations|At least 20% grouped by complete run|
|Test-ID|Unseen seeds and mission schedules within calibrated envelope|100-200 runs|
|Test-OOD condition|Held-out altitude/hot-day/rapid-transient conditions|50-100 runs|
|Test-engine variant|Entire parameter variants excluded from training|2 or more variants|
|Unknown fault|Fault mechanism excluded from classifier training|At least 2 families|
|Compound/sensor|Plant fault + sensor fault or environmental stress|50+ runs|



_Run counts are starting targets and can be scaled to compute. Grouped split integrity is more important than maximizing rows._ 

#### **Leakage controls** 

- Split by run/scenario/engine variant, never by randomly shuffling overlapping windows. 

- Do not let scenario ID, fault ID, random seed or future values become model inputs. 

- Fit normalization only on training healthy data for anomaly models. 

- Create windows after split or ensure all windows from a run stay in one partition. 

PAGE 33 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

- Freeze the test manifest before final model selection. 

- Keep a blind demonstration scenario whose fault onset and type are revealed only after the run. 

#### **Data versioning** 

##### **Dataset identity** 

```
dataset_version = hash(
  engine_config_schema, engine_parameter_sets,
  scenario_definitions, fault_definitions,
  simulator_commit, random_seed_manifest,
  signal_schema, resampling_config
)
```

|**Artifact**|**Recommended format**|
|---|---|
|Run manifest|JSON/YAML with hashes and seed|
|Aligned analytics frame|Parquet partitioned by dataset/run|
|Raw CAN capture|candump log or binary capture plus DBC hash|
|High-rate vibration event|Parquet/NumPy plus sample rate and calibration metadata|
|Labels/ground truth|Separate immutable event table; onset, progression and severity|
|Model training manifest|YAML/JSON with feature schema, splits, hyperparameters and metrics|
|Experiment report|Markdown/HTML/PDF generated from saved metrics, not screenshots alone|



#### **How to incorporate authorized data later** 

**1.** Create a data-use record: owner, authorization, classification/sensitivity, allowed storage and allowed outputs. 

**2.** Map source fields to the canonical signal dictionary without overwriting raw names/units. 

**3.** Run data-quality profiling before fitting any model. 

**4.** Evaluate the healthy simulator and estimator on real healthy segments; quantify residual/domain gap. 

**5.** Calibrate a small subset of physical parameters within bounded priors. 

**6.** Test the existing detector without retraining to measure transportability. 

**7.** Only then fine-tune residual models or thresholds using strict train/test separation. 

**8.** Document every claim that changed because of real-data evidence. 

PAGE 34 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **12 Technology stack and repository** 

Choose boring, interoperable components that the team can finish 

### **Selected stack** 

|**Layer**|**Choice**|**Reason**|
|---|---|---|
|Language|Python 3.12|Physics, estimation, ML, APIs and rapid research iteration|
|Numerics|NumPy, SciPy, pandas/Polars|Equations, filters, feature windows and analysis|
|Flight/engine reference|JSBSim FGPiston|Optional mission/engine reference and later coupling; not required<br>for first healthy model|
|State estimation|Custom/SciPy UKF or FilterPy-style<br>implementation|Transparent nonlinear observer with covariance|
|ML|scikit-learn, CatBoost or XGBoost, SHAP;<br>PyTorch optional|Strong tabular baselines first; deep models only when justified|
|CAN|SocketCAN/vcan, python-can,<br>cantools/DBC|Officially aligned reproducible ECU-style ingestion|
|API|FastAPI, Pydantic, SQLAlchemy|Typed control plane and model contracts|
|Streaming|In-process typed bus for MVP; MQTT for<br>two-node demo|Avoid infrastructure overhead; preserve deployment path|
|Database|PostgreSQL + TimescaleDB extension|Telemetry, events, runs and queries in one stack|
|Bulk artifacts|Parquet; MinIO/S3-compatible store later|Efficient run and window storage|
|Frontend|Next.js/React, TypeScript, ECharts, React<br>Three Fiber optional|Fast operator UI, strong charts and controlled 3D|
|Packaging|Docker Compose, Makefile, environment<br>files|One-command demo and reproducible services|
|Testing/CI|pytest, Ruff, mypy/pyright, Playwright,<br>GitHub Actions|Unit, contract, integration and UI smoke tests|
|Interoperability later|FMI/FMU and OpenModelica|Swap higher-fidelity plant models without rewriting platform|



The Functional Mock-up Interface is a standard for exchanging and co-simulating dynamic models. Treat it as an interface boundary for future Modelica or sponsor models; do not block the SIH MVP on FMU tooling. **[R19]** 

#### **Repository structure** 

**Recommended monorepo** 

PAGE 35 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|`aerosentinel-dt/`||
|---|---|
|`apps/`<br>||
|`api/`<br>|`# FastAPI control plane and WebSocket`<br>|
|`dashboard/`<br>|`# Next.js operator UI`|
|`services/`<br>||
|`scenario/`|`# mission/scenario definitions`|
|`plant/`|`# healthy physics and sensor generation`|
|`telemetry/`<br>|`# SocketCAN, DBC, quality and alignment`<br>|
|`twin/`|`# UKF, expected signals and residuals`|
|`diagnostics/`<br>|`# anomaly, classifier, XAI`<br>|
|`prognostics/`<br>|`# health index, PF RUL, mission margin`<br>|
|`events/`<br>|`# persistence, advisory, acknowledgement`|
|`packages/`<br>||
|`schemas/`<br>|`# Pydantic/domain contracts`<br>|
|`engine_models/`|`# reusable equations and parameters`|
|`features/`|`# window and vibration features`|
|`evaluation/`<br>|`# metrics, plots and reports`|
|`configs/`<br>||
|`engines/ missions/ fa`|`ults/ dbc/ models/ policies/`|
|`data/`|`# local ignored data; manifests only in git`|
|`experiments/`|`# tracked configs and generated reports`|
|`tests/`|`# unit, contract, integration, scenarios`|
|`infra/`|`# compose, database, MQTT, edge profile`|
|`docs/`<br>|`# ADRs, model cards, evidence, pitch`<br>|
|`Makefile  compose.yaml`|`pyproject.toml  README.md`|



#### **One-command developer workflow** 

##### **Make targets** 

|`make bootstrap          # create env, install deps, initialize database`|
|---|
|`make vcan-up            # create vcan0 (Linux/WSL2 or documented alternative)`|
|`make demo               # start database, API, simulator, analytics and UI`|
|`make scenario ID=S05    # run deterministic injector-degradation mission`|
|`make test               # unit + contract + integration tests`|
|`make evaluate DATA=v1   # build frozen experiment report`|
|`make evidence           # export demo logs, metrics, screenshots and manifest`|



#### **Configuration-first design** 

|**Config**|**Contains**|
|---|---|
|engine.yaml|Cylinder count, displacement, RPM/power limits, efficiencies, maps, thermal constants,<br>oil/electrical parameters and priors|
|mission.yaml|Timeline or phase rules, altitude/OAT/pressure, throttle/load, airspeed/cooling and reserve policy|
|fault.yaml|Mechanism, onset, progression, affected parameters, severity, threshold and truth labels|
|signals.yaml / DBC|Signal names, units, scale, range, rate, freshness and CAN encoding|
|estimator.yaml|State list, covariance, bounds, update rates and reset policy|
|models.yaml|Feature schema, model IDs, thresholds, calibration and unknown rejection|
|advisory.yaml|Persistence, severity mapping, mission-margin policy and human messages|



#### **Alternatives and tradeoffs** 

|**Choice**|**Alternative**|**Decision rule**|
|---|---|---|
|TimescaleDB|InfluxDB|Use PostgreSQL ecosystem and relational event/run metadata; Influx is<br>acceptable if team already knows it.|



PAGE 36 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Choice**|**Alternative**|**Decision rule**|
|---|---|---|
|MQTT|Kafka/Redpanda|MQTT is sufficient for a two-node demonstrator; Kafka is unnecessary<br>overhead.|
|CatBoost/XGBoost|Deep temporal network|Use deep sequence models only if grouped tests prove material benefit.|
|UKF|EKF/particle state<br>filter/neural observer|UKF balances nonlinear behavior, implementation effort and<br>explainability.|
|Python plant|Modelica/Simulink|Start in Python; integrate an FMU only after the platform works.|
|2D dashboard first|Full 3D engine|Health evidence has priority; add 3D as a linked visual layer, not the<br>analytical core.|



#### **Deployment profiles** 

|**Profile**|**Components**|**Use**|
|---|---|---|
|P0 Laptop MVP|All services in Docker Compose; vcan and browser|Development, internal selection and<br>reliable fallback demo|
|P1 Two-node|Edge process on laptop/Raspberry Pi/Jetson-like device; ground<br>stack on second machine|Demonstrate degraded link and local<br>anomaly continuity|
|P2 Replay-only|Recorded CAN/log stream with full analytics|Guaranteed presentation fallback|
|P3 Future HIL|CAN adapter + approved ECU/test simulator + ground station|Sponsor-guided validation only|



PAGE 37 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **13 Dashboard and operator experience** 

Design for evidence, uncertainty and action - not visual noise 



<!-- Start of picture text -->
AeroSentinel DT MISSION 021 | ENDURANCE | 18,000 f HEALTH 82 / 100<br>Engine state Observed vs expected EGT - Cylinder 2<br>RPM 2360 Event timeline<br>FuelPowerOiP 38.24171% Uhbar 12:10121212.14anomalyresidualfur C2  stablerankedonset<br>12115 RUL downgraded<br>12:16 preter ACK<br>Cylinder thermal<br>1182726Qaisinte1m/mec Fault evidence Mission context<br>Gi 181/724 oT€oT C2 spread resicunt ——— Atitude 18.000aTThvotelac72%<br>wet power mismatch — jtivntriysd<br>Yonder vation —<br>Current advisory<br>LIKELY.Confidence:injector084 restriction C2 RUL distribution and mission reserve<br>RULPSO: 3.60 ! Actions<br>Mission completion: 0.67 i {Compare scenarios |<br>d {Open evidence |<br>: {Repiay 1 { Export report}<br><!-- End of picture text -->

_Figure 5. Recommended live mission dashboard wireframe._ 

### **Information hierarchy** 

**1.** Connection and twin validity: telemetry freshness, sync score, model status and mission phase. 

**2.** Decision summary: current advisory, probable fault, confidence, severity, RUL interval and mission margin. 

**3.** Evidence: observed-versus-expected traces, residuals, per-cylinder comparison and top explanatory features. 

**4.** Trend and progression: fault parameter, anomaly persistence, health index and projected threshold crossing. 

**5.** Action and audit: acknowledgement, replay, what-if mission branch, report export and event bundle. 

#### **Primary screens** 

|**Screen**|**Must contain**|
|---|---|
|Mission overview|Map/mission timeline if available, phase, environment, engine summary, current events and completion<br>margin|
|Engine health|Per-cylinder CHT/EGT, oil, fuel, electrical, vibration and twin expected bands|
|Fault evidence|Diagnosis probabilities, unknown status, SHAP/local evidence, residual heat map and signature checklist|
|RUL and mission|Median/interval, end-of-life rule, assumed future mission, margin and scenario comparison|
|Replay/what-if|Scrubber, event markers, speed, fault truth toggle for evaluator mode, branch mission and side-by-side<br>outputs|
|Experiments|Model and dataset version, confusion matrix, calibration, lead-time plots and latency|
|System status|CAN rate, packet loss, data quality, edge/ground link, services, model checksum and logs|



PAGE 38 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Visual rules** 

- **Do not encode engine health only with color.** Use icon/text/severity, values and patterns; account for colorvision deficiency. 

- **Always distinguish measured, estimated and imputed data.** Use line style, legend and tooltips. 

- **Show uncertainty.** Expected sensor band and RUL interval must remain visible, not hidden behind a single score. 

- **Avoid alert floods.** Group symptoms under one evolving event; display supporting evidence and persistence. 

- **Use engineering units.** Every chart axis and KPI has a unit and timestamp. 

- **Keep evaluator mode separate.** Ground-truth fault controls and injected-fault label are visible only in simulation/replay mode, not operator mode. 

#### **Optional 3D schematic** 

A simple 3D engine schematic may color cylinders, cooling, oil and electrical subsystems by estimated state. It should link to real evidence: clicking cylinder 2 opens its CHT/EGT residuals, injector coefficient and vibration signature. Do not spend time on mechanically exact geometry or claim that animation is the digital twin. 

#### **Alert card specification** 

|**Field**|**Example**|
|---|---|
|Title|Probable cylinder-2 injector restriction|
|Status|WARNING - persistent for 48 s|
|Confidence|0.86 calibrated probability; known-fault gate passed|
|Severity|Estimated injector coefficient 0.82 +/- 0.05|
|Evidence|C2 EGT residual, C2 CHT balance, fuel/power residual, firing-order vibration|
|RUL|38 min median; 90% interval 24-61 min under current loiter profile|
|Mission margin|10th-percentile margin: -4 min after 15-min reserve|
|Recommended response|Authorized operator should evaluate return/mission shortening; inspect injector/fuel path|
|Validity|Twin synchronized; 94% critical signal coverage; model v0.7.2|
|Actions|Acknowledge, inspect evidence, branch mission, replay, export event|



PAGE 39 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **14 End-to-end workflows** 

From scenario definition to evidence-backed operator advisory 

### **Workflow A - healthy mission calibration** 

**1.** Select an engine parameter set and nominal mission with no injected fault. 

**2.** Run the plant and record raw CAN, decoded telemetry, true hidden state and configuration manifest. 

**3.** Verify physical sanity and signal units before estimator tuning. 

**4.** Initialize the UKF with bounded parameter priors and run synchronization. 

**5.** Tune process/measurement covariance using training missions only. 

**6.** Check innovation distributions, state coverage, residual trends and parameter drift. 

**7.** Store the approved healthy residual feature dataset by operating condition. 

**8.** Freeze a calibration report and model/configuration checksum. 

#### **Workflow B - fault scenario generation** 

**1.** Choose fault family, onset, progression, maximum severity, mission and environment from a versioned experiment manifest. 

**2.** Inject the mechanism into a health parameter or physical equation - never only into a displayed sensor. 

**3.** Generate telemetry while preserving hidden truth in a separate evaluator-only table. 

**4.** Run the twin without access to fault identity or future progression. 

**5.** Calculate detection time, threshold-crossing time, diagnosis and parameter-estimation error. 

**6.** Propagate health particles under the selected future mission and record RUL truth. 

**7.** Export an event bundle: manifest, telemetry, truth, outputs, metrics, plots and logs. 

#### **Workflow C - live runtime** 

##### **Runtime critical path** 

```
CAN/telemetry -> quality gate -> aligned frame -> UKF prediction/update
```

```
              -> expected signals + normalized residuals
```

- `-> condition-aware anomaly -> known/unknown diagnosis` 

- `-> severity/health update -> particle-filter RUL` 

- `-> persistence and policy -> event/advisory -> UI + audit` 

|**Failure in pipeline**|**Graceful behavior**|
|---|---|
|CAN link lost|Continue local buffer and prediction-only state for bounded time; mark coverage and<br>suppress unsupported diagnosis|
|Single sensor missing|Estimator omits measurement; analytical redundancy continues if observable|
|Twin diverges|Mark twin invalid; fall back to independent hard limits and telemetry display|
|ML service unavailable|Continue rules/residual indicators; do not cache stale classification as current|
|RUL unavailable|Show diagnosis and health trend; state why prognosis is withheld|
|Ground link lost|Edge retains recent data and local alert; synchronize events after link recovery|
|Database unavailable|Write bounded local spool and preserve run/event identity|
|UI unavailable|Analytics continues; logs and API health remain inspectable|



PAGE 40 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Workflow D - model training and approval** 

**1.** Select an immutable dataset and split manifest. 

**2.** Run feature generation with a versioned schema and no access to test truth during tuning. 

**3.** Train baselines and candidate models; save metrics by mission, fault, severity and engine variant. 

**4.** Calibrate probabilities and select unknown-rejection/persistence thresholds on validation data. 

**5.** Run robustness, leakage, latency, missing-data and OOD tests. 

**6.** Create a model card with intended use, data, limits, metrics, feature list and checksum. 

**7.** Require technical lead and validation owner approval before setting status=approved. 

**8.** Deploy by model ID; retain rollback to the previous approved version. 

#### **Workflow E - maintenance evidence/replay** 

**1.** Open an event and inspect the exact telemetry, quality, twin state, residual and model version. 

**2.** Replay at 1x or accelerated speed with the same run manifest. 

**3.** Compare the event against a healthy counterfactual under the same mission inputs. 

**4.** Branch a future mission: continue, reduce load, return or alternate environment. 

**5.** Compare RUL distribution and conservative mission margin for each branch. 

**6.** Export an evidence package and human-authored maintenance note; never auto-close the event based only on model output. 

#### **Workflow F - mentor/sponsor calibration** 

|**Session**|**Questions to resolve**|**Artifact to update**|
|---|---|---|
|Engine-domain review|Architecture, engine type, sensor ranges, plausible couplings<br>and fault definitions|engine.yaml, signal dictionary, fault<br>library|
|Controls/PHM review|Observer states, covariance, observability, RUL thresholds and<br>mission policy|estimator.yaml, prognostics design|
|Data-security review|What data can be collected, stored, exported and shown?|data-use record, deployment policy|
|Operator review|Which alert information is actionable and how should<br>uncertainty be phrased?|dashboard, advisory.yaml|
|Final evidence review|Which claims are supported, assumed or future work?|pitch, report and limitations register|



PAGE 41 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **15 APIs, schemas and configuration** 

Concrete contracts so six people can build one system 

### **REST control plane** 

|**Method and path**|**Purpose**|**Important fields**|
|---|---|---|
|POST /api/v1/runs|Create a deterministic run|scenario_id, engine_config_id, seed, mode|
|POST /api/v1/runs/{id}/start|Start simulator/live ingestion|source, speed, deployment_profile|
|POST /api/v1/runs/{id}/stop|Stop and finalize manifest|reason, operator|
|POST /api/v1/runs/{id}/faults|Inject fault in evaluator mode|fault_id, onset/progression override|
|GET /api/v1/runs/{id}|Run state and manifest|versions, services, timing|
|GET /api/v1/runs/{id}/events|Events and advisories|severity, evidence, acknowledgement|
|POST /api/v1/events/{id}/ack|Human acknowledgement|user, note, timestamp|
|POST /api/v1/runs/{id}/branch|Create what-if future mission|mission_profile, reserve, start_time|
|GET /api/v1/models|Approved models and cards|type, version, metrics, checksum|
|GET /api/v1/health|Platform readiness|service, CAN, DB, model and twin status|



#### **WebSocket streams** 

|**Channel**|**Payload**|
|---|---|
|/ws/runs/{id}/telemetry|Aligned engineering signals and quality summaries; rate-limited for UI|
|/ws/runs/{id}/twin|Expected signals, state, health parameters, covariance and sync status|
|/ws/runs/{id}/diagnostics|Anomaly, probabilities, severity, explanations and validity gates|
|/ws/runs/{id}/prognostics|RUL quantiles, mission margin, completion probability and assumptions|
|/ws/runs/{id}/events|Open/update/close/ack event messages|
|/ws/system|Service/link/decoder/model health|



#### **Internal MQTT topic plan for two-node demo** 

##### **Topic namespace** 

```
aerosentinel/{aircraft_id}/telemetry/decoded
aerosentinel/{aircraft_id}/telemetry/quality
aerosentinel/{aircraft_id}/twin/state
aerosentinel/{aircraft_id}/twin/residuals
aerosentinel/{aircraft_id}/health/anomaly
aerosentinel/{aircraft_id}/health/events
aerosentinel/{aircraft_id}/edge/heartbeat
aerosentinel/control/{aircraft_id}/scenario   # simulation mode only
```

Use TLS/authentication where the demo environment supports it, but do not spend the core build window creating a custom security protocol. Make simulation-control topics impossible to route to any real actuation interface. 

PAGE 42 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Twin-state contract** 

##### **Example twin output** 

```
{
  "run_id": "RUN-2026-08-001",
  "event_time_ns": 1787696400123456789,
  "model_id": "greybox-0.5.0",
  "estimator_id": "ukf-0.4.1",
  "mode": "NORMAL",
  "sync_score": 0.93,
  "data_coverage": 0.96,
  "states": {"power_kw": 66.2, "oil_temp_degC": 98.4},
  "health": {"injector_c2": 0.82, "cooling_eff": 0.97},
  "expected": {"cht_c2_degC": 183.1, "egt_c2_degC": 712.0},
  "uncertainty": {"injector_c2_std": 0.045},
  "validity": {"diagnostics_allowed": true, "rul_allowed": true}
}
```

#### **Diagnostic event contract** 

##### **Example event output** 

```
{
  "event_id": "EVT-0142",
  "status": "OPEN",
  "severity": "WARNING",
  "fault": {"class": "INJECTOR_RESTRICTION_C2", "probability": 0.86},
  "unknown_score": 0.12,
  "estimated_severity": {"injector_coeff": 0.82, "interval": [0.77, 0.87]},
  "evidence": ["z_egt_c2", "z_cht_c2", "fuel_power_residual", "vib_firing_order"],
  "rul": {"p10_min": 24, "median_min": 38, "p90_min": 61},
  "mission": {"remaining_min": 13, "reserve_min": 15, "p_complete": 0.42},
  "advisory": "Authorized operator should evaluate mission shortening or return.",
  "model_versions": {"classifier": "catboost-0.7.2", "rul": "pf-0.4.0"}
}
```

#### **Engine configuration example** 

##### **Illustrative YAML - values must be reviewed; do not claim they represent the target engine** 

```
engine_id: generic_4cyl_v1
cycle: four_stroke
ignition: spark
cylinders: 4
displacement_l: 1.35
rpm: {idle: 1400, continuous: 5200, maximum: 5800}
power_kw: {continuous: 68, maximum: 74}
thermal:
  cht_tau_s: [95, 105]
  egt_tau_s: [2.5, 5.0]
  cooling_eff_prior: {mean: 1.0, std: 0.05, bounds: [0.55, 1.15]}
lubrication:
  oil_capacity_l: 3.0
  pump_eff_prior: {mean: 1.0, std: 0.04, bounds: [0.5, 1.1]}
safety_limits: PLACEHOLDER_REQUIRES_DOMAIN_REVIEW
```

#### **Schema governance** 

- Version all public contracts using semantic versioning and reject incompatible decoder/model combinations. 

- Store unit with schema, not only in chart labels. 

- Use enumerations for quality, mission phase, fault family and estimator mode. 

- Generate Pydantic/TypeScript types from one canonical schema where practical. 

- Add contract tests between telemetry, twin, analytics and UI. 

- Never rename a signal silently after a model has been trained; create a migration and feature-schema version. 

PAGE 43 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **16 Implementation plan and team operating model** 

A deadline-driven build sequence that protects the critical path 



<!-- Start of picture text -->
Submission Build Plan - 26 Aug to 20 Sep 2026 ! in :<br> requromers oo} HfsaHreeH<br>H<br>H1<br>H<br>HH<br>H<br>H1<br>H<br>HH<br>H<br>H1<br>1<br>Rule: freeze the architecture early; spend the last five days on pro<br><!-- End of picture text -->

_Figure 6. Recommended execution timeline from 26 August to the SIH submission deadline._ 

### **Schedule assumptions** 

The plan starts on 26 August 2026 and works backward from the official SIH idea-submission deadline of 20 September 2026. Keep an internal freeze by 15 September so the team has several days for evidence, mentor review, PDF refinement and contingency. **[R2]** 

#### **Critical path** 

|**Dates**|**Work package**|**Exit evidence**|
|---|---|---|
|26-28 Aug|Requirements freeze, signal dictionary, engine assumptions,<br>mentor outreach, UI wireframe|Traceability matrix, engine/fault questions and<br>agreed MVP|
|29 Aug-2 Sep|Healthy plant + mission/atmosphere + deterministic run<br>manifests|Healthy S01-S04 scenarios, tests and sanity plots|
|30 Aug-5 Sep|vcan/DBC gateway, alignment, quality and storage|CAN replay into database and live chart|
|2-8 Sep|Four fault mechanisms and truth labels|Fault acceptance sheets and reproducible runs|
|5-11 Sep|UKF synchronization, residual engine and condition model|Observed/expected plots, sync metrics and held-out<br>healthy tests|
|8-14 Sep|Anomaly, fault classifier, XAI, PF RUL and mission margin|Frozen evaluation report with baselines|
|9-15 Sep|Dashboard, replay, what-if, event bundle and one-command<br>demo|Complete live story plus fallback replay|
|13-18 Sep|Ablations, robustness, mentor validation, pitch and six-slide<br>PDF|Evidence folder and reviewed claims|
|15 Sep|Internal feature freeze|Only bug, evidence and presentation changes<br>afterward|
|19 Sep|Submission package freeze|Final PDF, backup, repository tag and demo video|
|20 Sep|Official deadline|Submission receipt verified|



PAGE 44 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Recommended six-person team** 

|**Role**|**Owns**|**Minimum capability**|
|---|---|---|
|Technical lead / integrator|Architecture, contracts, critical path, final demo and claims|Systems thinking, Python/backend, integration<br>discipline|
|Engine/physics lead|Plant model, parameters, faults and domain review|IC engine/thermodynamics; recruit<br>mechanical/aerospace member or mentor|
|PHM/ML lead|Features, anomaly, diagnosis, calibration and experiments|Time-series ML, grouped evaluation, XAI|
|Estimator/prognostics lead|UKF, health parameters, PF RUL and uncertainty|Controls, state estimation or numerical methods|
|Data/edge lead|SocketCAN, DBC, quality, storage and deployment|Linux, streaming, databases and Docker|
|Frontend/pitch lead|Dashboard, replay UX, evidence visuals, slides and<br>narration|React/data visualization and communication|



#### **RACI for major artifacts** 

|**Artifact**|**Responsible**|**Accountable**|**Consulted**|
|---|---|---|---|
|Engine equations/config|Physics lead|Technical lead|Mechanical/aerospace mentor|
|CAN/data contracts|Data/edge lead|Technical lead|Physics + frontend|
|UKF/twin sync|Estimator lead|Technical lead|Physics + ML|
|Fault dataset|Physics + ML|Technical lead|Validation owner/mentor|
|Diagnostic models|ML lead|Technical lead|Estimator + physics|
|RUL/mission policy|Estimator lead|Technical lead|Physics + operator mentor|
|Dashboard/replay|Frontend lead|Technical lead|All module owners|
|Validation report|ML lead|Technical lead|Independent teammate/mentor|
|SIH deck/pitch|Frontend/pitch lead|Team leader|All owners|



#### **Daily operating rhythm** 

- **09:00 - 15 minute stand-up:** Yesterday evidence, today measurable exit, blocker and owner. 

- **13:00 - integration checkpoint:** Merge only when contract tests and one representative scenario pass. 

- **19:00 - evidence checkpoint:** Save plot/metric/log for completed work; screenshots alone do not count. 

- **20:00 - risk review:** Update top five risks, deadline impact and mitigation. 

- **Every second day - end-to-end demo:** Run from vcan/scenario through dashboard to prevent late integration collapse. 

- **Twice before submission - hostile review:** One teammate/mentor acts as evaluator and challenges every technical claim. 

#### **Definition of done** 

|**Work item is done only when...**|
|---|
|Code is committed, formatted and covered by an appropriate test.|



Inputs, outputs, units and failure behavior match the schema. A deterministic scenario demonstrates the behavior. 

A metric or acceptance assertion is saved in an evidence report. 

PAGE 45 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

**Work item is done only when...** 

The dashboard or API fails gracefully when the component is unavailable. 

Documentation and known limitations are updated. 

Another teammate can run it from a clean setup. 

#### **Scope-cut order when behind schedule** 

**1.** Cut photorealistic 3D and decorative animation. 

**2.** Cut federated learning, cloud fleet analytics and multi-aircraft views. 

**3.** Cut deep sequence models; keep rules, UKF residuals and boosted trees. 

**4.** Cut FMI/Modelica integration; retain the tested Python plant. 

**5.** Reduce represented faults but keep four deep mechanisms and document the rest. 

**6.** Never cut deterministic replay, data quality, physical traceability, baselines or honest limitations. 

PAGE 46 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **17 Verification and validation** 

Prove the chain from physics to mission decision 

### **Validation philosophy** 

Validation is layered because no single accuracy number can establish that the system works. First verify the equations and software; then validate healthy behavior; then validate injected fault sensitivity; then evaluate diagnostic and prognostic performance; finally test whether the integrated system remains safe and understandable under missing data and model mismatch. 

#### **V-model evidence ladder** 

|**Level**|**Question**|**Evidence**|
|---|---|---|
|L0 Requirements|Did every official need become a testable<br>requirement?|Traceability matrix and reviewed acceptance criteria|
|L1 Unit/equation|Are functions dimensionally and numerically correct?|Unit tests, bounds, reference calculations and invariants|
|L2 Subsystem|Do thermal, oil, vibration and electrical models<br>behave plausibly?|Parameter sweeps, response curves and domain review|
|L3 Twin|Does the observer track hidden states and<br>uncertainty?|State error, innovation tests, coverage and fault-truth<br>recovery|
|L4 Diagnostic|Are anomalies detected and faults isolated on held-<br>out runs?|Lead time, false alarms, macro-F1, calibration and unknown<br>rejection|
|L5 Prognostic|Are RUL distribution and mission probability<br>calibrated?|RUL error, interval coverage, sharpness and Brier score|
|L6 Integrated|Does the complete system survive realistic failures<br>and replay exactly?|End-to-end tests, latency, packet loss, restart and<br>deterministic evidence|
|L7 External|Does authorized data support transfer to a real<br>engine envelope?|Future sponsor/mentor calibration report|



#### **Twin-fidelity tests** 

|**Test**|**Metric**|**Pass concept**|
|---|---|---|
|Healthy held-out mission|MAE/RMSE by signal and phase|Within predeclared engineering tolerance; no<br>persistent bias|
|State confidence|Coverage of truth by state intervals|Close to nominal coverage on synthetic truth|
|Innovation consistency|Normalized innovation squared / residual<br>distribution|No systematic phase-dependent drift after calibration|
|Transient response|Lag and overshoot after throttle step|Stable, bounded and within configured response<br>tolerance|
|Parameter recovery|Error for injected injector/cooling/pump<br>health|Tracks trend and interval covers truth often enough|
|Missing sensor|Change in error and confidence|Uncertainty increases; system does not silently<br>appear equally certain|
|OOD mission|Sync/model-mismatch behavior|Flags reduced validity rather than confident<br>normal/fault output|



PAGE 47 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Fault-detection tests** 

|**Test dimension**|**Slices**|
|---|---|
|Fault|All four deep faults, sensor faults, at least two unknown families|
|Severity|Subtle/no-threshold, moderate and near-limit|
|Onset|Warm-up, climb, cruise and late mission|
|Progression|Step, ramp, exponential and intermittent|
|Environment|Nominal, high altitude and hot day|
|Engine variability|Held-out parameter sets|
|Data quality|Dropout, jitter, sensor bias/noise and delayed link|
|Compound|Fault plus environmental stress; fault plus sensor fault|



#### **Acceptance metrics table** 

|**Capability**|**MVP evidence target**|**Do not game it by**|
|---|---|---|
|False alarms|Report false alarms per mission hour on healthy test<br>missions|Using only clean training-like missions|
|Lead time|Distribution before static threshold or configured limit|Choosing the threshold after seeing test runs|
|Classification|Macro-F1 and per-class recall on grouped held-out runs|Reporting accuracy on imbalanced windows|
|Unknown rejection|AUROC/AUPR for known vs excluded fault mechanisms|Treating unknown as another trained class|
|Calibration|Reliability diagram and ECE/Brier score|Showing raw softmax probabilities as confidence|
|RUL|Error, interval coverage and width over prediction horizon|Only evaluating near failure|
|Mission decision|Brier score/confusion for completion event under selected<br>profiles|Using ground-truth fault label in the decision<br>model|
|Latency|p50/p95 end-to-end from aligned frame to UI message|Measuring only model.predict()|
|Replay|Output hash/numerical tolerance across repeated run|Ignoring model/config version drift|



#### **Ablation plan** 

|**Comparison**|**Question answered**|
|---|---|
|Static limits vs hybrid|Does the system warn earlier without unacceptable false alarms?|
|Raw features vs twin residuals|Does the physics layer improve generalization and diagnosis?|
|No condition model vs condition-aware|Does mission conditioning reduce false alarms across phases?|
|No quality features vs quality-aware|Does the system distinguish bad telemetry from bad engine behavior?|
|Point RUL vs PF interval|Does uncertainty improve mission decision calibration?|
|Classifier without SHAP/evidence vs full UI|Can evaluators and engineers understand why the alert fired?|
|One engine variant vs held-out variants|Does performance survive parameter variation?|



#### **Robustness and chaos tests** 

- Drop 1%, 5% and burst segments of CAN frames. 

- Delay one signal group and introduce clock skew. 

PAGE 48 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

- Restart analytics or database during a mission and verify recovery/audit behavior. 

- Inject a sensor value outside plausible range and a decoder-version mismatch. 

- Create a mission outside the calibrated altitude/load envelope. 

- Run an excluded compound fault and ensure the classifier can return unknown. 

- Throttle ground-link bandwidth and verify the edge alert continues. 

- Run the fallback replay after disconnecting the live simulator. 

#### **Evidence folder structure** 

**Recommended evidence package** 

```
evidence/SIH26054_v1/
  00_manifest.json
  01_requirements_traceability.pdf
  02_physics_verification/
  03_twin_fidelity/
  04_fault_detection/
  05_rul_calibration/
  06_latency_resilience/
  07_demo_runs/
  08_model_cards/
  09_claims_and_limitations.md
  10_reproduction_instructions.md
```

PAGE 49 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **18 Safety, security, risks and limitations** 

A credible defence project makes uncertainty and control boundaries explicit 

### **Safety design principles** 

|**Principle**|**Implementation**|
|---|---|
|Advisory only|No command path from UI/analytics to throttle, mixture, ignition, injection or engine controller|
|Independent hard limits|Basic safety/telemetry rules remain separate from ML and available when twin is invalid|
|Validity gating|Diagnosis/RUL outputs suppressed or marked invalid when sync, coverage or OOD gates fail|
|Human acknowledgement|Warnings require operator acknowledgement and preserve note/time/user in audit|
|Uncertainty visible|RUL interval, model status and data quality displayed with the decision|
|Fail informative|When a subsystem fails, communicate what is unavailable and why instead of freezing stale values|
|Replayable decisions|Every event links to inputs, model/config versions and evidence|
|No certification claim|All documents and UI state that the prototype is a research demonstrator|



#### **Threat model for the demonstrator** 

|**Threat**|**Control**|
|---|---|
|Spoofed/replayed telemetry|Sequence/timestamp checks, run identity, source authentication where available and anomaly in<br>data quality|
|Configuration tampering|Checksums, read-only approved configs, signed release artifact if feasible|
|Model substitution|Model registry, checksum, approval state and runtime model ID|
|Unauthorized fault injection|Simulation/evaluator mode only; role separation and explicit banner|
|Sensitive data leakage|Local-first deployment, access control, encrypted storage/transport and export allowlist|
|Denial of service/link loss|Bounded edge buffer, local critical rule path and ground resynchronization|
|Malicious dashboard action|No actuation endpoint; authenticated acknowledgement and audit|
|Dependency compromise|Pinned dependencies, software bill of materials and vulnerability scan before final release|



#### **Technical risk register** 

|**Risk**|**Likelihood / impact**|**Mitigation**|**Trigger to cut/change**|
|---|---|---|---|
|No real piston-engine data|High / High|Transparent synthetic ladder, mentor review, subsystem<br>evidence and calibration interface|Never claim field accuracy|
|Physics model too weak|Medium / High|Prioritize four coupled subsystems, tests and residual<br>analysis|Cut advanced ML; improve model<br>first|
|UKF parameters<br>unidentifiable|Medium / High|Estimate fewer bounded health parameters; excitation<br>tests|Use separate health estimators or<br>freeze parameter|
|False alarms across mission<br>phases|High / High|Condition model, normalized residuals, persistence and<br>held-out mission tests|Do not deploy classifier until<br>healthy false alarms acceptable|
|RUL looks arbitrary|High / High|Mechanism-specific thresholds, particle truth, interval<br>calibration and sensitivity|Withhold RUL for unsupported<br>faults|



PAGE 50 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Risk**|**Likelihood / impact**|**Mitigation**|**Trigger to cut/change**|
|---|---|---|---|
|Integration delay|High / High|Modular monolith, daily end-to-end run, stable schemas|Cut 3D/federation/Modelica|
|Demo network failure|Medium / High|Local Compose mode and deterministic replay fallback|Switch to replay immediately|
|Overclaiming military<br>readiness|Medium / High|Claims register, mentor review and visible limitations|Remove unsupported wording|
|Team lacks engine expertise|High / High|Recruit mechanical/aerospace member and faculty<br>mentor now|Reduce engine-specific claims;<br>strengthen generic framework|
|UI hides evidence|Medium / Medium|Evidence-first wireframe and operator review|Remove decorative components|



#### **Known limitations for the final report** 

- The target engine geometry, maps, control laws and approved operating limits are not public and are not inferred. 

- Synthetic fault progression is a hypothesis used for algorithm development; field degradation rates require sponsor data. 

- Vibration transfer paths and structural resonances are simplified. 

- The MVP does not establish airworthiness, reliability or operational safety. 

- The advisory policy is illustrative and must be replaced by approved procedures. 

- The ML models are valid only inside the tested feature, mission and engine-parameter envelope. 

- Fault interactions may create ambiguity that requires an unknown or multi-hypothesis output. 

- A successful replay demo proves software reproducibility, not engine certification. 

#### **Claims register** 

|**Claim type**|**Allowed wording**|**Avoid**|
|---|---|---|
|Implemented|"The prototype detects injected cooling degradation in held-out<br>simulated missions..."|"The system detects real UAV cooling<br>failures"|
|Research-supported|"Condition-aware anomaly modeling is supported by recent<br>aviation piston-engine research..."|"The paper proves our architecture is optimal"|
|Planned|"The FMI boundary allows future integration of sponsor models..."|"The system integrates all engine models"|
|Measured|"p95 inference latency was X ms on hardware Y..."|"Real-time" without<br>rate/hardware/measurement|
|Assumed|"Under the selected progression and future mission assumptions..."|RUL number without assumptions|



PAGE 51 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **19 Pitch, live demo and jury Q&A** 

Make the evaluator see the technical difference in the first minute 



<!-- Start of picture text -->
Winning Live Demonstration - One Fault, Complete Evidence Chain<br>highHeaithyaiitudemissionendurancayinder-2injectctor fautrestrictoBGTICHTinponer verges| residual beforeDetectsatc| earlyImRaprobabiltyExplain+ |SHAP + paraded + edictmission compiiontinue, AdviseATS or Inspec] compare tvesnoldReplay vs tin<br>The jury sees the same event from physics, sensors, Al evidence, uncertainty, mission consequence and maintenance action.<br><!-- End of picture text -->

_Figure 7. Live demo choreography: healthy synchronization to explainable mission advisory._ 

### **Pitch objective** 

The pitch must make one contrast unforgettable: a threshold alarm reacts after a sensor limit is crossed; AeroSentinel models the expected engine response under the current mission and can detect a persistent deviation earlier, explain the likely mechanism and quantify the remaining mission margin. Every visual should support that claim. 

#### **90-second opening script** 

###### **OPENING** 

A MALE UAV may remain airborne for many hours while altitude, temperature and load continuously change. A fixed alarm cannot tell whether a rising cylinder-head temperature is expected from a hot climb, caused by a drifting sensor, or evidence of cooling degradation. AeroSentinel maintains a synchronized virtual engine that predicts what each channel should read in the current mission. When reality persistently diverges, it identifies the probable fault, estimates its severity, and forecasts an uncertainty-aware mission margin. We will now inject a cylinder fault into a healthy high-altitude mission and show the complete chain from virtual CAN telemetry to an explainable operator advisory. 

#### **Ten-minute live-demo choreography** 

|**Time**|**Action**|**What evaluator must notice**|
|---|---|---|
|0:00-0:45|Problem and differentiator|Threshold alarm versus mission-conditioned expected behavior|
|0:45-1:30|Architecture|Point to plant, CAN, UKF, residual, diagnosis, PF RUL and UI - no deep detour|
|1:30-2:30|Healthy mission|Show altitude/throttle change while normalized residuals remain bounded and twin stays<br>synchronized|
|2:30-3:00|Inject fault|Evaluator mode: start gradual cylinder-2 injector restriction; state that truth is hidden from<br>analytics|



PAGE 52 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Time**|**Action**|**What evaluator must notice**|
|---|---|---|
|3:00-4:30|Early evidence|Observed/expected C2 traces, residual persistence, cross-cylinder imbalance and vibration<br>feature|
|4:30-5:30|Diagnosis|Fault probability, unknown gate, estimated injector coefficient and SHAP/evidence links|
|5:30-6:45|Prognosis|RUL distribution, end-of-life rule, mission remaining + reserve and completion probability|
|6:45-7:45|What-if|Compare continued loiter versus reduced-load return profile; show changed mission<br>margin|
|7:45-8:30|Replay/audit|Open event bundle, versions, telemetry quality and deterministic replay|
|8:30-9:15|Validation|One slide: baselines, false alarms, lead time, macro-F1, RUL coverage and latency|
|9:15-10:00|Feasibility and close|MVP status, mentor/calibration path, safety boundary and ask|



#### **Three-minute compressed pitch** 

**1.** 30 s: problem - changing mission conditions make static thresholds and generic anomaly models unreliable. 

**2.** 30 s: solution - grey-box digital twin predicts expected signals and synchronizes with telemetry. 

**3.** 60 s: demo - inject fault; show residual, explainable diagnosis and health parameter before threshold. 

**4.** 30 s: prognosis - particle-filter RUL distribution and mission-completion margin. 

**5.** 20 s: evidence - grouped held-out scenarios, baselines, uncertainty and one-command replay. 

**6.** 10 s: close - advisory-only, edge-ready architecture and path to sponsor calibration. 

#### **Six-slide SIH idea deck** 

|**Slide**|**Content**|**Visual**|
|---|---|---|
|1<br>Title/proble<br>m|PS, team, one-line value, why threshold monitoring fails in MALE<br>missions|One before/after expected-vs-observed graphic|
|2 Proposed<br>solution|AeroSentinel workflow, users, core outputs and differentiators|Architecture strip or data-to-decision flow|
|3 Technical<br>approach|Grey-box physics, UKF, residual/condition model, diagnosis, PF<br>RUL, edge-ground split|Layered architecture with four deep faults|
|4<br>Feasibility/va<br>lidation|Data ladder, synthetic DOE, metrics, current prototype status,<br>limitations and mentor plan|Evidence matrix and build timeline|
|5 Impact and<br>future|Availability, maintenance, mission assurance, deployment and<br>sponsor-specific calibration|Operational outcome and roadmap|
|6 References|Official PS and 8-12 strongest research/technical sources|Clean citations; no tiny wall of links|



The official SIH idea format limits the PDF to six slides including the title slide and asks for solution, technical approach, feasibility, impact and references. Follow the current template supplied by SIH rather than creating a longer deck. **[R3]** 

#### **Demo reliability checklist** 

- Laptop P0 mode runs without internet. 

- A deterministic replay begins within two clicks if live vcan fails. 

- All scenario IDs, model versions and expected event times are known. 

- Fault injection is never mistaken for real operational control. 

- Charts are pre-scaled and units readable on a projector. 

- The demo has one primary fault; additional faults are shown only if time remains. 

- A two-minute backup video exists but is not the primary demonstration. 

PAGE 53 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#####  One person narrates; one person operates; module owners answer questions. 

#### **Likely jury questions and strong answers** 

|**Question**|**Answer framework**|
|---|---|
|How is this a digital twin, not predictive<br>maintenance?|The virtual engine predicts hidden state and expected outputs from mission inputs, is corrected<br>continuously by telemetry through an observer, estimates physical health parameters and supports<br>replay/what-if. The classifier consumes twin residuals; it is not the twin itself.|
|Where did the data come from?|The end-to-end fault truth is generated by a transparent, versioned grey-box simulator because no<br>complete public target dataset exists. Public piston/IC evidence informs signatures, and the<br>architecture includes a controlled path for sponsor-authorized calibration. We label every result by<br>evidence tier.|
|Why not C-MAPSS?|C-MAPSS represents turbofan degradation. We may benchmark generic RUL code on it, but we do<br>not use it to validate piston-engine thermal, oil, misfire or injector behavior.|
|Why UKF?|The plant is nonlinear and we need both synchronized states and uncertainty. The UKF is<br>transparent and tractable at our state dimension. We estimate only observable bounded health<br>parameters.|
|What happens at a new fault?|A high anomaly with low calibrated known-class confidence is returned as unknown/model<br>mismatch. RUL can be withheld rather than forcing a diagnosis.|
|Can it run onboard?|The edge profile contains CAN decode, quality, compact model/observer and urgent health logic;<br>heavier classification, SHAP, RUL and replay run on the ground. We measure CPU, memory,<br>latency and degraded-link behavior.|
|What is your biggest limitation?|The absence of target-engine fault data. We address it honestly with a physics/data evidence<br>ladder, parameter uncertainty and an explicit sponsor-calibration plan; we do not claim<br>certification.|
|What is the novelty?|Mission-conditioned, uncertainty-normalized digital residuals; physical health-parameter<br>estimation; sensor-fault analytical redundancy; and conversion of RUL uncertainty into mission-<br>completion margin with replayable evidence.|
|What would you need from DRDO?|An approved signal/range dictionary, representative healthy logs across the envelope, selected<br>fault/test-bench segments or engine maps, operational end-of-life/advisory rules and<br>deployment/security constraints.|



#### **Closing statement** 

###### **CLOSE** 

AeroSentinel does not replace the engine controller or the human operator. It adds a continuously synchronized, explainable health layer that turns raw telemetry into earlier fault evidence and an uncertaintyaware mission decision. Our SIH prototype proves that complete data-to-decision workflow on reproducible aero-piston missions and is designed to accept DRDO engine models and authorized telemetry without rebuilding the platform. 

PAGE 54 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

**20 SIH submission packaging** 

Convert the engineering work into a concise, credible national-shortlisting package 

### **Submission narrative** 

|**Element**|**Recommended wording direction**|
|---|---|
|Problem|MALE UAV missions create long, changing operating conditions where static limits and isolated trend<br>monitoring cannot reliably distinguish expected behavior, sensor problems and emerging engine degradation.|
|Solution|A continuously synchronized hybrid digital twin combining mission-aware aero-piston physics, telemetry<br>quality, online state/health estimation, explainable fault diagnosis and probabilistic RUL.|
|Innovation|Digital residuals normalized by estimator uncertainty, condition-aware anomaly detection, analytical sensor<br>redundancy and mission-completion probability.|
|Feasibility|Generic configurable model, open tooling, SocketCAN demonstration, four deeply implemented faults,<br>reproducible simulation evidence and edge-ground deployment.|
|Impact|Earlier maintenance evidence, fewer avoidable mission aborts, improved availability and a reusable calibration<br>platform for indigenous UAV propulsion programs.|
|Limitations|Research demonstrator; target-engine calibration and operational thresholds require authorized sponsor data<br>and review.|



#### **Suggested abstract** 

###### **ABSTRACT DRAFT** 

AeroSentinel DT is an AI-enabled, mission-aware digital twin for real-time health monitoring of aero-piston engines used in long-endurance UAVs. A configurable grey-box engine model predicts per-cylinder thermal behavior, oil, fuel, electrical and vibration responses under changing altitude, environment and load. An Unscented Kalman Filter continuously synchronizes the virtual engine with CAN/ECU-style telemetry and estimates selected degradation parameters. Uncertainty-normalized residuals feed condition-aware anomaly detection and an explainable fault classifier covering injector, cooling, lubrication, misfire and sensor abnormalities. A particle-filter prognostics layer forecasts mechanism-specific remaining useful life and converts it into a conservative mission-completion margin. The prototype supports SocketCAN ingestion, edge-ground deployment, deterministic replay, what-if mission comparison and evidence-linked operator advisories. It is advisory-only and designed for later calibration using authorized DRDO engine models and telemetry. 

#### **Submission evidence to include** 

|**Evidence**|**Best compact representation**|
|---|---|
|Working system|QR/link to 90-120 s demo plus repository or controlled access|
|Architecture|One readable end-to-end diagram with edge/ground split|
|Engine credibility|Small model boundary table and four fault mechanisms|
|Validation|One baseline table: false alarms, lead time, macro-F1, RUL coverage and latency|
|Data honesty|Three-tier evidence ladder and explicit C-MAPSS limitation|
|Feasibility|Deadline-aligned build plan, open stack and mentor/calibration needs|
|Impact|Operator decision before/after and post-SIH DRDO integration path|



PAGE 55 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

**Best compact representation** 

**Evidence** 

Team credibility 

Relevant skills, verified product/project evidence and domain mentor 

#### **One-page claims checklist** 

- Every number in the deck is measured, sourced, clearly targeted or labeled illustrative. 

- The exact engine is described as generic/parameterized unless DRDO authorizes specificity. 

- The demo distinguishes injected ground truth from information available to the algorithm. 

- The dataset section names synthetic, public analogue and authorized data separately. 

- RUL always states failure threshold, mission assumption and interval. 

- No autonomous control or certification claim appears. 

- The prototype link/replay works offline and the PDF remains understandable without it. 

- References prioritize the official PS, primary research and official technical documentation. 

- The final six-slide PDF follows the latest official template and file constraints. 

- Team names, IDs, institute, contact details and mentor acknowledgements are verified before upload. 

#### **Repository release checklist** 

|**Check**|**Status**|
|---|---|
|Pinned dependencies and clean install instructions|[ ]|
|No sensitive data, secrets, personal tokens or prohibited engine information|[ ]|
|License and third-party notices reviewed|[ ]|
|Demo scenario and replay artifact included|[ ]|
|Engine assumptions and safety disclaimer visible|[ ]|
|Tests and evaluation report run from clean environment|[ ]|
|Release tag, commit hash and artifact checksums recorded|[ ]|
|Backup archive stored with two team members|[ ]|



#### **Final go/no-go test** 

###### **GO ONLY WHEN** 

A new teammate can start the stack, run the primary mission, observe a synchronized healthy twin, inject the selected fault, obtain the expected evidence/diagnosis/RUL, replay the event, and reproduce the evaluation report without help from the original developer. 

PAGE 56 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **A Engineering signal dictionary** 

Canonical names, units, rates and diagnostic roles 

This appendix is a starting schema, not a claim about the exact target ECU. The engine-domain lead must review ranges, rates and criticality. Store limits and freshness in configuration; do not hard-code them into UI components. 

|**Canonical signal**|**Unit**|**Rate**|**Meaning**|**Use**|
|---|---|---|---|---|
|time_ns|ns|all|Event time from synchronized clock|Alignment/audit|
|sequence|count|message|Monotonic frame/message sequence|Dropout/jitter|
|engine_rpm|rpm|20 Hz|Crankshaft/engine speed|Power, misfire, vibration order|
|throttle_cmd|%|20 Hz|Commanded throttle/load proxy|Mission condition|
|manifold_pressure|kPa|10 Hz|Intake/manifold pressure if available|Air/load estimation|
|estimated_load|%|10 Hz|Controller or derived engine load|Condition and stress|
|fuel_flow|kg/h|5 Hz|Total fuel flow|Efficiency/injector evidence|
|air_fuel_ratio|ratio|5 Hz|Measured/estimated AFR if available|Combustion context|
|injection_timing|deg/relative|5 Hz|Injection/ignition timing proxy|Combustion diagnosis|
|cht_c1..cN|degC|5 Hz|Per-cylinder head temperature|Cooling/cylinder balance|
|egt_c1..cN|degC|5 Hz|Per-cylinder exhaust gas temperature|Injector/combustion balance|
|oil_pressure|kPa|10 Hz|Lubrication pressure|Pump/leak/safety|
|oil_temperature|degC|5 Hz|Oil temperature|Viscosity/friction/thermal|
|bus_voltage|V|5 Hz|Electrical bus voltage|Alternator/battery|
|bus_current|A|5 Hz|Electrical current if available|Electrical balance|
|alternator_status|enum|2 Hz|Normal/degraded/offline|Electrical diagnosis|
|battery_soc|%|1 Hz|Estimated battery state|Mission reserve|
|vib_rms|m/s2|10 Hz|Window RMS|Overall vibration|
|vib_kurtosis|-|10 Hz|Window kurtosis|Impulsiveness|
|vib_crest_factor|-|10 Hz|Peak/RMS|Impact-like behavior|
|vib_order_1x|power|10 Hz|Shaft-frequency energy|Imbalance|
|vib_order_2x|power|10 Hz|Second-order energy|Mechanical/combustion context|
|vib_firing_order|power|10 Hz|Firing-event band/order energy|Misfire/combustion|
|vib_band_high|power|10 Hz|Selected broadband high-frequency energy|Bearing/unknown vibration proxy|
|altitude_m|m|5 Hz|Geometric/pressure altitude|Density/mission condition|
|oat_degC|degC|5 Hz|Outside-air temperature|Thermal/cooling condition|
|ambient_pressure|kPa|5 Hz|Ambient/static pressure|Density/air path|
|airspeed_mps|m/s|5 Hz|Airspeed or cooling-air proxy|Cooling effectiveness|
|vertical_speed|m/s|5 Hz|Altitude derivative|Mission phase|
|mission_phase|enum|2 Hz|Warmup/takeoff/climb/cruise/descent|Condition-aware analytics|
|link_quality|%/enum|2 Hz|Edge-ground link health|Deployment validity|
|telemetry_coverage|%|2 Hz|Valid critical signals|Output gating|
|twin_sync_score|0..1|2 Hz|Estimator consistency/freshness|Output gating|
|model_mismatch|bool|2 Hz|Persistent unexplained residual|Unknown/OOD|



PAGE 57 

###### **AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

|**Canonical signal**|**Unit**|**Rate**|**Meaning**|**Use**|
|---|---|---|---|---|
|fault_probability_*|0..1|2 Hz|Calibrated class probabilities|Diagnosis|
|health_parameter_*|various|2 Hz|Estimated injector/cooling/pump/etc.|Severity/RUL|
|rul_p10/median/p90|min or cycles|1 Hz|Mechanism-specific RUL distribution|Mission decision|
|mission_completion_p|0..1|1 Hz|Probability RUL exceeds remaining+reserve|Decision support|



#### **Signal metadata required for every channel** 

- Canonical name and source/native name 

- Engineering unit and conversion 

- Physical range, expected operating range and display range 

- Nominal update rate, maximum age and dropout threshold 

- Criticality and estimator/diagnostic consumers 

- Quality flags and imputation policy 

- Calibration/source/assumption note 

- Schema version and deprecation/migration history 

PAGE 58 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **B CAN, scenario and fault examples** 

Starter artifacts for implementation 

### **Illustrative DBC fragment** 

##### **Illustrative only - review byte order, scaling and ranges** 

```
VERSION "AeroSentinel demo DBC 0.1"
BO_ 256 ENGINE_FAST: 8 AEROSENTINEL_EDGE
 SG_ EngineRPM       : 0|16@1+ (0.25,0) [0|16383.75] "rpm" VECTOR__XXX
 SG_ ThrottleCmd     : 16|8@1+ (0.4,0) [0|100] "%" VECTOR__XXX
 SG_ EstimatedLoad   : 24|8@1+ (0.4,0) [0|100] "%" VECTOR__XXX
 SG_ ManifoldPress   : 32|16@1+ (0.01,0) [0|655.35] "kPa" VECTOR__XXX
 SG_ EngineState     : 48|4@1+ (1,0) [0|15] "" VECTOR__XXX
BO_ 288 FLUIDS: 8 AEROSENTINEL_EDGE
 SG_ OilPressure     : 0|16@1+ (0.1,0) [0|6553.5] "kPa" VECTOR__XXX
 SG_ OilTemperature  : 16|16@1+ (0.1,-50) [-50|6053.5] "degC" VECTOR__XXX
 SG_ FuelFlow        : 32|16@1+ (0.01,0) [0|655.35] "kg/h" VECTOR__XXX
 SG_ QualityBits     : 48|8@1+ (1,0) [0|255] "" VECTOR__XXX
```

#### **Mission configuration example** 

##### **YAML concept** 

```
scenario_id: S02_high_altitude_endurance
duration_s: 3600
seed: 2026082602
phases:
  - {name: warmup,  start_s: 0,    end_s: 180,  throttle: 0.18, altitude_m: 0}
  - {name: takeoff, start_s: 180,  end_s: 260,  throttle: 0.95, altitude_m: ramp(0,500)}
  - {name: climb,   start_s: 260,  end_s: 900,  throttle: 0.85, altitude_m: ramp(500,6500)}
  - {name: loiter,  start_s: 900,  end_s: 3200, throttle: 0.58, altitude_m: 6500}
  - {name: descent, start_s: 3200, end_s: 3600, throttle: 0.28, altitude_m: ramp(6500,1000)}
environment:
  isa_temperature_offset_C: 15
  turbulence_noise: low
reserve_time_s: 900
```

#### **Fault configuration example** 

##### **YAML concept** 

```
fault_id: F_INJECTOR_C2_RAMP
family: injector_abnormality
component: cylinder_2_injector
onset_s: 1650
progression: linear_ramp
severity:
  initial: 0.0
  maximum: 0.28
  rate_per_s: 0.00018
affected_parameters:
  injector_coeff_c2: '1 - severity'
end_of_life:
  type: performance_or_thermal_limit
  policy_id: demo_injector_v1
ground_truth_visibility: evaluator_only
```

PAGE 59 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Run manifest example** 

##### **Reproducibility contract** 

- `{ "run_id": "RUN-S02-FINJ-0007", "scenario_hash": "sha256:...", "engine_config_hash": "sha256:...", "fault_config_hash": "sha256:...", "dbc_hash": "sha256:...", "simulator_commit": "git:9e2c4d1", "analytics_models": {"anomaly":"iforest-0.6", "fault":"cat-0.7", "rul":"pf-0.4"}, "random_seed": 2026082602, "deployment_profile": "P0_LAPTOP", "started_at": "2026-09-14T10:15:00+05:30" }` 

- `"analytics_models": {"anomaly":"iforest-0.6", "fault":"cat-0.7", "rul":"pf-0.4"},` 

PAGE 60 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **C Test and review templates** 

Reusable checklists for technical evidence 

### **Fault acceptance sheet** 

**Field Entry** Fault ID / version Physical component Mechanism/equation Evidence source or expert rationale Mission and operating conditions Onset/progression/severity Expected signal signature Confounders/similar faults Detection metric and result Isolation metric and result Severity-estimation result RUL threshold and truth Limitations and reviewer 

#### **Model card fields** 

|**Category**|**Required content**|
|---|---|
|Identity|Model ID, type, code/data/feature versions and checksum|
|Purpose|Intended decision and where it sits in the architecture|
|Training data|Evidence tier, scenarios, engine variants, faults and split|
|Features|Names, units, windows, condition processing and quality handling|
|Metrics|Overall and sliced metrics, calibration, latency and robustness|
|Thresholds|How selected, persistence policy and unknown rejection|
|Limitations|Operating envelope, excluded faults, missing-data behavior and known failure modes|
|Approval|Owner, reviewer, date, status and rollback model|



PAGE 61 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

#### **Mentor-review questions** 

|**Domain**|**Questions**|
|---|---|
|Engine|Are model directions/time constants and four fault mechanisms plausible? Which sensor ranges or<br>couplings are wrong?|
|Controls|Are selected states/parameters observable? Are UKF bounds/noise and reset policies defensible?|
|PHM|Is each RUL threshold meaningful? Which faults should not receive RUL?|
|UAV operations|Which mission profiles and advisories are realistic? What reserve concept should be used?|
|Data/security|What data can be stored, shown and exported? What deployment constraints matter?|
|Human factors|Can an operator understand validity, evidence and uncertainty in seconds?|



#### **Final hostile-review checklist** 

- Can the team show where each official PS requirement is implemented? 

- Can the physics lead explain every fault mechanism without referring to the ML model? 

- Can the ML lead explain the grouped split and prove no window leakage? 

- Can the estimator lead show that uncertainty increases when a sensor disappears? 

- Can the RUL lead state the failure threshold and future mission assumption? 

- Can the data lead recover from CAN loss and reproduce a run from its manifest? 

- Can the frontend lead show evidence and validity rather than only a red alert? 

- Can the presenter answer why C-MAPSS is not the primary dataset? 

- Can the team name three explicit limitations before the evaluator finds them? 

- Can the complete demo run offline from a clean machine or reliable backup? 

PAGE 62 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **D Research reference matrix** How each source influenced the design 

|**Sources**|**Design use**|**Decision**|
|---|---|---|
|R1-R3|Official scope, rules and submission format|Requirements, deadline, official slide constraints|
|R4|DRDO digital-twin/virtual-sensor direction|Relevance and future sponsor-calibration path|
|R5-R7|Hybrid and distributed engine digital twins|Grey-box architecture, parameter estimation, edge-<br>ground split|
|R8-R10|Aviation piston condition-aware anomaly and<br>explainable diagnosis|Mission conditioning, autoencoder optionality,<br>CatBoost-SHAP|
|R11-R12|Multi-source XAI and aircraft-engine misfire<br>evidence|Feature fusion, vibration/order and per-cylinder<br>diagnosis|
|R13-R16|Particle-filter RUL and explainable prognosis|RUL distribution, uncertainty and explanation|
|R17-R18|ICE fault reviews and oil subsystem twin|Fault taxonomy and subsystem-specific physics|
|R19-R21|FMI, SocketCAN and JSBSim|Interoperability, telemetry and plant reference|
|R22|NASA C-MAPSS documentation|Explicit turbofan-domain limitation and secondary<br>benchmark use|



#### **Paper-reading prioritization for the team** 

|**Owner**|**Read first**|**Output expected**|
|---|---|---|
|Technical lead|R1, R5, R7|One-page architecture ADR and claim boundaries|
|Physics lead|R6, R12, R17, R18, R21|Engine assumptions, fault mechanisms and parameter questions|
|ML lead|R8-R11, R17|Condition-aware feature plan, baselines and evaluation|
|Estimator/RUL lead|R5, R13-R16|UKF/PF design, uncertainty metrics and failure modes|
|Data/edge lead|R7, R19-R20|Edge-ground contract, SocketCAN and model interface|
|Pitch/frontend lead|R1-R3 and executive sections|Six-slide storyboard and evidence-first UI|



PAGE 63 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **E Glossary** 

Terms the entire team must use consistently 

|**Term**|**Definition**|
|---|---|
|Digital twin|A virtual representation synchronized with a physical or simulated asset through data, used to<br>estimate state, analyze behavior and support decisions.|
|Grey-box model|A model combining known physical structure with empirically fitted parameters or learned residuals.|
|ECU/FADEC|Engine control electronics; FADEC denotes full-authority digital engine control.|
|CHT|Cylinder Head Temperature.|
|EGT|Exhaust Gas Temperature.|
|Residual|Difference between measured and twin-predicted behavior.|
|Innovation|Measurement residual inside a state estimator; its covariance supports normalization.|
|UKF|Unscented Kalman Filter, a nonlinear Bayesian state estimator using sigma points.|
|Analytical redundancy|Using a model or correlated measurements to estimate a sensor value and detect sensor failure.|
|Health parameter|A slowly varying parameter representing component effectiveness or degradation.|
|Anomaly detection|Detection of behavior outside learned/defined normal support, without necessarily naming a fault.|
|Fault diagnosis|Identification or ranking of plausible fault causes.|
|RUL|Remaining Useful Life to a defined end-of-life condition under stated future operation.|
|Particle filter|Sequential Monte Carlo method representing uncertainty with weighted samples.|
|Mission margin|Conservative RUL quantile minus remaining mission time and reserve.|
|Calibration|Agreement between predicted probability/interval and observed frequency/truth.|
|OOD|Out of distribution; outside the validated operating or feature envelope.|
|SHAP|Feature-attribution method based on Shapley values; explains model contribution, not causality.|
|SocketCAN|Linux kernel CAN networking interface.|
|DBC|CAN database describing frame and signal encodings.|
|FMI/FMU|Functional Mock-up Interface / Unit for exchanging and co-simulating dynamic models.|
|Model card|Versioned record of model purpose, data, metrics, thresholds and limitations.|
|Deterministic replay|Reproduction of a run from immutable inputs, versions and random seed within tolerance.|



PAGE 64 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **F Bibliography and primary sources** 

Official documents, peer-reviewed research and technical documentation 

- **[R1]** Smart India Hackathon 2026. Problem Statement SIH26054: AI-enabled real-time digital twin for aero-piston engines used in MALE UAVs. https://sih.gov.in/sih2026PS 

- **[R2]** Smart India Hackathon 2026 Guidelines (updated). Ministry of Education / Innovation Cell. https://sih.gov.in/letters/2026/SIH%202026%20Guidelines.pdf 

- **[R3]** Smart India Hackathon 2026 Idea Presentation Format. https://www.sih.gov.in/letters/2026/SIH2026-IDEA-PresentationFormat.pptx 

- **[R4]** DRDO Industry Academia Centre of Excellence, IISc Bengaluru - virtual sensors and aero-engine health-monitoring research direction. https://drdo.gov.in/drdo/en/offerings/schemes-and-services/dia-coes/drdo-industry-academia-centre- <u>excellence-iisc-bangalore-dia</u> 

- **[R5]** Nath, K. et al. A Digital Twin for Diesel Engines: Operator-infused Physics-Informed Neural Networks with Transfer Learning for Engine Health Monitoring. arXiv:2412.11967, v2, 2025. https://arxiv.org/abs/2412.11967v2 

- **[R6]** de Castro Pena, C. et al. Architecting Machine Learning and Digital Twin Solutions for Emissions Mitigation and Maintenance in Large-Bore Spark-Ignition Engines. ASME IDETC-CIE 2025. DOI: 10.1115/DETC2025-168974. https://doi.org/10.1115/DETC2025-168974 

- **[R7]** Hartwell, A. et al. Distributed digital twins for health monitoring: resource constrained aero-engine fleet management. The Aeronautical Journal 128 (2024), 1556-1575. https://doi.org/10.1017/aer.2024.23 

- **[R8]** Li, G., Xu, T. and Ding, S. An improved deep autoencoder framework for aviation piston engine unsupervised anomaly detection considering real-life data characteristics. The Aeronautical Journal (2026). https://doi.org/10.1017/aer.2026.10172 

- **[R9]** Xu, T., Li, G., Teng, Y. and Ding, S. Unsupervised Anomaly Detection in Aviation Piston Engines Across Multiple Flight Conditions Using Stacked Deep Auto-encoders. ICCES 2025/Mechanisms and Machine Science 187 (2026). https://doi.org/10.1007/978-3- <u>031-96732-0_25</u> 

- **[R10]** Xu, T., Li, G. and Ding, S. An Interpretable Approach for Multi-class Fault Diagnosis in Aviation Piston Engines Using OptunaCatBoost-SHAP. ICCES 2026 (2026). https://doi.org/10.1007/978-3-032-28967-4_31 

- **[R11]** Multi-Source Aero-Engine Fault Diagnosis Using Explainable Boosted Tree with Spatiotemporal Attention and Adaptive Feature Selection. Sensors 26(9), 2820 (2026). https://doi.org/10.3390/s26092820 

- **[R12]** Detection and identification of cylinder misfire in small aircraft engine in different operating conditions by linear and non-linear properties of frequency components. Experimental Rotax 912 ULS study. https://publicatoi ns.pik-potsdam.de/rest/items/item_29503_1/component/file_29504/content 

- **[R13]** Diaz-Gonzalez, A. et al. A Data-Driven Particle Filter Approach for System-Level Prediction of Remaining Useful Life. DX 2025, OASIcs 136. https://doi.org/10.4230/OASIcs.DX.2025.11 

- **[R14]** Zio, E. and Peloni, G. Particle filtering prognostic estimation of the remaining useful life of nonlinear components. Reliability Engineering & System Safety 96(3), 403-409 (2011). https://doi.org/10.1016/j.ress.2010.08.009 

- **[R15]** Yuan, C., Cai, Y. and Zhang, Z. Application of SHAP-based explainable machine learning in remaining useful life prediction for aircraft engine systems. International Journal of Machine Learning and Cybernetics 17, 417 (2026). https://doi.org/10.1007/s13042-026-03246-7 

- **[R16]** Avsar, R. Enhancing prognostic model interpretability for advanced engine failure prediction using prognostic metrics and explainable AI. The Aeronautical Journal 130 (2026), 1683-1704. https://doi.org/10.1017/aer.2026.10139 

- **[R17]** Srinivaas, A., Sakthivel, N. R. and Nair, B. B. Machine Learning Approaches for Fault Detection in Internal Combustion Engines: A Review and Experimental Investigation. Informatics 12(1), 25 (2025). https://doi.org/10.3390/informatcsi 12010025 

- **[R18]** Zhong, X. and Tian, T. Oil Transport Simulation and Oil Consumption Prediction with a Physics-Based and Data-Driven Digital Twin Model for Internal Combustion Engines. Lubricants 13(10), 463 (2025). https://doi.org/10.3390/lubricants13100463 

- **[R19]** Modelica Association. Functional Mock-up Interface Specification 3.0. https://fmi-standard.org/docs/3.0/ 

- **[R20]** Linux Kernel Documentation. SocketCAN - Controller Area Network. https://www.kernel.org/doc/html/latest/networking/can.html 

PAGE 65 

###### **AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

- **[R21]** JSBSim. FGPiston class reference and piston-engine configuration. 

   - https://jsbsim-team.github.io/jsbsim/classJSBSim_1_1FGPiston.html 

- **[R22]** NASA Open Data Portal. CMAPSS Jet Engine Simulated Data. https://data.nasa.gov/dataset/cmapss-jet-engine-simulated- <u>data</u> 

#### **Source-use note** 

The bibliography prioritizes primary research, official SIH/DRDO/NASA material and official technical documentation. Some research concerns turbofan, diesel or industrial spark-ignition engines rather than the target aero-piston engine; the dossier uses those sources for architecture or method evidence only and explicitly limits domain claims. 

PAGE 66 

**AEROSENTINEL DT  |  SIH26054 TECHNICAL DOSSIER** 

## **G Team launch checklist** 

What to do immediately after approving this architecture 

|**Next action**|**Owner**|**Due**|**Done**|
|---|---|---|---|
|Confirm the exact official PS text and download current SIH template|Team lead|Today|[ ]|
|Recruit/confirm IC-engine or aerospace mentor/member|Team lead|Within 24 h|[ ]|
|Freeze generic engine boundary and unresolved parameter questions|Physics lead|48 h|[ ]|
|Create monorepo, schemas, Compose and one-command skeleton|Technical/data lead|48 h|[ ]|
|Implement S01 healthy endurance scenario and sanity tests|Physics lead|3 days|[ ]|
|Stream ENGINE_FAST and thermal frames over vcan|Data lead|3 days|[ ]|
|Render live measured traces in dashboard|Frontend lead|4 days|[ ]|
|Implement first deep fault: injector restriction|Physics + ML|5 days|[ ]|
|Synchronize CHT/EGT/oil states with first UKF|Estimator lead|6 days|[ ]|
|Produce B0-B2 baseline evaluation|ML lead|8 days|[ ]|
|Complete first end-to-end fault-to-advisory demo|All|10 days|[ ]|
|Run hostile mentor review and cut scope|Team lead|Before feature<br>freeze|[ ]|



###### **IMMEDIATE RECOMMENDATION** 

Start with the healthy plant and CAN path today. The fastest way to discover architecture mistakes is to make one complete signal travel from a physical equation, through a CAN frame and estimator, into a chart with its unit, timestamp and quality flag. 

PAGE 67 

