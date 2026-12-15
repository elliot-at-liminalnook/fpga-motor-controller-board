"""Attribute the high-speed current bias to sampling held amplifier outputs."""
import argparse
from dataclasses import replace
from . import joined as j
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,rounded,save

# Same noise across models at the same speed and demand. Change only one
# amplifier behavior at a time, and test the quiet case independently.
TESTS={
  'base':{},
  'live':dict(mode=0),
  'short':dict(wait=800.),
  'long':dict(wait=1200.),
  'late':dict(rearm=4000.),
  'freeze':dict(mode=2),
  'quiet':dict(adc=0.,noise=0.,witness=0.),
}

def cases():
    for c,d in ((3,8),(5,9)):
        for speed in (2.,3.,3.25,3.5,3.75,4.,-4.):
            for kind in ('zero','work'):
                for label,args in TESTS.items():
                    t=j.setup('H',c,d,kind,speed,45.,label)
                    if kind=='work':t=replace(t,run=replace(t.run,request=15.))
                    yield j.Trial(replace(t,**args))
        for label in ('base','live','short','freeze'):
            for k in ('zero','work'):
                t=j.setup('H',c,d,k,4.,45.,'refine'+label)
                y=replace(t.run,steps=4,request=0. if k=='zero' else 15.)
                yield j.Trial(replace(t,run=y,**TESTS[label]))


def summary(rows):
    for n in (6,10):
        for label in TESTS:
            p=[r for r in rows if r['label'].startswith(label+'_') and r['groups']==n]
            need(len(p)==14,'Incomplete mechanism trial')
            reached=[r for r in p if r['grade']=='mean-in']
            def row(k):
                return next(r for r in p if '_'+k+'_4.0_' in r['label'])
            fail=[abs(r['speed_rad_s']) for r in p if r['grade']!='mean-in']
            yield rounded(dict(kHz=p[0]['carrier_kHz'],variant=label,misses=len(p)-len(reached),
                 slowest_miss_rad_s=min(fail) if fail else '',
                 zero_fast_A=row('zero')['mean_A'],seen_fast_A=row('zero')['observed_A'],
                 work_error_A=row('work')['error_A'],peak_held_A=row('zero')['hold_error_A'],
                 inside=row('zero')['during'],total=row('zero')['samples_total'],
                 ignored=row('zero')['skipped'],closely_spaced=row('zero')['closer_3us'],
                 low_slack=min(r['spare_busy'] for r in p)))


def verify(record=False):
    tests=list(cases())
    rows,info=j.execute(tests,'reach',recipe=('reach.py','joined.py'))
    results=list(summary(rows))
    print(tab(results),flush=True)
    by={r['case']:r for r in rows}
    drift=[]
    for r in rows:
        if 'refine' not in r['label']:continue
        ref=by[r['case'].replace('refine','')]
        drift.append(rounded(dict(case=ref['case'],base=ref['grade'],fine=r['grade'],
                     change_mA=(r['mean_A']-ref['mean_A'])*1000.,
                     peak_A=r['peak_A']-ref['peak_A'],inside=r['during']-ref['during'])))
    print(tab(drift),flush=True)
    need(len(drift)==16 and len(rows)==212,'Reach coverage')
    need(all(r['base']==r['fine'] and abs(r['change_mA'])<16. and abs(r['peak_A'])<.005
             for r in drift),'High speed refinement changed grade')
    by_key={(r['kHz'],r['variant']):r for r in results}
    need(by_key[60,'base']['misses']==0 and by_key[60,'freeze']['misses']>0 and
         by_key[100,'base']['zero_fast_A']<-.29 and by_key[100,'quiet']['zero_fast_A']<-.29 and
         abs(by_key[100,'live']['zero_fast_A'])<.02 and by_key[100,'live']['misses']>0,
         'Reassess high-speed hold contribution')
    charts={'reach':rows,'reach-groups':results,'reach-steps':drift}
    info.update(reports={k:data_hash(tab(v).encode()) for k,v in charts.items()})
    for name,output in charts.items():save(EVIDENCE/(name+'.csv'),tab(output),record)
    save(EVIDENCE/'reach.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
