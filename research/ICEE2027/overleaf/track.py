"""Independent reduced-order tracking simulation; not a Simscape or hardware experiment."""
from analyze import *

def reference(d):
 p=curves(d['T'])[0]; rows=[];elapsed=0
 for u,pieces,w in d['out']:
  for i,(h,c,lo,hi,s) in enumerate(pieces):
   y=np.linspace(0,1,21); ws=w[i]*(1-y)+w[i+1]*y; q=np.polyval(c[0],y); a=np.polyval(np.polyder(c[0]),y)/h*ws+q*(w[i+1]-w[i])/(2*h)
   t=elapsed+2*h*y/(np.sqrt(w[i])+np.sqrt(ws));elapsed=t[-1]
   rows.extend(zip(t,p(u[i]+h*y)*d['scale'],q*np.sqrt(ws),a))
 a=np.array(rows); keep=np.r_[np.diff(a[:,0])>1e-10,True];return a[keep]

def track(d,dt=.002):
 # worst uphill traction condition: 25 deg, mu=.8, beta=.75, Re=25N, Ri=15N, Ti=.7Nm
 plant=(25,.8,.75,25,15,.7); C,H=capacity(plant); R=plant[3];ref=reference(d);t=np.linspace(0,ref[-1,0],int(np.ceil(ref[-1,0]/dt))+1);dt=t[1]-t[0];x,v,a=[np.interp(t,ref[:,0],ref[:,j]) for j in [1,2,3]]
 xx=vv=integ=0.;out=np.empty((len(t),5));sat=0;work=0
 for i in range(len(t)):
  # slope known; nominal drag feedforward, proportional velocity and position feedback
  direction=np.sign(v[i]) if abs(v[i])>1e-6 else 0
  err=x[i]-xx;cmd=H+15*direction+m*(a[i]+12*(v[i]-vv)+16*err+32*integ);F=np.clip(cmd,-C,C);sat+=abs(cmd-F)>1e-8
  if abs(cmd-F)<1e-8 or (cmd-F)*err<0:integ+=err*dt
  out[i]=[t[i],xx-x[i],vv-v[i],cmd/C,F/C]
  # dissipative Coulomb drag: stop rather than numerically cross zero when static load holds
  net=F-H; old=vv
  if abs(vv)<1e-12:vv=0. if abs(net)<=R else dt*(net-R*np.sign(net))/m
  else:
   vv+=dt*(net-R*np.sign(vv))/m
   if vv*old<0 and abs(net)<=R:vv=0.
  xx+=dt*(old+vv)/2;work+=max(0,F*(old+vv)/2)*dt
 return out,dict(duration=t[-1],max_error_mm=1000*np.max(np.abs(out[:,1])),rms_error_mm=1000*np.sqrt(np.mean(out[:,1]**2)),max_speed_error=abs(out[:,2]).max(),saturated_pct=100*sat/len(t),peak_requested_util=abs(out[:,3]).max(),positive_tractive_work_J=work)

if __name__=='__main__':
 nom=run(40,1,[NOM]);rob=run(40,1);reserve=[(a,.97*mu,b,R,I,.97*T+.03*I*S*r/(eta*G)) for a,mu,b,R,I,T in ROB];res=run(40,1,reserve);rows=[];data=[]
 for label,d in [('nominal',nom),('robust',rob),('reserve',res)]:
  o,r=track(d);rows.append(dict(case=label,**r));data.append(o);print(label,r)
 # repeat at half time step for sensitivity
 for label,d in [('nominal',nom),('robust',rob),('reserve',res)]:
  _,r=track(d,.001);rows.append(dict(case=label+'_half_dt',**r));print(label,'half',r)
 write_csv('tracking.csv',rows)
 plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'legend.fontsize':7})
 fig,ax=plt.subplots(2,1,figsize=(3.42,2.9),layout='constrained')
 for o,label,c in zip(data,['Nominal','Robust','3% reserve'],['#b05c2a','#20577d','#287a65']):
  ax[0].plot(o[:,0],o[:,1]*1000,color=c,label=label,lw=.9);ax[1].plot(o[:,0],o[:,3],color=c,label=label,lw=.9)
 ax[0].set(ylabel='Position error (mm)');ax[0].legend(frameon=False,ncol=3);ax[1].axhline(1,color='0.3',ls=':');ax[1].axhline(-1,color='0.3',ls=':');ax[1].set(ylabel='Requested force / limit',xlabel='Time (s)');
 for a in ax:a.grid(alpha=.2)
 fig.savefig(F/'closed_loop.pdf');plt.close(fig)
