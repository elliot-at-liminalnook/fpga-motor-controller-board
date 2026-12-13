"""Couple the relative damping results to shared and local thermal poles."""
from itertools import product
from math import isclose,sqrt
import csv,sys
from cases import check,H,kt,ROOT
from thermal_policy import Model
from thermal_loss import sensitivity,steady

def coefficients():
    with (ROOT/'evidence'/'relative-final.csv').open() as f:
        rows=list(csv.DictReader(f))
    for gate,cap in product(('10','15'),('0','2.2','4.7')):
        group=[r for r in rows if r['gate']==gate and r['nF']==cap]
        check(len(group)==4 and {int(r['amps']) for r in group}=={-60,-30,30,60}
              and all(r['status']=='consistent' for r in group),'waveform grid')
        # 20 kHz. Absolute sine sum <= 2. One phase can reach amplitude.
        # The hot channel is already included in the shared heat flow.
        plate=max(.04*sum(float(r[k]) for k in ('heat_uJ','damp_uJ','rc_uJ'))/
                  abs(int(r['amps'])) for r in group)
        hot=max(.02*float(r['heat_uJ'])/abs(int(r['amps'])) for r in group)
        yield gate,cap,plate,hot,max(float(r['peak_V']) for r in group)

def run():
    for bad in (-1,.21,float('nan'),True):
        try:Model(1,1,2,.1,switching_W_A=.2,local_switch_W_A=bad)
        except ValueError:continue
        raise AssertionError('invalid junction allocation')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('gate nF peak_V plate_W_A local_W_A sink_K_W r_factor hold_C rated_C delta_local_C required_K_W crossing_A cold_burst_s status'.split())
    for (gate,cap,c,d,peak),sink,r in product(coefficients(),(1,2,5),(1,1.4)):
        m=Model(sink,r,2,.1,switching_W_A=c,local_switch_W_A=d)
        ref=Model(sink,r,2,.1,switching_W_A=c)
        delta=steady(m,30)-steady(ref,30)
        check(m.target((30,30))[0]==ref.target((30,30))[0] and
              isclose(delta,90*d),'local increment only')
        fet=H['fet']*r
        a=3*(sink*(fet+H['shunt'])+fet)
        b=2*sink*c+3*d
        headroom=110-m.ambient-2*sink
        amps=2*headroom/(b+sqrt(b*b+4*a*headroom))
        required=(110-m.ambient-3*fet*900-90*d)/(2+2700*(fet+H['shunt'])+60*c)
        check(isclose(steady(m,amps),110) and
              isclose(steady(Model(required,r,2,.1,switching_W_A=c,local_switch_W_A=d),30),
                      110),'rated temperature inversion')
        status,time=sensitivity(m)
        w.writerow([gate,cap,peak,c,d,sink,r,steady(m,9/kt(H)),steady(m,30),delta,
                    required,amps,time,status])

if __name__=='__main__':run()
