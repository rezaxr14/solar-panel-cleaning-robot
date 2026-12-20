"""V15 actuator sizing using the 750-W A6M80 servo represented in the assembly.
All torque, power and current values are factored sizing equivalents, not measured draw.
"""
from pathlib import Path
import csv, math
import numpy as np
import matplotlib.pyplot as plt
from engineering_audit import M,g,r,eta,S,V
ROOT=Path(__file__).resolve().parent
MOTOR={
    'model':'A6M80-750H2B1-M17', 'rated_power_W':750.0,
    'rated_torque_Nm':2.39, 'peak_torque_Nm':8.36,
    'rated_speed_rpm':3000.0, 'max_speed_rpm':6000.0,
    'rated_current_A':4.60, 'peak_current_A':16.30,
    'torque_constant_Nm_A':0.52, 'encoder_bits':17,
    'voltage_V':220.0, 'ip_rating':'IP67',
    'brake_holding_Nm':3.20, 'brake_voltage_V':24.0, 'brake_power_W':8.5,
}
DRIVE={'model':'A6-750RS','rated_power_W':750.0,'continuous_output_A':5.5,
       'max_output_A':16.9,'input_voltage_V':220.0,'braking_resistor_ohm':50.0,'braking_resistor_W':50.0,'dc_link_absorption_J':22.41}
G1=5.0; ETA1=math.sqrt(eta); RE=25.0; RI=15.0; TB_CASES=(0.5,0.6)

def motor_required(G,G1,Tb,accel=0.0):
    F=M*g*math.sin(math.radians(25))+RE+RI+M*accel
    return S*(r*F/(G*eta)+Tb/(G1*ETA1))

def ratio_window(Tb,accel=0.2,tc=None,pc=None,nmax=None):
    tc=tc or MOTOR['rated_torque_Nm']; pc=pc or MOTOR['rated_power_W']; nmax=nmax or MOTOR['rated_speed_rpm']
    F=M*(accel+g*math.sin(math.radians(25)))+RE
    A=S*r*(F+RI)/eta; B=S*Tb/(G1*ETA1); omega_w=V/r
    lo=A/(tc-B) if tc>B else math.inf
    hi_speed=nmax*2*math.pi/60/omega_w
    hi_power=(pc/omega_w-A)/B if B>0 else math.inf
    return lo,min(hi_speed,hi_power)

def main():
    rows=[]
    rpm=V*30/r*60/(2*math.pi)
    for Tb in TB_CASES:
        tau=motor_required(30,G1,Tb)
        power=tau*rpm*2*math.pi/60
        current=tau/MOTOR['torque_constant_Nm_A']
        lo,hi=ratio_window(Tb,.2)
        # Conservative usable-torque floor, kept separate from the nameplate rating.
        floor_lo,_=ratio_window(Tb,.2,tc=.7,pc=750.,nmax=3000.)
        rows.append(dict(brush_torque_Nm=Tb,gear_ratio=30,required_speed_rpm=rpm,
            factored_torque_Nm=tau,factored_power_W=power,equivalent_current_A=current,
            torque_utilization_pct=100*tau/MOTOR['rated_torque_Nm'],
            power_utilization_pct=100*power/MOTOR['rated_power_W'],
            current_utilization_pct=100*current/MOTOR['rated_current_A'],
            speed_utilization_pct=100*rpm/MOTOR['rated_speed_rpm'],
            rated_torque_ratio_lower=f'{lo:.5f}',rated_torque_ratio_upper=f'{hi:.5f}',
            torque_floor_0p7_ratio_lower=f'{floor_lo:.5f}'))
    with (ROOT/'motor_selection_v15.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary=[
        dict(metric='motor_rated_torque_Nm',value=MOTOR['rated_torque_Nm'],unit='N m'),
        dict(metric='motor_rated_power_W',value=MOTOR['rated_power_W'],unit='W'),
        dict(metric='motor_rated_speed_rpm',value=MOTOR['rated_speed_rpm'],unit='rpm'),
        dict(metric='motor_rated_current_A',value=MOTOR['rated_current_A'],unit='A'),
        dict(metric='brake_holding_torque_Nm',value=MOTOR['brake_holding_Nm'],unit='N m'),
        dict(metric='factored_steady_hold_torque_Nm',value=motor_required(30,G1,.5),unit='N m'),
        dict(metric='static_brake_torque_ratio',value=MOTOR['brake_holding_Nm']/motor_required(30,G1,.5),unit='ratio'),
        dict(metric='drive_continuous_current_A',value=DRIVE['continuous_output_A'],unit='A'),
        dict(metric='drive_braking_resistor_power_W',value=DRIVE['braking_resistor_W'],unit='W'),
        dict(metric='drive_braking_resistor_ohm',value=DRIVE['braking_resistor_ohm'],unit='ohm'),
        dict(metric='drive_dc_link_absorption_J',value=DRIVE['dc_link_absorption_J'],unit='J'),
        dict(metric='ratio_window_0p5Nm_rated_lower',value=ratio_window(.5,.2)[0],unit='ratio'),
        dict(metric='ratio_window_0p5Nm_rated_upper',value=ratio_window(.5,.2)[1],unit='ratio'),
        dict(metric='ratio_window_0p6Nm_0p7Nm_floor_lower',value=ratio_window(.6,.2,tc=.7,pc=750,nmax=3000)[0],unit='ratio'),
        dict(metric='ratio_window_speed_upper',value=3000*2*math.pi/60/(V/r),unit='ratio'),
        dict(metric='wheel_side_encoder_increment_mm',value=2*math.pi*r/(30*2**17)*1000,unit='mm/count'),
    ]
    with (ROOT/'motor_selection_v15_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.4),layout='constrained')
    ax[0].scatter([rpm],[rows[0]['factored_torque_Nm']],s=55,marker='o',label='30:1, 0.5 N m brush load')
    ax[0].scatter([MOTOR['rated_speed_rpm']],[MOTOR['rated_torque_Nm']],s=55,marker='s',label='750-W rated point')
    ax[0].axvline(MOTOR['rated_speed_rpm'],ls=':',color='.35');ax[0].axhline(MOTOR['rated_torque_Nm'],ls=':',color='.35')
    ax[0].set(xlabel='Motor speed (rpm)',ylabel='Motor torque (N m)',xlim=(0,3300),ylim=(0,2.7),title='Factored sizing point and nameplate rating')
    ax[0].legend(frameon=False,fontsize=7);ax[0].grid(alpha=.2)
    labels=['Torque','Power','Current','Speed']
    vals=[rows[0]['torque_utilization_pct'],rows[0]['power_utilization_pct'],rows[0]['current_utilization_pct'],rows[0]['speed_utilization_pct']]
    ax[1].bar(labels,vals);ax[1].axhline(100,ls='--',color='.35');ax[1].set(ylabel='Nameplate utilization (%)',ylim=(0,110),title='0.5 N m aggregate brush-load case');ax[1].grid(axis='y',alpha=.2)
    fig.savefig(ROOT/'figures'/'motor_selection_v15.pdf')
    plt.close(fig)
    print('Motor:',MOTOR);print('Drive:',DRIVE)
    for row in rows:print(row)
    print('30:1 0.6-N m floor limit:',ratio_window(.6,.2,tc=.7,pc=750,nmax=3000))
    print('35:1 0.6-N m floor sizing:',motor_required(35,G1,.6), 'rpm',V*35/r*60/(2*math.pi))
if __name__=='__main__':main()
