"""Take the physical measurements long enough before the scheduled behavior edge."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from . import wheel_bridge as w,height_control as h
from .wheel_bridge import d,b,cc,receipt,check,EVIDENCE

INPUTS=[*w.INPUTS,w.__file__,h.__file__,__file__,EVIDENCE/'mount_selection.json',
        EVIDENCE/'free_slots.json',EVIDENCE/'bank.json']
LOT='confirmation'
IDS=range(11020,11036)
LAGS=(0,50,500,1500)


def measure(i,inputs,ctrl):
    alignment,axis,simple=inputs
    base=replace(b.sample(LOT,i),lever=.34)
    noise=b.noise(LOT,i)
    drive=d.setup(alignment,LOT,i,base)
    rows=[]
    for push in (20.,40.):
        for usec in LAGS:
            m=replace(base,K=drive.d.plant.machine.K,subdiv=10,push=push,
                  imu_lag=base.imu_lag+usec/1e6,encoder_lag=base.encoder_lag+usec/1e6)
            reduced=b.execute(simple,m,ctrl,noise)
            actual,total=d.run(axis,drive,m,ctrl,noise,'I')
            for model,q,meta in [('reduced',reduced,{}),('current',actual,total)]:
                key=dict(index=i,stage=model,lead_us=usec)
                rows.append(w.evaluate(m,q,key,meta,drive.d))
    print(i,len(rows),flush=True)
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'threads')
    readers,profiles,meta=w.prepare()
    ctrl=replace(next(x for x in profiles if x.estimator=='offset'),pole=.6)
    class High:
        def pack(self):
            physical=ctrl.pack()
            physical[7]=.34
            return physical
    program=High()
    with ThreadPoolExecutor(workers)as pool:
        results=sum(pool.map(lambda k:measure(k,readers,program),IDS),[])
    files=cc.write('bank_motion',[('loads',results,False)],record)
    receipt('bank_motion',INPUTS,dict(compiler=meta,ids=list(IDS),lot=LOT,
              code=ctrl.code,packed=list(program.pack())),record,files)
    for key,batch in cc.group(results,['stage','push','lead_us']):
        print(key,sum(z['passed']for z in batch),sum(z['approved_map']for z in batch))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
