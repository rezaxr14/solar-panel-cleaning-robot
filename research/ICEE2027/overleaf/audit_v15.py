"""Reproducibility and manuscript consistency checks for V15."""
from pathlib import Path
import csv, re, subprocess
ROOT=Path(__file__).resolve().parent

def rows(name):
    with (ROOT/name).open(newline='') as f:return list(csv.DictReader(f))

motor=rows('motor_selection_v15.csv')
assert len(motor)==2
assert abs(float(motor[0]['factored_torque_Nm'])-0.6573)<1e-3
assert abs(float(motor[0]['required_speed_rpm'])-1591.55)<0.1
assert abs(float(motor[1]['factored_torque_Nm'])-0.706)<0.01

summary=rows('feedback_v15_summary.csv')
nom=[r for r in summary if float(r['dt'])==.001 and int(r['mode'])==1]
assert len(nom)==2
assert max(float(r['max_peak_mm']) for r in nom)<1.0
assert sum(int(r['peak_1mm_pass']) for r in nom)==96
stress=rows('stress_feedback_v15.csv')
assert len(stress)==5
assert abs(max(float(r['peak_mm']) for r in stress)-1.1515)<0.01
assert int(next(r for r in stress if float(r['plant_lag_ms'])==30)['pass_1mm'])==80

path=rows('shared_retime_v15_main.csv')
fine=next(r for r in path if r['case']=='fine_40s')
assert abs(float(fine['duration_s'])-193.544)<0.01
assert float(fine['gap_pct'])<0.00005

manuscript=(ROOT/'main.tex').read_text()
assert 'STEP files' not in manuscript and '36 geared-motor' not in manuscript
assert 'A6M80-750H2B1-M17' in manuscript
assert '0.7-N\\,m' in manuscript
assert '1.152 mm' in manuscript
assert '31.4--34.8' in manuscript
assert (ROOT/'main.tex').read_text()==manuscript

# Check citations are represented in the bundled bibliography snapshot.
cites=set()
for group in re.findall(r'\\cite\{([^}]+)\}',manuscript):cites.update(x.strip() for x in group.split(','))
bbl=(ROOT/'main.bbl').read_text()
missing=[c for c in cites if f'\\bibitem{{{c}}}' not in bbl]
assert not missing, f'Missing bibliography entries: {missing}'

# Verify final PDF is eight pages and contains searchable text.
info=subprocess.check_output(['pdfinfo',str(ROOT/'main.pdf')],text=True)
pages=int(re.search(r'Pages:\s+(\d+)',info).group(1))
assert pages==8, pages
text=subprocess.check_output(['pdftotext',str(ROOT/'main.pdf'),'-'],text=True)
assert 'Coupled Drive Sizing' in text and '1.152 mm' in text
assert 'We reconstructed' not in text
print('V15 audit passed: motor, force, path, controller, citations, and 8-page PDF.')
