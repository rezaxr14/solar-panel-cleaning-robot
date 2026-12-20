# Latest manuscript package

- Current source: **V26**
- Main manuscript: main.tex
- Tracked PDF: preview.pdf
- Overleaf archive: ICEE2027_Overleaf.zip
- Word companion: ICEE2027_first_page.docx
- Validation: python validate_v26.py
- Graphics: 10 embedded files; Fig. 1 combines original CAD images and face-on STEP projections, Fig. 2 is redrawn at column width. Earlier original assets preserved.
- References: 15.
- New analyses: candidate gear contact calculations, independent controller calibration, force-headroom and transition-preview sensitivity.
- The build generates the scientific result table from simulation output before compilation.
- The PDF/ZIP/DOCX are updated only after successful validation.

- Reproduce Figures 1 and 2 with `python revise_cad_figures_v26.py` (CadQuery, Matplotlib, Pillow; original PICS and MATLAB directories required).

- CAD renderer selects the actual tooth-rim section at mid-face width and checks the STEP outer diameter and tooth perimeter; the original oblique gear view remains included. CI renders figures before rerunning numerical studies.
