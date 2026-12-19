# Static inspection of the released Simscape model (V6)

The exact Git blob `cb3287c24aa3155fb3b3378e5cb02cfd7c73ac4b` (`MATLAB/Assem1.slx`, main) was read via the GitHub integration and its ZIP central directory and stored XML entries inspected. No MATLAB model was executed. The following block identifiers are from the actual XML, not reconstructed illustrations.

| Scenario XML | x source → converter → joint | z source → converter → joints | theta source → converter → joint |
|---|---|---|---|
| system_3705.xml | 3679 → 3101 → 3686 | 3680 → 3681 → 3687, 3690, 3704 | — |
| system_3715.xml | 3722 → 3744 → 3728 | 3723 → 3745 → 3729, 3730, 3731 | — |
| system_4331.xml | 4338 → 4360 → 4344 | 4339 → 4361 → 4345, 4347 | 5082 → 5085 → 5086 |

All seven converters specify `Unit=1` and `FilteringAndDerivatives=provide`, with direct workspace-position inputs and successive derivative blocks wired to ports 2 and 3. The listed joints specify `MotionActuationMode=InputMotion`, `TorqueActuationMode=ComputedTorque`, and `SenseTorqueForce=off`. The prismatic joints have `PositionTargetValueUnits=m`, and the revolute joint has `PositionTargetValueUnits=deg` (this is the target parameter, not the motion port). The source theta script explicitly converts degrees to radians. MathWorks documents `Unit=1` as no scaling; destination units apply. A metre-scale prismatic interpretation is therefore supported by the stored model, although a MATLAB compile and geometric frame check are still needed before treating it as a physical displacement calibration. The angular input is consistent with the default radian motion port, not degrees.

No occurrences of the strings `Spatial Contact Force`, `SpatialContactForce`, `Coulomb` or `Friction Force` were found in the inspected stored XML entries. This limited string search does not exclude other contact implementations. Motion input and automatic force computation demonstrate that these prescribed-motion paths are not themselves closed-loop wheel-traction tests. The 3/6 source-unit auxiliary translations are not evidence of 10-mm step clearance or 50-mm lateral-offset compensation.

Reproduce the static inspection on a checked-out repository with `python audit_slx.py ../../MATLAB/Assem1.slx > slx_audit.json` from this directory. MathWorks reference: https://www.mathworks.com/help/simscape/ref/simulinkpsconverter.html and https://www.mathworks.com/help/sm/ref/prismaticjoint.html.

V7 update: `audit_slx.py` executed locally on the uploaded archive's actual binary; output is `slx_audit.json`. Git blob SHA-1 matches the source above. No Simulink runtime or physical contact results were obtained.
