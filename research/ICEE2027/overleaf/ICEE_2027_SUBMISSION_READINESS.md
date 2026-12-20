# ICEE 2027 submission readiness — V18

## Venue and schedule

- **Venue:** 35th International Conference on Electrical Engineering (ICEE 2027), Shahed University, Tehran, Iran.
- **Dates:** 18–20 May 2027.
- **Relevant topic:** Control Engineering.
- **Published full-paper deadline:** 11 December 2026.
- **Published notification date:** 19 February 2027.
- **Published final-paper deadline:** 12 March 2027.
- **Status as of 20 December 2026:** the announced initial full-paper deadline has passed. No official extension or reopened submission window has been verified. If no initial paper was submitted, obtain written confirmation from the conference secretariat before expecting a late submission to be accepted. The final-paper deadline is not a substitute for the initial submission deadline.
- **Conference portal:** https://iceeconf.ir/2027. Its current submission status and any extension must be confirmed directly with the organizers.

The schedule and topic information above reflect the conference call records retained during preparation. Reconfirm all dates and requirements with the organizers before upload.

## Format precedent — not confirmed for 2027

The archived official ICEE 2026 author instructions stated that:
- standard papers were limited to six pages, with additional pages accepted up to ten pages for a fee;
- English papers had Word and LaTeX templates;
- when LaTeX was used, the first page also had to be uploaded as a Word file.

These are **2026 instructions**, not verified 2027 rules. Confirm the 2027 template, paper-size setting, page limit, extra-page fees, first-page Word requirement, similarity threshold, copyright form and PDF validation steps before submission.

## Current V18 manuscript package

- **Main source:** `main.tex` — V18, titled *Shared-Drive Co-Design and Simulation-Based Motion Control of an Inclined Photovoltaic Cleaning Robot*.
- **Compiled preview:** `preview.pdf` — 11 pages in the current archival build. It includes the technical paper and additional mechanical/CAD/animation illustrations after the references. Do not assume this page count complies with the 2027 submission limit.
- **Overleaf source archive:** `ICEE2027_Overleaf.zip` — source files, bibliography, IEEE class/style, figures, scripts and numerical outputs.
- **First-page Word companion:** `ICEE2027_first_page.docx` — regenerated from the current LaTeX title, author block, abstract and keywords.
- **Bibliography:** `references.bib` and generated `main.bbl`.
- **Technical audit:** `TECHNICAL_AUDIT_V18.md`.
- **Internal peer review:** `V18_PEER_REVIEW.md`.
- **Hardware test requirements:** `PROTOTYPE_VALIDATION_PLAN.md`.
- **Automated consistency check:** `python validate_v18.py`; the GitHub Actions build runs it before refreshing the Word/PDF artifacts.

The older `main_submission.pdf` / `main_submission.tex` references in prior readiness notes are not the current V18 package. Use the files listed above as the current source of truth.

## Portal metadata draft

- **Title:** Shared-Drive Co-Design and Simulation-Based Motion Control of an Inclined Photovoltaic Cleaning Robot
- **Authors:** Reza Nadimi; Behrad Mashadi Zamani Jalayer; Alireza Rezaee
- **Affiliation:** Department of Mechatronics, School of Intelligent Systems, College of Interdisciplinary Science and Technology, University of Tehran, Tehran, Iran
- **Corresponding author:** Dr. Alireza Rezaee — arrezaee@ut.ac.ir
- **Suggested topic:** Control Engineering
- **Keywords:** photovoltaic cleaning robot; shared drivetrain; traction constraints; path retiming; disturbance observer; absolute-position correction

## Required author decisions before submission

1. Confirm whether an initial paper was submitted by 11 December 2026. If not, ask the secretariat whether late initial submissions are accepted; do not assume the March final-paper date permits a new submission.
2. Confirm author names, order, affiliations, corresponding-author email and approval from every coauthor.
3. Confirm the 2027 template, page count, extra-page fees, first-page Word requirement, similarity threshold, copyright form and PDF validation system.
4. Confirm that source-derived geometry may be used. The base chassis CAD is identified elsewhere in the project as originating from an unknown third party. The manuscript avoids claiming authorship of that base geometry; confirm whether extracted dimensions from the modified STEP assembly require attribution.
5. Run the conference's required similarity check and verify the manuscript is unpublished and not under review elsewhere.
6. Confirm funding, conflict-of-interest and acknowledgments statements. None have been invented in this draft.
7. If accepted, prepare the final paper and copyright/registration documents using the current 2027 instructions, then ensure at least one author can present the paper in person.

## Scientific scope statement

The 35:1 drivetrain and A6M80-750H2B1-M17 servo with A6-750RS drive are catalog/design candidates, not a purchased or tested assembly. The 0.60 N m aggregate brush torque is the selected design scenario; 0.50 N m / 30:1 remains the baseline. Wheel–glass friction, driven-wheel load share and the 0.7 N m usable-torque floor are assumptions pending measurement. Tracking, retiming and obstacle-transition results are numerical/simulation results. No physical prototype performance, measured cleaning yield, measured brush torque, measured traction coefficient or hardware tracking accuracy is claimed.
