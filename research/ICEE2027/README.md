# ICEE 2027 — V10

Upload this ZIP directly to Overleaf and compile `main.tex` with pdfLaTeX and BibTeX. All figures are placed directly at the end of the paper; no atlas or selection macros. Body/reference pages are in IEEE conference format. The three appended figure pages are for editorial selection, not a claim of venue page-limit compliance.

## Reproduce the new analyses
Install `requirements.txt`, then run from this directory:

```
python reachability.py
python feedback_v10.py
python stress_feedback.py
python engineering_checks_v10.py
```

Outputs: `reachability.csv`, `feedback_v10_summary.csv`, `feedback_v10_vertices.csv`, `stress_feedback.csv`, `motor_screen_v10.csv`, `brush_kinematics.csv`, `step_contact_v10.csv`. Earlier scripts and results are retained for provenance and comparison. `engineering_audit.py` and `audit_slx.py` accept original CAD/model source paths. The controller test is a reduced-order numerical plant with assumed motor capacity and drag, not measured data. See `REVIEW_RESPONSE_V10.md` for remaining verification tasks.

Author list: Reza Nadimi, Behrad Mashadi Zamani Jalayer, Alireza Rezaee (corresponding). Final author consent and venue rules to be confirmed.
