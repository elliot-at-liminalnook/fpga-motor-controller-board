"""Challenge edge maps with DC solutions, time resolution and a second solver."""
from dataclasses import asdict,replace
from collections import defaultdict,Counter
from functools import lru_cache
import argparse
import json
import math
import re
import numpy as np
from . import edge_map as em,gate_result as result,driven as d,gate_choices as gc,transistor
from .held import HERE,WORK,EVIDENCE,digest,data_hash,need,canonical
from .baseline import save,tab,rounded

LIMIT={'drain_V':.25,'pin_min_V':.01,'gmax_V':.01,'gmin_V':.01,'shared_peak_A':.15,
       'bridge_uJ':.04,'up_ns':.08,'down_ns':.08,'mean_60k_mV':.35,'hb_max_V':.25,'half_ns_V_ns':.5}
WATCH=('drain_V','pin_min_V','gmax_V','shared_peak_A','hb_max_V','hb_min_V','bridge_uJ','mean_60k_mV')


@lru_cache(maxsize=1500)
def reference(t):
    # DC channel under its nominal gate bias. A passive lower switch
    # carries the negative of the outgoing phase current.
    m=d.device(t.temp)
    lo=transistor.dc(m,-t.current,t.lower)[0]
    hi=t.rail-t.current*t.series-transistor.dc(m,t.current,t.boost)[0]
    return lo,hi


class Guess(d.Driven):
    """Improve only the .nodeset guesses, never force the DC solution."""

    def body(self):
        deck=super().body()
        bottom,top=reference(self)
        i=self.current
        sw=bottom if self.up else top
        h=sw+(0. if self.up else self.boost)
        parts=d.device(self.temp).passives
        rail=self.rail if self.up else self.rail-i*self.series
        hints=dict(sw=sw,sh=sw,ihg=h,gh=h,hout=h,hpin=h,
             ihd=rail-(0. if self.up else i*parts['rd']),
             ihs=sw+(0. if self.up else i*parts['rs']),
             ild=sw+(i*parts['rd'] if self.up else 0.),
             ils=-i*parts['rs'] if self.up else 0.)
        for name,v in hints.items():
            deck,n=re.subn(r'V\('+name+r'\)=[^\s]+',f'V({name})={v:.13g}',deck)
            need(n==1,'Initial hint '+name)
        return deck


class Refined(em.Mode):
    def task(self,i):
        return Guess(**asdict(super().task(i)))


def with_hint(m):
    return Refined(**{**vars(m)})


def choose(rows):
    items=defaultdict(list)
    for j,r in enumerate(rows):
        if r['quality']:items[j].append(r['quality'])
        if abs(r['drain_V']-100.)<.25 or abs(r['pin_min_V']+.5)<.01:
            items[j].append('boundary')
        if 'slope' in r['warnings'] or r['slope_V_ns']>3.*r['half_ns_V_ns']:
            items[j].append('slope')
    for group in (em.THERMAL,('cold','faster','cold8','shorter','better_feed'),('cold60','slower')):
        group_ids=[j for j,r in enumerate(rows) if r['profile'] in group]
        for k in (*WATCH,'half_ns_V_ns'):
            op=min if k in ('pin_min_V','hb_min_V') else max
            items[op(group_ids,key=lambda j:rows[j][k])].append(k)
    for mode in em.modes():
        # Include an ordinary drive and a low-current event for each family.
        for amp in ((-30.,3.) if mode.name in em.THERMAL else (0.,)):
            j,=[j for j,r in enumerate(rows) if r['current']==amp and r['profile']==mode.name]
            items[j].append('control')
    return items


def validate(g):
    inputs=list(em.workload())
    need(len(g)==len(inputs),'Missing point')
    for x,(m,i) in zip(g,inputs):
        task=m.task(i)
        need((m.name,i)==(x['profile'],x['current']),'Edge identity')
        for k,v in asdict(task).items():
            if k in ('up','after'):continue
            same=(v==x[k] if isinstance(v,str) else math.isclose(v,x[k],rel_tol=1.e-7))
            need(same,'Changed mode '+k)
        need(gc.quality(x)==x['quality'] and x['after']==360.,'Solver screen')
        before,after=reference(task)
        yield rounded(dict(profile=m.name,current=i,guessed_lower_V=before,guessed_upper_V=after,
                           lower_error_mV=(x['bottom_V']-before)*1.e3,
                           upper_error_mV=(x['top_V']-after)*1.e3))


def inspect_warnings(m,amp,original):
    labels=[]
    for side in (True,False):
        task=replace(m.task(amp),up=side,after=360.)
        _,meta=d.run(task)
        need(original['up_hash' if side else 'down_hash']==meta['sha256'],'Different input deck')
        for message in meta['warnings']:
            regular=' '.join(message.split()).strip()
            labels.append(('up ' if side else 'down ')+regular)
    return labels


def assess(row,updates):
    checks={}
    problems=[]
    for k,limit in LIMIT.items():
        if len(updates)!=4:
            fine=spread=coarse=''
        else:
            a,b,x,y=updates
            fine=b[k]
            spread=max(abs(b[k]-a[k]),abs(y[k]-x[k]),abs(b[k]-y[k]))
            coarse=abs(fine-row[k])
            if spread>=limit:problems.append(k)
        checks['fine_'+k]=fine
        checks['delta_'+k]=spread
        checks['original_'+k]=coarse
    if len(updates)!=4 or any(v['quality'] for v in updates):problems.append('solver')
    if any((v['warnings'],v['over_1A'])!=(row['warnings'],row['over_1A']) for v in updates):
        problems.append('device screen')
    return checks,' '.join(problems)


def compare(rows):
    chosen=choose(rows)
    jobs=list(em.workload())
    detailed=[]
    review=[]
    failed=[]
    notes=[]
    best=rows.copy()
    for iteration,(j,reasons) in enumerate(sorted(chosen.items())):
        mode,amp=jobs[j]
        r=rows[j]
        if r['warning_count']:
            try:
                labels=inspect_warnings(mode,amp,r)
                for mark in labels:notes.append(dict(index=j,message=mark))
                if len(labels)!=r['warning_count']:notes.append(dict(index=j,message='warning count changed'))
            except ValueError as e:
                notes.append(dict(index=j,message='failed to reproduce '+type(e).__name__))
        updates=[]
        for method in ('ngspice','xyce'):
            for ps in (25.,12.5):
                try:
                    trial,paths=em.capture(with_hint(mode),amp,ps=ps,solver=method,tail=440.)
                    detailed.append(dict(index=j,**trial))
                    updates.append(trial)
                except (ValueError,RuntimeError) as e:
                    failure=dict(index=j,solver=method,step_ps=ps,error=type(e).__name__)
                    print(failure,str(e)[-140:],flush=True)
                    failed.append(failure)
        checks,disagreement=assess(r,updates)
        if not disagreement:best[j]=updates[1]
        review.append(rounded(dict(index=j,name=mode.name,current=amp,reason=' '.join(reasons),
                               original=r['quality'],review=disagreement,**checks)))
        print(f'{iteration+1}/{len(chosen)}',j,mode.name,amp,disagreement or 'agree',
              [q['quality'] for q in updates if q['quality']],flush=True)
        if notes:(WORK/'edge-warnings.csv').write_text(tab(notes))
        (WORK/'edge-review.csv').write_text(tab(review))
        if detailed:(WORK/'edge-fine.csv').write_text(tab(detailed))
    return detailed,review,failed,notes,best


def verify(record=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP map comparison')
        return
    f=EVIDENCE/'edge-map.json'
    doc=json.loads(f.read_text())
    need(not doc['missed'] and doc['sha256']==digest(EVIDENCE/'edge-map.csv'),'Unverified map input')
    raw=result.read('edge-map')
    dc=list(validate(raw))
    print('Largest DC difference mV',max(abs(z[k]) for z in dc for k in ('lower_error_mV','upper_error_mV')),flush=True)
    fine,review,failed,notes,best=compare(raw)
    unresolved=[r['index'] for r in review if r['review']]
    need(len(fine)+len(failed)==4*len(review),'Lost comparison')
    files={'edge-dc':dc,'edge-compare':review,'edge-refined':fine}
    if notes:files['edge-warnings']=notes
    meta=em.gate_grid.info()
    meta.update(software_map=digest(HERE/'edge_map.py'),comparison=digest(HERE/'edge_check.py'),
                data_source=digest(f),limits=LIMIT,failed=failed,unresolved=unresolved,
                hashes={k:data_hash(tab(v).encode()) for k,v in files.items()})
    print('Unresolved',unresolved,flush=True)
    for k,values in files.items():save(EVIDENCE/(k+'.csv'),tab(values),record)
    save(EVIDENCE/'edge-check.json',canonical(meta),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    a=p.parse_args()
    verify(a.record,a.local)
