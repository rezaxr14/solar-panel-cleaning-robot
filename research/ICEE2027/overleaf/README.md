# ICEE 2027 — Overleaf project (V18)

**Main file:** `main.tex`  
**Current preview:** `preview.pdf`  
**First-page Word companion:** `ICEE2027_first_page.docx`

This folder is the current working source for the ICEE 2027 manuscript. It contains the complete LaTeX project, IEEE class/style, all current and historical figures, scripts, numerical outputs, and review/validation records. The current technical figures are placed in the relevant sections. Older mechanical/CAD/animation figures and the superseded V15 observer-ablation plot remain after the references; no figure assets have been deleted.

## Compile in Overleaf
1. Upload the project archive or this folder to Overleaf.
2. Set `main.tex` as the main document.
3. Select **pdfLaTeX**.
4. The generated `main.bbl` is included. If references change, run BibTeX and compile twice.

## V18 additions and corrections
- Finalized the paper's selected design as the 35:1 (5×7) drivetrain with a 0.60 N m aggregate brush-load scenario. The 30:1/0.50 N m design remains the explicit baseline.
- Re-ran the fine-grid path optimizer for the final 35:1 design and archived all three reference-path results in `shared_retime_v17.csv`.
- Removed the superseded fixed-drag observer ablation from the main results. Its figure is retained after the references. The main controller comparison is the independently tuned PID versus the disturbance observer.
- Added marker-spacing sensitivity at 0.25, 0.50, 0.75 and 1.00 m (`marker_spacing_v18.csv`).
- Added ISO 6336-2 and ISO 6336-3 references and explicitly classified the Lewis/Hertz gear calculations as preliminary screening, not a gear rating.
- Quantified the 558 J gravitational energy released over a 4.8 m downhill stroke; resistor thermal duty remains a hardware validation item.
- Updated `engineering_v17.py` so STEP face-width extraction accepts either the original ZIP archive or the repository's `MATLAB/` directory.

## Reproducibility
Install `requirements.txt`. From this directory:

```bash
python engineering_v17.py /path/to/solar-panel-cleaning-robot
python validate_shared_retime_v17.py
python marker_spacing_v18.py
python run_feedback_v17.py
python validate_v18.py
```

The `engineering_v17.py` command can also be run without an argument; in that case it uses the archived 30/40 mm face-width inputs. To re-extract widths, pass the cloned repository root containing `MATLAB/` or the original STEP ZIP archive.

## Scope
The reported performance results are simulations and analytical screens, not physical measurements. The 35:1 gear is a proposed redesign; its material-specific ISO 6336 rating, shaft/bearing loads, lubrication and torque limit remain to be completed. The obstacle mode assumes a feasible force allocation and requires a full contact simulation or prototype test. The marker detector is a proposed sensor, not a selected or tested device. The combined tracking stress test does not meet the 1 mm target in every case (80/96 pass).

## Automatic GitHub refresh
The repository workflow `.github/workflows/icee-overleaf-build.yml` rebuilds `preview.pdf` and `ICEE2027_first_page.docx` whenever `ICEE2027_Overleaf.zip` or `build_first_page.py` changes on `research/icee2027`. The archive is the source of truth; the separate PDF and DOCX are generated review artifacts.
