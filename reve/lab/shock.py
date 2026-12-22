"""Commercial damping values, early-time cross-check and sensitivity to damaged bypasses."""
from dataclasses import replace
import argparse
from itertools import product
import subprocess
from unittest.mock import patch
from . import onset as m
from .onset import EVIDENCE,s,i,k,b,Trip,Onset,cc,np,receipt

INPUTS=[*m.INPUTS,m.__file__,__file__,'docs/rev-e/SHOCK-TEST.md','reve/reference/shock.tsv',
        EVIDENCE/'onset.json',EVIDENCE/'reserve.json',EVIDENCE/'shock-sources.json']


def early():
    # Isolate the prefix from failures at larger times. Keep the same
    # independent source initialization as the original 30 A example.
    a,o,_=next(m.cases())
    for method,step,x in product(('trap','gear'),(.5,.125),(False,True)):
        first=dict(alg=method,step=step,solver='xyce' if x else 'ngspice')
        obs=['I(Via)','I(Llead)','I(Lfast)','V(x)','V(g1)','V(g2)']
        try:
            w,L=k.o.spice.solve('E charged short',m.body(a,x,o),obs,200.e-9,step*1.e-9,
                               x,initial=False,method=method,reltol=1.e-5)
        except (RuntimeError,ValueError,subprocess.TimeoutExpired)as e:
            import re
            where=re.search(r'(?:time =|time point =)\s*([.e\d+\-]+)',str(e))
            out=dict(first,completed=0,failed_s=where[1] if where else '',
                    reason='timestep' if 'imestep too small' in str(e) else 'no result')
            yield out,out
            continue
        if L['warnings']:
            yield dict(first,completed=0,reason='warnings'),dict(sha256=L['sha256'],warnings=len(L['warnings']))
            continue
        t,current,lead,fast,v,g1,g2=np.array(w).T
        j=np.argmax(current)
        yield dict(first,completed=1,reason='',peak_A=current[j],t_ns=t[j]*1.e9-m.ORIGIN,
             cable_A=lead[j],cap_A=-fast[j],maximum_gate=max(g1.max(),g2.max()),
             minimum_gate=min(g1.min(),g2.min()),min_common=v.min()),L


def trials():
    extra=dict(common_nH=3.,bulk_nH=8.,gate_nH=8.,nH=20.,esl=3.,sink=.52)
    for sign,case in ((1,'local'),(-1,'external')):
        a=Trip(amps=65.*sign,case=case,temp=125.,step=1.,aux=False,nF=200.,esr=.515)
        o=Onset(initial=35.)
        for label,values in (('nominal',{}),('highC',dict(nF=211.,esr=.469)),
                               ('lowC',dict(nF=189.,esr=.571))):
            for j,path in enumerate(({},extra)):
                for slow in ([False,True] if sign==1 else [False]):
                    tag=f'{label}_{j}_{int(slow)}'
                    test=replace(a,tag=tag,**path,**values,slow=slow)
                    yield test,o,2 if label=='nominal' or (label=='highC' and not slow and j==0) else 1
        test=replace(a,**extra,nF=189.,esr=.571,slow=True)
        for tag,params,initial in [
            ('late',{},dict(delay=1550.)),('weak',dict(supply=10.),{}),
            ('missingC',dict(nF=94.5),{}),('missingR',dict(esr=.536*4/3+.035),{}),
            ('broken',dict(nF=1.),{}),('small_loop',dict(nH=2.),{}),
            ('charge',dict(aux=True),{}),('other',dict(storage='drain'),{}),
            ('refine',dict(step=.25),{}),('cold',dict(temp=25.),{})]:
            yield replace(test,tag=tag,**params),replace(o,**initial),2 if tag=='refine' else 1
        if sign<0:continue
        test=replace(a,nF=211.,esr=.469)
        for tag,params,initial in [
              ('slow_collapse',{},dict(width=100.)),('strike',{},dict(width=1.)),
              ('shortedR',dict(esr=.005),{}),('near',dict(esl=.5,bulk_nH=.5,common_nH=.1),{}),
              ('far',dict(esl=10.),{}),('instant_high',dict(supply=12.5),dict(width=1.)),
              ('weak_source',dict(),dict(extra_ohm=.1))]:
            yield replace(test,tag=tag,**params),replace(o,**initial),2 if tag in ('strike','near') else 1


def safety(a,o,x):
    capture={}
    solve=i.solve
    def whole(p,y):
        t,z,log=solve(p,y)
        sample=np.interp(np.arange(0.,t[-1],.25),t,z['x'])
        cap=abs(z['fast'])
        # Steady envelope only. This deliberately assigns all modeled R to
        # the resistors, and allows 15% extra dissipation on one.
        parts=3 if a.tag=='missingR' else 4
        peak=cap.max()**2*p.esr
        capture.update(maximum_slew=max(abs(sample[4:]-sample[:-4])),
             worst_fast_A=max(cap),worst_fast_V=max(abs(z['snub'])),
             assumed_part_W=1.15*peak/parts,fast_terminal_V=max(abs(z['a'])),
             inversion_V=min(z['snub']),cap_remaining_A=cap[-1])
        return t,z,log
    with patch.object(i,'solve',whole),patch.object(m,'TRIGGER',54.4):
        r,q,log=m.event(a,o,x,not x and (a.tag.startswith('nominal') or a.tag in ('refine','strike')))
    if r['completed']:
        r.update(capture)
        r['compare']=int(r['stresses'] and capture['maximum_slew']<=100. and
                         capture['worst_fast_V']<=100. and r['device_A']<=400.)
    return r,q,log


def run(record=False):
    prefix=[];logs=[];full=[];waves=[]
    with k.solvers()as solvers:
        for r,log in early():
            prefix.append(r);logs.append(log)
            print(r,flush=True)
        for a,o,reps in trials():
            for x in (False,True)[:reps]:
                r,q,log=safety(a,o,x)
                logs.append(log);waves+=q;full.append(r)
                print(len(full),a.case,a.tag,x,r['completed'],r.get('compare'),
                      *[round(r[key],3) for key in ('device_A','block_V','gate_high','peak_A','worst_fast_V')
                        if key in r],flush=True)
    pairs=[]
    for z in s.previous.pairs(full):
        line=[q for q in full if q['tag']==z['tag'] and q['case']==z['case'] and q['completed']]
        diff=''
        if len(line)==2:
            diff=abs(line[0]['device_A']-line[1]['device_A'])
            if diff>=2 or line[0]['compare']!=line[1]['compare']:z['compare']='disagree'
        pairs.append(dict(z,switch_gap_A=diff))
    files=cc.write('shock',[('early',b.columns(prefix),False),('cases',b.columns(full),False),
        ('pairs',pairs,False),('waves',waves,True)],record)
    receipt('shock',INPUTS,dict(solvers=solvers,logs=logs,prefix=len(prefix),
        trials=len(full),solved=sum(r['completed'] for r in full)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
