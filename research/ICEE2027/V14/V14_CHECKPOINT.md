# V14 checkpoint

## Manuscript outputs
- `main.pdf`: eight-page archival manuscript with Figure 8.
- `main_submission.pdf`: seven-page candidate without the archival Figure 8 page.
- `main.tex` and `main_submission.tex`: corresponding LaTeX sources.
- `ICEE2027_first_page.docx`: Word companion for the first page, following the archived ICEE 2026 instruction for LaTeX submissions.

## V14 changes
- Step-contact model reconciled to the 0.7 N m lower-bound torque case and a 3% reserve on both motor and remaining-wheel force limits.
- Feasible step cases: 18/27 at 0.7 N m and 24/27 at the 1.27 N m catalog rating.
- At 50% local wheel load, `mu=0.8`, 1-s step: 42.5 N minimum hub assistance versus 96.6 N reserved remaining-wheel traction at the 0.7 N m floor.
- Brush torque defined as aggregate torque at the first-stage output; 0.5 N m is a design scenario, not a measurement.
- Motor point 0.657 N m / 109.6 W / 1.29 A identified as a factored sizing equivalent, not measured draw.
- Holding-brake and drive dynamic-braking functions distinguished.
- Vertical trajectory limits corrected to m/s and m/s².
- CAD renders of the unidentified third-party base chassis removed. Figure 1 is a redrawn schematic; Figure 8 is a project-generated conceptual illustration only.
- All 28-, 40- and 47-s source paths rerun with the 30:1, 0.5 N m shared-drive parameters.
- Motor selection, design window, feedback controller and five held-out stress cases rerun.

## Verified key numbers
- 30:1 motor input speed at 10 m/min: 1,591.55 rpm.
- Factored sizing point at 0.5 N m first-stage brush torque: 0.65732 N m, 109.55 W, 1.289 A equivalent.
- Gear ratio interval from catalog motor ratings: 12.52:1–56.55:1.
- 30:1 drive force capacity: 157.25 N; worst-case traction limit: 149.42 N.
- Fine-grid 40-s path: 192.550887 s; same-grid gap 0.0000432%.
- Feedback: 0.619 mm nominal worst peak; 0.815 mm held-out stress worst peak.

## Audit
`python audit_v14.py` passes. It checks numeric results, figure paths, citations, PDF page counts and letter page size. Only underfull hbox warnings remain; there are no overfull boxes, undefined citations or unresolved references.

## Submission status
The ICEE 2027 announced full-paper deadline is 11 December 2026, which has passed as of 20 December 2026. No extension has been verified. The 2027 portal must confirm eligibility before submission. The 2026 archive required six pages, allowed extra pages up to ten for a fee, and required a Word first page alongside LaTeX; those rules are a precedent only until the 2027 instructions are confirmed.
