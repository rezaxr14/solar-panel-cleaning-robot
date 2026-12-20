"""Independent consistency checks for the V8 reported data and analytic interval."""
from pathlib import Path
import csv, math
import numpy as np
from design_window import window, metrics
ROOT=Path(__file__).parent

def read(name):
    with (ROOT/name).open() as f: return list(csv.DictReader(f))

lo,hi,ok=window(.5,.2)
assert ok and abs(lo-28.167636928)<1e-7 and abs(hi-33.929200659)<1e-7
assert metrics(30,.5)[0] >= .2
assert not window(.6,.2)[2]
counts=[z for z in range(72,145) if lo<=5*z/18<=hi]
assert counts==list(range(102,123))
for tb in [0.,.25,.5,.6,.75,1.]:
    for acc in [0.,.2]:
        lo,hi,ok=window(tb,acc)
        for G in np.linspace(20,40,1001):
            val=metrics(G,tb)[0]
            if abs(G-lo)>1e-8 and abs(G-hi)>1e-8:
                assert (np.isfinite(val) and val>=acc-1e-9)==bool(ok and lo<=G<=hi),(G,tb,acc,val,lo,hi,ok)
rows=read('coupled_tracking_vertices.csv'); summaries=read('coupled_tracking_summary.csv')
assert len(rows)==512 and len(summaries)==8
for s in summaries:
    rr=[r for r in rows if all(r[k]==s[k] for k in ['dt','lag_s','observer'])];assert len(rr)==64
    for key,raw in [('worst_peak_mm','peak_mm'),('worst_rms_mm','rms_mm'),('max_speed','vmax_m_s'),('worst_terminal_mm','terminal_mm')]:
        assert math.isclose(float(s[key]),max(float(r[raw]) for r in rr),rel_tol=1e-9)
    assert int(s['saturated_vertices'])==sum(float(r['sat_pct'])>0 for r in rr)
    assert int(s['vertices_meet_1mm'])==sum(float(r['peak_mm'])<=1 for r in rr)
print('PASS: gear ratio interval and 12,012 direct force-envelope checks; all 512 tracking runs reconcile with summary.')
