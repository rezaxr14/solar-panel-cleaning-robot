"""Tracking at all 64 uncertainty vertices; ideal reduced longitudinal plant only."""
from certify import *
from track import reference

def stress(d,params=ROB,dt=.004):
 ref=reference(d);t=np.linspace(0,ref[-1,0],int(np.ceil(ref[-1,0]/dt))+1);dt=t[1]-t[0]
 x,v,a=[np.interp(t,ref[:,0],ref[:,j]) for j in [1,2,3]]
 C,H=np.array([capacity(p) for p in params]).T;R=np.array([p[3] for p in params]);N=len(params)
 xx=np.zeros(N);vv=xx.copy();integ=xx.copy();peak=xx.copy();ss=xx.copy();sat=xx.copy();util=xx.copy(); work=xx.copy()
 for i in range(len(t)):
  direction=np.sign(v[i]) if abs(v[i])>1e-6 else 0.;err=x[i]-xx;cmd=H+15*direction+m*(a[i]+12*(v[i]-vv)+16*err+32*integ);F=np.clip(cmd,-C,C);lim=np.abs(cmd-F)>1e-8
  sat+=lim;integ+=dt*err*((~lim)|((cmd-F)*err<0));peak=np.maximum(peak,abs(err));ss+=err**2;util=np.maximum(util,abs(cmd)/C)
  if i==len(t)-1:break
  net=F-H;old=vv.copy();still=abs(old)<1e-12;vv=np.where(still,np.sign(net)*np.maximum(abs(net)-R,0)*dt/m,old+dt*(net-R*np.sign(old))/m);vv=np.where((old*vv<0)&(abs(net)<=R),0,vv);xx+=dt*(old+vv)/2;work+=np.maximum(0,F*(old+vv)/2)*dt
 return [dict(alpha=p[0],mu=p[1],beta=p[2],Re=p[3],Ri=p[4],Ti=p[5],peak_mm=1000*peak[i],rms_mm=1000*np.sqrt(ss[i]/len(t)),sat_pct=100*sat[i]/len(t),peak_util=util[i],work_J=work[i]) for i,p in enumerate(params)]

def reserve_params(f):return [(a,(1-f)*mu,b,R,I,(1-f)*T+f*I*S*r/(eta*G)) for a,mu,b,R,I,T in ROB]
if __name__=='__main__':
 rows=[];summary=[]
 for f in [0,.01,.03,.05]:
  d=certified_run(40,1,reserve_params(f));rr=stress(d);rows.extend(dict(reserve=f,duration=d['optimized'],**r) for r in rr)
  s=dict(reserve=f,duration=d['optimized'],max_peak_mm=max(r['peak_mm'] for r in rr),max_rms_mm=max(r['rms_mm'] for r in rr),worst_sat_pct=max(r['sat_pct'] for r in rr),vertices_saturated=sum(r['sat_pct']>0 for r in rr),vertices_meet_1mm=sum(r['peak_mm']<=1 for r in rr),max_requested_util=max(r['peak_util'] for r in rr));summary.append(s);print(s,flush=True)
 write_csv('stress_vertices.csv',rows);write_csv('stress_summary.csv',summary)
 # refinement at the most constrained vertex and 3% reserve (all vertices repeated at half step)
 d=certified_run(40,1,reserve_params(.03));rr=stress(d,dt=.002);write_csv('stress_half_dt.csv',rr)
 plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
 fig,ax=plt.subplots(1,2,figsize=(7.05,2.3),layout='constrained');xx=np.array([100*s['reserve'] for s in summary]);
 ax[0].plot(xx,[s['duration'] for s in summary],'-o',color='#20577d');ax[0].set(xlabel='Force reserve (%)',ylabel='Traversal time (s)');
 ax[1].plot(xx,[s['max_peak_mm'] for s in summary],'-o',color='#20577d',label='Worst peak');ax[1].plot(xx,[s['max_rms_mm'] for s in summary],'--s',color='#b05c2a',label='Worst RMS');ax[1].axhline(1,color='0.3',ls=':',label='1 mm target');ax[1].set(xlabel='Force reserve (%)',ylabel='Error over 64 vertices (mm)');ax[1].legend(frameon=False,fontsize=7)
 for a in ax:a.grid(alpha=.2)
 fig.savefig(F/'reserve_sweep.pdf');plt.close(fig)
