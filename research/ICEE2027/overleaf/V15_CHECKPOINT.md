# V15 checkpoint

## Completed

- Reframed the paper around shared-drive torque allocation and force-constrained path retiming.
- Replaced the 400-W actuator basis with the 750-W A6M80 brake-equipped candidate and A6-750RS drive data.
- Added motor holding-brake and dynamic-braking-resistor checks.
- Defined the 0.7-N m usable-torque floor as an explicit stress assumption and expanded the torque interval to the 2.39-N m nameplate rating.
- Added the 35:1 gearbox redesign case for 0.6-N m brush torque.
- Applied the 3% force reserve consistently to offline retiming and feedback.
- Recomputed the three path results, fixed-collocation comparison, and reachability comparison.
- Replaced the unfair controller baseline with a matched-constraint fixed-midrange-drag observer.
- Corrected nominal and stress-test accuracy claims.
- Removed internal CAD/source-history narration and moved step-contact screening to supplementary material.
- Compiled a five-page IEEE PDF with resolved citations.

## Remaining

- Measure aggregate brush torque and actual motor continuous torque.
- Confirm brake-equipped motor packaging and safety architecture.
- Measure tire--glass friction and load distribution.
- Measure actuator lag and validate tracking against external position ground truth.
- Verify braking-resistor thermal duty and auxiliary-axis torque limits.

The paper is a simulation-based design study; it does not claim prototype validation.
