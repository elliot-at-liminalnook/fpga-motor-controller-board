"""Check the first two milliseconds separately from the settled comparison."""
import csv,math,sys
from pathlib import Path
from cases import check,ROOT

def compare(path):
    with Path(path).open() as f,(ROOT/'evidence/intersample.csv').open() as old:
        rows=list(csv.DictReader(f))
        recorded=list(csv.DictReader(old))
    check(len(rows)==len(recorded)==1728,'early coverage')
    for r,o in zip(rows,recorded,strict=True):
        check(all(r[k]==v for k,v in o.items()),'settled trajectory')
        peak,mean,a,b=map(float,(r[k] for k in
                           ('early_peak_A','largest_mean_A','first_ms_A','second_ms_A')))
        check(1<=int(r['peak_cycle'])<=40 and all(map(math.isfinite,(peak,mean,a,b)))
              and max(abs(a),abs(b))<=mean<=peak,'step window')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('profile transition trials early_peak_A peak_cycle axis angle L_ratio command_A settled_peak_A first_ms_pass second_ms_pass'.split())
    for p in ('P','H'):
        g=[r for r in rows if r['profile']==p]
        for i,name in enumerate(('start','reverse','return')):
            cases=[r for j,r in enumerate(g) if j//2%3==i]
            check(len(cases)==288 and all((float(r['command_A'])*(-1)**int(r['axis']))
                  ==(1,-1,0)[i]*(.005 if p=='P' else .05) for r in cases),'sequence')
            def passed(k):
                if i==2:return ''
                return sum(.8<=float(x[k])/float(x['command_A'])<=1.2 for x in cases)
            worst=max(cases,key=lambda x:float(x['early_peak_A']))
            w.writerow([p,name,len(cases),*(worst[k] for k in
                ('early_peak_A','peak_cycle','axis','angle','L_ratio','command_A')),
                max(float(x['cycle_peak_A']) for x in cases),
                passed('first_ms_A'),passed('second_ms_A')])

if __name__=='__main__':compare(sys.argv[1])
