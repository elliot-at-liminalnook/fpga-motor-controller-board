"""As-wired detector, including output-assisted charging and known faults."""
from dataclasses import replace
import argparse
import numpy as np
from desat import ROOT, analyse, output, reference, write, digest, check_parts
from boost_screen import candidate, threshold
from drive_cases import first

FITTED=ROOT/'fitted'
SCREENS=('only','study','early','leak','late','hot','cold','coupling')


def actual(key,values):
    """Limit the selected sensing diode to its 0 V test capacitance.

    A 5 pF comparison, with the selected part's capacitance included in
    that number, is retained independently to challenge layout coupling.
    """
    case=candidate(key,*values)
    case=replace(case,sense=min(case.sense,1.50))
    if key=='late':
        # Only an assumption about net charging. Keep the larger
        # signed perturbations in leak and hot.
        case=replace(case,extra=-.015)
    return case


def estimate(case):
    return threshold(case,case.assist/1000. if case.assist else np.inf,case.high)[0]


def fixed(folder=FITTED):
    values=check_parts()
    sha=digest()
    records=[]
    for key in SCREENS:
        base=actual(key,values)
        for state,case in [('fitted',base),('open_aux',replace(base,assist=0.)),
                         ('open_blank',replace(base,external=.02)),
                         ('sense_5p',replace(base,sense=5.))]:
            predicted=estimate(case)
            end=100.+predicted+100.
            obs=analyse(case,[0.,end],[60.3,60.3],100.,end+10.,
                        folder/'fixed'/state/key,step=.5,steady=True)
            delay=obs['crosses_ns']
            error=delay-predicted
            records.append(dict(PCB=sha,network=state,corner=key,predicted_ns=predicted,
                                to90_ns=delay+300.,difference_ns=error,**obs))
            if not delay>0 or abs(error)>max(.5,predicted*.001) or obs['balance_pct']>.05:
                print(key,state,'threshold',delay,'vs',predicted,'error',error,
                      'charge %',obs['balance_pct'],flush=True)
                raise ValueError('Constant-drain analytical comparison')
    assert len(records)==4*len(SCREENS)
    write(folder/'fixed.csv',records)
    for state in sorted(set(r['network'] for r in records)):
        print(state,'threshold ns',[(r['corner'],round(float(r['crosses_ns']),2))
                                for r in records if r['network']==state])
    print('Largest absolute error ns, charge %',
          max(abs(r['difference_ns']) for r in records),max(r['balance_pct'] for r in records))


def limits(rec):
    """Classify absolute voltage separately from unintended detection."""
    return dict(negative=bool(rec['minV']<-.3),positive=bool(rec['maxV']>rec['bias_V']+.3),
                nuisance=bool(rec['commanded'] and rec['above_ns']>=50.),
                sense_pulse=bool(rec['peakSense_mA']>625.),clamp_pulse=bool(rec['peakNeg_mA']>300.))


def edge_run(folder=FITTED):
    actual_values=check_parts()
    sha=digest()
    rows=[]
    for name,p in first():
        if not name.endswith('_full') or 'old' in name:
            continue
        trace=reference(name,p)
        for tag in [p.first,p.other]:
            driven=tag==p.first
            start,fall=(p.start,p.fall) if driven else (p.stop+500.,p.stop+1000.)
            assist=output(p,trace,tag)
            cases={key:actual(key,actual_values) for key in SCREENS}
            cases.update(cross5=replace(cases['cold'],sense=5.),cross5hot=replace(cases['hot'],sense=5.))
            group=[]
            for key,case in cases.items():
                path=folder/'edges'/name/tag/key
                obs=analyse(case,trace['t'],trace[tag+'v'],start,fall,path/'base',drive=assist)
                bias=(15.275 if tag=='H' else 15.39)*p.bias
                rec=dict(PCB=sha,name=name,device=tag,commanded=driven,case=key,bias_V=bias,**obs)
                rec.update(limits(rec))
                if name in ('p_loose_full','p_weak_full'):
                    alt=analyse(case,trace['t'],trace[tag+'v'],start,fall,path/'half',
                                drive=assist,step=.25,method='trap')
                    for k in ['minV','maxV','activeMaxV','anodeMinV','anodeMaxV','above_ns']:
                        rec['delta_'+k]=alt[k]-obs[k]
                group.append(rec)
            rows.extend(group)
            print(name,tag,'low, high, sense mA, clamp mA, trip width ns',
                  np.round([min(d['minV'] for d in group)]+[max(d[k] for d in group)
                      for k in ['maxV','peakSense_mA','peakNeg_mA','above_ns']],4),flush=True)
            write(folder/'edges.csv',rows)
    assert len(rows)==200
    dif=max(abs(r.get('delta_'+k,0.)) for r in rows for k in ['maxV','minV','activeMaxV'])
    print('Charge %',max(r['balance_pct'] for r in rows),'step difference V',dif)
    print('Primary limit flags', {k:sum(r[k] for r in rows) for k in limits(rows[0])})
    assert dif<.02 and max(r['balance_pct'] for r in rows)<.25
    return rows


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--edges',action='store_true')
    args=cli.parse_args()
    if args.edges:
        edge_run()
    else:
        fixed()
