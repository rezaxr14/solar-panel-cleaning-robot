from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent

def read(path):
    with open(ROOT/path,newline='') as f:return list(csv.DictReader(f))
summary=read('feedback_v15_summary.csv');stress=read('stress_feedback_v15.csv')
rows={int(r['mode']):r for r in summary if float(r['dt'])==.001 and r['test']=='vertices'}
interior={int(r['mode']):r for r in summary if float(r['dt'])==.001 and r['test']=='interior'}
modes=[2,1];labels=['Fixed midrange drag\n(common governor)','Augmented-state\nobserver']
peak=[max(float(rows[m]['max_peak_mm']),float(interior[m]['max_peak_mm'])) for m in modes]
rms=[max(float(rows[m]['max_rms_mm']),float(interior[m]['max_rms_mm'])) for m in modes]
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,ax=plt.subplots(1,2,figsize=(7.05,2.45),layout='constrained')
x=np.arange(2)
ax[0].bar(x,peak,width=.54)
ax[0].axhline(1,color='.25',ls='--',lw=.9,label='1-mm target')
ax[0].set(xticks=x,xticklabels=labels,ylabel='Worst peak position error (mm)',yscale='log',title='Common constraints; 96 mechanical cases')
ax[0].legend(frameon=False,fontsize=7);ax[0].grid(axis='y',alpha=.2)
for i,v in enumerate(peak):ax[0].text(i,v*1.15,f'{v:.3g}',ha='center',fontsize=7)
xx=np.arange(len(stress));vals=[float(r['peak_mm']) for r in stress]
ax[1].bar(xx,vals,width=.54)
ax[1].axhline(1,color='.25',ls='--',lw=.9,label='1-mm target')
ax[1].set(xticks=xx,xticklabels=['15-ms lag','25-ms lag','30-ms lag','20-ms + 50-µm/2-ms','25-ms + 50-µm/2-ms'],ylabel='Worst peak position error (mm)',title='Actuator/sensor stress scenarios (96 cases each)',ylim=(0,1.15))
ax[1].tick_params(axis='x',rotation=12);ax[1].legend(frameon=False,fontsize=7);ax[1].grid(axis='y',alpha=.2)
for i,v in enumerate(vals):ax[1].text(i,v+.025,f'{v:.2f}',ha='center',fontsize=7)
fig.savefig(ROOT/'figures'/'feedback_v15.pdf');plt.close(fig)
print('controller peaks:',dict(zip(labels,peak)));print('stress peaks:',vals)
