"""Bit-level encoder traffic from the rotating drive studies. No trained labels on pins."""
import argparse

import numpy as np

from . import rating,travel as prior,tap_serial as tap
from .travel import p,cc,check,receipt,EVIDENCE
from .records import OUT,digest

INPUTS=[*tap.INPUTS,tap.__file__,rating.__file__,*prior.INPUTS,prior.__file__,
        EVIDENCE/'rating.json',EVIDENCE/'tap.json',EVIDENCE/'travel_drive.json']
READERS=('light','poll','OA')
FRESH=range(7800,7804)
PAST=(6005,6007,6507)
CASES=('forward','backward','reversal','stop','quiet','creep','stale','neg_stale',
       'low_stale','stale_rest','stuck_creep','reverse_stale','moving_stale','stale_slow')


def snapshots(disc,age):
    """Select a past observation. One previous sample is stored for ages 4,5."""
    check(3<=age<=5 and len(disc)>10,'capture policy')
    k=np.arange(0,len(disc),3)
    delay=0 if age==3 else 1
    # The absolute frame closes at k-1, before drive slot k starts.
    which=k+3*delay-age
    count=np.zeros(len(k),dtype=np.int64)
    have=which>=0
    count[have]=disc[which[have]]-disc[0]
    active=k>=age
    check(np.array_equal(count[np.nonzero(active)[0]-delay],disc[k[active]-age]-disc[0]),
           'counter is not a past sample')
    return count


def fixture(trial):
    row=trial.log
    reader=row['reader']
    n=row['inputs']
    x=trial.row.nominal
    w=x.stream[x.b.warm:]['data'][:(n+2)//3]
    _,disk=p.signals(x,n)
    disc=disk.counts.copy()
    if trial.episode in ('lost_optical','shared_angle'):disc[trial.at:]=disc[trial.at-1]
    kind=READERS.index(reader)
    age=prior.f.policy(reader)[1]
    check(age in (3,4,5),'changed capture')
    count=snapshots(disc,age)
    check(len(count)==len(w) and len(w)<65536,'serial length')
    payload=np.column_stack((count>>8,count,w)).astype(np.uint8)
    return bytes([kind])+len(w).to_bytes(2,'big')+payload.tobytes()


def capture(trials,fn):
    pairs=[]
    for t in trials:
        if t.log['reader'] not in READERS:continue
        z=prior.observe(t,fn)
        packet=fixture(t)
        high,optic=rating.limitations(z['reader'],z['disk_kHz'],z['max_accel'])
        sample=dict(index=z['index'],reader=z['reader'],motor=z['motor'],episode=t.episode,
              kind=t.event,original=z['original'],hazard=z['first_bad'],above=int(high or optic),
              event=t.at if t.event!='-' else -1,slots=z['inputs'],expected=z['identical'])
        pairs.append((sample,packet))
    return pairs


def run(workers=1,record=False):
    rtl=tap.model()
    lib,info=prior.library()
    fn=prior.connect(lib)
    def history(trials):
        return capture((t for t in trials if (t.log['index'],t.log['motor'],t.episode)
               in prior.f.TAIL+[(6507,'M83','low_stale')]),fn)
    past,meta=p.d.experiments('confirmation',PAST,history,workers,True,('forward','low_stale'))
    fresh,setup=p.d.experiments('confirmation',FRESH,lambda t:capture(t,fn),workers,True,CASES)
    packets=past+fresh
    check(len(past)==3 and len(fresh)==24*(len(CASES)+4),'reader and episode coverage')
    path=OUT/'tap_angle.bin'
    with path.open('wb') as f:
        for _,packet in packets:f.write(packet)
    print('tap runs',len(packets),sum(x['slots'] for x,_ in packets),flush=True)
    rows=tap.parse(tap.f.simulate(rtl,path,timeout=1300))
    results=[]
    for i,((x,_),reply) in enumerate(zip(packets,rows,strict=True)):
        raw=int(reply['first'])
        count=int(reply['frames'])
        status=int(reply['status'])
        check(int(reply['id'])==i and count==(x['slots']+2)//3,'order')
        start=-1 if raw<0 else (raw//1200)*3
        check(status==int(raw>=0) and (raw==-1 or raw%1200==1199),'wire withdrawal')
        check(x['expected']==start,('travel detector mismatch',i,x,reply))
        bad=x['hazard']
        margin=(bad-start+1) if bad>=0 and start>=0 else ''
        results.append(dict(**x,cohort='past' if i<len(past) else 'fresh',
                     frame_count=count,first_tick=raw,tap=start,margin_slots=margin,
                     before=int(start>=0 and (x['event']<0 or start<x['event']))))
    overview=[]
    for key,w in cc.group(results,['cohort','reader','episode']):
        overview.append(dict(**key,n=len(w),frames=sum(x['frame_count'] for x in w),
          decisions=sum(x['tap']>=0 for x in w),early=sum(x['before'] for x in w),
          outside=sum(x['above'] for x in w),hazards=sum(x['hazard']>=0 for x in w),
          missing=sum(x['tap']==-1 and x['kind']=='angle' for x in w)))
    files=cc.write('tap_motion',[('events',results,False),('summary',overview,False)],record)
    receipt('tap_motion',INPUTS,dict(prior=meta,setup=setup,c=info,version=tap.f.version(),
            traffic=digest(path),frames=sum(x['frame_count'] for x in results)),record,files)


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    q.add_argument('--workers',type=int,default=1)
    run(**vars(q.parse_args()))
