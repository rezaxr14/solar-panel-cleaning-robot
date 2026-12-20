# V23 independent-style technical review (not part of manuscript)

Assessment: V22 6.6/10; V23 source 7.4/10. Scores are editorial estimates, not an official reviewer decision or acceptance probability.

| Criterion (10 points each) | V22 | V23 |
|---|---:|---:|
| Novelty and positioning | 6.5 | 7.0 |
| Mechanical rigor | 6.5 | 7.8 |
| Planning and control methods | 7.5 | 7.7 |
| Validation and reproducibility | 6.0 | 6.8 |
| Scientific presentation | 6.5 | 7.7 |

The prior mechanical design map used only 10 N external drag; the model elsewhere permits 25 N. V23 adds 90 cases across load fractions, friction, duration and external resistance, derives the minimum assisting-wheel driven fraction and integer ratio requirement, and distinguishes a 35:1 brush-limited mode from a step-oriented 40:1 candidate. The latter is not a validated hardware modification. The 37.78:1 minimum common ratio has little margin and requires a larger gear.

The previous localization bound omitted finite correction time, timestamp skew, missed events and bounded slip-induced drift. V23 supplies a conditional invariant error budget and 18 sensitivity cases. It does not demonstrate a detector or watchdog implementation or improve the existing 80/96 combined-stress controller pass count.

The path-retiming text now distinguishes the exact polynomial constraints from the Bernstein sufficient restriction. The variable resistance amplitude is aligned with the code. Two verified peer-reviewed mobility sources improve positioning relative to adhesion and gap-negotiation work.

Remaining major issues: physical validation, measured brush torque and friction, actual load-transfer/differential mechanism design, formal gear/material and assembly qualification, robust controller performance in the 16 failed combined-stress cases, and auxiliary-axis dynamics. Actual ICEE submission format/page limits must be confirmed separately. No figures are removed and no internal audit is included in the publication.
