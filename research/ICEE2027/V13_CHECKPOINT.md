# V13 checkpoint

## Manuscript
- `main.tex` is the current manuscript.
- `main.pdf` is the compiled eight-page PDF.
- Corresponding author: Dr. Alireza Rezaee.
- Affiliation: College of Interdisciplinary Science and Technology, University of Tehran.

## Figure order
Figures 1–7 are placed next to the relevant technical discussion. Figure 8 is a single, non-floating full-width page after the references containing the older inclined-plane and circular-wheel/obstacle illustrations, alternate CAD views, and two animation frames. The duplicate older force-balance figure and the prior figure-selection workflow are removed.

## Text revision
The abstract now states the engineering problem, the source-data audit, the selected 30:1 drivetrain, the A6 candidate operating point, the shared-drive retiming result, the collocation comparison, and the feedback results. The introduction identifies the shared-actuation problem and the contribution relative to existing path-parameterization work. The conclusion states the design decision and prototype test sequence.

## New verification
`validate_shared_retime_v13.py` repeats the 40-s fine-grid optimization with the 30:1 transmission and 0.5-N m brush-load scenario:
- 30:1, 0.5 N m: 157.25 N drive capacity versus 149.42 N traction capacity; feasible; 192.550887 s.
- 25.3:1, 0.5 N m: 123.50 N drive capacity; maximum uphill acceleration -0.6292 m/s²; infeasible.
- 30:1, 0.6 N m: 138.81 N drive capacity; maximum uphill acceleration -0.0827 m/s²; infeasible.
- Coarse-grid 17-point collocation: 194.942207 s and 30,600 constraint rows.
- Coarse-grid adaptive exchange: 194.887521 s and 5,866 constraint rows.

## Reproducibility and scope
The controller results are reproduced by `feedback_controller_v12.py` and `stress_feedback_v12.py`. The A6 is a catalog candidate, the brush torque is a design scenario, and controller results are reduced-order simulations. No physical prototype results are claimed.
