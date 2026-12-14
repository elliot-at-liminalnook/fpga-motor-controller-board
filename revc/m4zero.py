"""Measure zero before enabling and challenge a startup assumption after movement."""
from dataclasses import dataclass
import argparse
import math
from statistics import fmean
from . import m4drive as m,aperture as a,ranges
from .held import HERE,EVIDENCE,WORK,canonical,digest,need,data_hash
from .baseline import rounded,tab,save

LENGTH=256
SEED=0x51917
ZERO=(0.,)*5


@dataclass(frozen=True)
class Quiet:
    inhibited:bool=True
    supported:bool=True
    stationary:bool=True
    verified_zero:bool=True

    def allowed(self):
        return self.inhibited and self.supported and self.stationary and self.verified_zero


def estimate(samples,check=Quiet()):
    need(check.allowed(),'Unqualified zero reference')
    need(len(samples)==LENGTH and all(len(v)==5 for v in samples),'Missing zero sample')
    values=[]
    for channel in zip(*samples,strict=True):
        need(all(type(v) is int and 0<v<4095 for v in channel),'Invalid code')
        mean=fmean(channel)-2048.
        need(abs(mean)<=4. and max(channel)-min(channel)<=8,'Unstable or excessive offset')
        values.append(mean)
    return tuple(values)


def sequence(bias,noise,seed=SEED):
    # Independent firmware fixture. Use a different deterministic generator
    # than the running converter model. Never use the future samples.
    frames=[]
    for _ in range(LENGTH):
        group=[]
        for v in bias:
            seed=(1664525*seed+1013904223)&0xffffffff
            error=noise*(seed/2147483648.-1.)
            group.append(math.floor(2048.5+v+error))
        frames.append(group)
    return frames


def trials():
    for mtr in ('P','H'):
        request=ranges.TINY[mtr]
        for angle in (0,30,60,90,120,150):
            for direction,k in (('z',0),('p',1),('n',-1)):
                for name,base,drift,noise in [
                    ('raw',1.,0.,0.),('clean',1.,0.,0.),('between',1.375,0.,0.),
                    ('noisy',1.375,0.,1.),('drift25',1.375,.25,1.),
                    ('drift50',1.375,.5,1.),('drift100',1.375,1.,1.)]:
                    correction=estimate(sequence((base,0.,0.,0.,0.),noise))
                    if name=='raw':correction=ZERO
                    yield m.Run(mtr,f'{angle}_{direction}_{name}',request*k,0.,n=7,shift=1680,
                                frames=460,tail_n=260,origin=120,angle=angle,feed=2,
                                zero=correction,bias=base+drift,noise=noise)
    # A wrong, constant balanced current during the supposedly quiet
    # interval. Both primary and backup see the same drift. At 90 degrees
    # the hidden vector points entirely in the torque-producing direction.
    for label,applied in [('valid',ZERO),('wrong',(-2.,1.,1.,-2.,1.))]:
        correction=estimate(sequence(applied,0.))
        yield m.Run('H','preload_'+label,0.,0.,n=7,shift=1680,feed=2,angle=90.,zero=correction)


def describe(rows):
    for mtr in ('P','H'):
        for key in ('raw','clean','between','noisy','drift25','drift50','drift100'):
            series=[r for r in rows if r['motor']==mtr and r['method']==key]
            err=max(abs(r['error_A']) for r in series)
            yield rounded(dict(motor=mtr,method=key,trials=len(series),
                max_error_mA=1000*err,misses=sum(r['miss'] for r in series),
                wrong_direction=sum(r['target_A']*r['mean_A']<0 for r in series),
                offset_U=series[0]['zero_U'],running_U=series[0]['bias_codes'],
                residual_counts=series[0]['bias_codes']-series[0]['zero_U']))


def verify(record=False):
    jobs=list(trials())
    rows,info=a.simulate(jobs)
    for r,c in zip(rows,jobs,strict=True):
        r['method']=r['case'].split('_')[-1]
        r['zero_U']=c.zero[0]
        limit=.002 if c.motor=='P' else .020
        r['miss']=int(bool(r['stop_flags']) or abs(r['error_A'])>limit+.005*abs(r['target_A']))
    stats=list(describe(rows))
    print(tab(stats),flush=True)
    print('False zero',rows[-1]['mean_A'],'A',flush=True)
    (WORK/'zero-sweep.csv').write_text(tab(rows))
    need(len(rows)==254 and all(r['trials']==18 for r in stats),'Calibration evidence')
    need(all(not r['misses'] for r in stats if r['method']=='clean') and
         all(r['misses']>0 for r in stats if r['method'] in ('raw','drift100')),
         'Recheck calibration and drift cases')
    # +/-80 A occupy 3276.8 codes. Two hidden counts on phase U with
    # the opposite half on V/W gives +97.65625 mA at 90 degrees.
    need(abs(rows[-1]['mean_A']-2.*80./1638.4)<.012,'Check hidden preload')
    need(abs(rows[-2]['mean_A'])<1.e-12,'Clean simulated zero should be within 1 pA')
    need(not any(r['stop_flags'] for r in rows),'Calibration stop')
    tables={'zero-sweep':rows,'zero-trends':stats}
    info.update(experiment=digest(HERE/'m4zero.py'),samples=LENGTH,seed=SEED,
                files={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for k,v in tables.items():save(EVIDENCE/(k+'.csv'),tab(v),record)
    save(EVIDENCE/'m4zero.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
