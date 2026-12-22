"""Check physical travel thresholds on fresh captures including all historical symptoms."""
import argparse
import ctypes as ct
from itertools import product
import numpy as np
from . import fresh as f
from .fresh import u,w,p,cc,check,n,receipt,EVIDENCE,mon

CPP='reve/lab/gap.c'
INPUTS=[*f.INPUTS,f.__file__,CPP,__file__,EVIDENCE/'align_drive.json',
        'docs/rev-e/EVIDENCE-TEST.md']
SCENES=p.SCENES+w.ADDED+[('colored_lift','positive','colored',.74),
         ('circling','reverse','lag',13.),('cold','positive','silent',1.)]
HOLD=range(6400,6464)
RUN=range(6500,6508)
BAD=[(5912,'D63','slow_colored'),(6149,'D50','colored'),(6152,'MJ','colored'),
     (6209,'D50','colored'),(6222,'GBM','slow_colored'),(6226,'MAD','colored')]


def library():
    return p.build('travel',[CPP],c=True,shared=True)


def connect(path):
    g=ct.CDLL(str(path)).gap_test
    x=np.ctypeslib.ndpointer(dtype=np.uint16,flags=('C_CONTIGUOUS','ALIGNED'))
    y=np.ctypeslib.ndpointer(dtype=np.int32,flags=('C_CONTIGUOUS','ALIGNED'))
    a=ct.c_uint
    g.argtypes=[a,x,a,a,a,y,a,a]
    g.restype=ct.c_int
    return g


def when(fn,reader,angle,counts,steps=5,pair=True):
    src=np.column_stack((angle,counts)).astype(np.uint16,order='C')
    out=np.empty(2,np.int32)
    check(src.shape==(len(angle),2) and 0<len(src)<100000,'gate length')
    check(fn(len(src),src,*f.policy(reader),out,steps,int(pair))==0,'invalid call')
    return tuple(map(int,out))


def measure(fn,lot,i,motor,scene,thresholds):
    name,reader,a,opt,at=p.sensor(lot,i,motor,scene)
    signals=n.variations(at,p.c.p.SENSORS[reader][1],a,opt.counts)
    hdr=dict(index=i,motor=motor,task=name,reader=reader,at=at,
           moving=int(name not in ('still','rest_trigger')),future=len(a)-at,
           span=int(np.ptp(opt.counts[at:])),invalid=int(opt.rate_hz>100000 or opt.acceleration>250000))
    for edges in thresholds:
        alerts={key:when(fn,reader,words,disc,edges) for key,(words,disc) in signals.items()}
        yield dict(rule=edges,**hdr,**{k:v[0] for k,v in alerts.items()},reason=alerts['healthy'][1])


def find(record=False):
    binary,info=library()
    fn=connect(binary)
    past=[]
    for i,k,label in BAD:
        scene=next(x for x in SCENES if x[0]==label)
        past.extend(measure(fn,'challenge' if i==5912 else 'confirmation',i,k,scene,[3,4,5,6]))
    data=[row for args in product(HOLD,p.c.DUTY,SCENES)
              for row in measure(fn,'confirmation',*args,[4,5,6])]
    totals=list(w.report(data,['rule']))
    for row in totals:
        row['three_miss']=sum(t['rule']==row['rule'] and t['moving'] and
                             t['three']<t['at'] for t in data)
        print(row,flush=True)
    files=cc.write('travel',[('old',past,False),('readers',data,True),('threshold',totals,False),
                ('tasks',list(w.report(data,['rule','task'])),False)],record)
    receipt('travel',INPUTS,dict(executable=info,observations=len(data)),record,files)


def observe(t,fn):
    x=t.log
    raw,disk=p.signals(t.row.nominal,x['inputs'])
    if t.episode=='moved':disk=p.d.pos.sense(t.row.nominal,x['inputs'],'moved')
    read=disk.counts.copy()
    if t.episode in ('lost_optical','shared_angle'):read[t.at:]=read[t.at-1]
    exact,_=when(fn,x['reader'],raw,read,pair=False)
    also,code=when(fn,x['reader'],raw,read)
    old=mon.a.flags(mon.a.features(t.signals,t.row.inputs[:,:,:3]),mon.PROFILE)
    before=p.d.first(old!=0)
    tor=t.row.pulses['torque'].ravel()[:x['inputs']]
    row=dict(**x,original=before,cause=int(old[before]) if before>=0 else 0,
             identical=exact,two=also,reason=code)
    for method,pos in [('old',before),('exact',u.earlier(before,exact)),('both',u.earlier(before,also))]:
        end=x['inputs'] if pos==-1 else pos+1
        result=p.d.shadow(t,pos+1 if pos>=0 else -1)
        for key in ('seen','hidden','unsafe','false'):row[method+'_'+key]=result[key]
        row[method+'_charged_us']=max(0,end-t.at)/.06 if t.event!='-' else ''
        row[method+'_abs_mNms']=np.sum(abs(tor[t.at:end]))/60 if t.event!='-' else ''
    return row


def confirm(workers=1,record=False):
    binary,info=library()
    fn=connect(binary)
    def process(trials):return [observe(t,fn) for t in trials]
    def select(trials):
        return process(t for t in trials if (t.log['index'],t.log['motor'],t.episode) in f.TAIL)
    prior,old=p.d.experiments('confirmation',[5510,6005,6007],select,workers,
                             extra=True,only=('moving_stale','forward','low_stale'))
    check(len(prior)==4,'previous exposures')
    cases,api=p.d.experiments('confirmation',RUN,process,workers,extra=True)
    table=[]
    for key,rows in cc.group(cases,['episode']):
        entry=dict(**key,count=len(rows),invalid=sum(t['exceeds_disk'] for t in rows),
                   hazards=sum(t['first_bad']>=0 and t['event']!='-' for t in rows))
        for method in ('old','exact','both'):
            for metric in ('seen','hidden','unsafe','false','charged_us','abs_mNms'):
                col=method+'_'+metric
                values=[t[col] for t in rows]
                entry[col]=max(values) if metric in ('charged_us','abs_mNms') else sum(values)
        table.append(entry)
    print('late',[(k,sum(t[k+'_unsafe'] for t in cases)) for k in ('old','exact','both')])
    files=cc.write('travel',[('exposed',prior,False),('events',table,False),('drive',cases,True)],record)
    receipt('travel_drive',[*INPUTS,EVIDENCE/'travel.json',*mon.INPUTS,mon.__file__],
            dict(executable=info,old=old,simulation=api,observations=len(cases)),record,files)


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    q.add_argument('--workers',type=int,default=1)
    q.add_argument('--drive',action='store_true')
    opts=q.parse_args()
    if opts.drive:confirm(opts.workers,opts.record)
    else:find(opts.record)
