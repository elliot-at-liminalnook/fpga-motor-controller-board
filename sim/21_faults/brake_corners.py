"""Lead opening at speed with both axes braking and correlated trip tolerances."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import math
import scenarios as sc
import netlist


def component_errors(ch,sign):
    # -1 means early OV, +1 late. Precision parts at 0.1% plus an
    # opposing 25 ppm/K drift across 100 K. No bias-current injection.
    names={'over-voltage trip level, upper':-1,'over-voltage trip level, lower':1}
    names.update({f'over-voltage divider, upper {i}':1 for i in range(1,4)})
    names.update({f'over-voltage divider, lower {i}':-1 for i in range(1,5)})
    lines=[]
    for group,ref,_,_,_,nets,_,note in netlist.circuit.PARTS:
        if group!=f'trip{ch}':
            continue
        if note in names:
            lines.append(f'r {ref} {1+.0035*sign*names.pop(note)}')
        if note==f'trip comparators 2 and over-voltage, motor {ch}':
            assert nets['9']==f'M{ch}_OV_TRIP_REF' and nets['8']==f'M{ch}_OV_SENSE'
            lines.append(f'cmp {ref}.3 {.003*sign}')
    assert not names and len(lines)==10
    return lines


def threshold(rail,sign):
    f=1+sign*.0035
    g=1-sign*.0035
    return (rail*23.7*f/(10*g+23.7*f)+sign*.003)*(1+82.4*f/(3.3*g))


def measure(case,request=60):
    rail,signs,steps,profile=case
    opened=sc.T_F+(steps-1)*.0005+.003
    # The original ideal-bank trials run to a common final time. For
    # split-bank studies give both profiles 12 ms after lead opening.
    s=sc.rig.Scenario(opened+.012 if profile else sc.T_F+.018)
    s.log_every=450
    if profile:
        settings=PROFILES[profile]
        s.rig(rail=rail,bank_count=len(settings))
        for i,(r,high,low,delay) in enumerate(settings,1):
            for key,value in zip(('ohm','high','low','delay'),(r,high,low,delay)):
                s.rig(**{f'bank{i}_{key}':value})
    else:
        s.rig(rail=rail,with_dump=1)
    sc.spin(s,(1,2))
    for ch,sign in enumerate(signs,1):
        sc.rig.imperfect(s,component_errors(ch,sign))
        s.write(sc.T_F-.003,ch,31,sc.amps(60))
        for k in range(steps):
            s.write(sc.T_F+k*.0005,ch,1,sc.amps(30-(30+request)*(k+1)/steps))
    sc.mark(s,sc.T_F-.0001)
    sc.mark(s,opened-.00005)
    s.event(opened,'supply_r',sc.OPEN)
    name=f'brake_corner_{round(rail*1000)}_{signs[0]}_{signs[1]}_{steps}'
    if profile:
        name+='_'+profile
    if request!=60:
        name+=f'_request{request}'
    (d,summary,events),_=sc.finish(s,'brake_open_'+name,s.total/sc.CLK)
    assert summary['frames']==summary['acks'] and summary['shoot_through_clocks']==0
    rows=[]
    energy=summary['dump_j']
    if profile:
        assert summary['diode_stuck']==0
        energy=0.
        for i in range(1,len(settings)+1):
            def get(k):
                return summary[f'bank{i}_{k}']
            energy+=get('J')
            assert abs(get('error_J'))<1.e-5 and get('numeric_J')<.01*max(1.,get('J'))
            rows.append(f"{name} bank{i} resistor {get('J'):.4f} J, peak {get('A'):.3f} A, "
                        f"switch+diode {get('loss_J'):.5f} J, integration {get('numeric_J'):.6f} J, "
                        f"balance {get('error_J'):.2g} J, edges {get('edges'):.0f}, "
                        f"TVS {summary['tvs_joules_all']:.5f} J")

    for ch,sign in enumerate(signs,1):
        before=(d['t']>=opened-.0005)&(d['t']<opened)
        rpm=d[f'omega{ch}'][(d['t']>=sc.T_F-.0005)&(d['t']<sc.T_F)].mean()*30/math.pi
        iq=d[f'iq_true{ch}'][before].mean()
        trip=next((t for t,k,v in events if t>=sc.T_GO and k==f'M{ch}_TRIP' and v),None)
        off=next((t for t,k,v in events if t>=sc.T_GO and k==f'M{ch}_GATES_OFF' and v),None)
        status='inactive' if rpm<10000 or iq>=-request/2 else 'trip' if trip else 'off' if off else 'braking'
        last=d["t"]>=d["t"][-1]-.0005
        final_iq=d[f'iq_true{ch}'][last].mean()
        final_rpm=d[f'omega{ch}'][-1]*30/math.pi
        rows.append(f"{name} M{ch} {threshold(rail,sign):.3f} V static, {rpm:.0f} rpm, {iq:.2f} A before opening, "
                    f"trip {trip}, gates off {off}, bus {summary['vbus_max']:.3f} V, phase {summary[f'peak{ch}']:.2f} A, "
                    f"banks {energy:.3f} J, last {final_iq:.2f} A at {final_rpm:.0f} rpm, {status}")
    return '\n'.join(rows)


NOMINAL=(.9,55.415,53.429,5e-6)
EARLY=(.855,54.16,52.04,3e-6)
LATE=(.945,56.62,54.77,8e-6)
PROFILES={'matched':(NOMINAL,NOMINAL),'split':(EARLY,LATE),'late':(LATE,LATE),
          'one':(NOMINAL,),'one_late':(LATE,)}


def study(split=False):
    cases=[(v,pair,n,None) for v,pair in [(3.3,(0,0)),(3.246,(-1,-1)),(3.246,(-1,1)),(3.39,(1,1))]
           for n in (1,12)]
    if split:
        cases=[(v,pair,n,profile) for profile in PROFILES for n in (1,12)
               for v,pair in [(3.3,(0,0)),(3.246,(-1,1))]]
    with ThreadPoolExecutor(sc.rig.workers(2)) as pool:
        for result in pool.map(measure,cases):
            print(result,flush=True)


def reserve():
    # Retain the original winding cap and regeneration setting. Change
    # only the commanded torque current in the lead-loss experiment.
    with ThreadPoolExecutor(sc.rig.workers(2)) as pool:
        jobs=[pool.submit(measure,(v,pair,1,'one_late'),target)
              for target in (10,20,30,40,50,60)
              for v,pair in [(3.3,(0,0)),(3.246,(-1,1))]]
        for job in jobs:
            print(job.result(),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--split',action='store_true')
    group.add_argument('--reserve',action='store_true')
    args=parser.parse_args()
    sc.rig.build(trip_fixture=True)
    if args.reserve:
        reserve()
    else:
        study(args.split)
