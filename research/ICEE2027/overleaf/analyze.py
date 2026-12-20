"""Reproducible conditional robust retiming study. No measured robot data."""
import numpy as np, csv, time, itertools
from pathlib import Path
from scipy.optimize import linprog, minimize_scalar
from scipy.sparse import coo_matrix
from source_paths import DATA, curves
import matplotlib.pyplot as plt
ROOT=Path(__file__).parent; F=ROOT/'figures'; F.mkdir(exist_ok=True)
m,g,r,G,eta,S=28.01,9.81,.03,25.3,.85,2.25
V=np.array([1/6,1.5,10.]); A=np.array([1.,2.,60.]) # x SI, z source units, theta deg
NOM=(25,.95,.85,15,5,1.5)
# fixed tilt along +x; friction/load/torque and resistance ranges are assumed
ROB=[(a,mu,b,R,I,T) for a,mu,b,R,I,T in itertools.product([0,25],[.8,1.0],[.75,.9],[10,25],[0,15],[.7,2.39])]
# symmetric force/torque envelope, including assumed braking capability

def capacity(p):
 a,mu,b,R,I,T=p; a=np.deg2rad(a)
 return min(mu*b*m*g*np.cos(a),eta*G*T/(S*r)-I),m*g*np.sin(a)

def bounds(params,sign):
 lo=[];hi=[]
 for p in params:
  C,H=capacity(p); R=p[3]*sign
  lo.append((-C-H-R)/m);hi.append((C-H-R)/m)
 return max(-A[0],max(lo)),min(A[0],min(hi))

def poly(p,l,h,scale):
 # q'(l+hy)=a*y^2+b*y+c, use the interval's own polynomial, including at right boundary
 i=np.searchsorted(p.x,l+h/2,side='right')-1; c3,c2,c1,_=p.c[:,i]; u=l-p.x[i]
 return np.array([3*c3*h*h,(6*c3*u+2*c2)*h,3*c3*u*u+2*c2*u+c1])*scale

def derivmax(c):
 a,b,d=c; y=[0.,1.]; z=-b/(2*a) if abs(a)>1e-15 else -1
 if 0<z<1:y.append(z)
 return max(abs(np.polyval(c,y)))

def phase_data(T,sx,params,step):
 p=curves(T); knots=np.unique(np.concatenate([c.x for c in p])); stops=[t for t in knots if max(abs(c.derivative()(t)) for c in p)<1e-8]
 scales=[sx,1,1]; phases=[]
 for l,r0 in zip(stops[:-1],stops[1:]):
  base=knots[(knots>=l)&(knots<=r0)]; u=np.concatenate([np.linspace(a,b,max(1,int(np.ceil((b-a)/step)))+1)[:-1] for a,b in zip(base[:-1],base[1:])]+[[r0]])
  pieces=[]
  for a,b in zip(u[:-1],u[1:]):
   h=b-a; c=np.array([poly(q,a,h,s) for q,s in zip(p,scales)]); sgn=np.sign(np.polyval(c[0],.5)); sgn=0 if abs(np.polyval(c[0],.5))<1e-10 else int(sgn)
   lo,hi=bounds(params,sgn)
   if lo>0 or hi<0: raise ValueError('zero-acceleration force infeasible')
   al=np.array([lo,-A[1],-A[2]]); ah=np.array([hi,A[1],A[2]])
   pieces.append((h,c,al,ah,sgn))
  phases.append((u,pieces))
 return phases

def phase_cap(pieces):
 k=1.
 for h,c,lo,hi,_ in pieces:
  for j,q in enumerate(c):
   k=max(k,derivmax(q)/V[j]); aa=np.polyval(np.polyder(q),[0,1])/h
   k=max(k,np.sqrt(max(0,aa.max())/hi[j]),np.sqrt(min(0,aa.min())/lo[j]))
 return k

def timecost(w,h):return np.sum(2*h/(np.sqrt(w[:-1])+np.sqrt(w[1:])))

def gradient(w,h):
 s=np.sqrt(np.maximum(w,1e-14)); d=2*h/(s[:-1]+s[1:])**2; out=np.zeros(len(w));out[:-1]-=d/(2*s[:-1]);out[1:]-=d/(2*s[1:]);return out

def optimize(pieces):
 n=len(pieces)+1; rr=[];cc=[];dd=[];bb=[]; cap=np.ones(n); h=np.array([p[0] for p in pieces])
 def row(i,c,b):
  rr.extend([len(bb)]*2);cc.extend([i,i+1]);dd.extend(c);bb.append(b)
 for i,(dt,cs,lo,hi,sgn) in enumerate(pieces):
  for j,c in enumerate(cs):
   M=derivmax(c)
   if M>1e-12: cap[i:i+2]=np.minimum(cap[i:i+2],(V[j]/M)**2)
   # acceleration polynomial in normalized interval y, coefficients linear in endpoint w
   y=np.array([0,.5,1.]); qp=np.polyval(c,y); qpp=np.polyval(np.polyder(c),y)/dt
   B=np.column_stack([qpp*(1-y)-qp/(2*dt),qpp*y+qp/(2*dt)])
   B[1]=2*B[1]-.5*(B[0]+B[2]) # quadratic Bernstein control coefficients
   for b in B:row(i,b,hi[j]);row(i,-b,-lo[j])
 mat=coo_matrix((dd,(rr,cc)),shape=(len(bb),n)).tocsr(); bb=np.array(bb); lim=list(zip(np.zeros(n),cap))
 def solve(obj):
  sol=linprog(obj,A_ub=mat,b_ub=bb,bounds=lim,method='highs'); assert sol.success,sol.message;return sol.x
 k=phase_cap(pieces); w=np.full(n,1/k**2); v=solve(-np.ones(n));
 if np.all(v[:-1]+v[1:]>0) and timecost(v,h)<timecost(w,h):w=v
 # convex objective, Frank-Wolfe refinement with exact line search and dual gap
 gap=0.
 for _ in range(16):
  grad=gradient(w,h);v=solve(grad);gap=grad@(w-v)
  if gap<1e-5*max(1,timecost(w,h)):break
  ls=minimize_scalar(lambda l:timecost((1-l)*w+l*v,h),bounds=(0,.999999),method='bounded',options={'xatol':1e-7})
  if ls.fun>=timecost(w,h)-1e-10:break
  w=(1-ls.x)*w+ls.x*v
 assert np.max(mat@w-bb)<1e-7 and np.all(w<=cap+1e-9)
 return w,max(0,gap)

def trapezoid_bound(T,sx,params):
 dif=np.diff(DATA[T][1])*sx; runs=[]; prev=0
 for d in dif:
  s=int(np.sign(d))
  if s and s==prev:runs[-1]+=d
  elif s:runs.append(d)
  prev=s
 total=0
 for d in runs:
  lo,hi=bounds(params,int(np.sign(d))); up,down=(hi,-lo) if d>0 else (-lo,hi)
  peak=min(V[0],np.sqrt(2*abs(d)/(1/up+1/down)))
  total+=peak/up+peak/down+max(0,abs(d)-.5*peak**2*(1/up+1/down))/peak
 return total

def run(T,sx=1,params=ROB,step=.025,detail=False):
 start=time.perf_counter(); ph=phase_data(T,sx,params,step); caps=[phase_cap(p) for u,p in ph]; uni=T*max(caps); local=sum((u[-1]-u[0])*k for (u,p),k in zip(ph,caps)); D=0;gap=0;out=[]
 for u,p in ph:
  w,gap0=optimize(p); h=np.diff(u); D+=timecost(w,h);gap+=gap0;out.append((u,p,w))
 assert D<=local*1.02, (T,D,local)
 return dict(T=T,scale=sx,uniform=uni,phase=local,optimized=D,lower=sx*sum(abs(np.diff(DATA[T][1])))/V[0],trap_lower=trapezoid_bound(T,sx,params),gap=gap,seconds=time.perf_counter()-start,n=sum(len(u)-1 for u,p,w in out),out=out)

def samples(res,local=False):
 rows=[];elapsed=0
 for u,pieces,w0 in res['out']:
  w=np.full_like(w0,1/phase_cap(pieces)**2) if local else w0
  for i,(h,c,lo,hi,sgn) in enumerate(pieces):
   y=np.linspace(0,1,21); ws=(1-y)*w[i]+y*w[i+1]; a=(w[i+1]-w[i])/(2*h); vel=np.array([np.polyval(q,y) for q in c])*np.sqrt(ws); acc=np.array([np.polyval(np.polyder(q),y) for q in c])/h*ws+np.array([np.polyval(q,y) for q in c])*a
   tt=elapsed+2*h*y/(np.sqrt(w[i])+np.sqrt(ws));elapsed=tt[-1]
   # continuous force check at uncertainty vertices, using the interval's own polynomial
   use=np.max([np.abs(m*acc[0]+capacity(p)[1]+sgn*p[3])/capacity(p)[0] for p in ROB],axis=0)
   assert np.max(np.abs(vel)/V[:,None])<1+1e-6 and np.all(acc>=lo[:,None]-1e-6) and np.all(acc<=hi[:,None]+1e-6)
   rows.extend(zip(tt,vel[0],acc[0],use,vel[1],vel[2]))
 return np.array(rows)

def write_csv(name,rows):
 keys=[k for k in rows[0] if k!='out'];
 with (ROOT/name).open('w') as f:
  w=csv.DictWriter(f,keys,extrasaction='ignore');w.writeheader();w.writerows(rows)

if __name__=='__main__':
 rows=[]
 for T in DATA:
  for sx in [.01,.1,1.]:
   d=run(T,sx); d['peak_robust_util']=samples(d)[:,3].max();rows.append(d); print({k:round(v,5) for k,v in d.items() if k!='out'},flush=True)
 write_csv('results.csv',rows)
 conv=[run(40,1,step=h) for h in [.2,.1,.05,.025,.0125]];write_csv('convergence.csv',conv)
 nom=run(40,1,[NOM]); print('nom',nom['optimized'], 'bounds robust',[bounds(ROB,s) for s in [-1,0,1]],'nom',[bounds([NOM],s) for s in [-1,0,1]],flush=True)
 # stress test nominal plan against uncertainty, no assertion of robust feasibility
 def utilization(res):
  maxu=0
  for u,pieces,w in res['out']:
   for i,(h,c,lo,hi,sgn) in enumerate(pieces):
    y=np.linspace(0,1,41); ws=(1-y)*w[i]+y*w[i+1]; acc=np.polyval(np.polyder(c[0]),y)/h*ws+np.polyval(c[0],y)*(w[i+1]-w[i])/(2*h)
    maxu=max(maxu,max(np.max(np.abs(m*acc+capacity(p)[1]+sgn*p[3])/capacity(p)[0]) for p in ROB))
  return maxu
 print('nom worst',utilization(nom),flush=True)
 write_csv('nominal_robust.csv',[dict(case='nominal',duration=nom['optimized'],worst_util=utilization(nom)),dict(case='robust',duration=rows[5]['optimized'],worst_util=rows[5]['peak_robust_util'])])
 plt.rcParams.update({'font.size':8,'axes.labelsize':8,'legend.fontsize':7,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'lines.linewidth':1.2})
 colors=['#20577d','#b05c2a','#287a65']; d=rows[5]; p=samples(d); l=samples(d,True)
 fig,ax=plt.subplots(3,1,figsize=(3.42,4.05),layout='constrained')
 for a,j,lab in zip(ax,[1,2,3],['Longitudinal speed (m/s)','Acceleration (m/s²)','Worst force utilization']):
  a.plot(l[:,0],l[:,j],color='0.45',ls='--',label='Phase dilation');a.plot(p[:,0],p[:,j],color=colors[0],label='Constrained path');a.set(ylabel=lab);a.grid(alpha=.2)
 ax[0].axhline(V[0],color=colors[1],ls=':');ax[0].axhline(-V[0],color=colors[1],ls=':');ax[0].legend(frameon=False,ncol=2,loc='upper right');ax[2].axhline(1,color=colors[1],ls=':');ax[2].set(xlabel='Physical time (s)');fig.savefig(F/'tracking.pdf');plt.close(fig)
 fig,ax=plt.subplots(1,2,figsize=(7.05,2.55),layout='constrained')
 for i,T in enumerate(DATA):
  rr=[d for d in rows if d['T']==T];x=[d['scale'] for d in rr];ax[0].plot(x,[d['phase'] for d in rr],color=colors[i],ls='--');ax[0].plot(x,[d['optimized'] for d in rr],color=colors[i],marker='o',label=f'{T} s')
 ax[0].set(xscale='log',yscale='log',xlabel='Longitudinal scale (m/source unit)',ylabel='Duration (s)');ax[0].legend(frameon=False,title='Source');ax[0].text(.012,220,'Solid: constrained path\nDashed: phase dilation',fontsize=7)
 ax[1].plot([.2,.1,.05,.025,.0125],[d['optimized'] for d in conv],marker='o',color=colors[0]);ax[1].set(xscale='log',xlabel='Maximum grid interval (source s)',ylabel='Duration (s)');ax[1].invert_xaxis()
 for a in ax:a.grid(alpha=.2,which='both')
 fig.savefig(F/'sensitivity.pdf');plt.close(fig)
 # conditional traction envelope and minimum continuous input torque for steady speed
 fig,ax=plt.subplots(1,2,figsize=(7.05,2.45),layout='constrained');angles=np.linspace(0,25,200)
 for i,b in enumerate([.6,.75,.9]):
  cap=.8*b*m*g*np.cos(np.deg2rad(angles));grav=m*g*np.sin(np.deg2rad(angles));ax[0].plot(angles,(cap-grav-25)/m,label=f'$\\beta$={b}',color=colors[i])
 ax[0].axhline(0,color='0.3',ls=':');ax[0].set(xlabel='Inclination (deg)',ylabel='Traction-only uphill acceleration (m/s²)');ax[0].legend(frameon=False)
 loads=np.linspace(0,165,180)
 for i,a in enumerate([0,15,25]):ax[1].plot(loads,S*r*(m*g*np.sin(np.deg2rad(a))+loads)/(eta*G),color=colors[i],label=f'{a}°')
 ax[1].axhline(.7,color='0.3',ls='--',label='Study floor');ax[1].axhline(1,color='0.3',ls=':',label='Reported nominal');ax[1].set(xlabel='Combined resistance (N)',ylabel='Required input torque (N m)');ax[1].legend(frameon=False,ncol=2)
 for a in ax:a.grid(alpha=.2)
 fig.savefig(F/'envelope.pdf');plt.close(fig)
