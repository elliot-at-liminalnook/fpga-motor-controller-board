"""Measure accepted command widths during single- and dual-axis braking."""
import math
from concurrent.futures import ThreadPoolExecutor
import scenarios as sc


def measure(name):
    result,_=sc.RUNS[name]()
    return describe(name,result)


def describe(name,result):
    data,summary,events=result
    lines=[]
    assert summary["shoot_through_clocks"]==0 and summary["acks"]==summary["frames"]
    opening=next(t for t,k,v in events if t>=sc.T_F and k=="supply_r")
    for ch in ((1,2) if name=="brake_open2_dump" else (1,)):
        trip=next((t for t,k,v in events if t>=sc.T_GO and k==f"M{ch}_TRIP" and v),None)
        def mean(field,end):
            window=(data["t"]>=end-.0005)&(data["t"]<end)
            return data[field+str(ch)][window].mean()
        width=summary[f"pwm_min{ch}"]
        short=summary[f"pwm_under24_{ch}"]
        assert width>0 and bool(short)==(width<24)
        lines.append(f'{name} M{ch}, {mean("omega",sc.T_F)*30/math.pi:.0f} rpm, '
              f'{mean("iq_true",opening):.2f} A before opening, trip {trip}, '
              f'{summary["vbus_max"]:.2f} V, '
              f'{short:g} of {summary[f"pwm_complete{ch}"]:g} below 24 clocks, '
              f'minimum {width:g} clocks, {summary[f"pwm_disabled{ch}"]:g} ended disabled')
    return '\n'.join(lines)


if __name__=="__main__":
    sc.rig.build(trip_fixture=True)
    with ThreadPoolExecutor(sc.rig.workers(2)) as pool:
        for result in pool.map(measure,["brake_open1","brake_open1_40","brake_open_steps12","brake_open2_dump"]):
            print(result,flush=True)
