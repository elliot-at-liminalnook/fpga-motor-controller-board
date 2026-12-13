"""Compare fixed-epoch samples against all clock updates in the same plant run."""
import csv,json,sys,math
from pathlib import Path
from cases import ROOT,check

def evaluate(path):
    with Path(path).open() as f,(ROOT/'evidence/compensate.csv').open() as old:
        current=list(csv.DictReader(f))
        baseline=list(csv.DictReader(old))
    check(len(current)==len(baseline)==1728,'incomplete plant run')
    for row,prior in zip(current,baseline,strict=True):
        check(all(row[k]==v for k,v in prior.items()),('sampled result changed',prior))
        mean,rms,peak,phase,sampled=map(float,(row[k] for k in
            ('cycle_mean_A','cycle_rms_A','cycle_peak_A','phase_peak_A','peak_A')))
        check(all(map(math.isfinite,(mean,rms,peak,phase,sampled))),'finite')
        check(abs(mean)<=rms<=peak and sampled<=peak and phase>=0,'cycle bounds')
    results={}
    for name in ('P','H'):
        group=[r for r in current if r['profile']==name]
        active=[r for r in group if float(r['command_A'])]
        rest=[r for r in group if not float(r['command_A'])]
        check(len(active)==576 and len(rest)==288,name)
        def passed(key):
            return sum(.8<=float(r[key])/float(r['command_A'])<=1.2 for r in active)
        results[name]=dict(sampled_pass=passed('mean_A'),cycle_pass=passed('cycle_mean_A'),
            worst_command=max(active,key=lambda r:float(r['cycle_peak_A'])),
            worst_zero=max(rest,key=lambda r:float(r['cycle_peak_A'])),
            worst_phase_A=max(float(r['phase_peak_A']) for r in group),
            worst_mean_difference_A=max(abs(float(r['mean_A'])-float(r['cycle_mean_A'])) for r in active))
    return results

if __name__=='__main__':
    print(json.dumps(evaluate(sys.argv[1]),indent=2,sort_keys=True,allow_nan=False))
