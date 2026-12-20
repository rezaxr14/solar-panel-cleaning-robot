# ICEE 2027 — Overleaf project (V18)

**Main file:** `main.tex`  
**Full Overleaf source archive:** `ICEE2027_Overleaf.zip`  
**Compiled preview:** `preview.pdf`  
**First-page Word companion:** `ICEE2027_first_page.docx`

This folder is the current working source for the ICEE 2027 manuscript. It contains the complete LaTeX project, IEEE class/style, all current and historical figures, scripts, numerical outputs, and review/validation records. Current technical figures are placed in the relevant sections. Earlier mechanical/CAD/animation figures and the superseded observer-ablation plot remain after the references; no figure assets have been deleted.

## Compile in Overleaf
1. Download `ICEE2027_Overleaf.zip` from this folder and upload it to Overleaf.
2. Set `main.tex` as the main document.
3. Select **pdfLaTeX**.
4. The generated `main.bbl` is included. If references change, run BibTeX and compile twice.

## Automatic GitHub refresh
The repository workflow `.github/workflows/icee-overleaf-build.yml` refreshes the source archive, `preview.pdf` and `ICEE2027_first_page.docx` whenever a file in this folder changes. For each source push it packages the current source, compiles the paper, runs `validate_v18.py` against figure references, citations, final-design retiming, marker-spacing, controller and step-transition data, regenerates the first-page Word companion, checks that all three deliverables are non-empty, and commits the refreshed artifacts. Temporary `.tmp` files are removed. Generated artifact commits do not trigger an endless rebuild.

## V18 engineering changes
- Final selected candidate: 35:1 (5×7) drivetrain with a 0.60 N m aggregate brush-load scenario; the 30:1 / 0.50 N m configuration remains the baseline.
- Re-ran the fine-grid path optimizer for the final 35:1 design; results are archived in `shared_retime_v17.csv`.
- Removed the superseded fixed-drag observer ablation from the main results. Its figure remains after the references; the main controller comparison is the independently tuned PID versus disturbance observer.
- Added absolute-marker spacing sensitivity from 0.25 to 1.00 m (`marker_spacing_v18.csv`).
- Added ISO 6336-2 and ISO 6336-3 references. Lewis/Hertz calculations are explicitly preliminary screens, not gear ratings.
- Quantified the 558 J gravitational energy released over a 4.8 m downhill stroke; braking-resistor thermal duty remains a hardware validation item.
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

`engineering_v17.py` can also run without an argument; it then uses the archived 30/40 mm face-width inputs. To re-extract widths, pass the cloned repository root containing `MATLAB/` or the original STEP ZIP archive.

## Scope
All performance values are numerical results, not physical measurements. The 35:1 gear is a proposed redesign; its material-specific ISO 6336 rating, shaft/bearing loads, lubrication and torque limit remain to be completed. The obstacle mode assumes a feasible force allocation and requires a full contact simulation or prototype test. The marker detector is proposed, not a selected or tested device. The combined tracking stress condition does not meet the 1 mm target in every case (80/96 pass).