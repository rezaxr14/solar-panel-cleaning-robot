# Prototype validation plan — V18 design

The paper reports analytical and simulation results. The following work is required before any of those results are described as measured hardware performance.

## 1. Brush torque and transmission ratio

**Selected candidate:** 35:1 total reduction (5×7), with aggregate brush torque referred to the first-stage output. The numerical design scenario is 0.60 N m; the 30:1 / 0.50 N m case is the baseline.

**Measure:** aggregate torque at the first-stage output while both brushes rotate under representative panel contact pressure, surface dust, brush wear and operating speed. Measure the actual first-stage-output-to-brush speed ratio at the same time.

**Instrumentation:** inline rotary torque transducer on the first-stage output, optical encoder/tachometer on each brush, and contact-force measurement at the brush supports.

**Decision threshold:** if measured aggregate torque exceeds 0.60 N m, recompute the drivetrain envelope before operating at 10 m/min. Do not infer brush-rotation torque from the brush-height linkage force.

## 2. Gearbox qualification

**Selected geometry:** stage 1: 18/90 teeth, module 1 mm; stage 2 redesign: 18/126 teeth, module 2 mm, assumed 40 mm face width. The 126-tooth gear is not in the original CAD and must be manufactured and inspected as a new part.

**Required work:** select gear material and hardness; verify tooth-root geometry, quality grade, backlash, alignment, shaft and bearing deflection, lubrication, contact pattern and fatigue life. Complete an ISO 6336-2 surface-durability rating and ISO 6336-3 tooth-bending rating with application-specific factors.

**Torque protection:** the 8.36 N m catalog peak torque is not an approved operating point. Keep peak torque disabled or clamp it to a gearbox limit established by the complete rating and physical test.

## 3. Motor, drive and braking system

**Selected catalog candidate:** A6M80-750H2B1-M17 with A6-750RS drive. The calculated steady-uphill sizing point for the 35:1 / 0.60 N m scenario is 0.647 N m at 1,856.8 rpm (125.8 W). The 0.7 N m usable-torque floor is an assumed stress case, not a measured derating curve.

**Measure:** continuous torque-speed operation near 1,857 rpm; phase current; motor/drive temperature; acceleration and deceleration duty; regenerative energy; and braking-resistor temperature.

**Equipment:** guarded servo dynamometer, calibrated torque transducer, current probes/power analyzer, thermocouples and resistor thermal logging.

**Braking requirement:** a 4.8 m downhill stroke at 25 degrees releases approximately 558 J, with about 19.4 W steady gravitational power at 10 m/min. Verify the resistor's pulse-energy and repeated-cycle thermal capability. Do not use the motor's holding brake as a dynamic brake.

## 4. Wheel traction and load distribution

**Measure:** normal load at each driven and guide wheel, longitudinal slip and drawbar force on representative glass at 0–25 degrees, under clean and dusty conditions.

**Equipment:** instrumented wheel mounts or load cells, inclinable glass fixture, drawbar load cell, wheel and chassis encoders.

**Decision thresholds:** validate the assumed lower-bound friction coefficient `mu=0.8` and driven-wheel load fraction `beta=0.75`. The selected design's modeled reserved traction capacity is 144.94 N. Recompute the force envelope from measured `mu` and `beta`; do not treat the assumed values as measured material properties.

## 5. Ten-millimetre step transition and brush disengagement

**Measure:** per-wheel load share during approach and pivot, hub-assist force, contact normal, tangential force, wheel torque, slip and guide retention. Measure clutch disengagement time and residual brush drag.

**Conditional numerical case:** 35:1, 0.7 N m usable motor torque, 25-degree incline, local wheel load fraction 0.25, friction coefficient 0.8, external resistance 10 N and a 1 s pivot. With brushes disengaged, the model gives a 41.29–45.72 N assist interval. With 0.60 N m brush torque, no interval exists.

**Test matrix:** 10-mm step; 30-mm wheel; 0.5-, 1- and 2-s commanded transitions; load fractions 0.25, 0.50 and 0.75; representative friction levels; brush engaged and disengaged.

**Acceptance:** verify contact normal remains positive, wheel traction is not exceeded, the common motor torque budget is respected, and the guide wheels remain captured. The local model is a force-allocation screen, not a full contact simulation.

## 6. Absolute-marker localization and tracking

**Measure:** true position from an independent laser tracker or calibrated linear encoder, onboard 17-bit encoder counts, marker sensor event timestamps, commanded/realized motor torque, speed, current, saturation, grade and actuator lag.

**Marker tests:** 0.25–1.0 m spacing; marker coordinate error; event latency/jitter; missed and false detections; installation offset; wheel slip; backlash; repeated travel in both directions.

**Controller tests:** straight and inclined paths, zero crossings, grade-calibration bias, injected encoder noise/delay, brush-load changes and emergency stops.

**Acceptance target:** peak longitudinal error below 1 mm at the specified test speed and acceleration. V18's nominal marker-assisted result is 0.690 mm with 96/96 simulated cases passing. The combined lag/noise/delay/scale-error stress case is 1.367 mm with 80/96 passing, so the 1-mm target is not met in every stress case.

## 7. Cleaning performance and energy

Measure cleaned area, residual dust mass or calibrated optical soiling, panel power recovery, brush speed, contact force and electrical energy. Report energy per cleaned area and cleaning uniformity over repeated trials. No cleaning-yield result is currently claimed.

## Data to archive

Store raw sensor logs, calibration certificates, motor/drive configuration, glass and dust preparation, wheel-load distribution, environmental conditions, gear inspection records, analysis scripts and processed CSVs. Record uncertainty and repeatability for each measured quantity.
