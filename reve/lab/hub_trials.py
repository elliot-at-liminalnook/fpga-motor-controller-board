"""Compare signed demand, real voltage headroom and brake duty on a common rail."""
import argparse
from dataclasses import dataclass,asdict
from multiprocessing import get_context
from itertools import product
import functools
from . import hub_checks as tests
from .hub_checks import h,check,np,r,d,p,f,tr,DT,receipt,replace,Source,EVIDENCE
from . import land_trials as lt

INPUTS=[*tests.INPUTS,tests.__file__,lt.__file__,__file__]
MOTORS={'H':('H',8,-1.,60.),'M':('M83',12,-1.,60.),'B':('M83',8,.25,49.9)}
MODES={'battery':Source(accept=1,brake=0.),'absent':Source(brake=0.),
       'single':Source(),'bank':Source(brake=1.),'three':Source(brake=2./3.),
       'stock':Source(brake=2.,on=2.50,off=.50,delay=10.e-6),
       'late':Source(brake=1.,on=2.5,off=.5,delay=50.e-6),
       'small':Source(brake=1.,capacity=.0004),
       'hot':Source(brake=1.,disable=.059),
       'reserve':Source(brake=1.,capacity=.0032),
       'free':Source(brake=2.,resistance=.005)}
PROFILES={'one':['both'],'two':['both']*2,'four':['both']*4,
          'solo':['return']*4,'opposed':['draw']+['return']*3,
          'vanish':['vanish']+['return']*3,
          'delay':['vanish']+['return']*2+['pause']}


@dataclass(frozen=True)
class Task:
    index:int
    lot:str
    kind:str
    run:str
    source:str
    line:str='base'
    corner:str='typ'
    R:float=0.
    slices:int=100
    speed:float=24.
    sample:int=0
    scale:float=1.


def experiments():
    for who,kind in product((10110,10114),('H','M','B')):
        for run,options in (('one','battery absent single'),('two','battery absent single stock'),
               ('four','battery absent single bank three small late hot reserve'),
               ('opposed','battery absent single'),('vanish','battery absent single bank'),
               ('solo','single bank'),('delay','single bank')):
            for supply in options.split():
                sample=int(who==10110 and kind=='H' and (
                         run=='four' or (run in ('opposed','vanish') and supply=='single')))
                yield Task(who,'selection',kind,run,supply,sample=sample)
    for kind,line in product(('H','M','B'),('short','remote')):
        for R,run,source in ((.005,'four','single'),(.005,'two','single'),
                     (.005,'four','bank'),(.03,'four','bank'),(.03,'two','single'),
                     (.03,'four','battery'),(.015,'four','reserve')):
            yield Task(10118,'challenge',kind,run,source,line,'low'if line=='short'else'hot',R)
    for kind,name in product(('H','M','B'),('single','bank','three','reserve')):
        for count in [200,400]:
            yield Task(10110,'selection',kind,'four',name,slices=count)


@functools.lru_cache(maxsize=96)
def fixture(lot,i,kind,lead,corner,request,speed,scale):
    motor,ratio,blend,amps=MOTORS[kind]
    return h.port(lot,i,motor,ratio,lead,corner,amps*scale,speed,request,blend=blend)


def get(key):
    ports=[]
    for j,mode in enumerate(PROFILES[key.run]):
        port,parts=fixture(key.lot,key.index+j,key.kind,key.line,key.corner,mode,key.speed,key.scale)
        ports.append(port)
    s=MODES[key.source]
    if key.R:s=replace(s,resistance=key.R)
    return ports,parts,s


def assess(index,key,ports,parts,source,result):
    code,master,log,tape,ctrl,v=result
    count=len(log['end'])
    size=len(ports)
    check(count>0,'empty replay')
    out=dict(id=index,**asdict(key),axes=size,**{'bus_'+k:t for k,t in asdict(source).items()},
                code=code,count=count,**master)
    out.update(cut_us=(master['over']-parts['brake'][0]*DT)*1.e6 if master['over']>=0. else '',
        minimum=min(v['minimum']),maximum=max(v['maximum']),draw=max(v['draw']),
        reverse=min(v['reverse']),phase=max(v['peak']),wire=sum(v['wire']),
        local=sum(v['resist']),branch_amps=max(np.maximum(v['draw'],-v['reverse'])),
        forward_W=master['forward']/.5,brake_W=master['dump']/.5,
        brake_req=max(0.,-np.min(log['demand'])),period_peak_A=np.max(log['source']),
        deficit=master['forward']-master['backward']-master['copper']-
            master['dump']-master['stored']-sum(v['input']),
        duration=count*DT)
    pilot=[];err=[];trust=[];rms=[];power=[];returning=[]
    start,stop=parts['brake']
    for i,(x,z,cmd,w,mix) in enumerate(ports):
        permit=int(x.d.accepted and d.l.limit(x,z,40.)>=abs(key.speed*z.gear))
        trust.append(permit)
        ne=[]
        for name in ('push','brake'):
            a,b=parts[name]
            sel=slice(a+100,min(count,b))
            values=ctrl['q'][i,sel]
            if len(values):ne.append(np.mean((values-cmd[sel,3])**2)**.5)
        if ne:err.append(max(ne))
        pre=slice(start+100,stop)
        full=count>=stop
        mean=float(np.mean(ctrl['torque'][i,pre])) if full else ''
        shaft=float(sum(ctrl['shaft'][i,start:stop])*DT)
        target=float(cmd[stop-1,3])
        if full:
            rms.append(np.mean((ctrl['q'][i,pre]-target)**2)**.5)
            power.append(min(0.,shaft))
            returning.append(max(0.,-sum(tape['source'][i,start:stop])))
        pilot.append(dict(id=index,axis=i,request=target,index=x.index,
           permit=permit,k=x.d.m.K,speed=d.l.limit(x,z,40.)/z.gear,torque=mean,
           brake_rms=rms[-1] if full else '',shaft=shaft,rail_J=sum(tape['source'][i,start:stop]),
           input=v['input'][i],peak=v['peak'][i],wire=v['wire'][i],error=v['error'][i],
           low=v['minimum'][i],high=v['maximum'][i],forward=v['draw'][i],reverse=v['reverse'][i]))
    low=np.minimum(tape['low'].min(axis=0),log['low'])
    high=np.maximum(tape['high'].max(axis=0),log['high'])
    line=np.maximum(tape['forward'].max(axis=0),-tape['reverse'].min(axis=0))
    # These first misses are known at 50 us precision from within-period extrema.
    def first(condition):
        event=np.flatnonzero(condition)
        return (int(event[0])-start)*50 if len(event)else ''
    out.update(eligible=int(all(trust)),first_low=first(low<40.),first_high=first(high>47.),
         first_limit=first(line>=36.),largest_tracking=max(err,default=''),
         physical=int(not code and out['minimum']>=40. and out['maximum']<=47. and
                      out['phase']<=72. and out['branch_amps']<36.),
         service=int(not code and master['source_max']<=120. and master['dump_max']<=80.
                           and master['highest']<=15000.+1.e-6),
         negative_shaft=-sum(power)if not code else '',
         returned=sum(returning)if not code else '',
         brake_tracking=max(rms)if not code else '')
    samples=[]
    if key.sample:
        for j,end in enumerate(log['end']):
            samples.append(dict(id=index,ms=(end-start*DT)*1000.,input=log['source'][j],
               hub=log['volts'][j],brake=log['dump'][j],
               net=log['demand'][j],lowest=low[j],highest=high[j],
               positive=sum(np.maximum(0.,tape['line'][:,j])),
               negative=-sum(np.minimum(0.,tape['line'][:,j])),line=line[j],
               peak=max(ctrl['peak'][:,j]),q=ctrl['q'][0,j],other=ctrl['q'][-1,j]))
    return out,pilot,samples


def direct(pair):
    index,key=pair
    ports,parts,config=get(key)
    return assess(index,key,ports,parts,config,h.evaluate(config,ports,key.slices))


def numerical(runs):
    rows=[]
    for r in runs:
        if r['slices']==100:continue
        keys=('index','kind','run','source','lot')
        a,=[v for v in runs if v['slices']==r['slices']//2 and all(r[k]==v[k]for k in keys)]
        probes=('low','high','minimum','maximum','draw','reverse','phase','dump_max','source_max')
        delta={k:abs(r[k]-a[k])for k in probes}
        rows.append(dict(id=r['id'],parent=a['id'],r_step_us=50./r['slices'],
          stable=int(all(v<(.1 if k in probes[:4] else 1.)for k,v in delta.items())),
          physical=int(a['physical']==r['physical']),service=int(a['service']==r['service']),
          same_end=int(a['code']==r['code']),energy=abs(a['dump']-r['dump']),**delta))
    return rows


def series(fn,jobs,workers):
    runs=[];devices=[];logs=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for item,details,samples in pool.imap(fn,enumerate(jobs)):
            runs.append(item);devices+=details;logs+=samples
            if len(runs)%10==0:print(len(runs),item['code'],item['minimum'],item['maximum'],flush=True)
    return runs,devices,logs


def run(record=False,workers=1):
    check(1<=workers<=4,'processes')
    compiler=h.library()
    h.connect()
    with p.j.extended():a,b,sym=tests.verify()
    data,drives,trace=series(direct,experiments(),workers)
    grids=numerical(data)
    files=p.cc.write('hub',[('exact',a,False),('clones',b,False),('cases',data,False),
       ('axes',drives,True),('grid',grids,False),('return',trace,True)],record)
    receipt('hub',INPUTS,dict(compiler=compiler,verification=sym,count=len(data)),
           record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
