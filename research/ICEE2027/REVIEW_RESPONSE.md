# Revision audit — V6

## New evidence and algorithm

- Replaced one-shot repair as the principal method with adaptive polynomial-extrema exchange. At every iteration, the outer relaxation gives a numerical lower bound and a repaired candidate gives a feasible upper bound; the algorithm retains the best bounds.
- Tested eight new cases, including four grid sizes for the 40-s path. At 0.2 s, the earlier best upper bound 218.0195 s falls to 194.8875 s (10.61% shorter); the gap falls from 12.4065% to below 0.001%. The new 0.025-s metre-scale results are 186.3534, 192.5509 and 291.7570 s. These are fixed-grid numerical bounds, not unrestricted continuous-time optima.
- Added the exact SLX block IDs, direct source-to-converter-to-joint connections, converter `Unit=1`, `InputMotion` and `ComputedTorque` settings and disabled actuation sensing. This supports metre-scale prismatic interpretation and confirms prescribed motion; the geometric frame and actual displacement calibration still require MATLAB compilation and inspection. A limited search for contact-related names did not find matches; this does not exclude alternative contact implementations.
- Added the semi-infinite programming literature context and MathWorks converter reference. The exchange technique is an application of established constraint generation, not a claim to invent exchange methods.
- Retained the V5 320-run reduced-order tracking study as a separately identified benchmark, not a new test of the exchange reference. The 1-mm target remains unmet.

## Remaining acceptance-critical evidence

1. Exact continuous motor torque-speed and thermal performance at the required gearbox input speed; identify whether the ZGA37 torque is rated or stall.
2. Measured rolling/brush resistance, wheel load distribution and wheel-glass friction. The model's uncertainty envelope is assumed; the original design resistance may make steady uphill travel infeasible.
3. Compile Simscape, audit joint frames and actual contact implementation, repair unsupported import constraints, and execute force-driven contact and tracking tests. The supplied audit is static.
4. Characterize the lateral mechanism with linkage geometry and contact transitions, and experimentally measure 10-mm step and 50-mm offset crossing.
5. Verify author approval, venue page/paper-size requirements, and rights to third-party base CAD geometry. The original CAD images are already in the repository and are linked to the branch's manuscript build; the local ZIP uses a vector schematic fallback unless the original PNGs are copied in.
