"""Summarize saved split-bank runs. Travel within the window is not a stopping distance."""
import argparse
import csv
import math
from pathlib import Path
import numpy as np
import scenarios as sc
from brake_corners import PROFILES


def rows():
    for profile in PROFILES:
        for steps in (1,12):
            for rail,lo,hi in [(3300,0,0),(3246,-1,1)]:
                case=f'faults_brake_open_brake_corner_{rail}_{lo}_{hi}_{steps}_{profile}'
                d,s,e=sc.rig.load(case)
                opening,=[t for t,k,v in e if k=='supply_r' and v==sc.OPEN]
                assert abs(opening-(sc.T_F+.003+(steps-1)*.0005))<1/sc.CLK
                assert not s['diode_stuck'] and not s['shoot_through_clocks'] and s['frames']==s['acks']
                t=d['t']
                sel=t>=opening
                assert abs(t[-1]-opening-.012)<13e-6 and 0<=t[sel][0]-opening<13e-6
                before=(t>=opening-.0005)&(t<opening)
                after=t>t[-1]-.0005
                for ch in [1,2]:
                    def delay(kind):
                        events=[x for x,k,v in e if k==f'M{ch}_{kind}' and v and x>=sc.T_GO]
                        return round((events[0]-opening)*1e6,3) if events else None
                    w=d[f'omega{ch}']
                    theta=d[f'theta{ch}'][sel]
                    turn=(theta[-1]-theta[0])/(2*math.pi)
                    integral=np.trapezoid(w[sel],t[sel])/(2*math.pi)
                    assert abs(turn-integral)<.001
                    iq=d[f'iq_true{ch}']
                    yield dict(profile=profile,rail_mV=rail,steps=steps,axis=ch,
                        opening_s=opening,peak_bus_V=s['vbus_max'],peak_phase_A=s[f'peak{ch}'],
                        trip_us=delay('TRIP'),off_us=delay('GATES_OFF'),
                        rpm_open=round(w[sel][0]*30/math.pi,2),rpm_end=round(w[-1]*30/math.pi,2),
                        turns=round(turn,5),iq_before_A=round(iq[before].mean(),3),
                        iq_end_A=round(iq[after].mean(),3),torque_end_Nm=round(d[f'torque{ch}'][after].mean(),4),
                        bank1_J=s['bank1_J'],bank2_J=s.get('bank2_J'),tvs_J=s['tvs_joules_all'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    data=list(rows())
    assert len(data)==40
    with args.out.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
    for a,b in zip(data[::2],data[1::2]):
        print(a['profile'],a['rail_mV'],a['steps'],round(a['peak_bus_V'],2),
              a['off_us'],b['off_us'],a['rpm_end'],b['rpm_end'],a['turns'],b['turns'])
