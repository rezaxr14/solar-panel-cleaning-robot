# Independent reviewer report — V18 manuscript

**Recommendation on V18:** Major revision.

**Scope of this review:** The manuscript, equations, archived simulation outputs, numerical scripts, and the claims made in the V18 paper were examined. This report is a separate project document. It is not part of the manuscript and is excluded from the Overleaf source archive.

## Overall assessment

The strongest research problem is the coupling between brush torque and wheel traction when both branches are driven by one motor. The force-envelope formulation and the path-retiming results can support a coherent simulation-based conference paper. V18 weakened that contribution by combining it with an obstacle-transition screen that did not demonstrate a realizable multi-wheel motion, a preliminary gear-stress calculation that could not establish a gear safety factor, and historical figure material that did not belong in a scientific article.

The manuscript also needed a reproducible description of the disturbance observer and its matched PID baseline. Its marker-correction results were useful but conditional on idealized event detection. No physical measurements were available to validate the assumed brush torque, friction, wheel-load share, motor thermal duty, gear life, marker performance, or cleaning effectiveness.

## Major reviewer comments and V19 disposition

### 1. The central contribution was diluted by an unsupported obstacle-crossing claim

**V18 concern:** The prescribed single-wheel pivot and constant hub-assist force did not establish a dynamically realizable trajectory for the complete chassis and shared drivetrain. Wheel-speed compatibility, contact transitions, load transfer, guide retention, and clutch behavior were not resolved.

**V19 action:** The obstacle-transition subsection, its equations, figures, abstract claim, contribution statement, and conclusion claim were removed from the scientific paper. The paper is now organized around drivetrain feasibility, path retiming, and longitudinal feedback. No step-crossing capability is claimed.

### 2. The proposed gearset was not mechanically qualified

**V18 concern:** The Lewis/Hertz screen omitted the material grade, heat treatment, gear quality, tooth-root geometry, lubrication, life, alignment, and shaft/bearing deflection needed for an allowable-load or fatigue rating. The calculated stresses could not establish a safety factor.

**V19 action:** The preliminary stress values and unsupported peak-torque discussion were removed from the paper. The 35:1 selection is described only as a ratio and packaging design candidate. The manuscript explicitly states that it is not a material-rated gearbox. A full ISO 6336 bending and surface-durability assessment requires the actual manufacturing and operating specifications and is not fabricated from missing data.

### 3. The controller was insufficiently reproducible

**V18 concern:** The results named observer gains but did not provide enough of the plant, observer, control law, and saturation structure for independent implementation.

**V19 action:** The manuscript now gives the reduced longitudinal plant, extended-state observer equations, disturbance and resistance bounds, preview-based force command, velocity-governor bounds, marker-offset filter, and the matched filtered-PID control law. It also identifies the calibration/evaluation split and the fixed 96-case test set.

### 4. The absolute-marker result depended on idealized detections

**V18 concern:** Marker crossings were timestamped without missed events, false detections, timestamp jitter, wheel slip, or backlash. The nominal 1-mm result therefore could not be generalized to a physical sensor installation.

**V19 action:** The marker correction law and its 50-ms filter are now explicit. The paper reports the combined stress result as 80/96 cases meeting 1 mm and states that missed/false detections, timestamp jitter, backlash, and wheel slip are not modeled. The claim is limited to the simulated event model; no hardware localization accuracy is claimed.

### 5. The path-retiming optimality statement needed a precise scope

**V18 concern:** The numerical bracket applied to the selected piecewise-affine squared-speed grid, not to an unrestricted continuous-time optimum.

**V19 action:** Adaptive exchange, 17-point fixed collocation, and an independent two-pass reachability implementation were recomputed on the selected 35:1 / 0.60-N m force envelope at 0.20-s and 0.05-s grid resolutions. Their durations, numerical gaps, row counts, and wall-clock runtimes are now compared in a dedicated table. The paper states explicitly that adaptive exchange is not the fastest solver; its advantage is a tighter same-grid numerical bound with fewer constraints than dense fixed collocation. The 0.000042% fine-grid value is not presented as a continuous-time global-optimality certificate.

### 6. Motor and braking assumptions needed clearer separation

**V18 concern:** The 0.7-N m usable-torque floor could be confused with a manufacturer derating curve. The holding brake and regenerative braking resistor also serve different functions.

**V19 action:** The 0.7-N m value is explicitly called a stress scenario, not a measured derating. The motor brake is identified as a stationary holding device. The resistor's pulse and repeated-cycle thermal capability is not inferred from its nameplate wattage.

### 7. The paper lacked physical cleaning and prototype validation

**V18 concern:** No measured brush torque, wheel/glass friction, motor temperature, tracking error, cleaning yield, or energy per cleaned area was available.

**V19 action:** The manuscript is consistently framed as a simulation-based design and control study. It does not imply experimental validation or cleaning-performance results. Those claims must be supported by instrumented prototype tests before they can be added.

### 8. The manuscript contained material that was not written for its readers

**V18 concern:** The post-reference gallery of earlier mechanical models, CAD screenshots, animation frames, and a superseded controller plot read as project history rather than part of the scientific argument.

**V19 action:** The historical gallery and superseded figures were removed from the manuscript. The Overleaf ZIP is now restricted to the actual article source, bibliography, IEEE class/style files, and figures cited in the article. Review notes and working scripts remain outside that package.

## Items that cannot be resolved from the available evidence

The following require new engineering data or physical tests and must not be replaced by invented values:

1. Material-specific gear bending, pitting, and fatigue qualification for the proposed 126-tooth gear.
2. Measured continuous motor torque-speed capability and motor/drive/resistor thermal duty.
3. Measured brush torque and wheel/glass friction under representative cleaning conditions.
4. Measured driven-wheel normal-load distribution and wheel-slip behavior.
5. Physical marker detection latency, dropout, false-event rate, and installation tolerance.
6. Physical obstacle-transition capability of the complete robot.
7. Cleaning yield, cleaning uniformity, and energy per cleaned area.

These are not presented as completed results in V19. The paper's claims have instead been narrowed to what the current model and archived numerical experiments support.

## Reviewer disposition after revision

V19 is substantially more coherent as a simulation-based conference paper. The main scientific narrative is now the shared-drive force envelope, discrete ratio selection, force-constrained path retiming, and longitudinal feedback/localization comparison. The remaining empirical items are clearly outside the evidence currently available and should be completed before any hardware-performance claim is made.
