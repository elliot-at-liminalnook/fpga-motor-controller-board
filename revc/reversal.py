"""Keep dynamic performance separate from mixed-window and settled current."""
import argparse
import json
import math
from statistics import fmean
from . import arearun as ar
from .held import EVIDENCE,HERE,WORK,digest,need,data_hash,canonical
from .baseline import tab,rounded,save

PERIOD_US=50
MS=1000//PERIOD_US


def observation(values,cutoff,window=MS):
    """A late violation rules out earlier claims of permanent settling."""
    need(len(values)>=window>0 and cutoff>0 and all(map(math.isfinite,values)),'Bad integration window')
    averages=[fmean(values[j:j+window]) for j in range(len(values)-window+1)]
    last=max((j for j,v in enumerate(averages) if abs(v)>cutoff),default=-1)
    settled='' if last==len(averages)-1 else (last+1+window)*PERIOD_US
    return rounded(dict(mean_A=fmean(values),mean_abs_A=fmean(map(abs,values)),
        rms_A=math.sqrt(fmean(x*x for x in values)),peak_A=max(map(abs,values)),
        highest_average_A=max(map(abs,averages)),settled_by_us=settled,
        signed_Ams=math.fsum(values)*PERIOD_US/1000.,absolute_Ams=math.fsum(map(abs,values))*PERIOD_US/1000.,
        missed_windows=sum(abs(v)>cutoff for v in averages),windows=len(averages)))


def split(j,rows,original):
    r=j.run
    need(r.test=='reversal' and r.speed==12. and not r.request and r.motor=='H','Unknown speed profile')
    need(len(rows)==r.frames and all(z['frame']==k and not z['request_uA'] and z['active']
             and not (z['fault'] or z['trip']) for k,z in enumerate(rows)),'Interrupted reversal')
    need(abs(original['error_limit_A']-.02)<1.e-8 and original['screen'] in ('outside','inside'),
        'Invalid original test')
    i=r.origin
    end=i+120
    mixed=max(r.frames-r.tail_n,i+15)
    need(mixed<end<r.frames-30-MS,'Original window does not overlap')
    values=[z['q'] for z in rows]
    acc=2.*r.speed/(120*PERIOD_US*1.e-6)
    inertia=ar.md.ranges.Rig(r.motor).params()['J']
    for phase,left,right in [('incoming',i-30,i),('ramp',i,end),('outgoing',end,r.frames),
                      ('original',mixed,r.frames),('late',end+30,r.frames),('last_5ms',r.frames-5*MS,r.frames)]:
        z=observation(values[left:right],original['error_limit_A'])
        status='inside' if abs(z['mean_A'])<=original['error_limit_A'] else 'outside'
        if phase=='original':
            need(status==original['screen'] and abs(z['mean_A']-original['error_A'])<1.e-7,'Altered baseline')
        yield rounded(dict(profile=j.table,name=r.name,samples=r.n,phase=phase,start=left,
              exclusive_end=right,acceleration_rad_s2=acc,inertial_Nm=inertia*acc,
              ramp_frames=max(0,min(end,right)-max(i,left)),mean_comparison=status,
              peak_phase_A=max(x['peak'] for x in rows[left:right]),**z))


def verify(record=False):
    file=WORK/'area-trace.txt'
    manifest=EVIDENCE/'area-drive.json'
    meta=json.loads(manifest.read_text())
    need(file.is_file() and digest(file)==meta['raw'],'Run revc.arearun on the same sources first')
    need(meta['fitted_rows']==digest(EVIDENCE/'area-drive.csv'),'Changed summary')
    results={(p['profile'],p['case']):p for p in ar.gate_result.read('area-drive')}
    experiments={j.name:j for j in ar.tasks() if j.run.test=='reversal'}
    detail={name:[] for name in experiments}
    with file.open() as f:
        for line in f:
            tag,line=line.split(' ',1)
            if tag not in detail:continue
            keys=ar.md.KEYS+([] if tag.startswith('base_') else ar.EXTRA)
            row=dict(zip(keys,map(float,line.split()),strict=True))
            detail[tag].append(row)
    rows=[r for k,j in experiments.items() for r in split(j,detail[k],results[j.table,j.run.name])]
    need(len(rows)==24,'Reversal coverage')
    save(EVIDENCE/'reversal.csv',tab(rows),record)
    save(EVIDENCE/'reversal.json',canonical(dict(manifest=digest(manifest),recipe=digest(HERE/'reversal.py'),
         frame_us=PERIOD_US,window=MS,results=data_hash(tab(rows).encode()))),record)
    for row in rows:
        if row['phase'] in ('ramp','outgoing','late'):
            print(*(row[k] for k in ('profile','samples','phase','mean_A','peak_A','highest_average_A','missed_windows')))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
