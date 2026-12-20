"""V20 publication figures generated from the V20 CSV files."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"


def read_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


plt.rcParams.update({"font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42, "ps.fonttype": 42})

gear = read_csv("gear_screen_v20.csv")
labels = ["Stage 1 (5:1)", "Stage 2 baseline (6:1)", "Stage 2 redesign (7:1)"]
fig, axes = plt.subplots(1, 2, figsize=(7.05, 2.65), layout="constrained")
for ax, key, ylabel in (
    (axes[0], "lewis_bending_MPa", "Lewis root-bending demand (MPa)"),
    (axes[1], "pitch_hertz_MPa", "Pitch-point Hertz pressure (MPa)"),
):
    for label in labels:
        for width_fraction, style in ((1.0, "-"), (0.5, "--")):
            q = [r for r in gear if r["stage_label"] == label
                 and float(r["brush_torque_Nm"]) == 0.60
                 and float(r["face_width_fraction"]) == width_fraction]
            q.sort(key=lambda r: float(r["motor_torque_Nm"]))
            ax.plot([float(r["motor_torque_Nm"]) for r in q],
                    [float(r[key]) for r in q], marker="o", linestyle=style,
                    linewidth=1.1, markersize=3.5,
                    label=f"{label}, {int(width_fraction*100)}% width")
    ax.set_xlabel("Motor-shaft torque (N m)")
    ax.set_ylabel(ylabel)
    ax.set_xticks([0.70, 2.39, 8.36], ["0.70", "2.39", "8.36"])
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=5.8, ncol=2)
fig.savefig(FIG / "gear_strength_v20.pdf")
plt.close(fig)

step = read_csv("step_transition_v20.csv")
fig, axes = plt.subplots(1, 2, figsize=(7.05, 2.5), layout="constrained", sharey=True)
for ax, brush_torque, title in (
    (axes[0], 0.60, "Brush engaged (0.60 N m)"),
    (axes[1], 0.00, "Brush disengaged"),
):
    q = [r for r in step if float(r["motor_torque_Nm"]) == 0.70
         and float(r["brush_torque_Nm"]) == brush_torque
         and float(r["duration_s"]) == 1.0
         and float(r["local_load_fraction"]) == 0.25]
    mus, drags = [0.60, 0.80, 1.00], [10.0, 17.5, 25.0]
    matrix = np.zeros((len(mus), len(drags)), dtype=int)
    for i, mu in enumerate(mus):
        for j, drag in enumerate(drags):
            record = next(r for r in q if float(r["friction_mu"]) == mu
                          and float(r["external_drag_N"]) == drag)
            matrix[i, j] = int(record["feasible"] == "True")
    ax.imshow(matrix, origin="lower", vmin=0, vmax=1,
              cmap=ListedColormap(["#d7dce0", "#4a998d"]), aspect="auto")
    ax.set(xticks=range(len(drags)), xticklabels=["10", "17.5", "25"],
           yticks=range(len(mus)), yticklabels=["0.6", "0.8", "1.0"],
           xlabel="External drag (N)", title=title)
    for i in range(len(mus)):
        for j in range(len(drags)):
            ax.text(j, i, "Feasible" if matrix[i, j] else "Blocked",
                    ha="center", va="center", fontsize=6.5, color="black")
axes[0].set_ylabel("Wheel--step friction coefficient")
fig.savefig(FIG / "step_shared_v20.pdf")
plt.close(fig)
