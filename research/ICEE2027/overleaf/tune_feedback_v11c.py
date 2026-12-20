from feedback_v11 import *
oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.15;analyze.A[0]=.1
try:p=planning_params();d=certified_run(40,1,p,step=.05)
finally:analyze.V[0]=oldv;analyze.A[0]=olda
t,x,v,a=exact_reference(d,.002);params=np.array([ROB11[38]])
rows=[]
for bw in [25.,35.,50.]:
 for kp in [2000.,2500.,3000.,4000.]:
  for kd in [120.,160.,200.,250.]:
   out=run_plant_v11(t,x,v,a,params,1,.02,.00002,kp,kd,.02,0.,bw,0.)[0]
   row=dict(bw=bw,kp=kp,kd=kd,peak_mm=out[0],rms_mm=out[1],max_speed=out[3],sat_pct=out[2],peak_time=out[11])
   rows.append(row);print(row,flush=True)
with open(ROOT/'tune_feedback_v11c.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
