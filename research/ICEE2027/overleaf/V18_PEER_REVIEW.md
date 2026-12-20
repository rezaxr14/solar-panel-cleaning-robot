# V18 internal peer review

## Overall assessment
V18 is a coherent numerical design study with a defensible central problem: a single motor must supply both brush and traction branches, so the brush load changes the wheel-force envelope available to motion planning and feedback. The manuscript no longer presents source-file inspection as a contribution. It presents the selected 35:1 drivetrain, path-retiming method, controller comparison and obstacle-mode screen as engineering results with explicit assumptions.

## What is now stronger

1. **Baseline versus selected design is explicit.** The original 30:1 / 0.50 N m configuration is retained as the comparison baseline; the proposed high-load design is 35:1 / 0.60 N m. The final design uses the 18/126 second-stage pair (5×7 total reduction).
2. **The final path results use the final design.** The 28 s, 40 s and 47 s references were re-optimized with 35:1 and 0.60 N m. Durations are 187.3496 s, 193.5441 s and 292.7672 s. Same-grid gaps are 0.0000412%, 0.0000424% and 0.0000429%.
3. **Controller benchmark is fairer.** The main result compares independently tuned PID and disturbance observer on the same 96 evaluation cases. The nominal worst-case error is 2.881 mm for PID and 0.690 mm for the observer, a 76.1% reduction. The previous fixed-drag observer ablation is no longer the headline comparison; its figure is retained after the references.
4. **Localization robustness is quantified.** At 500 ppm scale error, 0.25 m marker spacing yields 96/96 nominal passes. Effective spacing up to 0.75 m preserves the 80/96 pass count in the combined stress condition; 1.0 m yields 73/96. This is a spacing sensitivity test, not a missed-detection probability model.
5. **Gear claims are appropriately bounded.** The proposed 126-tooth gear is identified as a redesign. Lewis/Hertz estimates are explicitly preliminary; ISO 6336-2/-3 are cited as the required rating route. No safety factor or safe peak torque is claimed.
6. **Downhill energy is no longer hidden behind power alone.** A 4.8 m descent at 25 degrees releases about 558 J, in addition to the 19.4 W steady descent power estimate. The resistor's thermal duty still needs measurement.
7. **Figures remain intact.** Current figures appear beside the technical sections. Earlier mechanical models, CAD views, animations and the superseded observer-ablation figure remain after the references.

## Remaining reviewer-critical issues

### 1. No physical validation
There are no measured brush torques, wheel--glass friction coefficients, motor temperatures, brake-resistor temperatures, traversal times, tracking errors or cleaning-yield measurements. The paper must continue to identify its results as simulation and design-screening results.

### 2. Gear design is not rated
The simplified Lewis/Hertz screen does not include a material grade/hardness, quality grade, root fillet geometry, manufacturing tolerance, lubrication regime, life cycles, bearing/shaft deflection or ISO load factors. The 8.36 N m servo peak case gives high calculated contact pressure. The peak torque must not be enabled until a full ISO 6336 rating and test are completed.

### 3. Step transition is a necessary-condition screen
The step model prescribes a pivot path and constant assist force. It does not prove that a common shaft, differential, clutch and wheel set can realize the required velocity distribution. At 25 degrees and 25 N external drag, none of the 27 screened cases is feasible at the 0.7 N m torque floor; only 3/27 pass at rated torque. The proposed brush-disengagement mode works only in a narrow low-drag/high-support region. A multibody contact model or physical step test is essential.

### 4. Marker detector remains hypothetical
The simulation assumes timestamped marker crossings and bounded ±0.10 mm marker-coordinate error. It does not model false detections, sensor dropout, event-timestamp jitter, wheel slip, backlash or installation misalignment. The combined stress condition reaches 1.367 mm and only 80/96 cases meet the 1 mm target. Do not claim universal 1 mm accuracy.

### 5. Path optimization scope
The numerical bracket applies to the selected piecewise-affine squared-speed grid, not an unrestricted continuous-time optimum. The reachability baseline is an independent implementation of the published method, not the official TOPP-RA software. The auxiliary axes use kinematic limits and no jerk constraint.

### 6. Motor/drive integration
The motor and drive are catalog candidates. Continuous torque versus speed, current limits, supply architecture, regenerative operation, braking resistor thermal duty, STO and emergency stop behavior need bench verification. The 0.7 N m floor is an assumed stress case, not a measured derating curve.

## Recommended next tests
1. Measure aggregate brush torque over the operating speed range and brush contact pressure.
2. Measure wheel--glass friction and the normal-load share on dry, dusty and wet-glass conditions.
3. Complete ISO 6336-2/-3 rating for both gear stages, including fatigue life and lubrication.
4. Run a motor/drive dynamometer test with the 35:1 ratio, current/temperature logging and downhill regenerative duty.
5. Build the brush clutch and verify brush disengagement time and residual drag.
6. Perform instrumented 10 mm step and 50 mm guide-transition tests.
7. Implement the marker sensor and test detection latency, dropout, false events, marker-coordinate error and wheel slip.
8. Measure cleaning mass removal or reflectance recovery and energy per cleaned area.

## Reproduction
`python validate_v18.py` checks figure and citation coverage and cross-checks final-design retiming, marker-spacing, controller and obstacle-mode claims against the CSVs. The individual numerical scripts are listed in `README.md`.
