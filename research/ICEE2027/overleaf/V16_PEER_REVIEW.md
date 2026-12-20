# Independent-style technical review — V16

## Recommendation: borderline / major revision if hardware validation is required

The paper now has a coherent engineering question: how much wheel traction is available when the same motor supplies the cleaning brush, and how should the gear pair and motion controller be chosen accordingly? The discrete gear-pair decision and the localization error budget materially improve V15. This remains a numerical design-and-control contribution, not an experimental cleaning-performance paper. The strongest submission positioning is a coupled drivetrain sizing and constrained longitudinal control study.

## Major issues and resolution

| Issue | V16 action | Remaining concern |
|---|---|---|
| V15 proposed a 35:1 gear ratio without optimizing packaging | Derived inverse brush-load capacity and swept integer gear teeth. 115 teeth is the minimum screened candidate meeting 0.10 m/s²; 116 reaches traction ceiling. 126 buys additional load margin. | Tooth bending, pitting, shafts, interference, bearing life and packaging not checked. |
| Mechanical redesign and trajectory solver were loosely connected | Checked identical robust acceleration intervals at all three velocity signs for 30:1/0.50 N m and 35:1/0.60 N m. This establishes equal optimization constraints and therefore the same trajectory solution under the model. | The full robot has additional auxiliary axes and contact transitions not dynamically coupled. |
| V15's fixed-drag observer was an artificially weak sole baseline | Added a filtered PID with integral action, back-calculation anti-windup, common reference, force governor, preview and delay compensation; nine gain/filter candidates on 12 independent interior calibration cases. Selected gains 225, 20, 100 and 100 s^-1 filter; 96-case evaluation gives 4.511 mm peak versus 0.704 mm for ESO. | Finite tuning search, not a proof of best PID performance. ESO tuning history is retained. The old comparison is an ablation, not the strongest baseline. |
| Constant brush and drag loads | Added sinusoidal aggregate brush load 0.35–0.60 N m and external resistance spanning bounded values, with lag/noise/delay. Tested 35:1 design with worst-load force limiter. | Brush load only enters force capacity in this reduced model; no rotating inertia, contact pressure, or brush torque transient identified from data. |
| Encoder resolution mistaken for absolute accuracy | Introduced systematic position-scale perturbation and analytical error budget. 500 ppm produces 2.549 mm peak and 0/96 passes; 100 ppm passes in the specific nominal test. | No external absolute sensor or slip correction has been implemented. 62 ppm and 0.39 m marker spacing are design budgets, not controller guarantees. |
| Retiming superiority overstated | Kept same-path dense collocation and reachability comparisons; verified all three phase-wise baseline durations under the new design envelope. Adaptive method is row-efficient, not faster. | External TOPP-RA package not actually run. Numerical gap applies only to the grid and floating point. |
| Abstract focused on audit details | Rewritten around shared-drive problem, discrete sizing, cycle-time reduction, tuned control comparison, variable-load response and localization. | A hardware validation paper needs measurements before acceptance. |
| User figure instructions | Every V15 image reference retained; new figures in relevant sections; old mechanical/CAD groups after references. | Third-party CAD publication permission remains unverified. |

## Additional technical scrutiny

1. The motor candidate is catalog-based. The 0.7 N m lower bound is a design stress assumption, not a measured torque-speed or thermal envelope; the 3% reserve is an engineering choice. The 35:1 gear is a proposal, not a fabricated modification. Its higher brush-load margin (0.675 N m at 0.10 m/s² versus 0.609 N m at 32.22:1) must be weighed against 10 mm extra center distance and increased shaft speed. The 115-tooth choice has only about 0.002 N m brush-load margin above 0.60 N m and is not the recommended higher-margin option.
2. The force model is a conservative capacity screen, with fixed efficiency and symmetric motoring/braking force. It does not resolve power circulation when wheels regenerate and brushes consume torque, or motor thermal duty. Holding brake and dynamic regeneration are distinct. A four-quadrant electromechanical model and measured continuous torque would improve credibility.
3. The brush torque is referred to the first-stage output. Actual rotation ratio, cleaning pressure and removal efficiency are unknown. The brush drive may stop or reverse with wheel motion. This coupling must be verified mechanically and cleaning yield measured before productivity or cleaning-efficiency claims.
4. The step analysis is a local wheel-corner screen at 30:1, not a full contact-aware vehicle model. Assistance-wheel torque sharing, wheel slip, weight transfer, panel frame clearance, lateral 50-mm misalignment and guide retention remain unverified. Do not claim integrated obstacle-crossing success.
5. The observer meets 1 mm in all 96 nominal 35:1 cases at both time steps. The combined variable-load/30-ms lag/50-micrometre noise/2-ms delay test achieves 1.250 mm worst peak and 80/96 passes. This is the genuine remaining accuracy limit. The governor limits commanded force rather than mathematically guaranteeing speed invariance. The tuned PID stays below 10 m/min in the reported 35:1 tests, and the observer stays below 0.152 m/s.
6. The reference still follows the existing workspace trajectories; auxiliary translations and rotation are kinematically limited, not contact-actuated. The 0.14 m/s reference and 0.08 m/s² cap used for feedback are intentionally slower than the offline limits. No jerk or wheel inertia is modeled. The optimization objective and clock cap restrict the feasible trajectory class.
7. The 35:1 controller comparison is more credible than V15 but remains synthetic. No stochastic population inference follows from 64 vertices and 32 deterministic-seed interior samples. The independent PID calibration set prevents choosing the comparator on evaluation cases; the disturbance observer was previously developed using earlier model studies. No claim of universal superiority over PID is warranted.
8. For 500 ppm scale error over a 4.8 m stroke, geometric error is about 2.4 mm even with perfect encoder-coordinate tracking. With a 0.704 mm nominal transient budget and 0.1 mm external anchor error, the residual geometric budget allows ~0.39 m between anchors. Dynamic anchor correction has not been simulated. This is a measurement-system specification and the most important next accuracy improvement.

## Reviewer scoring (judgment, not an official prediction)
- Problem clarity and relevance: 8/10
- Mechanical modeling and design decision: 8/10
- Numerical rigor and reproducibility: 8/10
- Novelty: 6.5/10 (application-specific integration of established techniques)
- Comparison methodology: 7.5/10
- Control validation: 6.5/10
- Hardware validation: 2/10
- Presentation: 8/10

## Required next experimental/modeling evidence
Measure brush torque over dust and pressure, tire–glass friction and driven wheel normal load, and motor force response and temperature. Verify gear strength and packaging. Calibrate absolute travel position independently of motor encoder and run full-vehicle contact tests. Measure cleaning effectiveness. These cannot be replaced by additional numerical precision or rewriting. Publication rights for retained third-party assets must be confirmed by the authors.
