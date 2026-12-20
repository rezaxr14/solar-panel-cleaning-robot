"""V12 held-out lag/noise/delay stress tests at the fixed controller gains."""
from feedback_controller_v15 import *

def main():
    p=transformed(G_CAD,G1,TB);p=[(a,.97*mu,b,R,I,.97*T+.03*I*S*r/(eta*G)) for a,mu,b,R,I,T in p]
    oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.14;analyze.A[0]=.08
    try:d=certified_run(40,1,p,step=.05)
    finally:analyze.V[0]=oldv;analyze.A[0]=olda
    t,x,v,a=exact_reference(d,.001);rng=np.random.default_rng(2027);params=np.vstack((np.array(ROB),rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))
    rows=[]
    for lag,noise,delay in [(.015,.00002,0.),(.025,.00002,0.),(.03,.00002,0.),(.02,.00005,.002),(.025,.00005,.002)]:
        out=run_plant(t,x,v,a,params,1,lag,noise,900.,65.,.03,delay)
        row=dict(plant_lag_ms=1000*lag,model_force_lag_ms=30,noise_um=1e6*noise,encoder_delay_ms=1000*delay,peak_mm=out[:,0].max(),rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),speed_exceed=int((out[:,3]>1/6).sum()),max_speed=out[:,3].max(),shaft_rpm=out[:,4].max());rows.append(row);print(row,flush=True)
    write_csv('stress_feedback_v15.csv',rows)
if __name__=='__main__':main()
