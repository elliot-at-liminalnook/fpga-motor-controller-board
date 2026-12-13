"""Isolated stop and transfer sensitivity to distributed energy storage."""
from ride_through import simulate
from itertools import product

import csv,sys
from cases import H,kt,check

def hold(load,winding,delay,volts,cap):
    i=load/kt(H)
    watts=2+2*(1.5*i*i*(H['R']*winding+H['fet']+H['shunt'])+.05*i)
    energy=cap*(volts**2-24**2)/2
    check(watts>0 and volts>24,'stored energy range')
    return watts,energy/watts,2*watts*delay/(volts**2-24**2)

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('factor per_node_uF nominal_pack_J_at_24nodes complete_48 low_link max_extra_deg worst_hold_ms worst_required_uF min_V'.split())
    for factor in (1,2,4,6,8,10,12):
        nominal=.00173*factor
        rows=[]
        timers=[]
        required=[]
        for volts,R,g,profile,delay in product((30,36,50.4),(1,1.4),(3,9),('fixed','taper'),(.020,.050)):
            # Compare identical profiles with 80% of nominal capacitance present.
            cap=.8*nominal
            r=simulate(2,g,R,profile,delay,1,dt=25e-6,cap=cap,initial_V=volts)
            rows.append(r)
            power,t,need=hold(g,R,delay,volts,cap)
            check((cap>=need)==(t>=delay),'hold bound')
            timers.append(t)
            required.append(need)
        complete=sum(r['result']=='rest_and_wait' for r in rows)
        low=sum(r['result']=='low_link' for r in rows)
        check(complete+low==48,'unexpected energy path')
        w.writerow([factor,round(nominal*1e6),12*nominal*50.4**2,complete,low,
                    max(r['extra_deg'] for r in rows),min(timers)*1e3,max(required)*1e6,
                    min(r['min_V'] for r in rows)])
if __name__=='__main__':run()
