"""V9 independent fixed-sampling ablation: exact same-grid constraints and local dilation.
A comparison with equal solver budgets; not an implementation of TOPP-RA.
"""
from exchange import *

def fixed_phase(pieces,nodes,clock=1.):
    n=len(pieces)+1; rr=[];cc=[];dd=[];bb=[];h=np.array([p[0] for p in pieces])
    def add(i,b,d):
        rr.extend([len(bb)]*2);cc.extend([i,i+1]);dd.extend(b);bb.append(d)
    for i,(dt,cs,lo,hi,sgn) in enumerate(pieces):
        for j,c in enumerate(cs):
            for y in np.linspace(0,1,nodes):
                p=np.polyval(c,y);pp=np.polyval(np.polyder(c),y)/dt;b=np.array([1-y,y]);add(i,p*p*b,V[j]**2)
                ab=pp*b+p*np.array([-1,1])/(2*dt);add(i,ab,hi[j]);add(i,-ab,-lo[j])
    M=coo_matrix((dd,(rr,cc)),shape=(len(bb),n)).tocsr(); b=np.array(bb); lim=[(0,clock)]*n
    def lp(c):
        z=linprog(c,A_ub=M,b_ub=b,bounds=lim,method='highs');assert z.success,z.message;return z.x
    w=lp(-np.ones(n)); w=(1-1e-8)*w+1e-8*min(clock,1/phase_cap(pieces)**2)
    for _ in range(50):
        grad=gradient(w,h);v=lp(grad);gap=max(0.,grad@(w-v))
        if gap<1e-9*max(1,timecost(w,h)):break
        ls=minimize_scalar(lambda z:timecost((1-z)*w+z*v,h),bounds=(0,.999999),method='bounded',options={'xatol':1e-10})
        if ls.fun>=timecost(w,h)-1e-12:break
        w=(1-ls.x)*w+ls.x*v
    J=timecost(w,h);grad=gradient(w,h);v=lp(grad);lower=J-max(0.,grad@(w-v));k,sv,ac=audit(pieces,w);k*=1+1e-9
    upper=J*k; wf=w/k**2;assert audit(pieces,wf)[0]<1+1e-7 and np.max(M@w-b)<1e-7
    return lower,upper,sv,ac,len(bb)

def run():
    rows=[]
    for step in [.2,.05]:
        for nodes in [3,5,9,17]:
            start=time.perf_counter();lo=up=0.; sv=ac=0.; count=0
            for _,p in phase_data(40,1.,ROB,step):
                a,b,c,d,e=fixed_phase(p,nodes);lo+=a;up+=b;sv=max(sv,c);ac=max(ac,d);count+=e
            row=dict(method='fixed',nodes=nodes,step=step,lower_s=lo,upper_s=up,gap_pct=100*(up-lo)/lo,raw_speed_ratio=sv,raw_accel_ratio=ac,rows=count,runtime_s=time.perf_counter()-start);rows.append(row);print(row,flush=True)
        d=exchange_run(40,1.,step); n=sum(len(p) for u,p,w in d['out']); row=dict(method='adaptive',nodes=3,step=step,lower_s=d['lower'],upper_s=d['optimized'],gap_pct=d['gap_pct'],raw_speed_ratio=float('nan'),raw_accel_ratio=float('nan'),rows=n*27+d['cuts'],runtime_s=d['runtime']);rows.append(row);print(row,flush=True)
    write_csv('fixed_collocation.csv',rows)
if __name__=='__main__':run()
