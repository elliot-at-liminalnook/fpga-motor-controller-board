"""Grid and tolerance screen for standard-stock feedback options.

Use the actual solved loads for all options. Recompute entire PCB for any
adopted pair. Derive output directly from the FB KCL with mV, kΩ, µA.
Gowin DS1103E table 3-20 for LVCMOS33. SLVSG98B p6 and LOGIC.md.
"""
import json
import math
from inventory import BOARD,OUT,digest,table,write
from rail_caps import stages
from guard_screen import actual,window,shifted
from rail_result import FOLDER,states

OPTIONS=[(55.6,10.,'initial K option, E192'),(56.2,10.2,'two existing values on board'),
         (113.,20.5,'second pair on board'),(56.,10.,'E24'),
         (55.5,10.,'45.3 + 10.2, extra position'),(114.,20.5,'113 + 1, extra position')]

BANKS=[('J1',24,27),('J1',26,27),('J1',29,28),('J1',31,28),('J2',2,1),('J2',4,1)]


def predicted(rt,rb,vg,vd,side):
    # The sense pin sits at vg+v. Current through the upper resistor
    # must supply the lower one as well as the signed feedback leakage.
    v={-1:495.,0:500.,1:510.}[side]
    current=(vg+v-vd)/(rb*(1-side*.0035))+side*.070
    return v+vg+current*(rt*(1+side*.0035))


def study(db,config,rt,rb,source):
    st=stages['3V3']
    active=math.isclose(st.ratio,rt/rb,rel_tol=1.e-9) and math.isclose(config.feedback,rt)
    low=[]
    high=[]
    normal=[]
    alarm=[]
    for op in db:
        g=op.gnd(st.control,st.ctl_pin)
        d=op.gnd(st.low,2)
        vlo=predicted(rt,rb,g,d,-1)
        vhi=predicted(rt,rb,g,d,1)
        tap=op.get('3V3',st.top)
        if active:
            for s,x in [(-1,vlo),(1,vhi)]:
                if abs(x-tap-shifted(op,config,'3V3',s))>1.e-7:
                    raise ValueError('Mismatch with primary sense circuit')
        rising=window(config,'3V3','H',-1,op)
        low.append(vlo-window(config,'3V3','L',1,op))
        high.append(rising-vhi)
        for k,n,p in BANKS:
            delta=op.get('3V3','SOM.'+k,n)-op.gnd('SOM.'+k,p)-tap
            normal.extend((vlo+delta,vhi+delta))
            alarm.append(window(config,'3V3','H',1,op)+delta)
    margins=[min(normal)-3135.,3465.-max(normal),min(low),min(high)]
    return dict(upper_kohm=rt,lower_kohm=rb,installed=active,description=source,
                operating_states=len(db),target_mV=predicted(rt,rb,0.,0.,0),
                sockets_low_mV=min(normal),sockets_high_mV=max(normal),
                low_voltage_margin_mV=margins[0],high_voltage_margin_mV=margins[1],
                low_alarm_margin_mV=margins[2],high_alarm_margin_mV=margins[3],
                smallest_margin_mV=min(margins),latest_trip_at_socket_mV=max(alarm))


def run(folder,h=.05):
    config=actual()
    sha=digest(BOARD)
    path=FOLDER/'dc'/f'{h:g}'/'rails'
    db=list(states(path,sha,True))
    results=[study(db,config,*option) for option in OPTIONS]
    if sum(r['installed'] for r in results)!=1:
        raise ValueError('Missing unique installed option')
    table(folder/'divider-options.csv',results)
    write(folder/'divider-options.json',dict(sha256=sha,grid_mm=h,options=results,
          inputs={f.name:digest(f) for f in sorted(path.iterdir()) if f.suffix in ('.csv','.json')}))
    for r in results:
        print(r['upper_kohm'],r['lower_kohm'],*(round(r[k],3) for k in ('sockets_low_mV',
             'sockets_high_mV','low_alarm_margin_mV','high_alarm_margin_mV','smallest_margin_mV')))
    return results


if __name__=='__main__':
    run(OUT/'live')
