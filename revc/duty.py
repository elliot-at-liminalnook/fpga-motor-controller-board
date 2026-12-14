"""Price the carrier choice in switching loss under an identical rotating load."""
import argparse
from . import model,stage
from .sweep import sweep,Power,Job,ramp
from .held import HERE,EVIDENCE,canonical,digest,need
from .baseline import save,tab


def jobs():
    # Keep the early and nominal cutoffs. A late detector comparison
    # estimates the normal waveform separately from permission to operate.
    for amp in (30,55,60):
        for corner,tag in enumerate(('early','nominal','late')):
            if amp==30 and corner!=1: continue
            yield Job(f'{tag}_{amp}',volts=50.4,uH=8.8,corner=corner),ramp(float(amp))
    yield Job('low_voltage',volts=33.6,uH=16.,corner=1),ramp(60.)


def verify(record=False):
    model.check_sources()
    rows=[]
    meta=dict(source={p.name:digest(p) for p in [HERE/'duty.py',HERE/'sweep.py',HERE/'drive.py',
                                                HERE/'stage.py',EVIDENCE/'frames.json']})
    for mult in (2,3,5):
        spec=Power(f'm{mult}',mult)
        z,meta[spec.name]=sweep(spec,list(jobs()))
        need(len(z)==16,'Incomplete duty comparison')
        for r in z:
            if r['result']!='continued':continue
            # With 90 nC per switch and 50 V model fit, sum the charge
            # loss on three balanced hard edges once per switching cycle.
            nF=2.*stage.CHOICES['gan36'].sw['Qoss_nC']/50.
            drop=stage.CHOICES['gan36'].reverse_V
            estimate=3*.5*nF*1.e-9*((r['V']+drop)**2+drop**2)*r['kHz']*1000
            need(abs(r['W_charge']/estimate-1.)<.2,'Inspect passive commutation fraction')
            r['cap_check_W']=round(estimate,6)
            r['cap_difference_W']=round(r['W_charge']-estimate,6)
        fields=('cap_check_W','cap_difference_W')
        for r in z:
            for k in fields:r.setdefault(k,'')
        print(spec.name,'stops',sum(r['result']=='stopped' for r in z),flush=True)
        rows.extend(z)
    save(EVIDENCE/'duty.csv',tab(rows),record)
    save(EVIDENCE/'duty.json',canonical(meta),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
