"""Search actual feed inductors across ordinary duty and reverse interruption jobs."""
from dataclasses import dataclass,replace
from multiprocessing import get_context
from itertools import product
import argparse
from . import cable as c
from .cable import b,f,l,p,check,EVIDENCE,np,DT,receipt

INPUTS=[*c.INPUTS,c.__file__,__file__,'docs/rev-e/CHOKE-TEST.md','reve/reference/choke.tsv',
          EVIDENCE/'cable.json',EVIDENCE/'choke-sources.json']


@dataclass(frozen=True)
class Choke:
    order:str
    uH:float
    tol:float
    mOhm:float
    current:float
    heat:float
    pieces:int=1
    drop:float=.10

    def profile(self,lead,corner,gear,n=0):
        base=b.wire_for(lead,'ZL',n or {8:4,12:3}[gear])
        factor,height={'typ':(1.,1.),'low':((1.-self.tol)*(1.-self.drop),1.),
         'hot':(1.+self.tol,1.4),'thin':(.5,1.),'double':(2.,1.),
         'bypass':(0.,0.)}[corner]
        return replace(base,L=base.L+factor*self.pieces*self.uH*1.e-6,
                   R=base.R+height*self.pieces*self.mOhm*.001)

    def feasible(self,peak):
        return peak<=min(100.,self.current)


COILS={'bare':Choke('none',0.,0.,0.,1.e4,1.e4,0),
       'small':Choke('SER2915L-152KL',1.5,.1,1.65,100.,30.),
       'ser':Choke('SER2915H-222KL',2.2,.1,2.05,100.,30.),
       'we':Choke('74436410150',1.5,.15,1.44,110.,36.),
       'large':Choke('7443640330',3.3,.15,2.64,89.8,30.)}
COILS.update({'two_'+key:replace(COILS[key],pieces=2) for key in ('we','small','ser')})
PICK=(40.,42.,44.,46.,48.,50.,55.)
BINS=3000


def jobs():
    for i in (10040,10041):
        # Pair the 60 A and 40 A drive, not the same reduction on both.
        for (motor,gear),name in product((('H',8),('M83',12)),COILS):
            for lead in ('short','base','remote'):
                corners=('typ','low','hot') if name!='bare' else ('typ',)
                for corner in corners:
                    yield i,motor,gear,name,lead,corner,'healthy',42.
                    if corner=='hot':continue
                    for mode,level in product(('front','return'),(0.,8.)):
                        yield i,motor,gear,name,lead,corner,mode,level


def first(v):
    return int(np.argmax(v)) if np.any(v) else -1


def trip(when,wave,setting,voltage=40.,delay=2.e-6,drift=1.32):
    check(len(wave['age']) and np.all(np.diff(wave['age'])>0.),'feed not sampled')
    high=first(abs(wave['amp'])>=drift*setting)
    low=first(wave['vbus']<voltage)
    if high<0 and low<0:return dict(observed=0,limit=0,late_us='',cut_A='',start_A='')
    start=low if high<0 else high if low<0 else min(high,low)
    end=int(np.searchsorted(wave['age'],wave['age'][start]+delay-1.e-15))
    if end>=len(wave['age']):return dict(observed=0,limit=0,late_us='',cut_A='',start_A='')
    amps=max(abs(wave['amp'][:end+1]))
    return dict(observed=1,limit=int(when.feasible(amps)),late_us=wave['age'][end]*1.e6,
                cut_A=amps,start_A=wave['amp'][start])


def one(task):
    idx,(i,motor,gear,name,lead,corner,mode,level)=task
    item=COILS[name]
    x,z,cmd,parts=f.prepare('selection',i,motor,gear,24.)
    wire=item.profile(lead,corner,gear)
    s=parts['push'][0]
    start=parts['brake'][0] if mode=='return' else s
    event=10. if mode=='healthy' else start*DT+.003+f.T*(.35 if i%2 else .73)
    # No response until after the observation. This allows exact common
    # pre-withdrawal histories for the threshold sweep. Limit extrapolation.
    settings=replace(wire,start=event,after=level,alarm=0,low=0.,high=100.,permit=32.e-6)
    code,w,t,m,wave=f.evaluate(settings,x,z,cmd,BINS)
    record=dict(id=idx,device=i,motor=motor,gear=gear,name=name,order=item.order,
        pieces=item.pieces,mode=mode,level=level,line=lead,corner=corner,
        series_uH=wire.L*1.e6,R=wire.R,code=code,coverage=len(wave['age']),amp=m['peak'],
        wire=max(m['draw'],-m['reverse']),voltage=m['minimum'],joule=m['wire'],
        eligible=int(l.limit(x,z,40.)>=gear*24.))
    outcomes=[]
    if mode=='healthy':
        a,e=parts['push']
        line=np.sqrt(np.mean(t['line2'][a:e])/DT)
        record.update(rms=line,coil_W=(wire.R-l.LINES[lead][1]*.001)*line*line)
        for k in PICK:
            ok=not code and line<=item.heat and m['peak']<=72. and m['minimum']>=40. and m['maximum']<=47.
            outcomes.append(dict(id=idx,setting=k,limit=int(ok and record['wire']<k*.9),
                              observed=1,late_us='',cut_A='',start_A=''))
    else:
        check(len(wave['age'])<BINS and m['elapsed']>=event,'coverage')
        for k in PICK:
            outcomes.append(dict(id=idx,setting=k,**trip(item,wave,k)))
    return record,outcomes


def summarize(rows,cases):
    totals=[]
    for r in cases:
        u=rows[r['id']]
        r.update({k:u[k] for k in ('name','line','mode')})
    for tags,X in p.cc.group(cases,['name','setting']):
        healthy=[v for v in X if v['mode']=='healthy']
        fault=[v for v in X if v['mode']!='healthy']
        item=COILS[tags['name']]
        worst=max((r['cut_A'] for r in fault if r['observed']),default=None)
        ok=sum(u['limit']for u in healthy)
        count=sum(u['limit']for u in fault)
        edge=max(rows[r['id']]['wire']for r in healthy)
        totals.append(dict(**tags,parts=item.pieces,all_normal=len(healthy),normal=ok,
                     all_fault=len(fault),fault=count,min_V=min(rows[t['id']]['voltage'] for t in healthy),
                     amp=edge,missing=sum(1-t['observed']for t in fault),cut=worst,
                     heat=max(rows[t['id']]['coil_W']for t in healthy),
                     pass_all=int(ok+count==len(X))))
    return totals


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tool=f.library()
    f.connect()
    rows=[];choice=[]
    work=list(enumerate(jobs()))
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for k,(unit,actions)in enumerate(pool.imap(one,work),1):
            rows.append(unit);choice+=actions
            if k%75==0:print(k,len(work),flush=True)
    results=summarize(rows,choice)
    print([t for t in results if t['pass_all']])
    files=p.cc.write('choke',[('events',l.h.land.columns(rows),True),('grid',choice,True),
                               ('candidates',results,False)],record)
    receipt('choke',INPUTS,dict(program=tool,events=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
