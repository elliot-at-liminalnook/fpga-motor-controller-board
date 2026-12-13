"""Preserve aborted runs. Add independent checks at smaller time steps."""
import csv,subprocess,sys
from pathlib import Path
from stress import CONFIGS,TESTS,FIELDS,trial,check,audit

def refine(src,out):
    print(audit(src))
    with Path(src).open() as f: rows=list(csv.DictReader(f))
    with Path(out).open('w') as f:
        writer=csv.DictWriter(f,lineterminator='\n',fieldnames=list(rows[0]))
        writer.writeheader()
        for name,rl,idx,net in CONFIGS:
            for event in TESTS:
                group=[r for r in rows if r['config']==name and r['event']==event[0]]
                if not group or group[0]['status']!='unresolved':continue
                attempts=[]
                for method in ['trap','gear']:
                    for step in [.075,.0375]:
                        try: x=trial(rl,*event,idx,30,net,step*1e-9,method)
                        except (RuntimeError,subprocess.TimeoutExpired,AssertionError,ValueError) as exc:
                            print(name,event[0],method,step,'abort',repr(exc),flush=True)
                            x={}
                        attempts.append((method,step,x))
                ok=[x for _,_,x in attempts if x]
                dv=de=0
                if ok:
                    def spread(k):return max(x[k] for x in ok)-min(x[k] for x in ok)
                    dv=max(map(spread,FIELDS[:4]))
                    de=max(map(spread,FIELDS[4:6]))
                success=len(ok)==4 and dv<=.2 and de<=2 and max(max(x['flux_error'],x['charge_error']) for x in ok)<=.005
                status='unresolved' if not success else ('limit' if any(max(x['peak_high_V'],x['peak_low_V'])>=float(group[0]['rating']) or abs(x['gate_end_V'])>=.5 for x in ok) else 'screen')
                for m,h,x in attempts:
                    writer.writerow(dict(config=name,device=group[0]['device'],event=event[0],method=m,step_ns=h,
                                         rating=group[0]['rating'],dv=dv,de=de,status=status,**x))
                f.flush()
                print(name,event[0],status,flush=True)
if __name__=='__main__':refine(*sys.argv[1:])
