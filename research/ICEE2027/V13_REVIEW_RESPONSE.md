# V13 revision record and remaining reviewer risks

## Changes made in V13

1. Rewrote the abstract around the engineering problem, why shared wheel–brush actuation matters, the source-derived 30:1 transmission, the failed original motor choices, the A6 candidate operating point, the retiming result, and the measured numerical tracking metrics.
2. Rewrote the introduction to distinguish the paper's contribution from existing PV cleaning work and established time-optimal path parameterization.
3. Placed Figures 1–7 beside the corresponding discussion: robot/CAD architecture, mechanical model, motor audit, gear-ratio window, step assistance, retiming comparison, and tracking results.
4. Moved the older inclined-plane and circular-wheel/obstacle illustrations, alternate CAD views, and animation frames to one full-width Figure 8 after the references. Removed the duplicate older force-balance drawing.
5. Reran the fine-grid adaptive optimizer with the 30:1 transmission and the 0.5-N m referred brush-load scenario. The 40-s source path takes 192.550887 s; the same-grid lower bound is 192.550804 s and the gap is 0.0000432%.
6. Verified that the 30:1, 0.5-N m case is traction-limited: 157.25 N drive capacity exceeds the 149.42 N traction limit. The 25.3:1 case cannot sustain uphill motion at the same brush load.
7. Added the reproducible script and CSV output for the shared-drive retiming validation.
8. Removed editorial notes and duplicate figures from the manuscript appendix.
9. Corrected the path-coordinate description using the original MATLAB labels and Simscape audit: the prismatic x/z trajectories are metre-valued, the physical-signal converters apply no scaling, and the angular source is converted from degrees to radians.

## Remaining technical risks that cannot be resolved by editing

- The 0.5-N m brush torque is a design scenario. It must be measured on the physical brush/transmission.
- The A6 motor is a 220-V AC catalog candidate. The actual supply/inverter, drive wiring, braking resistor thermal rating, and downhill duty cycle need hardware checks.
- Wheel–glass friction and driven-wheel normal-load share are assumed ranges. They require measurement on the intended panel surface.
- The wheel-step calculation is a local rigid-wheel model. Full-vehicle contact, guide retention, chassis compliance, and linkage clearance require multibody or physical validation.
- The 1-mm tracking result is from a reduced-order simulation with stated encoder noise, delay, and force-response scenarios. It is not a hardware accuracy claim.
- Cleaning efficiency and energy per cleaned area have not been measured.

## Reviewer positioning

The paper's strongest defensible contribution is the integrated, source-grounded correction of the shared-drive design and the resulting coupling between brush torque, traction, motor operating point, path timing, and feedback control. The adaptive exchange algorithm is a specialized constraint-generation method; the manuscript does not claim a new general-purpose TOPP algorithm or superiority in runtime over reachability methods.
