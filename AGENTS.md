# Repository agent instructions

## Non-negotiable figure preservation

- **Never delete, remove, hide, or silently drop a figure, diagram, animation, image, plot, or figure reference from the research paper or its source archive.**
- Do not remove a figure to reduce page count, simplify the narrative, avoid a difficult critique, or make validation pass.
- When a figure is outdated, regenerate a corrected version under a new versioned filename and update the paper to use it. Preserve the previous source asset in the repository or figures/alternatives/.
- Keep the Overleaf ZIP, preview PDF, first-page DOCX, and manuscript synchronized after every substantive revision.

## Reviewer critiques must be solved, not erased

- Do not remove a research contribution merely because its first model or claim is insufficient. Improve the model, equations, assumptions, code, numerical checks, figures, and wording; then state the exact scope the evidence supports.
- In particular, preserve and develop both the **10-mm obstacle/step-transition analysis** and the **gear tooth stress analysis**. Never delete these topics or their figures to silence a critique.
- A simplified obstacle model must be presented as a necessary-condition or feasibility screen unless a full multibody/contact simulation or physical experiment actually proves traversal. Check contact normal, friction, assisting-wheel traction, shared-drive torque allocation, and the assumptions behind load distribution.
- Gear bending/contact estimates must be reported with their inputs and assumptions. Do not claim a safety factor, pitting life, safe peak torque, or gearbox qualification without verified material/hardness, heat treatment, geometry, quality, alignment, lubrication, duty life, and appropriate ISO/AGMA rating factors.
- If an input is unknown, identify it and show a sensitivity or a bounded scenario. Never invent material properties, test results, or hardware validation.

## Research-paper quality

- Keep internal repository audits and development diary language out of the manuscript. Write for reviewers: research question, model, derivation, reproducible results, limitations, and engineering implications.
- Keep every numerical claim traceable to a script/CSV and every plotted result traceable to generated data.
- Do not state that simulation establishes physical performance. Distinguish simulation, analytical screening, catalogue ratings, and measured prototype results.
- Preserve existing results unless a corrected model demonstrates why a version must be superseded; keep the superseded data and script for traceability.

## ICEE 2027 delivery

- The canonical project is research/ICEE2027/overleaf/.
- Maintain main.tex, bibliography, all referenced figures, ICEE2027_Overleaf.zip, preview.pdf, ICEE2027_first_page.docx, README.md, and LATEST.md.
- After edits, regenerate the numerical outputs and figures, compile LaTeX, run the validator, refresh the ZIP/DOCX/PDF, and commit the complete update to research/icee2027.
- Do not report a build or push as complete until the GitHub commit and workflow result have been checked.

## Publication-only manuscript rule (mandatory)

- `main.tex`, included LaTeX files, abstract, captions, tables, bibliography, compiled preview and first-page DOCX must contain only reader-facing scientific content. Never include internal audits, agent reasoning, deliberation, reviewer-response narratives, version history, repository checks, build logs, or commentary about what was removed, restored, fixed or verified by an agent. Keep those exclusively in separate development records outside the Overleaf upload archive.
- Describe methods, assumptions, quantitative results and engineering implications directly. Include concise scientific limitations where material to interpretation, not repetitive defensive disclaimers or process narration. Do not suppress negative results or fabricate experimental evidence.
- Preserve every existing manuscript figure and historical asset. Improve models and figures rather than deleting them. Keep `research/ICEE2027/overleaf/preview.pdf` tracked at the stable GitHub path and refresh it with the source ZIP and first-page DOCX after every substantive revision.
- Validate publication-only language, figure preservation, numerical results and package consistency before pushing refreshed artifacts.

## CAD and figure provenance (mandatory)

- Do not use generative image tools to create, replace, or edit engineering figures, robot illustrations, or CAD views. Work from original project CAD/STEP geometry, existing source figures, and reproducible drawing/rendering scripts only. Do not invent components, wheel locations, gear geometry or assemblies.
- The robot has exactly three wheels in the arrangement specified by the author: two on the left and one on the right. Do not depict a four-wheel architecture or describe the fourth wheel as hidden. Verify component orientation against the original assembly before annotating it.
- Figure 1(b): use an orthographic face-on view of the actual gear teeth and a black rectangular callout linking it to the existing cross-sectional view. Figure 2: improve the existing figure's layout and labels, without replacing its geometry with synthetic artwork. Preserve the original files.
