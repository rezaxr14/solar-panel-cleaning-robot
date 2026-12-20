"""Plot the revised equal-budget feedback comparison and shared-torque step screen."""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
ROOT=Path(__file__).resolve().parent
plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
f=pd.read_csv(ROOT/'feedback_v17.csv');f=f[f.dt==.001];cases=[(False,0.,0.),(True,0.,0.),(False,.0005,0.),(False,.0005,.25),(True,.0005,.25)];labels=['Nominal','Variable\nload','500 ppm','500 ppm\n+ marks','Variable +\nmarks'];o=[];p=[]
for v,s,d in cases:
    q=f[(f.varying==v)&(f.scale_error==s)&(f.anchor_spacing==d)];o.append(q[q['mode']==1].iloc[0]);p.append(q[q['mode']==3].iloc[0]);
fig,ax=plt.subplots(1,2,figsize=(7.05,2.7),layout='constrained');x=np.arange(len(cases));w=.34
for i,(rr,lab,col) in enumerate([(p,'Tuned PID','#b56c42'),(o,'Disturbance observer','#267a89')]):
    ax[0].bar(x+(i-.5)*w,[q.peak_mm for q in rr],width=w,label=lab,color=col);ax[1].bar(x+(i-.5)*w,[q.pass_1mm for q in rr],width=w,label=lab,color=col)
ax[0].axhline(1,color='.3',ls='--',lw=.9);ax[0].set(ylabel='Worst peak error (mm)');ax[1].set(ylabel='Cases meeting 1 mm',ylim=(0,103))
for a in ax:a.set(xticks=x,xticklabels=labels);a.grid(axis='y',alpha=.2);a.legend(frameon=False,fontsize=7,loc='upper left')
fig.savefig(ROOT/'figures'/'feedback_v17.pdf');plt.close(fig)
q=pd.read_csv(ROOT/'step_recovery_v17.csv');q=q[(q.motor_Nm==.7)&(q.duration_s==1)&(q.load_fraction==.25)]
fig,ax=plt.subplots(1,2,figsize=(7.05,2.55),layout='constrained',sharey=True)
for a,tb,ttl in zip(ax,[.6,0.],['Cleaning engaged','Brush disengaged']):
    z=q[q.brush_Nm==tb];mx=z.pivot(index='mu',columns='external_drag_N',values='feasible').astype(int);a.imshow(mx.values,origin='lower',vmin=0,vmax=1,cmap=plt.matplotlib.colors.ListedColormap(['#d7dce0','#4a998d']),aspect='auto');a.set(xticks=range(len(mx.columns)),xticklabels=[f'{v:g}' for v in mx.columns],yticks=range(len(mx.index)),yticklabels=[f'{v:g}' for v in mx.index],xlabel='External drag (N)',title=ttl)
    for j in range(mx.shape[0]):
        for i in range(mx.shape[1]):a.text(i,j,'Feasible' if mx.iloc[j,i] else 'Blocked',ha='center',va='center',fontsize=7,color='black')
ax[0].set(ylabel='Friction coefficient');fig.savefig(ROOT/'figures'/'step_shared_v17.pdf');plt.close(fig)
