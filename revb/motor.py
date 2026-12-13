"""Locked-rotor H sensitivity, identical control and fixed 39 mOhm resistance."""
import csv,sys,math
from pathlib import Path
from itertools import product
from cases import ROOT,check

def run(path,tuned=False):
    with Path(path).open() as f:rows=list(csv.DictReader(f))
    with (ROOT/'evidence/intersample.csv').open() as f:
        base=[x for x in csv.DictReader(f) if x['profile']=='H']
    order=lambda r:(r["L_ratio"],r["angle"],r["axis"],r["command_A"])
    replay=[r for r in rows if r["bus_V"]=="48" and r["L_ratio"] in (".8","1","1.2")]
    if tuned:
        base=[r for r in base if r['L_ratio']=='1']
        replay=[r for r in replay if r['L_ratio']=='1']
    for a,b in zip(sorted(base,key=order),sorted(replay,key=order),strict=True):
        check(all(a[k]==b[k] for k in a),'nominal replay')
    check(len(rows)==8064,'grid size')
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('bus_V,L_uH,epoch_pass,full_pass,peak_mA,worst_rms_mA,release_peak_mA'.split(','))
    for v,L in product([48,50.4,36,24],[.8,1,1.2,1.5,2,3,4]):
        g=[r for r in rows if float(r['bus_V'])==v and float(r['L_ratio'])==L]
        keys={(float(r['angle']),int(r['axis']),float(r['command_A'])) for r in g}
        check(keys==set(product([i/4 for i in range(48)],(0,1),(-.05,0.,.05))),'coverage')
        active=[r for r in g if float(r['command_A'])]
        rest=[r for r in g if not float(r['command_A'])]
        for r in g:
            check(all(math.isfinite(float(x)) for k,x in r.items() if k!='profile'),'finite')
            check(abs(float(r['cycle_mean_A']))<=float(r['cycle_rms_A'])<=float(r['cycle_peak_A'])
                and float(r['cycle_peak_A'])>=float(r['peak_A']),'statistics')
        def score(key):
            return sum(.8<=float(r[key])/float(r['command_A'])<=1.2 for r in active)
        def high(key,group=active):return round(1000*max(float(r[key]) for r in group),6)
        out.writerow([v,16*L,score('mean_A'),score('cycle_mean_A'),high('cycle_peak_A'),
                      high('cycle_rms_A'),high('cycle_peak_A',rest)])

if __name__=='__main__':run(sys.argv[1])
