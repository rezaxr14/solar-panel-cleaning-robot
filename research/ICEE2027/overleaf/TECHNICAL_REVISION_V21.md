# V21 technical revision

- Replaced the overcrowded abstract with an operating-margin and control-focused summary; corrected the misleading wording that a 193.544-s retiming reduced a 40-s original path.
- Inverted the V20 shared-force obstacle model to obtain minimum factored motor torque by a convex scalar minimization. For the selected scenario: 0.455 N m unloaded, 0.748 N m loaded, residual brush limit 0.502 N m at the 0.7 N m floor. Of 81 scenarios only 11 have a nonempty constant-assist contact/traction interval independently of the motor cap.
- Added ideal rolling kinematic compatibility: 5.48 degrees relative rotation, 2.87 mm circumferential displacement. This is a design requirement for a differential/compliant/independent drive, not evidence one is already installed.
- Separated signed shaft power from the conservative magnitude torque sizing envelope. At 25 degrees and 10 m/min, 0.60 N m resisting brush torque gives positive motor power even in descent. Zero brush load gives regeneration. Electrical conversion losses and transient thermal qualification are not inferred.
- Preserved all 13 previous figure references and both mechanical contributions. The existing numerical cases, scripts and figures are retained.
- CI regenerates the new datasets, validates thresholds and compiles the tracked preview PDF, first-page DOCX and Overleaf ZIP.
