# ICEE 2027 — Manuscript source package (V19)

**Main manuscript:** `main.tex`  
**Overleaf source archive:** `ICEE2027_Overleaf.zip`  
**Compiled preview:** `preview.pdf`  
**First-page Word companion:** `ICEE2027_first_page.docx`

The manuscript is organized around one research problem: allocating a shared motor's finite torque between photovoltaic-brush loading and wheel traction, then using the resulting force envelope in path retiming and longitudinal feedback control.

## Manuscript scope

V19 contains three connected contributions:

1. A branch-coupled drivetrain model and discrete gear-ratio selection for the stated brush-load and motor-torque scenarios.
2. Force-constrained path retiming using a piecewise-affine squared path rate and polynomial-extrema constraints.
3. A longitudinal disturbance-observer controller, a matched filtered-PID comparison, and simulated absolute-marker correction under encoder-scale and load disturbances.

The manuscript reports numerical simulation results only. It does not claim prototype performance, qualified gear strength, step-crossing capability, measured cleaning yield, or measured energy per cleaned area. The 35:1 second-stage gear is a proposed ratio/packaging design; material-specific strength and fatigue qualification remain outside the paper's scope.

## Overleaf package

The source archive is intentionally limited to the files required to compile the article:

- `main.tex`
- `references.bib` and the compiled `main.bbl`
- `IEEEtran.cls` and `IEEEtran.bst`
- Only the figure assets referenced in the manuscript

Review notes, audit documents, development scripts, numerical CSVs, and historical illustrations remain in the GitHub research directory and are not placed in the Overleaf ZIP.

## Build and validation

The GitHub Actions workflow compiles the manuscript first, creates the minimal Overleaf archive from the compiled source, runs `validate_v19.py`, regenerates the first-page Word companion, and refreshes `preview.pdf`. The workflow commits the three generated deliverables to the `research/icee2027` branch.

## Reproduction

Install the packages in `requirements.txt`. From this directory:

```bash
python validate_shared_retime_v17.py
python baselines_v19.py
python marker_spacing_v18.py
python run_feedback_v17.py
python validate_v19.py
```

The numerical scripts and source datasets remain available in this repository; they are not bundled into the Overleaf upload archive. The solver runtimes in the manuscript are single-run measurements from one common environment; rerunning the benchmark can change wall-clock values, so update the comparison table if the archived CSV is regenerated.
