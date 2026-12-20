import csv
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
root=Path(__file__).parent
if (root/'observer_v16.csv').exists() and (root/'pid_tuned_v16.csv').exists():
    with (root/'observer_v16.csv').open() as f: combined=list(csv.DictReader(f))
    with (root/'pid_tuned_v16.csv').open() as f: combined+=list(csv.DictReader(f))
    with (root/'feedback_v16.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(combined[0]));w.writeheader();w.writerows(combined)
with (root/'feedback_v16.csv').open() as f: rows=list(csv.DictReader(f))
rows=[r for r in rows if float(r['dt'])==.001]
plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,2,figsize=(7.05,2.55),layout='constrained');labels=['Nominal','Variable load','100 ppm','500 ppm'];xx=np.arange(4)
for j,mode in enumerate([3,1]):
    rs=[r for r in rows if int(r['mode'])==mode];ax[0].bar(xx+(.18 if j else -.18),[float(r['peak_mm']) for r in rs],width=.35,label=['Filtered PID','Disturbance observer'][j]);ax[1].bar(xx+(.18 if j else -.18),[int(r['pass_1mm']) for r in rs],width=.35,label=['Filtered PID','Disturbance observer'][j])
ax[0].axhline(1,ls='--',color='.3');ax[0].set(yscale='log',ylabel='Worst peak error (mm)');ax[1].set(ylabel='Cases within 1 mm (of 96)',ylim=(0,105));
for a in ax:a.set(xticks=xx,xticklabels=labels);a.tick_params(axis='x',rotation=15);a.grid(axis='y',alpha=.2)
ax[0].legend(frameon=False,fontsize=7);fig.savefig(root/'figures/feedback_v16.pdf');plt.close(fig)
