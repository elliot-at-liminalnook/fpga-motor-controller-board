"""Test the timing price of limiting a normal winding request versus branch fault duty."""
from . import choke as d
from .choke import np,check,b,p,f,DT,receipt,replace,get_context,product,EVIDENCE
from .compile import build
from .records import OUT
import argparse
import ctypes as ct
import csv

FORM='reve/lab/rush.c'
HEAD='reve/controller/transition.h'
INPUTS=[*d.INPUTS,d.__file__,FORM,HEAD,__file__,EVIDENCE/'choke.json',
          EVIDENCE/'choke-candidates.csv','docs/rev-e/RUSH-TEST.md']
RATES=(120,20,12,8,4)
PICKS=('ser','large','two_we','two_small','two_ser')
MOTORS=(('H',8),('M83',12))
CALL=None


def library():
    direct=f.library()
    _,compiled=build('rush',[FORM],c=True,shared=True)
    return dict(feed=direct,rate=compiled)


def connect():
    global CALL
    f.connect()
    CALL=ct.CDLL(str(OUT/'bin/rush.so')).shape
    CALL.restype=ct.c_int
    CALL.argtypes=[ct.c_uint,ct.c_uint,ct.c_int,ct.c_void_p,ct.c_void_p]


def apply(cmd,slope):
    target=np.rint(1000.*cmd[:,3]).astype('i4')
    check(np.max(abs(cmd[:,3]-target*.001))<=.000500001,'mA')
    result=np.empty_like(target)
    check(CALL(len(cmd),slope*1000,60000,target.ctypes.data,result.ctypes.data)==0,'interpolation')
    delta=target-np.r_[0,result[:-1]]
    check(np.array_equal(result-target,np.clip(delta,-1000*slope,1000*slope)-delta),
          'control discrepancy')
    values=cmd.copy()
    values[:,3]=result*.001
    return values


def response(cmd,steps,w):
    fields={}
    limit=True
    for part,(a,z)in steps.items():
        if part=='accelerate':continue
        target=cmd[a,3]
        origin=cmd[a-1,3]
        sign=1. if target>origin else -1.
        actual=w['q'][a:z]
        hit=d.first(sign*(actual-origin)>=.9*abs(target-origin))
        rms=np.sqrt(np.mean((actual[40:]-target)**2))
        fields[part+'_90']=(hit+1)*50 if hit>=0 else -1
        fields[part+'_mean']=np.mean(actual[40:])-target
        fields[part+'_rms']=rms
        fields[part+'_extra']=max(0.,float(max(sign*(actual-target))))
        limit=limit and hit>=0 and rms<=max(1.,.1*abs(target))
    fields['track']=int(limit)
    return fields


def jobs():
    # Include both devices, cable extremes and all component corners.
    for i,(motor,gear),lead in product((10040,10041),MOTORS,('short','base','remote')):
        for corner in ('low','typ','hot'):
            for name in PICKS:yield i,motor,gear,lead,corner,name


def one(job):
    i,motor,gear,lead,corner,name=job
    coil=d.COILS[name]
    cable=coil.profile(lead,corner,gear)
    x,z,cmd,schedule=f.prepare('selection',i,motor,gear,24.)
    rows=[]
    for slope in RATES:
        shaped=apply(cmd,slope)
        code,w,t,m,_=f.evaluate(replace(cable,low=15.,high=60.,alarm=0),x,z,shaped)
        check(code==0,'missed full motion')
        rows.append(dict(device=i,motor=motor,gear=gear,line=lead,corner=corner,name=name,
             speed=slope,peak=m['peak'],minimum=m['minimum'],maximum=m['maximum'],
             large=max(m['draw'],-m['reverse']),reverse=m['reverse'],
             copper=m['wire'],**response(cmd,schedule,w)))
    return rows


def score(rows):
    with (EVIDENCE/'choke-candidates.csv').open() as table:
        trials=[r for r in csv.DictReader(table) if r['fault']==r['all_fault']]
    output=[]
    for tag,group in p.cc.group(rows,['name','speed']):
        for pick in trials:
            if pick['name']!=tag['name']:continue
            setting=float(pick['setting'])
            gap=min(.9*setting-q['large'] for q in group)
            low=min(q['minimum'] for q in group)
            peak=max(q['peak'] for q in group)
            response=max(q['brake_90'] for q in group)
            complete=all(t['track'] and t['maximum']<=47. and t['peak']<=72. for t in group)
            output.append(dict(**tag,setting=setting,added=int(pick['parts']),
                   normal_margin=gap,low=low,phase=peak,alarm=float(pick['cut']),
                   high=max(q['maximum']for q in group),active=int(complete),reverse_90=response,
                   pass_all=int(gap>=1. and low>=40.1 and complete)))
    choices=[t for t in output if t['pass_all']]
    if not choices:return output,{}
    # Prefer fewer components, faster change, then balance the current margins.
    def rank(q):
        spare=min(q['normal_margin'],min(100.,d.COILS[q['name']].current)-q['alarm'])
        return q['added'],-q['speed'],-spare,-q['low']
    best=min(choices,key=rank)
    return output,{k:best[k]for k in ('name','speed','setting')}


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tool=library()
    connect()
    rows=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for i,items in enumerate(pool.imap(one,jobs()),1):
            rows.extend(items)
            if i%20==0:print(i,len(rows),flush=True)
    picks,best=score(rows)
    print(best)
    files=p.cc.write('rush',[('loads',rows,True),('plans',picks,False)],record)
    receipt('rush',INPUTS,dict(compiler=tool,winner=best,count=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
