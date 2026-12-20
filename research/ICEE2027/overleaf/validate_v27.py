"""V27 manuscript, mechanics, gear-screen and Overleaf package checks."""
from pathlib import Path
import csv
import math
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parent
TEX = (ROOT / "main.tex").read_text(encoding="utf-8")


def read_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def one(rows, **conditions):
    found = [
        row for row in rows
        if all(
            math.isclose(float(row[key]), float(value), abs_tol=1e-9)
            if key != "stage_label" else row[key] == str(value)
            for key, value in conditions.items()
        )
    ]
    assert len(found) == 1, (conditions, len(found))
    return found[0]


figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", TEX)
expected_figures = {
    "figures/robot_cad_v27.pdf", "figures/shared_drive_v27.pdf",
     "figures/design_window.pdf",
    "figures/codesign_v16.pdf", "figures/path_reference_v15.pdf",
    "figures/exchange_v15.pdf", "figures/feedback_v17.pdf",
    "figures/mechanics_refined.pdf", 
     "figures/step_design_v22.pdf",
    "figures/mesh_contact_v22.pdf",
}
assert set(figures) == expected_figures
for original in ("figures/alternatives/fig1_v2_schematic.pdf","figures/cad_drivetrain.png","figures/cad_gearbox.png","figures/shared_drive_v15.pdf"):
    assert (ROOT / original).is_file()
assert "two on the left and one on the right" in TEX
assert "original robot schematic" in TEX
assert "completed-robot" not in TEX.lower()
assert len(figures) == 10 and all((ROOT / f).is_file() for f in figures)
assert (ROOT / "figures/robot_cad_v27_preview.png").is_file()
assert (ROOT / "figures/shared_drive_v27_preview.png").is_file()

citation_keys = set()
for group in re.findall(r"\\cite\{([^}]+)\}", TEX):
    citation_keys.update(k.strip() for k in group.split(",") if k.strip())
BBL = (ROOT / "main.bbl").read_text(encoding="utf-8")
missing = [k for k in sorted(citation_keys) if f"\\bibitem{{{k}}}" not in BBL]
assert not missing, missing
assert len(citation_keys) == 15
assert {"iso6336_2_2019", "iso6336_3_2019"} <= citation_keys

for label in ("eq:gear_branch", "eq:lewis", "eq:hertz",
              "eq:steptrajectory", "eq:stepcontact", "eq:stepassist", "eq:stepdrive"):
    assert f"\\label{{{label}}}" in TEX
for phrase in ("41.3--45.7", "449.8", "396.8", "499.9", "443.8", "0.676",
               "234.490", "0.190", "material grade"):
    assert phrase.lower() in TEX.lower(), phrase
assert not re.search(r"\b(?:internal audit|technical audit|repository audit|reviewer response|development diary|agent instructions|chain of thought|commit history|build workflow|V(?:1[0-9]|2[0-9]) revision)\b", TEX, flags=re.I)
assert len(read_csv("step_design_v22.csv")) == 1428
assert len(read_csv("mesh_contact_v22.csv")) == 3
assert len(read_csv("step_codesign_v23.csv")) == 90
assert len(read_csv("localization_budget_v23.csv")) == 18
assert len(read_csv("controller_tuning_v24.csv")) == 11
assert len(read_csv("controller_robustness_v24.csv")) == 8
assert len(read_csv("controller_cases_v24.csv")) == 768
assert len(read_csv("gear_candidates_v24.csv")) == 3
for archived in ("figures/motor_selection_v15.pdf","figures/gear_strength_v20.pdf","figures/step_shared_v20.pdf"):
    assert (ROOT / archived).is_file()
assert len(read_csv("force_headroom_v25.csv")) == 24
assert len(read_csv("force_headroom_cases_v25.csv")) == 2304
results = (ROOT / "force_headroom_results_v25.tex").read_text(encoding="utf-8")
assert "tab:headroom25" in results
assert not re.search(r"\b(?:internal audit|reviewer response|development diary|agent instructions|chain of thought|commit history|build workflow)\b", results, re.I)
for row in read_csv("controller_robustness_v24.csv"):
    assert math.isfinite(float(row["peak_mm"]))
    assert 0 <= int(row["pass_1mm"]) <= 96

for label in ("eq:step_gear_min","eq:loc_budget","tab:coupledstep"):
    assert f"\\label{{{label}}}" in TEX
for phrase in ("0.731","0.676","0.537","0.413","0.538","0.208"):
    assert phrase in TEX
assert {"nguyen2022adhesion","kim2023vacuum"} <= citation_keys
for label in ("eq:mesh_radius", "fig:meshcontact", "fig:stepdesign"):
    assert f"\\label{{{label}}}" in TEX

step = read_csv("step_transition_v20.csv")
assert len(step) == 324
for motor, brush, expected in ((0.70, 0.60, 0), (0.70, 0.00, 11),
                               (2.39, 0.60, 11), (2.39, 0.00, 11)):
    subset = [r for r in step if float(r["motor_torque_Nm"]) == motor
              and float(r["brush_torque_Nm"]) == brush]
    assert len(subset) == 81
    assert sum(r["feasible"] == "True" for r in subset) == expected

engaged = one(step, motor_torque_Nm=0.70, brush_torque_Nm=0.60,
              grade_deg=25, local_load_fraction=0.25, friction_mu=0.80,
              duration_s=1.0, external_drag_N=10.0)
disengaged = one(step, motor_torque_Nm=0.70, brush_torque_Nm=0.0,
                 grade_deg=25, local_load_fraction=0.25, friction_mu=0.80,
                 duration_s=1.0, external_drag_N=10.0)
rated = one(step, motor_torque_Nm=2.39, brush_torque_Nm=0.60,
            grade_deg=25, local_load_fraction=0.25, friction_mu=0.80,
            duration_s=1.0, external_drag_N=10.0)
assert engaged["feasible"] == "False"
assert float(engaged["assist_lower_N"]) > 40.0
assert float(engaged["assist_upper_N"]) < 0.0
for row in (disengaged, rated):
    assert row["feasible"] == "True"
    assert math.isclose(float(row["assist_lower_N"]), 41.285, abs_tol=0.08)
    assert math.isclose(float(row["assist_upper_N"]), 45.723, abs_tol=0.08)

gear = read_csv("gear_screen_v20.csv")
assert len(gear) == 36
stage1 = one(gear, stage_label="Stage 1 (5:1)", motor_torque_Nm=2.39,
             brush_torque_Nm=0.60, face_width_fraction=1.0)
stage2 = one(gear, stage_label="Stage 2 redesign (7:1)", motor_torque_Nm=2.39,
             brush_torque_Nm=0.60, face_width_fraction=1.0)
assert math.isclose(float(stage1["lewis_bending_MPa"]), 40.9011, abs_tol=0.01)
assert math.isclose(float(stage1["pitch_hertz_MPa"]), 449.7926, abs_tol=0.02)
assert math.isclose(float(stage2["lewis_bending_MPa"]), 33.4269, abs_tol=0.02)
assert math.isclose(float(stage2["pitch_hertz_MPa"]), 396.8242, abs_tol=0.03)
half = one(gear, stage_label="Stage 1 (5:1)", motor_torque_Nm=2.39,
           brush_torque_Nm=0.60, face_width_fraction=0.5)
assert math.isclose(float(half["lewis_bending_MPa"]),
                    2.0 * float(stage1["lewis_bending_MPa"]), rel_tol=1e-10)
assert math.isclose(float(half["pitch_hertz_MPa"]),
                    math.sqrt(2.0) * float(stage1["pitch_hertz_MPa"]), rel_tol=1e-10)

archive = ROOT / "ICEE2027_Overleaf.zip"
required = {"main.tex", "references.bib", "main.bbl", "IEEEtran.cls",
            "IEEEtran.bst", "force_headroom_results_v25.tex", *figures}
with zipfile.ZipFile(archive) as zf:
    assert set(zf.namelist()) == required
    assert zf.read("main.tex").decode("utf-8") == TEX
    assert zf.read("force_headroom_results_v25.tex").decode("utf-8") == results
    assert zf.read("references.bib").decode("utf-8") == (
        ROOT / "references.bib"
    ).read_text(encoding="utf-8")

preview = ROOT / "preview.pdf"
assert preview.is_file() and preview.stat().st_size > 0
info = subprocess.check_output(["pdfinfo", str(preview)], text=True)
pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
assert pages >= 7
log = (ROOT / "main.log").read_text(encoding="utf-8", errors="replace")
assert "Undefined control sequence" not in log
assert "There were undefined references" not in log
assert "Overfull \\hbox" not in log
print(f"PASS V27: {len(figures)} figures, {len(citation_keys)} citations, "
      f"{len(step)} step cases, {len(gear)} gear cases, {pages}-page preview.")
