"""Identify contact resistance combinations that change the 0.30 A verdict.

Use a bordered matrix with fixed rail current. The signed current in one
contact after changing only its resistance by d is i / (1 + d Hjj). H is
the current-current block of the inverse of the constrained system. Test
the identity and the crossing against direct KCL solves, including grounds.
"""
from pathlib import Path
import numpy as np

from inventory import ROOT,OUT,BOARD,DESIGN,table,write,digest
from part_evidence import read,verify_sha,need
from socket_power import RAILS,LIMIT,contacts,grouping,balance,initial,states

RESISTANCE=(5.,10.,20.,45.,90.)
EXTRA=(0.,5.,20.,50.)


def response(z,m,total):
    z,m=np.asarray(z,float),np.asarray(m,float)
    n,k=m.shape
    if total<0 or z.shape!=(n,n) or not np.isfinite(z).all() or not np.isfinite(total):
        raise ValueError('Invalid terminal resistance')
    inv=np.linalg.inv(np.block([[z+np.eye(n)*total,m],[m.T,np.zeros((k,k))]]))
    h=inv[:n,:n]
    np.testing.assert_allclose(m.T@h,0.,atol=1.e-10)
    need(np.min(h.diagonal())>0,'No alternative path')
    return h


def crossing(equal,admittance,old,limit=LIMIT):
    if old<=0 or limit<=0 or np.any(np.asarray(admittance)<=0.):
        raise ValueError('Bad contact data')
    # Negative = unreachable with a nonnegative changed contact resistance.
    return old+(np.abs(equal)/limit-1.)/admittance


def envelope(ops,net,z,r,floor):
    """One exceptional contact at a time. Floor is fixed module path per contact."""
    m=grouping(net)
    h=response(z,m,r+floor)
    names=contacts(net)
    total=np.full(len(names),r+floor)
    rows=[]
    for op in ops:
        v=np.array([op.pin[net][p] for p in names])
        b=initial(op.case=='high')[net]
        amps=balance(z,v,b,m,total)[0]
        rows.append((op.name,v,b,amps))
    amps=np.array([a[3] for a in rows])
    peak=np.abs(amps).argmax(axis=0)
    idx=np.arange(len(names))
    top=amps[peak,idx]
    critical=crossing(top,h.diagonal(),r)
    for j,p in enumerate(names):
        event,v,b,base=rows[peak[j]]
        # Check a 9:1 resistance spread at all pins. Include the effect
        # on *other* currents and compare to a direct solution.
        probes=[r/9.]
        threshold=critical[j]
        if threshold>0:
            probes.append(threshold)
        for new in probes:
            d=new-r
            rr=total.copy()
            rr[j]+=d
            exact=balance(z,v,b,m,rr)[0]
            trial=base-h[:,j]*d*base[j]/(1.+d*h[j,j])
            need(np.max(abs(trial-exact))<1.e-8,'One-contact perturbation differs')
            if threshold>0 and new==threshold:
                need(abs(abs(exact[j])-LIMIT)<1.e-8,'Changed limit')
        yield dict(rail=net,pin=p,load=ops[0].case,event=event,peer_mOhm=r,extra_mOhm=floor,
                   base_A=top[j],effective_mOhm=1/h[j,j],transition_mOhm=threshold,
                   feasible=threshold>0.,above_if_equal=abs(top[j])>LIMIT,
                   min_feasible_ratio=r/threshold if threshold>0 else None,
                   ideal_mate_abs_A=abs(top[j])/(1.-r*h[j,j]))


def sharing(ops,system,r):
    """Check circulation if every module ground had the same low resistance."""
    names=contacts('GND')
    z=system['GND']['r_mOhm']
    m=grouping('GND')
    worst=None
    for op in ops:
        a,_=balance(z,[op.pin['GND'][p] for p in names],
                    initial(op.case=='high')['GND'],m,np.full(len(names),r))
        j=int(np.argmax(np.abs(a)))
        if worst is None or abs(a[j])>worst['peak_A']:
            worst=dict(total_path_mOhm=r,peak_A=abs(a[j]),pin=names[j],event=op.name,load=op.case,
                       above=abs(a[j])>LIMIT,most_positive_A=a.max())
    return worst


def comparisons(ops,system):
    for case in ('study','high'):
        group=[q for q in ops if q.case==case]
        need(len(group)==19,'Missing operating state')
        for net in RAILS:
            z=system[net]['r_mOhm']
            for r in RESISTANCE:
                for floor in EXTRA:
                    yield from envelope(group,net,z,r,floor)


def run(folder):
    primary=folder/'socket-power.json'
    details=read(primary)
    need(digest(BOARD)==details['board_sha256'] and details['limit_per_pin_A']==LIMIT,'Stale inputs')
    for k,v in details['inputs'].items():
        verify_sha(DESIGN/k,v)
    paths=[primary,Path(__file__).resolve(),Path(__file__).with_name('socket_power.py').resolve()]
    hashes={str(p.relative_to(ROOT)):digest(p) for p in paths}
    previous=None
    all_cases=[]
    common=[]
    for h in (.07,.05):
        folder_in=OUT/'probe'/'dc'/f'{h:g}'/'rails'
        ops=list(states(folder_in,digest(BOARD),True))
        system=details['transfer'][str(h)]
        trials=list(comparisons(ops,system))
        need(len(trials)==28*2*len(RESISTANCE)*len(EXTRA),'Resistance study coverage')
        all_cases.extend(dict(h_mm=h,**q) for q in trials)
        equal=[sharing(ops,system,r) for r in (.01,.1,.25,.50,1.,1.5,2.,2.5,3.,3.5,4.,4.5,5.,10.,20.,45.,90.)]
        common.extend(dict(h_mm=h,**q) for q in equal)
        if previous is not None:
            delta=max(abs(a['transition_mOhm']-b['transition_mOhm']) for a,b in zip(previous,trials,strict=True))
            print('Maximum change in critical contact resistance mΩ',delta)
        previous=trials
    for net in RAILS:
        for r in RESISTANCE:
            a=max((v for v in trials if v['rail']==net and v['peer_mOhm']==r and v['extra_mOhm']==0.),
                  key=lambda v:v['transition_mOhm'])
            print(net,r,'crossing mΩ',round(a['transition_mOhm'],4),a['pin'],a['event'],a['load'])
    outliers=[]
    systems=details['transfer']
    for h in (.07,.05):
        ops=list(states(OUT/'probe'/'dc'/f'{h:g}'/'rails',digest(BOARD),True))
        system=systems[str(h)]
        e={}
        for net in RAILS:
            z=system[net]['r_mOhm']
            m=grouping(net)
            names=contacts(net)
            for mod in (0.,20.):
                diag=response(z,m,45.+mod).diagonal()
                for op in ops:
                    b=initial(op.case=='high')[net]
                    base=balance(z,[op.pin[net][p] for p in names],b,m,np.full(len(b),45.+mod))[0]
                    for name,amps in zip(names,base/(1.-40.*diag),strict=True):
                        e[(op.case,op.name,name,mod)]=abs(amps)
        if h==.07:
            coarse=e
        else:
            hist=e
    for k,a in hist.items():
        if (coarse[k]>LIMIT+1.e-9)!=(a>LIMIT+1.e-9):
            outliers.append(dict(load=k[0],event=k[1],pin=k[2],extra_mOhm=k[3],coarse_A=coarse[k],fine_A=a))
    need(len(outliers)==details['classification_changes'],'Inspect any other changed verdicts')
    need(sum(a>LIMIT+1.e-9 for a in hist.values())==details['cases']['low']['over'],'Cross-check overloads')
    print('Threshold-sensitive cases',outliers)
    need(hashes=={str(p.relative_to(ROOT)):digest(p) for p in paths},'Inputs changed')
    files={'socket-thresholds.csv':all_cases,'socket-common.csv':common}
    for name,items in files.items():
        table(folder/name,items)
    write(folder/'socket-limits.json',dict(board_sha256=digest(BOARD),inputs=hashes,
          files={k:digest(folder/k) for k in files},changed=outliers,max_delta_mOhm=delta))


if __name__=='__main__':
    run(OUT/'live')
