"""Cross-check V18 manuscript claims against archived numerical outputs.

Run from this directory with: python validate_v18.py
The checks are intentionally limited to claims that are explicitly reported
in the V18 manuscript; they do not replace physical validation.
"""
from pathlib import Path
import math
import re
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parent
tex = (ROOT / "main.tex").read_text(encoding="utf-8")
audit = (ROOT / "TECHNICAL_AUDIT_V18.md").read_text(encoding="utf-8")


def close(actual, expected, tol, label):
    assert math.isclose(float(actual), float(expected), rel_tol=0.0, abs_tol=tol), (
        f"{label}: expected {expected}, got {actual}"
    )


# Every manuscript figure and citation must resolve.
figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
missing_figures = [name for name in figures if not (ROOT / name).is_file()]
assert not missing_figures, f"Missing figure assets: {missing_figures}"

cites = set()
for group in re.findall(r"\\cite\{([^}]+)\}", tex):
    cites.update(key.strip() for key in group.split(",") if key.strip())
bbl = (ROOT / "main.bbl").read_text(encoding="utf-8")
missing_cites = [key for key in sorted(cites) if f"\\bibitem{{{key}}}" not in bbl]
assert not missing_cites, f"Missing bibliography entries: {missing_cites}"
assert len(figures) == 23, f"Unexpected figure-reference count: {len(figures)}"
assert len(cites) == 14, f"Unexpected citation count: {len(cites)}"

# Final-design retiming: verify the CSV, not just the manuscript's prose.
ret = pd.read_csv(ROOT / "shared_retime_v17.csv").sort_values("source_duration_s")
assert set(ret["total_ratio"]) == {35}
assert set(ret["brush_torque_Nm"].round(2)) == {0.60}
assert list(ret["source_duration_s"]) == [28, 40, 47]
expected_times = [187.3496, 193.5441, 292.7672]
expected_gaps = [0.0000412, 0.0000424, 0.0000429]
for row, expected_time, expected_gap in zip(ret.itertuples(), expected_times, expected_gaps):
    close(row.retimed_duration_s, expected_time, 0.0001, "Retimed duration")
    close(row.gap_pct, expected_gap, 0.0000002, "Same-grid gap")
assert ret["gap_pct"].max() < 0.00005

# Marker spacing: nominal and combined-stress pass counts at every spacing.
markers = pd.read_csv(ROOT / "marker_spacing_v18.csv")
nominal = markers[markers["condition"] == "nominal_500ppm"].sort_values(
    "effective_marker_spacing_m"
)
combined = markers[markers["condition"] == "combined_500ppm"].sort_values(
    "effective_marker_spacing_m"
)
assert list(nominal["effective_marker_spacing_m"]) == [0.25, 0.50, 0.75, 1.00]
assert list(nominal["cases_meeting_1mm"]) == [96, 96, 96, 96]
assert list(combined["cases_meeting_1mm"]) == [80, 80, 80, 73]
assert list(combined["evaluated_cases"]) == [96, 96, 96, 96]

# Controller claims: compare independently tuned PID and observer on identical
# evaluation cases, then verify the marker-assisted scale-error cases.
feedback = pd.read_csv(ROOT / "feedback_v17.csv")
obs_nominal = feedback[
    (feedback["mode"] == 1)
    & (feedback["scale_error"] == 0.0)
    & (feedback["anchor_spacing"] == 0.0)
    & (~feedback["varying"])
    & (feedback["lag"] == 0.02)
    & (feedback["dt"] == 0.001)
]
pid_nominal = feedback[
    (feedback["mode"] == 3)
    & (feedback["scale_error"] == 0.0)
    & (feedback["anchor_spacing"] == 0.0)
    & (~feedback["varying"])
    & (feedback["lag"] == 0.02)
    & (feedback["dt"] == 0.001)
]
assert len(obs_nominal) == len(pid_nominal) == 1
close(pid_nominal.iloc[0]["peak_mm"], 2.881, 0.001, "PID nominal peak error")
close(obs_nominal.iloc[0]["peak_mm"], 0.690, 0.001, "Observer nominal peak error")
close(
    100 * (1 - obs_nominal.iloc[0]["peak_mm"] / pid_nominal.iloc[0]["peak_mm"]),
    76.1, 0.1, "Nominal peak-error reduction",
)
obs_marker = feedback[
    (feedback["mode"] == 1)
    & (feedback["scale_error"] == 0.0005)
    & (feedback["anchor_spacing"] == 0.25)
    & (~feedback["varying"])
    & (feedback["lag"] == 0.02)
    & (feedback["dt"] == 0.001)
]
assert len(obs_marker) == 1
assert int(obs_marker.iloc[0]["pass_1mm"]) == 96
close(obs_marker.iloc[0]["peak_mm"], 0.690, 0.001, "Marker-assisted peak error")

# The disengaged-brush transition case must be feasible; the same case with
# the selected 0.60-N m brush load must not be reported as feasible.
steps = pd.read_csv(ROOT / "step_recovery_v17.csv")
step_base = (
    (steps["ratio"] == 35)
    & (steps["motor_Nm"] == 0.7)
    & (steps["grade_deg"] == 25)
    & (steps["load_fraction"] == 0.25)
    & (steps["mu"] == 0.8)
    & (steps["duration_s"] == 1.0)
    & (steps["external_drag_N"] == 10.0)
)
disengaged = steps[step_base & (steps["brush_Nm"] == 0.0)]
engaged = steps[step_base & (steps["brush_Nm"] == 0.60)]
assert len(disengaged) == len(engaged) == 1
assert bool(disengaged.iloc[0]["feasible"])
assert not bool(engaged.iloc[0]["feasible"])
close(disengaged.iloc[0]["assist_lower_N"], 41.285, 0.01, "Step assist lower bound")
close(disengaged.iloc[0]["assist_upper_N"], 45.723, 0.01, "Step assist upper bound")

# Check high-consequence design statements are present in both the paper and
# the audit so later edits cannot silently revert to superseded assumptions.
required_claims = {
    "selected 35:1 ratio": "35{:}1",
    "selected 0.60 N m brush scenario": "0.60",
    "selected motor speed": "1,856.8",
    "selected shaft torque": "0.647",
    "downhill energy": "558",
    "simulation-only scope": "physical drivetrain, contact and localization validation",
}
for label, phrase in required_claims.items():
    assert phrase in tex, f"Manuscript no longer states {label}: {phrase}"
assert "0.6471 N m" in audit
assert "558 J" in audit
assert "No material-based safety factor" in audit

# The source archive must contain the same main source and the V18 validator.
archive = ROOT / "ICEE2027_Overleaf.zip"
assert archive.is_file() and archive.stat().st_size > 0
with zipfile.ZipFile(archive) as zf:
    names = set(zf.namelist())
    assert "main.tex" in names, "Source archive is missing main.tex"
    assert "validate_v18.py" in names, "Source archive is missing validate_v18.py"
    archived_tex = zf.read("main.tex").decode("utf-8")
    assert archived_tex == tex, "Source archive main.tex is stale"

print(
    f"PASS: {len(figures)} figure references; {len(cites)} citations; "
    f"{len(ret)} final-design retiming cases; {len(markers)} marker cases; "
    "controller, step-transition, design-claim and source-archive checks."
)
