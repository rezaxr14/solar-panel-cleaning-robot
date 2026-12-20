from feedback_v11 import *
oldv=analyze.V[0];olda=analyze.A[0];analyze.V[0]=.15;analyze.A[0]=.1
try:p=planning_params();d=certified_run(40,1,p,step=.05)
finally:analyze.V[0]=oldv;analyze.A[0]=olda
t,x,v,a=exact_reference(d,.001)
for i in [38,45,52,53,60,63]:
 out=run_plant_v11(t,x,v,a,np.array([ROB11[i]]),1,.02,.00002,900.,65.)[0]
 print(i,ROB11[i],'peak',out[0],'time',out[11],'rms',out[1],'sat',out[2])
