"""Cross-check manuscript claims against the archived numerical outputs."""
from pathlib import Path
import re
import pandas as pd
ROOT=Path(__file__).resolve().parent
tex=(ROOT/'main.tex').read_text()

# All included figures must exist.
figs=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',tex)
missing=[f for f in figs if not (ROOT/f).exists()]
assert not missing, f'Missing figures: {missing}'

# Every manuscript citation must have a bibliography entry in the compiled BBL.
cites=set()
for group in re.findall(r'\\cite\{([^}]+)\}',tex): cites.update(x.strip() for x in group.split(','))
bbl=(ROOT/'main.bbl').read_text()
missing_cites=[c for c in cites if f'\\bibitem{{{c}}}' not in bbl]
assert not missing_cites, f'Missing bibliography entries: {missing_cites}'

# Final-design retiming table.
ret=pd.read_csv(ROOT/'shared_retime_v17.csv')
assert set(ret.total_ratio)=={35}
assert set(round(x,2) for x in ret.brush_torque_Nm)=={0.60}
assert list(ret.source_duration_s)==[28,40,47]
assert ret.gap_pct.max()<0.00005

# Marker sensitivity: nominal pass counts and combined-stress pass counts.
mark=pd.read_csv(ROOT/'marker_spacing_v18.csv')
nom=mark[mark.condition=='nominal_500ppm'].sort_values('effective_marker_spacing_m')
comb=mark[mark.condition=='combined_500ppm'].sort_values('effective_marker_spacing_m')
assert list(nom.cases_meeting_1mm)==[96,96,96,96]
assert list(comb.cases_meeting_1mm)==[80,80,80,73]

# Core controller and step-transition claims.
fb=pd.read_csv(ROOT/'feedback_v17.csv')
obs=fb[(fb['mode']==1)&(fb['scale_error']==0.0005)&(fb['anchor_spacing']==0.25)&(fb['varying']==False)&(fb['lag']==0.02)]
assert len(obs)==1 and int(obs.iloc[0].pass_1mm)==96
steps=pd.read_csv(ROOT/'step_recovery_v17.csv')
case=steps[(steps.motor_Nm==.7)&(steps.brush_Nm==0)&(steps.external_drag_N==10)&
           (steps.load_fraction==.25)&(steps.mu==.8)&(steps.duration_s==1)]
assert len(case)==1 and bool(case.iloc[0].feasible)
assert abs(case.iloc[0].assist_lower_N-41.29)<.02
assert abs(case.iloc[0].assist_upper_N-45.72)<.02

print(f'PASS: {len(figs)} figure references; {len(cites)} citations; '
      f'{len(ret)} final-design retiming cases; {len(mark)} marker cases; '
      'controller and step-transition claims match source CSVs.')
