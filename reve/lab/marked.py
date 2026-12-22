"""Short rolls with independent movement evidence. A rotation is never authorized here."""
from dataclasses import replace
import argparse
import numpy as np
from . import hall_start as hs
from .hall_start import hr,b,cohort,RAD,cc,check,identify,receipt,EVIDENCE
from ..controller import witnessed as w

ANGLES=(.25,.5,1.,2.,4.,8.,16.)
CHANGES=('clean','next','permuted','frozen','reverse','polarity','cycle','swap',
         'wrong_turn','paired','replug','shared_adaptor','external_flip')
INPUTS=[*hs.INPUTS,hs.__file__,__file__,w.__file__,EVIDENCE/'hall_start.json',
        'docs/rev-e/MARKED-TEST.md']


def record(r,lot,i,j,arc,direction,base):
    samples=241
    interval=.00025
    duration=(samples-1)*interval
    t=np.arange(samples)*interval
    start=base
    length=direction*arc*RAD
    def motion(delay):
        a=np.pi*np.clip((t-delay)/duration,0.,1.)
        return start+.5*length*(1.-np.cos(a)),.5*length*np.pi/duration*np.sin(a)
    d=r.drive
    pos,speed=motion(d.delay)
    voltage=d.machine.coefficient(pos)*speed[:,None]
    lines=voltage-np.roll(voltage,-1,axis=1)
    g=cohort.rng(lot,i,'noise',8420+j)
    y=hr.p.digitize(lines,d.interface,d.scale,d.offset,g)
    zero=hr.p.digitize(np.zeros((128,3)),d.interface,d.scale,d.offset,g)
    count=r.counts(motion(1.e-6)[0])%hr.CPR
    words=r.hall(motion(6.e-6)[0],direction)
    return hr.coast.Turn(d.case.label,direction,interval,count,y,zero,True,j),words


def change(turn,words,fit,key):
    t=turn
    if key in ('next','permuted','paired'):
        bias=1 if key=='next' else 2
        lut=np.zeros(7,dtype=int)
        for ix,word in enumerate(fit.word):lut[word]=fit.word[(ix+bias)%6]
        words=lut[words]
    if key=='frozen':words=np.full_like(words,words[0])
    if key=='reverse':t=replace(t,code=(-t.code)%hr.CPR)
    if key in ('wrong_turn','external_flip'):t=replace(t,sign=-t.sign)
    if key in ('polarity','shared_adaptor'):
        t=replace(t,line=-t.line,quiet=-t.quiet)
    if key in ('cycle','paired'):
        def shifted(a):return np.roll(a,fit.trained.phase_sign,axis=1)
        t=replace(t,line=shifted(t.line),quiet=shifted(t.quiet))
    if key=='swap':t=replace(t,line=-t.line[:,[2,1,0]],quiet=-t.quiet[:,[2,1,0]])
    return t,words


def trial(r,fits,base,t,words,key,tag):
    fit=fits.get(key,fits['clean'])
    x,hall=change(t,words,fit,key)
    try:
        obs=w.estimate(fit,x,hall,r.drive.case)
        warning=obs.warning()
    except identify.Refusal as ex:
        warning=str(ex)
        obs=None
    # For a drive connected as measured, map the physical phase vector into
    # that same frame. 'replug' models separate drive leads changing downstream.
    order=r.drive.machine.order
    truth=order*r.drive.machine.axis(base)
    if key in ('cycle','paired'):truth+=hr.TAU/3.
    if key in ('swap','replug'):truth=-truth
    if key=='external_flip':truth=-truth
    if key=='external_flip' and fit.trained.phase_sign!=-order:
        raise RuntimeError('adversarial direction')
    def metric(a):
        return abs(float(hr.sectors.difference(a,truth)))/RAD
    mid=metric(fit.center[fit.word.index(hall[0])])
    strict=obs.crossing() if obs else warning
    return dict(**tag,case=key,accepted=int(not warning),warning=warning,center_deg=mid,
              strict=int(not strict),reason=strict,
              disagreement_deg=obs.center_error/RAD if obs else '',
              fit_deg=metric(obs.phase) if obs else '',ratio=obs.ratio if obs else '',
              wander_deg=obs.wander/RAD if obs else '',edges=obs.changes if obs else '',
              boundary_deg=obs.hall_error/RAD if obs else '',
              negative_start=int(not warning and mid>90.))


def inspect(lot,indices,angles=ANGLES,reps=2,changes=CHANGES):
    for i in indices:
        r=hr.fixture(lot,i)
        fits={'clean':hs.predict(r,lot,i)}
        if 'shared_adaptor' in changes:fits['shared_adaptor']=hs.guarded(*hs.examine(r,lot,i,'both'))
        if 'external_flip' in changes:fits['external_flip']=hs.guarded(*hs.examine(r,lot,i,'mirrored'))
        for j,arc in enumerate(angles):
            for rep in range(reps):
                ix=rep+32*j
                base=cohort.rng(lot,i,'task',8510+rep).uniform(-np.pi,np.pi)
                direction=1-2*(rep%2)
                t,words=record(r,lot,i,ix,arc,direction,base)
                for k in changes:
                    yield trial(r,fits,base,t,words,k,dict(lot=lot,index=i,arc_deg=arc,
                                repeat=rep,direction=direction))


def summarize(rows):
    for tag,sub in cc.group(rows,['arc_deg','case']):
        success=[r for r in sub if r['accepted']]
        def peak(k):return max((r[k] for r in success),default='')
        chosen=[r for r in success if r['strict']]
        yield dict(**tag,trials=len(sub),admit=len(success),negative=sum(x['negative_start'] for x in sub),
             strict=len(chosen),strict_reverse=sum(x['negative_start'] for x in chosen),
             strict_fit=max((x['fit_deg'] for x in chosen),default=''),
             center_peak_deg=peak('center_deg'),estimate_peak_deg=peak('fit_deg'),
             edge_peak_deg=peak('boundary_deg'),wander_peak_deg=peak('wander_deg'))


def run(record=False):
    raw=list(inspect('challenge',range(8166,8182),reps=8))
    rows=list(summarize(raw))
    for x in rows:
        if x['case']=='clean' or x['arc_deg']==8.:print(x,flush=True)
    out=cc.write('marked',[('roll',raw,True),('summary',rows,False)],record)
    receipt('marked',INPUTS,dict(turns=len(raw),separate_wheels=16,starts=128),record,out)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
