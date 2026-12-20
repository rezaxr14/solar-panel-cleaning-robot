# Prototype validation plan

The paper is a source-based design and simulation study. The following tests are needed before converting its conditional results into hardware claims.

## 1. Brush torque and transmission ratio

**Measure:** aggregate torque at the first-stage output while both brushes rotate under representative panel contact pressure, surface dust, brush wear and operating speed. Measure the actual first-stage-output-to-brush speed ratio `k_b` at the same time.

**Instrumentation:** inline rotary torque transducer on the first-stage output, optical encoder/tachometer on each brush, and contact-force measurement at the brush supports.

**Decision thresholds:** the nominal model uses 0.5 N m aggregate first-stage brush torque. The 30:1 drive loses uphill feasibility near 0.587 N m at the 0.7 N m motor-torque floor in the stated worst-case load model. Treat a measured value near or above that threshold as a drivetrain redesign trigger; do not infer brush torque from the brush-height linkage force.

## 2. Motor and servo drive

**Measure:** continuous torque-speed operation at approximately 1,592 rpm; phase current; motor and drive temperature; acceleration/deceleration duty; regenerative energy; and braking-resistor temperature.

**Equipment:** guarded servo dynamometer, calibrated torque transducer, current probes/power analyzer, thermocouples and resistor thermal logging.

**Decision thresholds:** verify the factored sizing requirement of 0.657 N m at 1,592 rpm against the available continuous motor/drive envelope and the 0.7 N m lower-bound torque assumption used by the robust planner. The 0.657 N m and 109.6 W figures are factored sizing equivalents, not measured draw. Verify the external resistor's resistance and thermal rating against the actual downhill duty. Do not use the motor's holding brake as a dynamic brake.

## 3. Wheel traction and load distribution

**Measure:** normal load at each driven and guide wheel, longitudinal slip and drawbar force on representative glass at 0–25 degrees, under clean and dusty conditions.

**Equipment:** instrumented wheel mounts or load cells, inclinable glass fixture, drawbar load cell, wheel and chassis encoders.

**Decision thresholds:** validate the assumed lower-bound friction coefficient `mu=0.8` and driven-wheel load fraction `beta=0.75`. The modeled worst-case traction capacity is 149.42 N before the 3% reserve. Recompute the force envelope from measured `mu` and `beta`; do not treat the assumed values as measured material properties.

## 4. Ten-millimetre step transition

**Measure:** per-wheel load share during approach and pivot, hub-assist force, contact normal, tangential force, wheel torque, slip and guide retention.

**Test matrix:** 10-mm step; 30-mm wheel; 0.5-, 1- and 2-s commanded transitions; load fractions 0.25, 0.50 and 0.75; representative friction levels.

**Decision thresholds:** under the 0.7 N m lower-bound torque case and 3% force reserve, the local model predicts 42.5 N minimum hub assistance at 50% local wheel load and `mu=0.8`, against 96.6 N remaining-wheel traction. The local model predicts no feasible solution at 75% local wheel load. Verify these loads and contact conditions on the full vehicle before relying on the local model.

## 5. Fifty-millimetre lateral-guide offset

**Measure:** lateral force, linkage angle, displacement, servo torque/current, mechanical efficiency, load sharing and clearance through the complete 50-mm travel.

**Decision threshold:** the report's factored servo estimate recomputes to 16.0 N m under its assumed load/pivot model. The linkage Jacobian and efficiency must be measured before choosing the servo; 50 mm remains a target, not a validated offset.

## 6. Tracking controller

**Measure:** true position from an independent laser tracker or calibrated linear encoder, onboard 17-bit encoder counts, commanded/realized motor torque, speed, current, saturation, grade and actuator lag.

**Test matrix:** straight and inclined paths, both travel directions, zero-crossings, grade-calibration bias, injected encoder noise/delay, brush load changes and emergency stops.

**Acceptance target:** peak longitudinal tracking error below 1 mm at the specified test speed and acceleration, with no uncommanded speed overshoot or loss of contact. The paper's 0.619-mm nominal and 0.815-mm stress values are simulation results only.

## 7. Cleaning performance and energy

Measure cleaned area, residual dust mass or calibrated optical soiling, panel power recovery, brush speed, contact force and electrical energy. Report energy per cleaned area and cleaning uniformity over repeated trials. No cleaning-yield result is currently claimed.

## Data to archive

Store raw sensor logs, calibration certificates, motor/drive configuration, glass and dust preparation, wheel-load distribution, environmental conditions, analysis scripts and processed CSVs. Record uncertainty and repeatability for each measured quantity.
