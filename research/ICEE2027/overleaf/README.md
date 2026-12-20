# ICEE 2027 — Manuscript source package (V23)

**Main manuscript:** main.tex  
**Overleaf source archive:** ICEE2027_Overleaf.zip  
**Compiled preview:** preview.pdf  
**First-page Word companion:** ICEE2027_first_page.docx

V21 extends the directional power and obstacle operating-margin calculations. The underlying V20 study develops the shared wheel--brush drivetrain study and restores two mechanical analyses as explicit, reproducible contributions rather than deleting them when their initial claims were too broad.

## Manuscript contributions

1. Branch-coupled drivetrain sizing and discrete gear-ratio co-design for the 30:1 baseline and 35:1 redesign.
2. A 10-mm wheel-step transition force screen that simultaneously checks local contact, friction, remaining-wheel traction and the shared-drive torque budget. It is explicitly a necessary-condition screen, not proof of successful traversal.
3. Preliminary Lewis tooth-root bending and Hertz pitch-contact stress demands for both gearbox stages, using CAD-derived tooth counts, modules and face widths. The calculation reports assumptions and width sensitivity but does not invent a material safety factor.
4. Force-constrained path retiming and a matched longitudinal disturbance-observer / filtered-PID comparison with marker-assisted localization.

The paper reports numerical and analytical design-screen results only. It does not claim prototype performance, a qualified gearbox, verified obstacle traversal, measured cleaning yield or measured energy per cleaned area.

## Figure preservation

Figures are research assets and must not be deleted to make the manuscript shorter or to avoid a difficult reviewer comment. V20 retains all ten previously cited graphics and adds the mechanical free-body diagram, step-transition feasibility plot and gear-stress-demand plot. Historical and alternative figures remain in figures/alternatives/ and the research repository. New versions are added with versioned filenames; existing figures are not overwritten or silently removed.

## Build and validation

The branch workflow regenerates the step and gear CSVs/plots, compiles main.tex, rebuilds the minimal Overleaf ZIP, regenerates the first-page DOCX and refreshes preview.pdf. It runs validate_v23.py before committing generated artifacts.

## Reproduction

Run these commands from the Overleaf directory:

- python obstacle_screen_v20.py
- python gear_screen_v20.py
- python plot_v20.py
- python operating_margins_v21.py
- python mechanical_design_v22.py
- python codesign_v23.py
- python package_overleaf.py
- python validate_v23.py

The step model is a prescribed single-wheel pivot with a constant-assist interval. The gear model is a preliminary Lewis/Hertz stress-demand calculation. Neither substitutes for multibody contact validation or an ISO 6336 rating using verified material, manufacturing, lubrication and life data.

## V21 engineering design requirements

The new step threshold, wheel compatibility and descent power CSV files quantify minimum actuator torque, residual brush load and relative wheel motion. They are generated and checked before the PDF is compiled. The tracked preview PDF is retained at the stable repository path; older previews remain accessible in Git history.

V22: run `python mechanical_design_v22.py` to reproduce 1,428 step geometry/load/friction scenarios and the line-of-action pressure results. All thirteen previous graphics remain, and two new analytical plots are included. The publication package excludes internal development records.

## V23

`codesign_v23.py` reproduces the high-drag step sizing and marker error budgets. The 35:1 transmission remains the motion-control benchmark; 37.78:1 and 40:1 are conditional alternative mechanical designs. The publication package retains all 15 V22 graphics. Reviewer assessments are maintained outside the Overleaf directory.
