"""Reproducible V14 numerical, manuscript, and PDF consistency checks."""
from pathlib import Path
import csv, math, re, subprocess
import numpy as np
from engineering_audit import M, g, r, eta, S, V
from motor_selection_v11 import MOTOR, motor_required, ratio_window

ROOT = Path(__file__).resolve().parent

def rows(name):
    with (ROOT/name).open(newline='') as f:
        return list(csv.DictReader(f))

def near(a, b, tol=1e-5):
    assert abs(float(a)-float(b)) <= tol, (a,b,tol)

# Motor operating point and ratio interval.
rpm = V*30/r*60/(2*math.pi)
tau = motor_required(30, 5, .5)
power = tau*rpm*2*math.pi/60
current = tau/MOTOR['torque_constant_Nm_A']
lo, hi = ratio_window(.5, .2)
near(rpm, 1591.5494309189537)
near(tau, .6573221141276674)
near(power, 109.55368568794458)
near(current, 1.2888668904464067)
near(lo, 12.518236446623632)
near(hi, 56.54866776461628)

# Shared-drive capacity and retiming results.
shared = rows('shared_retime_v14.csv')
steady = [x for x in shared if x['case']=='steady_limit']
case30 = next(x for x in steady if float(x['total_ratio'])==30 and float(x['brush_torque_Nm'])==.5)
case253 = next(x for x in steady if float(x['total_ratio'])==25.3)
case06 = next(x for x in steady if float(x['brush_torque_Nm'])==.6)
near(case30['traction_capacity_N'],149.42011904228124)
near(case30['drive_capacity_N'],157.24899987151554)
near(case30['duration_s'],192.55088744699526)
assert float(case30['gap_pct']) < .001
assert float(case253['uphill_accel_upper_m_s2']) < 0
assert float(case06['uphill_accel_upper_m_s2']) < 0
paths = [x for x in shared if x['case']=='fine_grid_path']
assert len(paths)==3
for x, expected in zip(sorted(paths,key=lambda z:int(z['source_duration_s'])),
                       [186.35339124885675,192.55088744699526,291.7569665645508]):
    near(x['duration_s'],expected)
    assert float(x['gap_pct']) < .001

# Step model reconciled to the 0.7 N m lower-bound case and 1.27 N m catalog rating.
step = rows('step_assist_v12.csv')
for limit, expected in [(.7,18),(1.27,24)]:
    rr = [x for x in step if float(x['torque_limit_Nm'])==limit]
    assert len(rr)==27
    assert sum(x['system_feasible'].lower()=='true' for x in rr)==expected
nom = next(x for x in step if float(x['torque_limit_Nm'])==.7 and float(x['duration_s'])==1
           and float(x['local_load_fraction'])==.5 and float(x['friction_mu'])==.8)
near(nom['minimum_assist_N'],42.5)
near(nom['remaining_wheels_traction_cap_N'],96.62501031400852)

# Controller and held-out stress results.
fb = rows('feedback_v12_summary.csv')
obs = [x for x in fb if float(x['dt'])==.001 and int(x['mode'])==1]
assert len(obs)==2
near(max(float(x['max_peak_mm']) for x in obs),.6189542932147128)
stress = rows('stress_feedback_v12.csv')
assert len(stress)==5
assert all(int(x['pass_1mm'])==96 for x in stress)
near(max(float(x['peak_mm']) for x in stress),.8151055759633846)

# Manuscript sources, figure files, citations, and generated PDFs.
tex = (ROOT/'main.tex').read_text()
figs = re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', tex)
missing = [f for f in figs if not (ROOT/f).exists()]
assert not missing, missing
assert not any(x in tex for x in ['figures/cad_assembly.png','figures/cad_drivetrain.png',
                                   'figures/cad_side.png','figures/cad_gearbox.png',
                                   'figures/gear_animation.jpg','figures/belt_animation.jpg'])
assert not re.search(r'(?<!\\)%', tex), 'Unescaped percent sign in TeX source'
keys = set(re.findall(r'\\cite\{([^}]+)\}', tex))
keys = {k.strip() for group in keys for k in group.split(',')}
bib = (ROOT/'references.bib').read_text()
bibkeys = set(re.findall(r'@\w+\s*\{\s*([^,]+)', bib))
assert keys <= bibkeys, (keys-bibkeys)
for pdf in ['main.pdf','main_submission.pdf']:
    assert (ROOT/pdf).exists()
    info = subprocess.check_output(['pdfinfo',str(ROOT/pdf)],text=True)
    pages = int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))
    assert pages == (8 if pdf=='main.pdf' else 7), (pdf,pages)
    assert '612 x 792 pts' in info
log = (ROOT/'main.log').read_text(errors='replace')
assert 'Undefined control sequence' not in log
assert 'Citation' not in log or 'undefined' not in log
assert 'Reference' not in log or 'undefined' not in log
assert 'Overfull \\hbox' not in log

print('V14 audit: PASS')
print(f'motor: {rpm:.2f} rpm, factored torque {tau:.4f} N m, power {power:.2f} W, equivalent current {current:.3f} A')
print(f'gear-ratio window: {lo:.2f}:1 to {hi:.2f}:1')
print(f'30:1 / 0.5 N m: drive {float(case30["drive_capacity_N"]):.2f} N vs traction {float(case30["traction_capacity_N"]):.2f} N')
print('path durations:', [round(float(x['duration_s']),3) for x in sorted(paths,key=lambda z:int(z['source_duration_s']))])
print('step feasibility: 18/27 at 0.7 N m; 24/27 at 1.27 N m')
print(f'feedback peaks: {max(float(x["max_peak_mm"]) for x in obs):.3f} mm nominal; {max(float(x["peak_mm"]) for x in stress):.3f} mm stress')
print('PDFs: 8-page archive; 7-page submission candidate; letter size; all figure refs present')
