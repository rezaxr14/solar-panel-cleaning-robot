"""Independent TOPP-RA-style two-pass baseline on identical affine squared-rate cells.
Terminal clock is free at common stationary endpoints, as in exchange.py.
Local 2-D polytopes are projected with LP; forward step chooses largest feasible next rate.
This is an independent adaptation of Pham & Pham (2018), not their software package.
"""
from certify import *

def local_rows(piece,nodes):
    h,cs,lo,hi,_=piece; rows=[]; rhs=[]
    for j,c in enumerate(cs):
        for y in np.linspace(0,1,nodes):
            p=np.polyval(c,y);pp=np.polyval(np.polyder(c),y)/h;b=np.array([1-y,y]);a=pp*b+p*np.array([-1.,1.])/(2*h)
            rows.extend([p*p*b,a,-a]);rhs.extend([V[j]**2,hi[j],-lo[j]])
    return np.array(rows),np.array(rhs)

def two_pass(pieces,nodes):
    cells=[local_rows(p,nodes) for p in pieces]; K=np.ones(len(cells)+1)
    for i in range(len(cells)-1,-1,-1):
        M,b=cells[i];res=linprog([-1.,0.],A_ub=M,b_ub=b,bounds=[(0,1),(0,K[i+1])],method='highs');assert res.success,res.message
        K[i]=res.x[0]
    w=np.zeros(len(K));w[0]=K[0]
    for i,(M,b) in enumerate(cells):
        rhs=b-M[:,0]*w[i]; c=M[:,1]; upper=min(K[i+1],np.min(rhs[c>1e-12]/c[c>1e-12],initial=np.inf)); lower=max(0,np.max(rhs[c<-1e-12]/c[c<-1e-12],initial=-np.inf))
        assert upper>=lower-1e-7 and np.min(rhs[abs(c)<=1e-12],initial=0)>-1e-7
        w[i+1]=max(0.,upper)
        assert np.max(M@w[i:i+2]-b)<1e-6
    k,sv,ac=audit(pieces,w);k*=1+1e-9;wf=w/k**2
    assert audit(pieces,wf)[0]<1+1e-7
    h=np.array([p[0] for p in pieces]);return timecost(w,h),timecost(wf,h),sv,ac

def main():
    rows=[]
    for step in [.2,.05]:
        for nodes in [3,9,17]:
            phases=phase_data(40,1.,ROB,step);times=[]
            for repeat in range(3):
                t=time.perf_counter(); a=np.array([two_pass(p,nodes) for _,p in phases]);times.append(time.perf_counter()-t)
            row=dict(step=step,nodes=nodes,raw_s=a[:,0].sum(),feasible_s=a[:,1].sum(),raw_speed_ratio=a[:,2].max(),raw_accel_ratio=a[:,3].max(),median_runtime_s=np.median(times),rows=sum(len(p) for _,p in phases)*nodes*9);rows.append(row);print(row,flush=True)
    write_csv('reachability.csv',rows)
if __name__=='__main__':main()
