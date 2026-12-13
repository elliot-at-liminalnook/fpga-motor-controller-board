"""Paired acquisition comparison for the 48 V locked H motor."""
from cases import ROOT,check
from pathlib import Path
import csv,sys,math

def evaluate(path):
    with Path(path).open() as f,(ROOT/'evidence/intersample.csv').open() as g:
        wide=list(csv.DictReader(f))
        base=[r for r in csv.DictReader(g) if r['profile']=='H']
    check(len(wide)==len(base)==864,'coverage')
    for a,b in zip(wide,base,strict=True):
        check(all(a[k]==b[k] for k in list(b)[:7]),'matched case')
        check(all(math.isfinite(float(v)) for k,v in a.items() if k!='profile'),'finite')
        check(float(a['peak_A'])<=float(a['cycle_peak_A']) and
              abs(float(a['cycle_mean_A']))<=float(a['cycle_rms_A'])<=float(a['cycle_peak_A']),'bounds')
    for name,rows in [('ideal80',base),('candidate165',wide)]:
        active=[r for r in rows if float(r['command_A'])]
        rest=[r for r in rows if not float(r['command_A'])]
        def score(k):return sum(.8<=float(r[k])/float(r['command_A'])<=1.2 for r in active)
        print(name,score('mean_A'),score('cycle_mean_A'),
              max(float(r['cycle_peak_A']) for r in active),max(float(r['cycle_peak_A']) for r in rest))
if __name__=='__main__':evaluate(sys.argv[1])
