from pathlib import Path
s=Path('feedback_controller_v15.py').read_text().split('def main():')[0]
s=s.replace('from design_window import PC,NMAX','from design_window import PC,NMAX\nG_CAD=35.; G1=5.; TB=.6; Q=2*np.pi*r/(G_CAD*2**17)\nPC=750.')
s=s.replace('delay_s=0.):','delay_s=0., varying=False, scale_error=0.):')
s=s.replace('hist=np.zeros(n);','last_meas=0.; hist=np.zeros(n);')
s=s.replace('om=abs(vv)*G_CAD/r;T=', 'Rt=Re if not varying else 17.5+(Re-17.5)*np.cos(2*np.pi*t[i]/11.)\n            Bt=TB if not varying else .475+.125*np.cos(2*np.pi*t[i]/7.+.3*k)\n            om=abs(vv)*G_CAD/r;T=')
s=s.replace('T-S*TB/(G1*np.sqrt(eta))','T-S*Bt/(G1*np.sqrt(eta))')
s=s.replace('hist[i]=xx; meas=Q*np.round((hist[max(0,i-delay_n)]+noise','hist[i]=xx; meas=Q*np.round(((1+scale_error)*hist[max(0,i-delay_n)]+noise')
s=s.replace('if mode==0:\n                # legacy','if mode==3:\n                # filtered backward difference independent of assumed friction/force\n                raw=(meas-last_meas)/dt if i else 0.\n                vh+=(1-np.exp(-dt*80.))*(raw-vh)\n                last_meas=meas\n                Rhat=17.5;dhat=0.\n            elif mode==0:\n                # legacy')
s=s.replace('elif mode==2:\n                j=', 'elif mode==2 or mode==3:\n                j=')
s=s.replace('cmd=Hhat+17.5*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas))','cmd=Hhat+17.5*drj+m*(ar[j]+kd*(vr[i]-vh)+kp*(xr[i]-meas)+(m*3000.*integ if mode==3 else 0.))')
s=s.replace('if mode!=0:\n                vg=', 'rawcmd=cmd\n            if mode!=0:\n                vg=')
s=s.replace('if mode==0 and (abs(cmd-target)<1e-8 or (cmd-target)*(xr[i]-meas)<0):integ+=dt*(xr[i]-meas)','if mode==3:\n                integ+=dt*((xr[i]-meas)+10.*(target-rawcmd)/(m*3000.))\n                integ=min(.01,max(-.01,integ))')
s=s.replace('max(abs(net)-Re,0.)','max(abs(net)-Rt,0.)').replace('net-Re*np.sign(old)','net-Rt*np.sign(old)').replace('abs(net)<=Re','abs(net)<=Rt')
s=s.replace('+TB/(G1*np.sqrt(eta))','+Bt/(G1*np.sqrt(eta))')
# Only plant sees varying brush load; the governor always uses worst-case TB.
s=s.replace('meas+=vh*delay_s','meas+=vh*delay_s if mode!=3 else 0.')
Path('feedback_v16.py').write_text(s+'''\ndef main():\n    from validate_shared_retime_v15 import capacities\n    p,*_=capacities(35.,5.,.6)\n    oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.14;analyze.A[0]=.08\n    try:d=certified_run(40,1,p,step=.05)\n    finally:analyze.V[0]=oldv;analyze.A[0]=olda\n    rng=np.random.default_rng(2027);params=np.vstack((np.array(ROB),rng.uniform([0,.8,.75,10,0,.7],[25,1,.9,25,15,2.39],size=(32,6))))\n    rows=[]\n    for dt,lag,noise,delay,var,scale in [(.001,.02,.00002,0.,False,0.),(.002,.02,.00002,0.,False,0.),(.001,.03,.00005,.002,True,0.),(.001,.02,.00002,0.,False,.0001),(.001,.02,.00002,0.,False,.0005)]:\n        t,x,v,a=exact_reference(d,dt)\n        for mode in [3,1]:\n            out=run_plant(t,x,v,a,params,mode,lag,noise,900.,65.,.03,delay,var,scale)\n            row=dict(dt=dt,lag=lag,noise=noise,delay=delay,varying=var,scale_error=scale,mode=mode,duration_s=t[-1],peak_mm=out[:,0].max(),rms_mm=out[:,1].max(),pass_1mm=int((out[:,0]<=1).sum()),max_speed=out[:,3].max(),max_shaft_rpm=out[:,4].max());rows.append(row);print(row,flush=True)\n    write_csv('feedback_v16.csv',rows)\nif __name__=='__main__':main()\n''')
