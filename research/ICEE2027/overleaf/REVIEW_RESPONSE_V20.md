# V20 reviewer-response record

| Critique | V20 response |
|---|---|
| The obstacle-crossing contribution was removed instead of improved. | Restored a 10-mm step-transition model, free-body figure, 81-case mode sweep per torque/brush condition, a generated feasibility figure and a quantitative assist-force interval. The model is explicitly a necessary-condition screen, not proof of traversal. |
| Preliminary gear-stress numbers were removed because they did not establish safety. | Restored and corrected the Lewis/Hertz demand calculations for both stages. Stage-2 transmitted torque now subtracts the brush take-off torque. Full-width and 50%-width cases, explicit elastic/load assumptions, a stress plot and ISO 6336-2/-3 qualification requirements are included. No safety factor is claimed. |
| Figures were removed from the manuscript. | All ten V19 in-text graphics remain. Three mechanical figures are added, and the validator enforces the exact 13-figure set and the ZIP contents. |
| The Overleaf package could become stale after source edits. | The branch workflow now builds from main.tex, regenerates V20 data/figures, compiles the PDF, rebuilds the source ZIP and first-page DOCX, validates the outputs and commits the refreshed artifacts. |
