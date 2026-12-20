# ICEE 2027 manuscript instructions

1. Preserve every figure. Never remove an existing manuscript figure or its asset to satisfy a critique or page limit. Add a corrected version under a new filename and keep historical figures in the repository.
2. Do not delete the obstacle-crossing or gear-strength contributions. Improve their models and calculations, include their figures and quantitative results, and clearly state what the evidence does and does not establish.
3. Obstacle/step results are force-screen results unless full multibody/contact analysis or physical testing is available. Never label a nonempty force interval as proof of traversal.
4. Lewis/Hertz gear stresses are demand estimates, not a safety rating. Never invent material strength or safety factors. State all assumptions and the missing inputs required for ISO 6336/AGMA qualification.
5. Trace every manuscript number to a versioned script and CSV. Regenerate figures from those data.
6. Keep main.tex, references.bib, main.bbl, all cited figures, Overleaf ZIP, preview PDF, first-page DOCX, README and LATEST synchronized on research/icee2027.
7. Compile and run the current versioned validator referenced in LATEST.md after each substantive update. Commit generated artifacts only after validation passes.

## Publication-only manuscript rule (mandatory)

- `main.tex`, included LaTeX files, abstract, captions, tables, bibliography, compiled preview and first-page DOCX must contain only reader-facing scientific content. Never include internal audits, agent reasoning, deliberation, reviewer-response narratives, version history, repository checks, build logs, or commentary about what was removed, restored, fixed or verified by an agent. Keep those exclusively in separate development records outside the Overleaf upload archive.
- Describe methods, assumptions, quantitative results and engineering implications directly. Include concise scientific limitations where material to interpretation, not repetitive defensive disclaimers or process narration. Do not suppress negative results or fabricate experimental evidence.
- Preserve every existing manuscript figure and historical asset. Improve models and figures rather than deleting them. Keep `research/ICEE2027/overleaf/preview.pdf` tracked at the stable GitHub path and refresh it with the source ZIP and first-page DOCX after every substantive revision.
- Validate publication-only language, figure preservation, numerical results and package consistency before pushing refreshed artifacts.

## CAD and figure provenance (mandatory)

- Do not use generative image tools to create, replace, or edit engineering figures, robot illustrations, or CAD views. Work from original project CAD/STEP geometry, existing source figures, and reproducible drawing/rendering scripts only. Do not invent components, wheel locations, gear geometry or assemblies.
- The robot has exactly three wheels in the arrangement specified by the author: two on the left and one on the right. Do not depict a four-wheel architecture or describe the fourth wheel as hidden. Verify component orientation against the original assembly before annotating it.
- Figure 1(b): use an orthographic face-on view of the actual gear teeth and a black rectangular callout linking it to the existing cross-sectional view. Figure 2: improve the existing figure's layout and labels, without replacing its geometry with synthetic artwork. Preserve the original files.
