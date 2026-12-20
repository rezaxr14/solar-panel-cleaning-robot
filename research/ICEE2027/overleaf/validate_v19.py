"""V19 manuscript and numerical-consistency checks.

Run from the Overleaf project directory with: python validate_v19.py
The checks verify reported numerical claims and the clean, compile-ready archive.
"""
from pathlib import Path
import math
import re
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parent
TEX = (ROOT / "main.tex").read_text(encoding="utf-8")


def close(actual, expected, tolerance, label):
    assert math.isclose(float(actual), float(expected), rel_tol=0.0,
                        abs_tol=tolerance), (
        f"{label}: expected {expected}, got {actual}"
    )


# Manuscript assets and bibliography.
figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", TEX)
missing_figures = [name for name in figures if not (ROOT / name).is_file()]
assert not missing_figures, f"Missing manuscript figures: {missing_figures}"
assert len(figures) == 10, f"Expected 10 in-text graphics, found {len(figures)}"

citation_keys = set()
for group in re.findall(r"\\cite\{([^}]+)\}", TEX):
    citation_keys.update(key.strip() for key in group.split(",") if key.strip())
BBL = (ROOT / "main.bbl").read_text(encoding="utf-8")
missing_citations = [
    key for key in sorted(citation_keys)
    if f"\\bibitem{{{key}}}" not in BBL
]
assert not missing_citations, f"Missing bibliography entries: {missing_citations}"
assert len(citation_keys) == 11, (
    f"Expected 11 cited references, found {len(citation_keys)}"
)

# The article must contain scientific content only: no development gallery,
# project diary, internal audit, or unsupported step-crossing contribution.
for phrase in (
    "Additional mechanical illustrations",
    "V18 technical audit",
    "internal peer review",
    "brush-disengagement",
    "Coupled obstacle traversal",
):
    assert phrase.lower() not in TEX.lower(), (
        f"Non-manuscript or withdrawn material remains in main.tex: {phrase}"
    )

# Check that the control model and correction law are reproducibly stated.
for label in ("eq:plant", "eq:eso", "eq:observer_control", "eq:marker"):
    assert f"\\label{{{label}}}" in TEX, f"Missing model equation {label}"
for phrase in ("0.647", "1,856.8", "193.544", "2.881", "0.690", "1.367"):
    assert phrase in TEX, f"Key quantitative result missing from manuscript: {phrase}"
assert "80 of 96" in TEX
assert "material-rated gearbox" in TEX

# Final-design retiming values.
retiming = pd.read_csv(ROOT / "shared_retime_v17.csv").sort_values(
    "source_duration_s"
)
assert set(retiming["total_ratio"]) == {35}
assert set(retiming["brush_torque_Nm"].round(2)) == {0.60}
assert list(retiming["source_duration_s"]) == [28, 40, 47]
for row, expected in zip(
    retiming.itertuples(), (187.3496, 193.5441, 292.7672)
):
    close(row.retimed_duration_s, expected, 0.0001, "Retimed duration")
assert list(retiming["gap_pct"].round(8)) == [
    0.00004118, 0.00004238, 0.00004286
]
assert retiming["gap_pct"].max() < 0.00005

# Recomputed baseline comparison uses the same selected 35:1 / 0.60 N m
# force envelope for all three path-retiming methods.
baselines = pd.read_csv(ROOT / "baselines_v19.csv")
assert set(baselines["method"]) == {
    "adaptive_exchange", "fixed_collocation", "reachability"
}
assert set(baselines["step_s"]) == {0.20, 0.05}
for row in baselines.itertuples():
    close(row.traction_capacity_N, 144.937515, 0.001,
          "Baseline traction capacity")
    close(row.drive_capacity_N, 159.511549, 0.001,
          "Baseline drive capacity")
    close(row.uphill_accel_limit_m_s2, 0.1360683, 1e-6,
          "Baseline uphill acceleration limit")
    assert row.feasible_duration_s >= row.raw_duration_s - 1e-7
adaptive_rows = baselines[baselines["method"] == "adaptive_exchange"]
assert adaptive_rows["gap_pct"].max() < 0.00005

# Published benchmark table must match the freshly recomputed records.
expected_benchmarks = [
    ("adaptive_exchange", 0.20, 195.8933389, 3.7854e-05, 5953, 2.3792),
    ("fixed_collocation", 0.20, 195.9218921, 0.0194331, 30600, 0.6238),
    ("reachability", 0.20, 210.4764495, None, 30600, 0.6084),
    ("adaptive_exchange", 0.05, 193.6640970, 4.3760e-05, 22378, 3.2249),
    ("fixed_collocation", 0.05, 193.6695598, 0.0030890, 122400, 2.2557),
    ("reachability", 0.05, 193.9210952, None, 122400, 2.4509),
]
for method, step, duration, gap, rows, runtime in expected_benchmarks:
    record = baselines[
        (baselines["method"] == method) & (baselines["step_s"] == step)
    ]
    assert len(record) == 1
    record = record.iloc[0]
    close(record["feasible_duration_s"], duration, 0.0002,
          f"{method} duration at h={step}")
    assert int(record["rows"]) == rows
    close(record["runtime_s"], runtime, 0.002,
          f"{method} runtime at h={step}")
    if gap is not None:
        close(record["gap_pct"], gap, 0.000002,
              f"{method} gap at h={step}")
assert "\\label{tab:solver}" in TEX
for phrase in ("195.893", "195.922", "210.476", "193.664", "193.670",
               "193.921", "0.000038", "0.019433", "0.000044", "0.003089",
               "2.379", "0.624", "0.608", "3.225", "2.256", "2.451",
               "80.5\\%", "81.7\\%"):
    assert phrase in TEX, f"Matched benchmark missing from manuscript: {phrase}"

# Section order: controller methodology precedes the results section.
section_names = re.findall(r"\\section\{([^}]+)\}", TEX)
assert section_names.index("Longitudinal Feedback and Localization") < section_names.index("Numerical Results")
assert "Discussion and Limitations" in section_names
assert not re.search(r"\bwe\b", TEX, flags=re.IGNORECASE)

# Marker-spacing sensitivity.
markers = pd.read_csv(ROOT / "marker_spacing_v18.csv")
nominal = markers[
    markers["condition"] == "nominal_500ppm"
].sort_values("effective_marker_spacing_m")
stress = markers[
    markers["condition"] == "combined_500ppm"
].sort_values("effective_marker_spacing_m")
assert list(nominal["cases_meeting_1mm"]) == [96, 96, 96, 96]
assert list(stress["cases_meeting_1mm"]) == [80, 80, 80, 73]
assert list(stress["evaluated_cases"]) == [96, 96, 96, 96]

# Matched controller comparison and marker-assisted stress result.
feedback = pd.read_csv(ROOT / "feedback_v17.csv")


def select_feedback(mode, scale, spacing, lag, varying, delay, dt=0.001):
    rows = feedback[
        (feedback["mode"] == mode)
        & (feedback["scale_error"] == scale)
        & (feedback["anchor_spacing"] == spacing)
        & (feedback["lag"] == lag)
        & (feedback["varying"] == varying)
        & (feedback["delay"] == delay)
        & (feedback["dt"] == dt)
    ]
    assert len(rows) == 1, (
        f"Expected one feedback record, found {len(rows)} for "
        f"{(mode, scale, spacing, lag, varying, delay, dt)}"
    )
    return rows.iloc[0]


pid = select_feedback(3, 0.0, 0.0, 0.02, False, 0.0)
observer = select_feedback(1, 0.0, 0.0, 0.02, False, 0.0)
close(pid["peak_mm"], 2.881, 0.001, "PID nominal peak error")
close(observer["peak_mm"], 0.690, 0.001, "Observer nominal peak error")
close(
    100 * (1 - observer["peak_mm"] / pid["peak_mm"]),
    76.1, 0.1, "Observer peak-error reduction",
)
marker_nominal = select_feedback(1, 0.0005, 0.25, 0.02, False, 0.0)
assert int(marker_nominal["pass_1mm"]) == 96
close(marker_nominal["peak_mm"], 0.690, 0.001,
      "Marker-assisted nominal peak error")
marker_stress = select_feedback(1, 0.0005, 0.25, 0.03, True, 0.002)
assert int(marker_stress["pass_1mm"]) == 80
close(marker_stress["peak_mm"], 1.367, 0.002,
      "Marker-assisted combined-stress peak error")

# The Overleaf archive contains only files needed to compile the article.
archive = ROOT / "ICEE2027_Overleaf.zip"
assert archive.is_file() and archive.stat().st_size > 0
required = {
    "main.tex", "references.bib", "main.bbl",
    "IEEEtran.cls", "IEEEtran.bst", *figures,
}
with zipfile.ZipFile(archive) as zf:
    names = set(zf.namelist())
    assert names == required, (
        f"Archive contents differ from compile inputs. "
        f"Missing={sorted(required - names)}, extra={sorted(names - required)}"
    )
    assert zf.read("main.tex").decode("utf-8") == TEX
    assert zf.read("main.bbl").decode("utf-8") == BBL
    assert zf.read("references.bib").decode("utf-8") == (
        ROOT / "references.bib"
    ).read_text(encoding="utf-8")

print(
    f"PASS: {len(figures)} in-text graphics; {len(citation_keys)} references; "
    f"{len(retiming)} retiming cases; {len(markers)} marker cases; "
    "controller comparison, manuscript scope, equations and source archive."
)
