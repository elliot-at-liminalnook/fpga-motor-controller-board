"""Offline mixed-method switching comparison using the immutable A charge models."""
from cases import check,ROOT
from pathlib import Path
import csv,sys,subprocess
sys.path.insert(0,str(ROOT.parent/'sim/02_gate_drive'))
from rail_damping import trial,models

A=(.2,1.911160853552701,28.819640658693334)
TESTS=[('normal',50.4,30,.55,.1),('peak',50.4,60,.55,.1),
       ('raised',60.3,60,.55,.1),('short',60.3,0,.55,.12),
       ('light',50.4,5,.55,.1),('fast',60.3,60,.66,.12),('slow',60.3,60,.44,.08)]
CONFIGS=[('A',A,0,(0,0,0)),('local',A,0,(470,.22,4)),
         ('tight',(.2,1,10),1,(220,.33,3)),('mount',(.2,1.5,18),3,(110,.33,7)),
         ('maxC',(.2,1.5,18),2,(110,.33,7))]
FIELDS=['peak_high_V','peak_low_V','peak_rail_V','off_gate_V','channel_uJ','resistor_uJ',
        'local_A','gate_end_V','load_peak_A','high_ns','flux_error','charge_error']

def sweep(path):
    with Path(path).open('w') as f:
        writer=csv.DictWriter(f,fieldnames=['config','device','event','method','step_ns','rating','dv','de','status']+FIELDS)
        writer.writeheader()
        for name,rl,idx,net in CONFIGS:
            model,rating,_=list(models())[idx]
            for event in TESTS[:4] if name=='A' else TESTS:
                results=[]
                errors=[]
                for method,h in [('trap',.2),('trap',.1),('gear',.1)]:
                    try:
                        x=trial(rl,*event,idx,30,net,h*1e-9,method)
                        results.append((method,h,x))
                    except (RuntimeError,subprocess.TimeoutExpired,AssertionError,ValueError) as exc:
                        errors.append((method,h,str(exc)))
                dv=de=0
                if results:
                    base=results[1 if len(results)>1 else 0][2]
                    dv=max(abs(x[k]-base[k]) for _,_,x in results for k in FIELDS[:4])
                    de=max(abs(x[k]-base[k]) for _,_,x in results for k in FIELDS[4:6])
                ok=not errors and dv<=.2 and de<=2 and all(max(x['flux_error'],x['charge_error'])<=.005 for _,_,x in results)
                status='unresolved' if not ok else ('limit' if any(max(x['peak_high_V'],x['peak_low_V'])>=rating or abs(x['gate_end_V'])>=.5 for _,_,x in results) else 'screen')
                for m,h,x in results+[(m,h,{}) for m,h,_ in errors]:
                    writer.writerow(dict(config=name,device=model,event=event[0],method=m,step_ns=h,rating=rating,dv=dv,de=de,status=status,**x))
                f.flush()
                print(name,event[0],status,round(dv,4),round(de,4),errors,flush=True)
    audit(path)

def audit(path):
    with Path(path).open() as f:rows=list(csv.DictReader(f))
    check(len(rows)==96,'coverage')
    for event,target in zip(TESTS,[141.35,148.63,171.03,118.26]):
        x=next(r for r in rows if r['config']=='A' and r['event']==event[0] and r['method']=='trap' and r['step_ns']=='0.1')
        check(abs(max(float(x[k]) for k in FIELDS[:2])-target)<.2,event)
    return {c: {k:sum(x['config']==c and x['status']==k for x in rows)//3 for k in ('limit','screen','unresolved')} for c,*_ in CONFIGS}

if __name__=='__main__':sweep(sys.argv[1])
