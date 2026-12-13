"""Clock-free analog veto hypothesis. Lumped thresholds, propagation and wire faults."""
import csv,subprocess,tempfile,sys
from pathlib import Path
import numpy as np
from cases import check

def net(fault,broken,ns):
    # 1 V normalised logic. Each channel stores RUN only while feedback is intact.
    # Initial release is a pulse, deliberately absent after the trip.
    sign=-1 if fault=='negative' else 1
    ramp=f'Vfault current 0 PWL(0 {60*sign} 1u {60*sign} 2u {90*sign} 2.1u {60*sign} 5u {60*sign})'
    sensing=fault in ('current','negative')
    lines=['* Dual independent inhibit test, no clock or CPU',
           'Vclear clear 0 PULSE(0 1 0.2u 1n 1n 100n 20u)',
           'Vevent event 0 PULSE(0 1 1u 1n 1n 1u 20u)',
           ramp]
    for channel in ('A','B'):
        # Different sense paths with their own local low-pass response.
        current='60' if broken==channel+'_sensor' or not sensing else 'V(current)'
        event='0' if sensing or broken==channel+'_contact' else 'V(event)'
        threshold,rc=(66,20) if channel=='A' else (69,40)
        lines.extend([f'Bs{channel} s{channel} 0 V={current}',
                      f'Rf{channel} s{channel} f{channel} 1k',
                      f'Cf{channel} f{channel} 0 {rc}p',
                      f'Bok{channel} ok{channel} 0 V=(abs(V(f{channel}))<{threshold} && {event}<0.5) ? 1 : 0',
                      f'Bl{channel} l{channel} 0 V=(V(ok{channel})>0.5 && (V(clear)>0.5 || V(q{channel})>0.5)) ? 1 : 0',
                      f'Rdelay{channel} l{channel} q{channel} 1k',
                      f'Cdelay{channel} q{channel} 0 15p IC=0'])
    # Test stuck primary PWM mask and stuck-permissive driver inhibit separately.
    a='1' if broken in ('A_output','both') else 'V(qA)'
    b='1' if broken in ('B_output','both') else 'V(qB)'
    lines.extend([f'Bmask mask 0 V=({a}>0.5) ? 1 : 0',
                  f'Bdisable dis 0 V=({b}>0.5) ? 0 : 1',
                  f'.tran {ns}n 4u 0 {ns}n uic','.control','run','set wr_singlescale',
                  'set numdgt=13','wrdata out v(mask) v(dis) v(qA) v(qB) v(current)','.endc','.end'])
    return '\n'.join(lines)+'\n'

def simulate(fault,broken,step):
    with tempfile.TemporaryDirectory() as d:
        Path(d,'veto.cir').write_text(net(fault,broken,step))
        p=subprocess.run(['ngspice','-b','veto.cir'],cwd=d,capture_output=True,text=True,timeout=15)
        check(not p.returncode and 'aborted' not in p.stderr.lower(),p.stderr)
        t,a,b,qa,qb,current=np.loadtxt(Path(d,'out')).T
    on=(a>.5)&(b<.5)
    check(t[-1]>=3.999e-6 and all(on[(t>.5e-6)&(t<1e-6)]),'initial state')
    where=np.flatnonzero((t>1e-6)&~on)
    if broken=='both':
        check(not len(where),'planted dual failure')
        return None
    check(len(where)>0 and not on[where[0]:].any(),'miss or restart')
    k=where[0]
    delay=(t[k]-1e-6)*1e9
    if fault in ('current','negative'):
        # A linear ramp lags an RC by tau*(1-exp(-t/tau)).
        active_b=broken in ('A_sensor','A_output')
        tau=40 if active_b else 20
        target=69 if active_b else 66
        x=delay-15*np.log(2)
        check(abs(60+.03*(x-tau*(1-np.exp(-x/tau)))-target)<.05,'threshold hand check')
    else:
        check(abs(delay-(.5+15*np.log(2)))<1.1,'trip hand check')
    return float(delay)

def run(path):
    with Path(path).open('w') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(['event','fault','mask_or_disable_ns','refined_ns','outcome'])
        for event in ['current','negative','stop','rail_loss','watchdog_timeout']:
            for fault in ['none','A_output','B_output','A_sensor' if event in ('current','negative') else 'A_contact',
                          'B_sensor' if event in ('current','negative') else 'B_contact','both']:
                a,b=[simulate(event,fault,s) for s in (.5,.25)]
                if b is not None:check(abs(a-b)<1,'step refinement')
                w.writerow([event,fault,a,b,'no_inhibition' if b is None else 'inhibited'])
if __name__=='__main__':run(sys.argv[1])
