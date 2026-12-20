"""V11 motor/drive selection audit using the CAD-compatible A6M60 400 W servo candidate.
All motor ratings below are manufacturer-published; robot loads remain model assumptions.
"""
from pathlib import Path
import csv, math
import numpy as np
import matplotlib.pyplot as plt
from engineering_audit import M, g, r, eta, S, V, a

ROOT=Path(__file__).resolve().parent
G=30.0; G1=5.0; TB=.5; RE=25.0; RI=15.0
ETA1=math.sqrt(eta)
# A6M60-400H2B1-M17 motor, manufacturer data
MOTOR={
    'model':'A6M60-400H2B1-M17', 'voltage_V':220.0, 'rated_power_W':400.0,
    'rated_torque_Nm':1.27, 'peak_torque_Nm':4.45,
    'rated_speed_rpm':3000.0, 'max_speed_rpm':6000.0,
    'rated_current_A':2.51, 'peak_current_A':8.78,
    'torque_constant_Nm_A':.51, 'encoder_bits':17,
    'shaft_diameter_mm':14.0, 'frame_mm':60.0,
    'ip_rating':'IP67', 'brake_holding_Nm':1.27,
    'brake_voltage_V':24.0, 'brake_power_W':7.3,
}
DRIVE={
    'model':'A6-400RS', 'input_voltage_V':220.0, 'rated_power_W':400.0,
    'continuous_output_A':2.8, 'max_output_A':10.1,
    'speed_loop_bandwidth_Hz':2000.0, 'braking_resistor_min_ohm':45.0,
    'dc_link_absorption_J':26.29,
}

def motor_required(G, G1, Tb, Re=RE, Ri=RI):
    F=M*g*math.sin(a)+Re+Ri
    return S*(r*F/(G*eta)+Tb/(G1*ETA1))

def ratio_window(Tb=.5, accel=.2, tc=MOTOR['rated_torque_Nm'], pc=MOTOR['rated_power_W'], n_rated=MOTOR['rated_speed_rpm']):
    F=M*g*math.sin(a)+RE+RI+M*accel
    A=S*r*F/eta
    B=S*Tb/(G1*ETA1)
    wheel_omega=V/r
    lower=A/(tc-B) if tc>B else math.inf
    upper_speed=(n_rated*2*math.pi/60)/wheel_omega
    upper_power=(pc/wheel_omega-A)/B if B>0 else math.inf
    return lower,min(upper_speed,upper_power)

def main():
    rows=[]
    for tb in [0,.25,.5,.6,.75,1.0]:
        torque=motor_required(G,G1,tb)
        rpm=V*G/r*60/(2*math.pi)
        omega=rpm*2*math.pi/60
        power=torque*omega
        current=torque/MOTOR['torque_constant_Nm_A']
        rows.append(dict(brush_torque_at_stage1_output_Nm=tb,gear_ratio=G,first_stage_ratio=G1,
            required_motor_rpm=rpm,factored_motor_torque_Nm=torque,
            factored_mechanical_power_W=power,factored_equivalent_current_A=current,
            torque_utilization_pct=100*torque/MOTOR['rated_torque_Nm'],
            current_utilization_pct=100*current/MOTOR['rated_current_A'],
            power_utilization_pct=100*power/MOTOR['rated_power_W'],
            speed_utilization_pct=100*rpm/MOTOR['rated_speed_rpm']))
    with (ROOT/'motor_selection_v11.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    lo,hi=ratio_window(.5,.2)
    # Force reserve is traction-limited and independent of motor ratio.
    H=M*g*math.sin(a); C=.8*.75*M*g*math.cos(a)
    accel_nom=(C-H-RE)/M
    accel_reserved=(.97*C-H-RE)/M
    summary=[
        dict(metric='required_input_speed_rpm',value=V*G/r*60/(2*math.pi),unit='rpm'),
        dict(metric='factored_torque_Nm_at_0p5Nm_brush',value=motor_required(G,G1,.5),unit='N m'),
        dict(metric='motor_rated_torque_Nm',value=MOTOR['rated_torque_Nm'],unit='N m'),
        dict(metric='motor_rated_power_W',value=MOTOR['rated_power_W'],unit='W'),
        dict(metric='motor_rated_speed_rpm',value=MOTOR['rated_speed_rpm'],unit='rpm'),
        dict(metric='gear_ratio_lower_bound_at_0p2m_s2',value=lo,unit='ratio'),
        dict(metric='gear_ratio_upper_bound_at_0p2m_s2',value=hi,unit='ratio'),
        dict(metric='nominal_traction_acceleration',value=accel_nom,unit='m/s^2'),
        dict(metric='traction_acceleration_after_3pct_reserve',value=accel_reserved,unit='m/s^2'),
        dict(metric='17bit_encoder_linear_resolution',value=2*math.pi*r/(G*2**17),unit='m/count'),
        dict(metric='drive_external_resistor_minimum',value=DRIVE['braking_resistor_min_ohm'],unit='ohm'),
        dict(metric='drive_dc_link_absorption',value=DRIVE['dc_link_absorption_J'],unit='J'),
    ]
    with (ROOT/'motor_selection_v11_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(7.05,2.45),layout='constrained')
    ax[0].scatter([V*G/r*60/(2*math.pi)],[motor_required(G,G1,.5)],s=55,marker='o',label='CAD ratio, factored demand')
    ax[0].scatter([MOTOR['rated_speed_rpm']],[MOTOR['rated_torque_Nm']],s=55,marker='s',label='Manufacturer rated point')
    ax[0].axvline(MOTOR['rated_speed_rpm'],ls=':',color='.35')
    ax[0].axhline(MOTOR['rated_torque_Nm'],ls=':',color='.35')
    ax[0].set(xlabel='Motor speed (rpm)',ylabel='Motor torque (N m)',xlim=(0,3400),ylim=(0,1.5),title='Operating point and rated point')
    ax[0].legend(frameon=False,fontsize=7);ax[0].grid(alpha=.2)
    labels=['Torque','Current','Power','Speed']
    vals=[rows[2]['torque_utilization_pct'],rows[2]['current_utilization_pct'],rows[2]['power_utilization_pct'],rows[2]['speed_utilization_pct']]
    ax[1].bar(labels,vals);ax[1].axhline(100,ls='--',color='.35');ax[1].set(ylabel='Utilization of rated value (%)',ylim=(0,110),title='Factored design-point utilization');ax[1].grid(axis='y',alpha=.2)
    fig.savefig(ROOT/'figures'/'motor_selection_v11.pdf');plt.close(fig)
    print('A6M60 candidate',MOTOR)
    print('A6-400RS drive',DRIVE)
    print('gear ratio window at 0.2 m/s^2',lo,hi)
    print('nominal and reserved traction acceleration',accel_nom,accel_reserved)
    for row in rows: print(row)

if __name__=='__main__': main()
