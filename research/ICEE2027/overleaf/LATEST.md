# Latest manuscript package

- Current manuscript: **V23**
- Main LaTeX file: main.tex
- Overleaf source archive: ICEE2027_Overleaf.zip
- Compiled preview: preview.pdf (rebuilt by the branch workflow)
- First-page Word companion: ICEE2027_first_page.docx
- Validation command: python validate_v23.py
- In-text graphics: 15 (all 13 V21 graphics retained; 2 analytical figures added).
- Cited references: 15, including ISO 6336-2:2019 and ISO 6336-3:2019 for the required full gear-rating route.
- Mechanical additions: 10-mm step-transition force screen and preliminary Lewis/Hertz demand estimates for both gear stages.
- Obstacle scope: necessary-condition force screen only; no successful traversal or physical validation is claimed.
- Gear scope: stress-demand estimates only; no material-specific safety factor, pitting life or allowable peak torque is claimed.
- Build outputs: ICEE2027_Overleaf.zip, preview.pdf, ICEE2027_first_page.docx, generated V20 figures and CSVs.

- V21 additions: signed descent power, minimum step motor torque, residual brush torque limit, and wheel-speed compatibility. Reproduce with python operating_margins_v21.py.
- The preview remains tracked at preview.pdf in this GitHub directory, alongside the DOCX and source ZIP.

- V22: load redistribution and involute mesh analysis; corrected feedback method description. Reproduce with `python mechanical_design_v22.py`.

- V23: 90 coupled obstacle/transmission cases and 18 localization error budgets; two additional peer-reviewed mobility references; corrected polynomial and controller descriptions. Reproduce with `python codesign_v23.py`.
