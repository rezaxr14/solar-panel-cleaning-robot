# ICEE 2027 — V13 manuscript and reproducible research

## Overleaf
Upload `ICEE2027_V13_Overleaf.zip` to Overleaf and compile `main.tex` with pdfLaTeX. The project includes the IEEEtran class/style, bibliography source and generated bibliography file.

## Figure placement
- Figures 1–7 are placed in the paper body beside the sections that discuss them.
- Figure 8, containing the earlier inclined-plane and circular-wheel/obstacle illustrations, alternate CAD views and animation frames, follows the references.
- The duplicate older free-body drawing has been removed.

## Main engineering results
- STEP-derived wheel radius: 30 mm.
- STEP-derived gear stages: 5:1 and 6:1; total reduction: 30:1.
- The 36 geared-motor operating points in the original report do not meet the 1,592-rpm input speed required for 10 m/min. The MATLAB source labels the prismatic x/z trajectories in metres; the Simscape converter applies no scaling and the revolute trajectory is converted to radians.
- Catalog replacement candidate: A6M60-400H2B1-M17, 400 W, 1.27 N m, 3,000 rpm, 220 V AC.
- At the assumed 0.5-N m referred brush load, the 30:1 drive requires 0.657 N m at 1,592 rpm (109.6 W).
- For that brush load, the motor-limited drive-force capacity is 157.25 N and the worst-case tire–glass traction limit is 149.42 N. The path retiming is therefore traction-limited.
- Fine-grid retiming of the 40-s reference path: 192.5509 s; same-grid numerical gap: 0.0000432%.
- Encoder-based controller: worst peak error 0.619 mm in 96 nominal simulations and 0.815 mm in 480 held-out stress simulations.

## Reproduction
Install `requirements.txt`. From this directory:

```bash
python validate_shared_retime_v13.py
python feedback_controller_v12.py
python stress_feedback_v12.py
```

The shared-drive validation script reproduces the 30:1, 0.5-N m brush-load retiming result and checks the 25.3:1 and 0.6-N m infeasible cases. Earlier scripts and CSV files are retained for provenance.

## Scope
The A6 servo is a catalog candidate, not a purchased or installed motor. The 0.5-N m brush torque is a design scenario, not a measured load. The tracking results are from a reduced-order numerical plant; no physical prototype or cleaning-yield results are claimed.
