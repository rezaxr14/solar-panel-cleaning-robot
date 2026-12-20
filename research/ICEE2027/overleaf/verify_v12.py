from pathlib import Path
import csv, re, subprocess
R=Path(__file__).resolve().parent

def rows(name):
    with open(R/name,newline='') as f:return list(csv.DictReader(f))
# Motor window at 0.5 N m brush torque and 0.2 m/s^2.
w=next(x for x in rows('design_window.csv') if abs(float(x['brush_Nm'])-.5)<1e-9 and abs(float(x['target_accel_m_s2'])-.2)<1e-9)
assert abs(float(w['min_ratio'])-12.518)<.01 and abs(float(w['max_ratio'])-56.548)<.02
# Nominal feedback: proposed mode 1, 1-ms integration step.
f=rows('feedback_v12_summary.csv')
nom=[x for x in f if int(x['mode'])==1 and abs(float(x['dt'])-.001)<1e-12]
assert len(nom)==2
peak=max(float(x['max_peak_mm']) for x in nom)
assert abs(peak-.6189543)<1e-5
# Held-out feedback tests.
st=rows('stress_feedback_v12.csv')
assert len(st)==5 and all(int(x['pass_1mm'])==96 for x in st)
stress_peak=max(float(x['peak_mm']) for x in st)
assert abs(stress_peak-.8151056)<1e-5
# Step-assist feasibility count.
step=rows('step_assist_v11.csv')
assert len(step)==27 and sum(x['system_feasible'].strip().lower()=='true' for x in step)==24
# Adaptive row reduction against 17-point fixed collocation.
fc=rows('fixed_collocation.csv')
r17=next(x for x in fc if x['method']=='fixed' and int(x['nodes'])==17 and abs(float(x['step'])-.2)<1e-12)
ad=next(x for x in fc if x['method']=='adaptive' and abs(float(x['step'])-.2)<1e-12)
reduction=1-int(ad['rows'])/int(r17['rows'])
assert reduction>.80
# PDF build checks.
pdf=R/'main.pdf'
info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))
log=(R/'main.log').read_text(errors='replace')
assert 'Undefined references' not in log and 'There were undefined references' not in log
assert 'Overfull \\hbox' not in log
print({'motor_window':(float(w['min_ratio']),float(w['max_ratio'])),'nominal_peak_mm':peak,'stress_peak_mm':stress_peak,'step_assist_feasible':24,'step_assist_total':27,'adaptive_row_reduction_pct':100*reduction,'pdf_pages':pages})
