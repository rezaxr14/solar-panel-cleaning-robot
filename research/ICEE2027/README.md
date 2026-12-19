# ICEE 2027 research checkpoint V6

**Adaptive Constraint Generation for Force-Constrained Retiming of an Inclined Photovoltaic Cleaning Robot**

This directory contains the manuscript, original-source audit, Python numerical experiments, CSV results and publication figures. The original robot project on `main` is unchanged. Use `main.tex` in Overleaf; the IEEEtran conference class and BibTeX style are supplied in the Overleaf ZIP. The compiled draft is six pages using the current schematic fallback. The original CAD images are included on the GitHub research branch; use those for the repository build. Check the final conference-specific page and paper-size requirements.

## Reproduce

Run with Python 3, NumPy, SciPy and Matplotlib. From this directory:

```
python -m pip install -r requirements.txt
python analyze.py
python certify.py
python grid_study.py
python exchange.py
python stress.py
python draw_figures.py
python final_figures.py
python audit_slx.py ../../MATLAB/Assem1.slx > slx_audit.json
```

`exchange.py` performs adaptive polynomial-extrema constraint generation, including eight completed tests. The 47-s, 0.1-m/unit exchange case exceeded the original execution budget; its one-shot result is in `certificate.csv`. Runtimes are host-dependent. The force-reserve tracking results are the prior one-shot benchmark, not new exchange-plan tracking results. Original SLX XML block identifiers were independently inspected through the GitHub integration; the audit script is supplied for checkout-based reproduction and has not been run locally on the binary model. `SOURCE_AUDIT.md` and `SLX_AUDIT.md` document provenance. `REVIEW_RESPONSE.md` records the remaining limitations.

The LP and polynomial-root calculations use floating point. The bracket is for the fixed grid and assumed reduced-order force model, not an interval-arithmetic proof or physical experiment. No measured actuator curve, contact-aware multibody result, or cleaning-efficiency result is claimed.
