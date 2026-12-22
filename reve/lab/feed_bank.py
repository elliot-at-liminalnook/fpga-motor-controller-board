"""High-effort and recovery episodes through a cable and a specific local capacitor bank."""
import argparse
import csv
from itertools import product
from multiprocessing import get_context
from . import feed_load as l,hot_cycle as z
from .feed_load import check,receipt,p,f,DT,np,replace,ROOT,EVIDENCE

INPUTS=[*l.INPUTS,l.__file__,z.__file__,__file__,'docs/rev-e/BANK-TEST.md',
           EVIDENCE/'feed.json',EVIDENCE/'hot_cycle.json']
FAMILY={'ZS':(3,4,5,6,7,8,9),'ZL':(2,3,4,5,6)}
PERIODS=(.5,1.,2.,60.)


def bank(key,count):
    with (ROOT/l.CATALOG).open() as fp:
        match=[r for r in csv.DictReader(fp) if r['code']==key]
    check(len(match)==1 and key in FAMILY and count>0,'unknown bank')
    r=match[0]
    u=float(r['uF'])*count
    low=u*float(r['min_fraction'])*1.e-6
    resistance=(float(r['spec_mohm'])/count+1.)*.001
    amps=float(r['ripple_A'])*float(r['rate_factor_at_60k'])*count
    volume=np.pi*float(r['diameter_mm'])**2/4*float(r['length_mm'])*count*.001
    return dict(series=key,part=r['part'],count=count,low=low,r=resistance,screen=amps,
          volume_mL=volume,precharge_J=.5*u*1.2e-6*42.**2)


def wire_for(line,kind,n):
    item=bank(kind,n)
    return replace(l.circuit(line),cap=item['low'],esr=item['r'])


def setup(i,gear,moving):
    x,params,matrix,schedule=f.prepare('selection',i,'H',gear,z.MOTION*moving,hold=.54,
                                  plateau=.24,down=.03,end=.23)
    start,off=schedule['push']
    matrix[off:,3]=240./gear
    return x,params,matrix,start,off


def trials():
    for i,gear,mode,series in product(range(10020,10024),(8,12),(0,1),FAMILY):
        for count in FAMILY[series]:
            yield i,gear,mode,series,count


def one(job):
    idx,(i,gear,moving,series,count)=job
    x,params,matrix,start,end=setup(i,gear,moving)
    spec=bank(series,count)
    wire=wire_for('base',series,count)
    code,w,t,m,_=f.evaluate(replace(wire,alarm=0,low=15.,high=60.),x,params,matrix)
    check(code==0 and len(matrix)-start==10000 and end-start==4800,'cycle length')
    row=dict(id=idx,device=i,motion=moving,gear=gear,**spec,
             max_A=m['peak'],max_input_A=max(-m['reverse'],m['draw']),
             min_V=m['minimum'],max_V=m['maximum'],residual=m['error'])
    def stats(lo,hi):
        d=slice(lo,hi)
        return dict(ripple2=np.mean(t['ripple2'][d])/DT,line2=np.mean(t['line2'][d])/DT,
            supply_W=np.mean(t['source'][d])/DT,phase2=np.mean(w['rms_sum'][d]),
            tracking2=np.mean((w['q'][d]-matrix[d,3])**2),
            effort=np.mean(w['torque'][d])*gear*.9)
    base=stats(start-10000,start)
    boost=stats(start,end)
    full=stats(start,len(matrix))
    return values(row,spec,wire,base,boost,full,t,start)


def values(row,spec,wire,base,boost,full,t,start):
    for label,fields in [('steady',base),('boost',boost),('cycle',full)]:
        row.update({label+'_'+k:v for k,v in fields.items()})
    row.update(centre_drift=abs(np.mean(t['cap'][-200:])-np.mean(t['cap'][start-200:start])),
              quarter_A=np.sqrt(np.mean(t['ripple2'][start+40:start+4800])/DT))
    answer=[]
    for period in PERIODS:
        def mean(k):return base[k]+(full[k]-base[k])*.5/period
        current=np.sqrt(mean('ripple2'))
        ratio=current/spec['screen']
        answer.append(dict(id=row['id'],period=period,bank_A=current,
                 line_A=np.sqrt(mean('line2')),supply_W=mean('supply_W'),
                 bank_W=wire.esr*current*current,line_W=wire.R*mean('line2'),
                 util=ratio,even=int(ratio<=1.),uneven=int(1.25*ratio<=1.)))
    return row,answer


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tool=f.library()
    f.connect()
    rows=[];motion=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for i,(case,data)in enumerate(pool.imap(one,enumerate(trials())),1):
            rows.append(case);motion.extend(data)
            if i%12==0:print(i,flush=True)
    for r in motion:
        case=rows[r['id']]
        r.update({k:case[k] for k in ('device','gear','motion','series','count')})
    summary=[]
    for keys,items in p.cc.group(motion,['gear','series','count','period']):
        check(len(items)==8,'incomplete comparison')
        a=max(items,key=lambda x:x['util'])
        summary.append(dict(**keys,max_A=a['bank_A'],util=a['util'],worst=a['id'],
                  even=sum(s['even']for s in items),uneven=sum(s['uneven']for s in items)))
    output=p.cc.write('feed_bank',[('cycles',rows,True),('tests',motion,True),
                                  ('counts',summary,False)],record)
    receipt('feed_bank',INPUTS,dict(program=tool,count=len(rows)),record,output)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
