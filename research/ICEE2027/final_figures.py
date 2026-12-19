"""Plots for revised results; all axes from generated CSVs or cited XML metadata."""
from certify import *
import csv
from matplotlib.patches import Circle, FancyArrowPatch

def read(name):
 with (ROOT/name).open() as f:return [{k:float(v) for k,v in r.items()} for r in csv.DictReader(f)]
plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'legend.fontsize':7,'axes.labelsize':8})
# Grid refinement, source clock sensitivity.
r=read('certificate_grid.csv');c=read('certificate.csv');a=[v for v in c if v['scale']==.01];fig,ax=plt.subplots(1,2,figsize=(7.05,2.45),layout='constrained')
h=[v['step'] for v in r];ax[0].plot(h,[v['bernstein'] for v in r],'--s',label='Bernstein feasible',color='#b57642');ax[0].plot(h,[v['upper'] for v in r],'-o',label='Repaired feasible',color='#20577d');ax[0].plot(h,[v['lower'] for v in r],':^',label='Collocation lower bound',color='#287a65');ax[0].set(xscale='log',xlabel='Maximum source interval (s)',ylabel='Duration (s)');ax[0].invert_xaxis();ax[0].legend(frameon=False)
xx=np.arange(3);ax[1].bar(xx,[v['upper'] for v in a],width=.6,color='#45789c',label='Feasible duration');ax[1].set(xticks=xx,xticklabels=['1','2','10'],xlabel='Maximum source-clock rate',ylabel='Duration (s)');
for i,v in enumerate(a):ax[1].text(i,v['upper']+.9,f"{v['upper']:.2f}",ha='center',fontsize=8)
ax[1].set_ylim(0,48)
for b in ax:b.grid(axis='y',alpha=.2)
fig.savefig(F/'certificate_grid.pdf');plt.close(fig)
# source-clock-compatible corrected solution compared with phase dilation
res=certified_run(40,1);p=samples(res);l=samples(run(40,1),True)
fig,ax=plt.subplots(3,1,figsize=(3.42,3.75),layout='constrained')
for a,j,lab in zip(ax,[1,2,3],['Speed (m/s)','Acceleration (m/s²)','Worst force / capacity']):
 a.plot(l[:,0],l[:,j],color='0.5',ls='--',lw=.9,label='Phase dilation');a.plot(p[:,0],p[:,j],color='#20577d',lw=1.1,label='Repaired plan');a.set(ylabel=lab);a.grid(alpha=.2)
ax[0].axhline(V[0],color='#b05c2a',ls=':',lw=.8);ax[0].axhline(-V[0],color='#b05c2a',ls=':',lw=.8);ax[0].legend(frameon=False,loc='upper right');ax[2].axhline(1,color='#b05c2a',ls=':',lw=.8);ax[2].set(xlabel='Physical time (s)');fig.savefig(F/'corrected_motion.pdf');plt.close(fig)
# Source geometry: actual assembly origin positions in gear subassembly (x/y projection); root panel origin displacement.
fig,ax=plt.subplots(1,2,figsize=(7.05,2.0),layout='constrained',gridspec_kw={'width_ratios':[1,1.2]})
# centers in gear assembly xy-plane, all nearly equal x; show relative y and dimension only
x=[0,0,0];y=[0,126,180];a=ax[0];a.plot(x,y,'o-',color='#20577d',ms=5,lw=.9)
for yi,lab in zip(y,['Gear 2 / shaft 3','Gear 1 / pinion 2','Pinion 1 / shaft 1']):a.annotate(lab,(0,yi),xytext=(12,yi),va='center',fontsize=7)
for lo,hi in [(0,126),(126,180)]:
 a.annotate('',xy=(-12,lo),xytext=(-12,hi),arrowprops=dict(arrowstyle='<->',lw=.8,color='.25'));a.text(-19,(lo+hi)/2,f'{hi-lo} mm',ha='right',va='center',fontsize=7)
a.set(xlim=(-63,105),ylim=(-20,205),xticks=[],yticks=[],title='(a) Gear-axis origin offsets');a.set_aspect('auto');a.spines[['left','bottom']].set_visible(False)
a=ax[1];a.plot([-2.620306466825123,-.305306466825124],[0,0],'o-',color='#20577d',lw=1,ms=6);a.annotate('SOLAR PANEL-2',(-2.620306466825123,0),xytext=(-2.6203,.18),ha='center',fontsize=7);a.annotate('ind_SOLAR PANEL-1',(-.305306466825124,0),xytext=(-.3053,.18),ha='center',fontsize=7);a.annotate('',xy=(-2.6203,-.18),xytext=(-.3053,-.18),arrowprops=dict(arrowstyle='<->',lw=.8,color='.25'));a.text(-1.4628,-.32,'2.315 m',ha='center',fontsize=8);a.set(xlim=(-3.25,.35),ylim=(-.45,.45),xlabel='Root assembly x-coordinate (m)',yticks=[],title='(b) Panel-instance origins');a.spines['left'].set_visible(False);a.grid(axis='x',alpha=.2)
fig.savefig(F/'cad_metadata.pdf');plt.close(fig)
