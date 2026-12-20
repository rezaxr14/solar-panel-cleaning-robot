"""Step-contact sensitivity using the 0.7 N m usable-torque stress floor and 2.39 N m 750-W servo rating.
This remains a local rigid-wheel model, not a full vehicle/contact simulation.
"""
from pathlib import Path
import csv, math
import numpy as np
import matplotlib.pyplot as plt
import step_assist_v11 as model
from motor_selection_v15 import MOTOR

ROOT = Path(__file__).resolve().parent
TORQUE_LIMITS = (0.7, 2.39)  # conservative study floor; catalog continuous rating
FORCE_RESERVE = 0.97


def calculate(torque_limit):
    original = MOTOR['rated_torque_Nm']
    MOTOR['rated_torque_Nm'] = torque_limit
    original_limits = model.limits
    model.limits = lambda: FORCE_RESERVE * original_limits()
    rows = []
    for duration in model.DURATIONS:
        for load in model.LOADS:
            for mu in model.MU_VALUES:
                intervals = model.find_intervals(load, mu, duration)
                pmin = intervals[0][0] if intervals else float('nan')
                pmax = intervals[-1][1] if intervals else float('nan')
                pcap = FORCE_RESERVE * mu * (1-load) * model.M * model.g * math.cos(math.radians(25))
                atmin = model.evaluate(load, mu, duration, pmin) if intervals else {}
                rows.append(dict(
                    torque_limit_Nm=torque_limit, duration_s=duration,
                    local_load_fraction=load, friction_mu=mu,
                    minimum_assist_N=pmin, maximum_local_assist_N=pmax,
                    remaining_wheels_traction_cap_N=pcap,
                    assist_margin_N=pcap-pmin if intervals else float('nan'),
                    system_feasible=bool(intervals and pmin <= pcap),
                    peak_wheel_torque_at_min_Nm=atmin.get('peak_wheel_torque_Nm', float('nan')),
                    max_friction_util_at_min=atmin.get('max_friction_util', float('nan')),
                ))
    model.limits = original_limits
    MOTOR['rated_torque_Nm'] = original
    return rows


def main():
    rows = []
    for limit in TORQUE_LIMITS:
        rows.extend(calculate(limit))
    with (ROOT/'step_assist_v15.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

    # Plot the conservative 0.7 N m case for a one-second transition.
    one = [r for r in rows if r['duration_s'] == 1.0 and r['torque_limit_Nm'] == 0.7]
    colors = ['#20577d', '#b05c2a', '#287a65']
    fig, ax = plt.subplots(1, 2, figsize=(7.05, 2.45), layout='constrained')
    for color, mu in zip(colors, model.MU_VALUES):
        rr = [r for r in one if r['friction_mu'] == mu]
        x = [r['local_load_fraction'] for r in rr]
        ax[0].plot(x, [r['minimum_assist_N'] for r in rr], marker='o', color=color,
                   label=fr'$\mu={mu:g}$')
        ax[1].plot(x, [r['assist_margin_N'] for r in rr], marker='o', color=color,
                   label=fr'$\mu={mu:g}$')
    ax[0].set(xlabel='Local wheel-load fraction', ylabel='Minimum hub-assist force (N)',
              title='1-s step; 0.7 N m floor, 3% force reserve')
    ax[1].axhline(0, color='.35', ls='--')
    ax[1].set(xlabel='Local wheel-load fraction', ylabel='Remaining-wheel traction margin (N)',
              title='Feasibility after assist-wheel limit')
    for a in ax:
        a.grid(alpha=.2); a.legend(frameon=False, fontsize=7)
    fig.savefig(ROOT/'figures'/'step_assist_v15.pdf')

    for limit in TORQUE_LIMITS:
        rr = [r for r in rows if r['torque_limit_Nm'] == limit]
        one = [r for r in rr if r['duration_s'] == 1.0]
        print(dict(torque_limit_Nm=limit, feasible_all_durations=sum(r['system_feasible'] for r in rr),
                   total_cases=len(rr), feasible_1s=sum(r['system_feasible'] for r in one),
                   one_second_cases=len(one)))
    for r in rows:
        if r['duration_s'] == 1.0 and r['local_load_fraction'] == .5 and r['friction_mu'] == .8:
            print(r)

if __name__ == '__main__':
    main()
