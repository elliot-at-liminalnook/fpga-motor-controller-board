"""Paired recovery, false alarms and independent cluster recount for E1."""
from collections import Counter
import argparse
import json
import numpy as np

from . import handpanel as p
from .handpanel import h,target,read,check,receipt,EVIDENCE,manifest
from .coast_compare import write
R=p.base.score
INPUTS=[*p.INPUTS,p.__file__,__file__]


def checked(role,rare=False):
    tag=EVIDENCE/('grip_'+role+'.json')
    receipt0=json.loads(tag.read_text())
    for k in ('inputs','outputs'):
        check(manifest(receipt0[k])==receipt0[k],f'change in {role} {k}')
    rows=read(role,rare)
    p.check_rows(rows,role,p.membership(role,rare))
    return rows


def counts(candidate,reference,rare=False):
    # Use the actual pair identities and read binary job results directly.
    lookup={(x['seed'],x['pair']):x for x in candidate}
    check(len(lookup)==len(candidate),'duplicate')
    n=len(reference)//12
    groups=np.zeros((n,1 if rare else 10,2),int)
    for x in reference:
        ix=(x['seed'],x['pair'])
        if rare and not x['jobs']['7']['success']:continue
        y=lookup.pop(ix,None)
        check(y and y['mass_g']==x['mass_g'] and y['robot']==x['robot'] and y['page']==x['page'],
              ('mismatched object',ix))
        system=10*(x['page']-(8 if rare else 0))+x['robot']
        for a,b in [(x,y),*zip(x['axes'],y['axes'],strict=True)]:
            for name,r in a['jobs'].items():
                if name=='71' or not r['success']:continue
                t=b['jobs'][name]
                check(not r['trip'] and not (t['success'] and t['trip']),('trip counted',ix,name))
                if name=='7':
                    check(r['detected'] and r['original'] and
                          (not t['success'] or (t['detected'] and t['original'])),
                          ('passive counted',ix))
                groups[system,0 if rare else int(name)-1]+=[1,t['success']]
    check(not lookup,'surplus jobs')
    return groups[:,0] if rare else groups


def movement(rows):
    jobs=[x['jobs']['7'] for x in rows]
    def n(k):return sum(j.get(k,0) for j in jobs)
    return dict(attempt=len(rows),refused=n('refused'),changed=n('moved'),
        trip=n('trip'),successful=n('success'),false=n('false'),
        original=n('original'),quiet=n('original')-n('success'),
        detected=n('detected'),active=sum(j.get('moved',0)*j['success'] for j in jobs),
        alarm_no_drift=sum(j.get('detected',0)*(1-j.get('moved',0)) for j in jobs),
        clearance=sum(j.get('held_min_mm',18)<18. for j in jobs),
        force=sum(j.get('peak_N',0)>7.5 for j in jobs),
        speed=sum(not j.get('recovered',1) for j in jobs),
        distance=sum(j.get('slide_mm',0)>2. for j in jobs),
        bad_control=sum(not j.get('control_valid',1) for j in jobs),
        impossible=sum(not j.get('feasible',1) for j in jobs))


def placements(role,rows):
    for x in rows:
        a=x['jobs']['9']
        if 'ordinary' not in a:continue
        for event in ('ordinary','delayed'):
            j=a[event]
            yield dict(role=role,page=x['page'],pair=x['pair'],event=event,
                  carry=x['jobs']['6']['success'],both=a['success'],early=j['early'],
                  at_table=int(j['landing']==2.65),
                  command_before_support=int((j['release_ms'] or 0.)<0.),
                  clear=j['clear'],end=j['relift_mm'],trip=j['trip'])


def required(rare,selected):
    """Assuming a simultaneous kinetic slide. Hidden analysis for reporting only."""
    for x,y in zip(rare,selected,strict=True):
        i=x['pair']
        source=h.P.bank(x['seed'])
        weight=source['m'][i]*9.80665
        force=weight/(.55*source['mu'][i].sum())
        slide=force/source['kin'][i]
        z=x['jobs']['7']
        base=y['jobs']['7']
        yield dict(page=x['page'],pair=i,refused=z.get('refused',0),success=z['success'],
                   static_N=force,sliding_N=slide,spare_N=6.55-slide,
                   peak_N=z.get('peak_N',''),ref_N=base['peak_N'],
                   alarm=z.get('alarm_ms',''),ref_ms=base['alarm_ms'],
                   held_mm=z.get('held_min_mm',''),reference_mm=base['held_min_mm'])


def verify_bootstrap(clusters,extra,summary):
    random=np.random.default_rng(R.SEED)
    def duplicate(a):
        size=len(a)
        return np.vstack([a[random.integers(0,size,(100,size))].sum(1) for _ in range(50)])
    draws=duplicate(clusters)
    if extra is not None:draws[:,6]=duplicate(extra)
    valid=np.all(draws[:,:,0]>0,axis=1)
    selected=draws[valid].astype(float)
    means=np.mean(selected[:,:,1]/selected[:,:,0],axis=1)
    bound=np.quantile(means,[.025,.975])
    check(np.max(abs(bound-[summary['lower'],summary['upper']]))<1.e-12 and
          int(sum(~valid))==summary['empty'],'bootstrap disagreement')
    return int(sum(valid))


def run(record=False):
    refs=checked('reference')
    extended=checked('reference',True)
    choice=checked('robust')
    rare=checked('robust',True)
    source=[t for t in extended if t['jobs']['7']['success']]
    metrics,groups=R.common(choice,refs)
    extra=R.supplement(rare,extended)
    check(np.array_equal(groups,counts(choice,refs)) and
          np.array_equal(extra,counts(rare,extended,True)),'cluster totals')
    stats={}
    judged=[]
    for name,supp in [('ordinary',None),('supplement',extra)]:
        assessment=R.assess(groups,supp)
        assessment['valid_bootstraps']=verify_bootstrap(groups,supp,assessment)
        scores=np.array(assessment['matches'])/assessment['denominators']
        assessment['without_recovery']=float(np.delete(scores,6).mean())
        assessment['double_recovery']=float((scores.sum()+scores[6])/11)
        assessment['worst_family']=int(np.argmin(scores))+1
        stats[name]=assessment
        for k,r in metrics.items():
            i=int(k)-1
            full=k!='7' or supp is None
            den=assessment['denominators'][i]
            common=assessment['matches'][i]
            ci=assessment['intervals'][i]
            judged.append(dict(source=name,task=k,attempts=r['attempts'] if full else len(extended),
                reference=den,robust=r['done'] if full else '',evaluated=r['attempts'] if full else len(rare),
                matched=common,lost=den-common,gained=r['gained'] if full else '',
                retention=common/den,**ci,refused=r['refused'] if full else movement(rare)['refused'],
                trips=r['trips'] if full else movement(rare)['trip']))
    stats.update(reference=R.diagnostics(refs),candidate=R.diagnostics(choice))
    refusal=Counter(a['station']['refusal'] for x in choice for a in x['axes']
                    if 'refusal' in a['station'])
    stats['reasons']=dict(refusal)
    moves=[dict(group=group,**movement(rows)) for group,rows in [
        ('reference',refs),('robust',choice),('ref_all',extended),('ref_selected',source),
        ('robust_selected',rare)]]
    inputs=INPUTS+[target(k,a) for k in p.CHOICES for a in (False,True)]
    inputs.extend(EVIDENCE/('grip_'+k+'.json') for k in p.CHOICES)
    places=list(placements('reference',refs))+list(placements('robust',choice))
    files=write('grip_score',[('tasks',judged,False),('movement',moves,False),
                ('place',places,True),('loads',list(required(rare,source)),False)],record)
    receipt('grip_score',inputs,stats,record,files)
    for k in ('ordinary','supplement'):
        print(k,*(stats[k][j] for j in ('mean','lower','upper','passes_statistical_rule')))
    return stats


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
