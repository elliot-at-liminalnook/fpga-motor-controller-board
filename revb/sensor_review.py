"""Summarize seed 2 across all current paired fixtures, including failed calibration."""
from pathlib import Path
import sys,json
from cases import check

def report(base):
    out={}
    status=[]
    for variant in ('default','loaded','wide','combined','correction'):
        d=base/variant
        folder=d/'wide-placement' if variant in ('wide','combined') else d
        out[variant]={}
        for i in ((0,1) if variant in ('default','correction') else (1,)):
            axis='PH'[i]
            text=(folder/f'route{i}.log').read_text()
            check('Program finished normally' in text,'incomplete route')
            raw=json.loads((folder/f'timing{i}.json').read_text())
            clock,=raw['fmax'].values()
            count=sum(x['type']=='routing' for p in raw['critical_paths'] for x in p['path'])
            error=(d/f'check{i}.log').read_text()
            if error:
                check(error.strip().endswith('AssertionError: wire calibration') and count<10,
                      'unclassified check failure')
                facts=dict(achieved_MHz=clock['achieved'],calibrated_routes=count,
                           warnings=[x for x in text.splitlines() if x.startswith('Warning:')])
                result='fail'
            else:
                facts=json.loads((d/f'result{i}.json').read_text())[axis]
                check(facts['calibrated_routes']==count and facts['achieved_MHz']==clock['achieved'],
                      'summary cross-check')
                result='pass'
            status.append(f'{variant} {i} {result}')
            out[variant][axis]=dict(result=result,**facts)
    check(status==(base/'status').read_text().splitlines(),'incomplete checks')
    return out

if __name__=='__main__':print(json.dumps(report(Path(sys.argv[1])),indent=2))
