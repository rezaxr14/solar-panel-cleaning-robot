# V8 supplemental research checkpoint

Title: Shared-Drive Co-Design and Adaptive Retiming for an Inclined Photovoltaic Cleaning Robot.

The full six-page V8 manuscript, updated author block and CAD/video figures are in the separately delivered ICEE2027_V8_Overleaf.zip. Its SHA-256 is 1f344efb9536225e6f4259c28e10f10d1d976fd8e001b8b4a87b04c1417e062a. PDF SHA-256: 27cc0b396a0d95ad49ec5e8da13bd4da090c3621a62d6d5d0ad4280d9e1539ef. The previous main.tex is preserved until the local artifact can be transferred exactly.

New runnable analyses:
- python design_window.py
- python coupled_tracking.py
- python verify_v8.py (after regenerating the full vertex dataset)
- python prepare_animation_frames.py ../../Animations

The V8 ratio window is [28.1676,33.9292] for 0.5 Nm aggregate brush torque, 0.2 m/s^2 uphill acceleration, 10 m/min, and a hypothetical continuous 0.7 Nm / 120 W / 1800 rpm replacement envelope. The 30:1 CAD reduction lies inside the interval. The 0.6 Nm acceleration case has no feasible reduction.
The local run checked 12,012 direct force-envelope comparisons and reconciled all 512 tracking runs. The committed summary retains the eight aggregate rows. At 20 ms modeled force lag, worst peak and RMS errors are 23.437/3.695 mm with fixed resistance feedforward and 7.512/0.885 mm with the estimator. The 1 mm peak requirement remains unmet; the model records speed overshoot instead of applying a governor. Results are numerical, with ideal velocity and delivered force observation.
The supplied videos are source CAD animations. Selected frame times are 15.5 s and 5.8 s, with crops recorded in the script.

Author block requested for V8: Reza Nadimi, Behrad Mashadi Zamani Jalayer, Alireza Rezaee (corresponding author), Department of Mechatronics, School of Intelligent Systems, College of Interdisciplinary Science and Technology, University of Tehran. Coauthor consent and venue requirements must be verified before submission.
