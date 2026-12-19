# ICEE 2027 research checkpoint V7

**CAD- and Catalog-Informed Drivetrain Feasibility and Adaptive Retiming of a Photovoltaic Cleaning Robot**

V7 incorporates the original reports and CAD exports. The new source audit finds a 30:1 CAD-inferred ratio rather than the report's 25.3:1 and an incompatible catalog motor speed range. The proposed shared-drive model and adaptive retiming results are conditional on a replacement motor envelope, not physical measurements. See `ENGINEERING_AUDIT.md` and `SLX_AUDIT.md`.

## Build

Upload the entire Overleaf ZIP, select `main.tex`, and compile with pdfLaTeX. `main.bbl` is supplied for systems without BibTeX; `references.bib` is the source. Standard IEEEtran class/style are included in the ZIP. The six-page draft uses the supplied IEEE conference template; the exact ICEE 2027 page-size and page-limit rules still need confirmation.

## Reproduce

From `research/ICEE2027` in a checkout (or supply paths from an extracted archive):

```
python -m pip install -r requirements.txt
python engineering_audit.py ../../MATLAB
python prepare_cad.py ../../PICS
python audit_slx.py ../../MATLAB/Assem1.slx > slx_audit.json
python analyze.py
python certify.py
python grid_study.py
python exchange.py
python shared_retime.py
python stress.py
python draw_figures.py
python final_figures.py
```

The new `cad_geometry.csv`, `motor_catalog.csv`, `shared_drive.csv` and `shared_retime.csv` were generated using the uploaded CAD files and Phase II catalog transcription. The local SLX audit was executed on the uploaded binary. V6 baseline data remain included for comparison; the original 47-s, 0.1-m/unit adaptive test exceeded its budget, and the stress results are the earlier no-brush benchmark. The shared-drive sweep executes the five feasible combinations and rejects the seven that cannot sustain worst-case uphill motion. No physical experiments or contact-aware Simscape runs were performed. The numerical gap is fixed-grid and uses floating-point calculations.
