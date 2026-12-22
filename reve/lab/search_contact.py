"""Separate contact detection, release and moving freely with a biased sensor."""
from . import port_hand as h
from .port_hand import (np,check,patch,base,rng,B,EVIDENCE,argparse,cc,get_context,receipt)
from ..controller import zero_reference as zero
from .crest import tables
from ..controller.identify import Refusal
P=base.h.C.P
J=P.J
INPUTS=[*h.INPUTS,h.__file__,__file__,zero.__file__,P.__file__,J.__file__,
        'docs/rev-e/SEARCH-TEST.md',EVIDENCE/'port_hand.json',EVIDENCE/'port_hand-all.csv.gz']
STUDY={'neutral':(0.,0.),'warm':(.39,.39),'cold':(-.39,-.39)}
EXTRA={'high':(.78,.78),'low':(-.78,-.78),'shift':(0.,.39),
        'loaded':(.39,0.),'close':(0.,0.)}
OLD=60
REFERENCE=0


def sensor(program,drift):
    noise,_,rate,delay,lag,sample=h.spec('far')
    check(not h.LIB.port_config(rate,delay,lag,sample),'port config')
    return program.modify(rig={'bias':program.rig['bias']+drift*h.p.GF,
                'force_rms':program.rig['force_rms']*(noise/.00104)})


def idle(program,drift):
    device=sensor(program,drift)
    run=B.run(device,P.finger.schedule(.15,target=0.,surface=1.))
    check((run.available[-2000:]>0).all() and not np.any(run.digital+run.over),
          'not stationary or lost sensor')
    a=run[-2000::5]
    check(len(a)==400,'number of observations')
    law=program.law
    check(not law.get('bank',0.) and law['near_rate']==60.,'controller shape')
    return zero.proposed_zero(np.arange(400)*.00025-a.estimate_age,a.estimated,law['tare'],
            law['load_scale'],unloaded=True,stationary=True)


def reach(program,i,key,open_path,tight=False):
    # Preserve both parts of pairs.obstacle. Record the cause of each miss.
    o=P.bank(key)
    gap=1. if open_path else (.00005 if tight else o['obst'][i])
    q=P.fixture(program,1./o['kobs'][i]).modify(old=dict(seek=.020),
              law=dict(seek=.020,near_speed=.020,max_speed=.020))
    frames=P.finger.schedule(.25 if open_path else .4,target=.020,surface=gap)
    y=B.run(q,frames)
    warning=y.estimated[::5]>.010
    warning[:80]=False
    detect=(1+J.first(warning[1:]&warning[:-1]))*5+1
    if detect<len(y):
        frames[detect:,0]=0.
        frames[detect:,list(P.finger.INPUT).index('withdraw')]=1.
        after=B.run(q,frames)
        check(np.array_equal(y[:detect],after[:detect]),'leaked anticipation')
        y=after
    d=J.common(y)
    first=J.first(y.finger>=.004)
    onset=J.first(y.peak>0.)
    clear=onset+3000<len(y)and max(y.finger[onset+3000:])<gap and not np.any(y.peak[onset+3000:])
    detected=detect<len(y)
    ok=(first<=5000 and first<len(y)and not detected)if open_path else (
        onset<=detect<=onset+300 and detected and clear and d['peak_N']<1.)
    return dict(win=int(ok and d['valid']),trip=d['trip'],actual=int(onset<len(y)),
             alert=int(detected),peak=d['peak_N'],A=d['phase_A'],
             clear=int(clear),onset=onset/20. if onset<len(y)else '',
             response=(detect-onset)/20. if detected and onset<len(y)else '',
             reach=first/20. if first<len(y)else '',travel=np.max(y.finger)*1.e3,
             mean_mN=y.estimated[400:2000].mean()*1.e3,
             desired_mm_s=y.desired_v[400:2000].mean()*1.e3)


def task(job):
    lot,g,i,options=job
    key=int(rng('confirmation'if lot=='repeat'else lot,g,'task',41822).integers(1,1<<30))
    program,station=base.h.L.hardware(key,i,base.stock())
    result=[]
    cases=EXTRA if lot=='challenge'else STUDY
    with patch.object(B,'native',lambda _:h.LIB):
        for scene,(prior,drift)in cases.items():
            for policy in options:
                row=dict(lot=lot,page=g,device=i,seed=key,scene=scene,policy=policy,
                    refused=station.get('refusal',''),zero_gf='',wins=0,touch='',free='',
                    peak_N='',peak_A='',trip='',alert='',contact='',onset='',clear='',ms='',
                    false='',reach='',travel='',bias_mN='',seek_mm_s='')
                if program:
                    p=sensor(program,drift)
                    if policy==REFERENCE:
                        try:offset=idle(program,prior)
                        except Refusal as exc:
                            row.update(refused=str(exc));result.append(row);continue
                        row.update(zero_gf=(offset-p.law['tare'])/h.p.GF)
                        p=p.modify(law=dict(tare=offset))
                    else:p=p.modify(law=dict(near_rate=float(policy)))
                    a=reach(p,i//2,key,False,scene=='close')
                    b=reach(p,i//2,key,True)
                    row.update(wins=a['win']*b['win'],touch=a['win'],free=b['win'],
                        peak_N=a['peak'],peak_A=max(a['A'],b['A']),trip=max(a['trip'],b['trip']),
                        alert=a['alert'],contact=a['actual'],onset=a['onset'],clear=a['clear'],
                        ms=a['response'],false=b['alert'],reach=b['reach'],travel=b['travel'],
                        bias_mN=b['mean_mN'],seek_mm_s=b['desired_mm_s'])
                result.append(row)
    return result


def overview(rows):
    out=[]
    for tag,items in cc.group(rows,['lot','scene','policy']):
        def values(key):return [r[key]for r in items if r[key]!='']
        def q(key,f=1.):return np.quantile(values(key),f)if values(key)else ''
        out.append(dict(**tag,total=len(items),refused=sum(bool(i['refused'])for i in items),
            **{k:sum(values(k))for k in ('wins','touch','free','false','alert','contact','trip')},
            peak_N=q('peak_N'),peak_A=q('peak_A'),worst_ms=q('ms'),p95_ms=q('ms',.95),
            seek=q('seek_mm_s',.5),reach=q('reach',.5),travel=q('travel',.5),bias=q('bias_mN',.5)))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    studies=[]
    with base.linked():
        base.load()
        meta=h.build()
        with get_context('fork').Pool(workers)as pool:
            for lot,pages,count,policies in [('repeat',[12560],4,(60,)),
                       ('selection',range(12580,12582),12,(60,80,100,0)),
                       ('confirmation',range(12590,12594),24,None),
                       ('challenge',range(12600,12602),12,None)]:
                options=policies or (60,best,0)
                jobs=[(lot,g,i,options)for g in pages for i in range(count)]
                for n,result in enumerate(pool.imap(task,jobs),1):
                    studies+=result
                    if not n%8:print(lot,n,len(studies),flush=True)
                if lot=='repeat':
                    control=tables('port_hand-all')
                    tags={'neutral':'far','warm':'warm','cold':'cold'}
                    for s in studies:
                        ref,=[v for v in control if v['task']=='8' and v['page']==str(s['page'])
                           and v['device']==str(s['device'])and v['mode']==tags[s['scene']]]
                        check(int(ref['won'])==s['wins'] and float(ref['peak_N'])==s['peak_N'] and
                              int(ref['false'])==s['false'] and str(s['reach'])==ref['open_ms'],'repeat')
                if lot=='selection':
                    def score(k):
                        cases=[v for v in studies if v['policy']==k]
                        return (-sum(a['wins'] for a in cases),max(a['peak_N']for a in cases if a['peak_N']!=''),k)
                    best=min((80,100),key=score)
    out=cc.write('search_contact',[('trials',studies,True),('scores',overview(studies),False)],record)
    receipt('search_contact',INPUTS,dict(meta=meta,selection=best,tests=len(studies)),record,out)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
