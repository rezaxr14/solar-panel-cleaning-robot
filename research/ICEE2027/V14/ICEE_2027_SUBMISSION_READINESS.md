# ICEE 2027 submission readiness

## Venue and schedule

- **Venue:** 35th International Conference on Electrical Engineering (ICEE 2027), Shahed University, Tehran, Iran.
- **Dates:** 18–20 May 2027.
- **Relevant topic:** Control Engineering (the call lists Control Engineering among the conference topics).
- **Published full-paper deadline:** 11 December 2026.
- **Published notification date:** 19 February 2027.
- **Published final-paper deadline:** 12 March 2027.
- **Current status (20 December 2026):** the announced initial full-paper deadline has passed. No official extension or reopened submission window has been verified. If no initial paper was submitted, the authors must obtain explicit confirmation from the conference secretariat before expecting a late submission to be accepted. The final-paper deadline is not a substitute for the initial submission deadline.
- **Conference portal:** https://iceeconf.ir/2027 (the page could not be independently loaded during this preparation pass).

The schedule and topic information above are from the ICEE 2027 call circulated by the conference account and Shahed University affiliates. See the linked source records in the assistant response and verify any extension directly with the organizers.

## Format precedent — not yet confirmed for 2027

The archived official ICEE 2026 author instructions state:

- papers may be submitted in English or Persian;
- maximum standard length is six pages;
- additional pages are accepted up to ten pages for 2,000,000 IRR per extra page;
- English papers have Word US-letter/A4 templates and a LaTeX template;
- when LaTeX is used, the first page must also be uploaded as a Word file;
- each accepted paper needs a registration and presentation at the conference;
- the conference requested IEEE Xplore indexing for English papers, but indexing was not guaranteed in the instructions.

These are **2026 instructions**, not verified 2027 rules. Confirm the 2027 page limit, extra-page fee, current LaTeX template, first-page Word requirement and any PDF-checking/copyright steps before upload.

## Current prepared files

- `main_submission.pdf`: seven-page US-letter submission candidate, without the archival Figure 8 page.
- `main_submission.tex`: source for that candidate.
- `main.pdf`: eight-page archival version retaining Figure 8 at the end; do not upload unless the conference explicitly accepts it as part of the paper.
- `main.tex`: complete source for the archival version.
- `ICEE2027_first_page.docx`: first-page Word companion, prepared to match the LaTeX title, author block, abstract and keywords.
- `TECHNICAL_AUDIT_V14.md`: numerical and source consistency checks.
- `PROTOTYPE_VALIDATION_PLAN.md`: measurements required before hardware claims.

Under the 2026 precedent, the seven-page candidate would be one page over the six-page standard and would incur one extra-page fee if the same rule applies in 2027. A six-page version has not been asserted as the official 2027 requirement.

## Portal metadata draft

- **Title:** Shared-Drive Design and Motion Control of an Inclined Photovoltaic Cleaning Robot
- **Authors:** Reza Nadimi; Behrad Mashadi Zamani Jalayer; Alireza Rezaee
- **Affiliation:** Department of Mechatronics, School of Intelligent Systems, College of Interdisciplinary Science and Technology, University of Tehran, Tehran, Iran
- **Corresponding author:** Dr. Alireza Rezaee — arrezaee@ut.ac.ir
- **Suggested topic:** Control Engineering
- **Keywords:** photovoltaic cleaning robot; drivetrain sizing; traction constraints; path parameterization; semi-infinite optimization

## Required author decisions before submission

1. Confirm that the paper was not already submitted by 11 December 2026. If it was not, ask the secretariat whether late initial submissions are accepted; do not assume the March final-paper date permits a new submission.
2. Confirm author names, order, affiliations, corresponding-author email and approval from every coauthor.
3. Confirm the 2027 template, page count, extra-page fees, first-page Word requirement, similarity threshold, copyright form and any PDF validation system.
4. Confirm that the source-derived geometry may be used. The project README identifies the base chassis CAD as originating from an unknown third party. CAD renders were removed from the manuscript; the paper disclaims authorship of that base geometry. Confirm that reporting extracted dimensions from the modified STEP assembly is acceptable and add any attribution the original source requires.
5. Run the conference's required similarity check and verify the manuscript is unpublished and not under review elsewhere.
6. Confirm funding, conflict-of-interest and acknowledgments statements. None have been invented in this draft.
7. If accepted, prepare the final paper and copyright/registration documents using the current 2027 instructions, then ensure at least one author can present the paper in person.

## Scientific scope statement

The A6 servo is a catalog candidate, the 0.5 N m brush torque and wheel–glass parameters are design assumptions, and all tracking results are reduced-order simulations. The paper does not claim a built prototype, measured cleaning yield, measured brush torque, measured traction coefficient or hardware tracking accuracy. The proposed prototype tests are documented separately in `PROTOTYPE_VALIDATION_PLAN.md`.
