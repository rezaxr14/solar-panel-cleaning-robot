# V9 checkpoint

The V9 local Overleaf archive is the complete 7-page working draft with restored original mechanical diagrams, new refined step diagram, selectable Figure 1 variants, figure atlas, full source and data. This commit archives the new numerical studies and referee review without replacing the older branch manuscript. The original mechanical-layout and mechanics PDFs already exist under figures/. The complete V9 LaTeX and binary gallery are in the downloadable Overleaf archive, not in this checkpoint.

Run from research/ICEE2027:
- python fixed_collocation.py
- python speed_headroom.py

Read REVIEW_V9.md for the full critique. The 17-point fixed collocation comparison is substantially stronger than the original uniform baseline. The 8% speed reserve avoids observed speed exceedances at 64 tested vertices at both timesteps, at +8.6% cycle time, but is not a guaranteed governor. The 1 mm peak tracking requirement remains unmet.
