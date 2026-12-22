"""Publish a local, self-contained controller review with measured provenance for every extract."""
from collections import defaultdict
from dataclasses import asdict
import argparse
import csv
import gzip
import json
import math
import re
from .records import DOCS, ROOT, EVIDENCE, check, digest, receipt, compare
from . import builder,damped_cost,price_drivers,merchants
from ..controller import profile as api,review

ASSETS=ROOT/'reve/review'
FILES=['index.html','ui.css','ui.js','trials.js','planner.js','readout.js','decision.js']
COSTS=('installed-costs','price_drivers-costs','damped_cost-costs')
EXTRA=ROOT/'reve/reference/needs.tsv'
INPUTS=[__file__,api.__file__,review.__file__,builder.__file__,review.PATH,EXTRA,
        *damped_cost.INPUTS,damped_cost.__file__,merchants.__file__]


def val(text):
    if not text:return None
    if text in ('True','False'):return text=='True'
    try:
        n=float(text)
    except ValueError:
        return text
    check(math.isfinite(n),'Bad number in chart')
    return int(n)if n.is_integer() else n


def brief(x,places=5):
    if isinstance(x,float):
        x=round(x,places)
        if x.is_integer():return int(x)
    return x


def meta(f):
    content=f.read_text()
    title=next((s[2:].strip()for s in content.splitlines() if s.startswith('# ')),f.stem)
    summary=next((s.strip()for s in content.splitlines()if (s.strip() and
              s[0].isalpha()) or s.startswith('**')),'')
    clean=lambda t:re.sub(r'[*`_]','',re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',t))
    return [f.stem,clean(title),clean(summary)[:195]]


def rows(path):
    source=gzip.open if path.suffix=='.gz'else open
    with source(path,'rt',encoding='utf-8',newline='')as stream:
        for record in csv.DictReader(stream):
            yield {k:val(t)for k,t in record.items()}


def take(row,fields):
    return {name:brief(row[name],6)for name in fields.split()}


class Extract:
    def __init__(self):
        self.used=set()
        self.index={}
        self.totals={}
        for name in sorted(EVIDENCE.glob('*.json')):
            if name.stem=='atlas':continue
            obj=json.loads(name.read_text())
            for key,v in obj.get('outputs',{}).items() if isinstance(obj.get('outputs'),dict)else []:
                if key.startswith('reve/evidence/'):self.index[key]=name,v

    def table(self,stem):
        f=EVIDENCE/(stem+'.csv')
        if not f.exists():f=f.with_suffix('.csv.gz')
        self.used.add(f)
        k=f.relative_to(ROOT).as_posix()
        check(k in self.index,'No record for '+k)
        doc,hash_value=self.index[k]
        check(hash_value==digest(f),'Stale table '+k)
        self.used.add(doc)
        return rows(f)

    def trim(self,stem,keys='',predicate=lambda u:True):
        selected=[take(u,keys)if keys else u for u in self.table(stem)if predicate(u)]
        self.totals[stem]=len(selected)
        return selected

    def history(self,stem,keys,fields,condition=lambda r:True,decimals=4):
        # Preserve irregular sample times. No interpolation or averages in this extraction.
        t=defaultdict(list)
        for row in self.table(stem):
            if not condition(row):continue
            key='_'.join(str(row[k])for k in keys.split())
            t[key].append([brief(row[f],decimals)for f in fields.split()])
        self.totals[stem]=sum(map(len,t.values()))
        for key,series in t.items():
            check(all(a[0]<b[0]for a,b in zip(series,series[1:])),(stem,key,'out of time order'))
        return t

    def planner(self):
        motors=review.catalog()
        sample={r['key']:r for r in self.table('builder-motors')}
        jobs=[]
        seen={(r['key'],r['job']):r for r in self.table('builder-jobs')}
        for key,v in motors.items():
            for task in api.TASKS:
                record=seen[key,task]
                u=api.review(v,builder.complete(task))
                check(u['permission']is None and record['permission']=='none' and u['state']==record['outcome'],
                        'Contradictory planning evidence')
                jobs.append(dict(key=key,task=task,requires=u['required'],loss=u['loss'],
                       issues=list(u['issues'].values()),local=u['work']))
        with review.PATH.open(encoding='utf-8')as stream:
            raw={u['key']:u for u in csv.DictReader(stream,delimiter='|')}
        # Unknown motors start without catalog ratings, fixtures or prior outcomes.
        proposals={}
        for drive in api.PORTS:
            templates={}
            for task in api.TASKS:
                u=api.review(api.Model('Unidentified motor',drive),builder.complete(task))
                check(u['permission']is None,'Unreviewed custom motor')
                templates[task]=dict(requires=u['required'],loss=u['loss'],warnings=u['issues'],local=u['work'])
            proposals[drive]=dict(port=api.PORTS[drive],jobs=templates)
        return dict(personal=proposals,motors={k:dict(**sample[k],raw=raw[k],model=asdict(m))for k,m in motors.items()},
               ports=api.PORT_TEXT,sensors=api.SENSORS,losses=api.LOSSES,tasks={k:asdict(v)for k,v in api.TASKS.items()},
               jobs=jobs,points=self.trim('builder-points'))

    def costs(self):
        data=[]
        names='design axes scenario task stage engine link assembled_drive used_drive sensing attachment connection support integration common host tools mechanism installed system system_total spare_modules repair_unit expected_service purchased_unit local_mass_g short unknown nonlibrary gate open'
        for k in COSTS:
            for row in self.table(k):
                check(row['gate']=='hold','Unreviewed release change')
                # The archive treats host as common infrastructure AND breaks it out.
                row['common']-=row['host']
                composed=sum(row[j]for j in 'assembled_drive sensing attachment connection support integration common'.split())
                check(abs(composed-row['installed'])<1.e-6 and
                      abs(row['system']-composed-row['host']-row['tools']-row['mechanism'])<1.e-6 and
                      abs(row['system_total']-row['system']*row['axes'])<1.e-5,'Double-counted installation')
                data.append([brief(row[f],5)for f in names.split()])
        # Preserve order quantity, quote and shortage per source across each baseline basket.
        cols='module group offer per_copy fitted order on_hand status missing unit billed consign'
        baskets=defaultdict(list)
        modules=defaultdict(list)
        for name in COSTS:
            for r in self.table(name.replace('-costs','-offers')):
                key=f"{r['design']}_{r['axes']}"
                check(r['scenario']=='basis','Offer variant missing in atlas')
                baskets[key].append([brief(r[k],6)for k in cols.split()])
            for r in self.table(name.replace('-costs','-modules')):
                key=f"{r['design']}_{r['axes']}"
                check(r['scenario']=='basis','Module variant missing in atlas')
                modules[key].append(take(r,'module requested built bare coverage total service allowance labor delivery pcb parts'))
                lines=[a for a in baskets[key]if a[0]==r['module']]
                check(abs(sum(x[-2]for x in lines)-r['parts'])<.001,'Supplier subtotal')
        check(len(baskets)==len(modules)==len(data)//15,'Basket coverage')
        return dict(fields=names.split(),rows=data,columns=cols.split(),baskets=baskets,modules=modules)

    def data(self):
        h=self.history
        tab=self.trim
        out=self.planner()
        out.update(
          # Only pre-recorded histories. The scorecards use the full lot.
          leg=h('leg_gain_fresh-signals','device case id',
                'frame body foot compression peak_load issued current peak measured body_rate voltage feeder',decimals=6),
          legs=tab('leg_gain_fresh-scores'),
          land=tab('leg_gain_fresh-cases',
              'device id case L spring peak_A status end_max_mm_s peak_frame ground clear impact stroke_mm stroke_pad_mm low high peak_rad_s copper_J returned_J alarm touch effort good'),
          flight=tab('flight-summary'),sole=tab('sole_held-scores',predicate=lambda x:x['lot']=='confirmation'),
          guard=h('land_check-signals','index change','frame read_um issued estimate reason match travel',
                  lambda r:r['frame']<=800 and ((r['index'] in (13368,13384) and r['change']=='normal')
                  or (r['index']==13360 and r['change'] in ('both','freeze'))),decimals=7),
          strip=tab('rack_fresh-summary'),support=tab('rack_budget_fresh-summary'),
          passive=tab('rack_stop-summary'),
          armScores=tab('reaction-cases','case mode event_H_A peak_N positive_window_mJ command_step_A post_drop_mm reported witness trip cut'),
          arm=h('reaction-signals','case mode',
                'ms normal_N hand_N proposed_A H_true_A E_true_A peak_A pending on',
                lambda u:u['case']in ('slow_36','air_shared_fake_2790_1','fast_24','sweep_rigid','wall_both_blind_2790_1')),
          grip=h('grip_late_confirmation-waves','pair model',
                 'ms height_mm speed_mm_s reading request left right peak_A frame_current alarm veto normal_left normal_right'),
          pads=tab('port_hand-scores'),port=tab('port-ranges'),
          rim=h('rim-signals','episode','tick deg rad Nm command active',lambda r:r['index']==8540),
          wheel=tab('rim-trials',predicate=lambda r:r['index']==8540),rimTotals=tab('rim-summary'),
          shaft=h('retimed-trace','policy','ms goal angle speed amps q torque',decimals=6),
          durations=tab('retimed-summary',predicate=lambda r:r['lot']=='confirmation'),
          power=h('confinement-signals','device gear fraction','tick set_A measure_A physical_A Nm volts clipped peak_A',
                  lambda u:u['speed']==24),
          motion=tab('confinement-cases','device gear speed fraction goal call mean relative truth_emf_q act_vq q clipped samples peak low high floor floor_rad_s',
                     lambda u:u['speed']==24 and u['device']in (12720,12726,12732)),
          speed=tab('confinement-summary'),over=tab('earlier-summary'),
          trips=tab('intake-scores',predicate=lambda u:u['lot']=='confirmation'),
          wires=tab('regions-all','topology axes g scenario log masters locations accepted state complete motion fits discarded',
            lambda u:u['scenario']in ('reserved','occupied','cascade','retry','loaded','two_lanes')),
          clocks=tab('array-spread'),records=tab('journal-runs'),
          split=tab('split-fit'),observer=tab('observer-fit'),schedule=tab('option-summary'),
          costs=self.costs(),
          parts=tab('offers','key channel maker name stock tiers url age package category warning checked'))
        for u in [*price_drivers.catalog().values(),damped_cost.offer()]:
            r=asdict(u)
            r.update(tiers=merchants.prices(u.tiers),checked='page bytes'if u.age=='public page'else'indexed or manual')
            out['parts'].append(r)
        keys={r['key']for r in out['parts']}
        check(len(keys)==len(out['parts']) and all(x[2]in keys
              for b in out['costs']['baskets'].values()for x in b),'Inconsistent component snapshot')
        check(all(r['url'].startswith('https://')for r in out['parts']),'Listing URL')
        with EXTRA.open(encoding='utf-8')as stream:out['needs']=list(csv.DictReader(stream,delimiter='\t'))
        drives=ROOT/'reve/reference/drives.csv'
        with drives.open(encoding='utf-8')as stream:
            out['drives']=[{k:val(v)for k,v in row.items()}for row in csv.DictReader(stream)]
        self.used.add(drives)
        docs=sorted(DOCS.glob('*.md'))
        self.used.update(docs)
        out['docs']=[meta(x)for x in docs]
        out['links']=sorted([path.name for path in self.used if path.parent==EVIDENCE])
        return out


def payload(d):
    return json.dumps(d,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c')


def html(files,data):
    template,css,*js=[f.read_text()for f in files]
    for key,value in [('STYLE',css),('SCRIPT','\n'.join(js)),('DATA',payload(data))]:
        marker=f'<!-- {key} -->'
        check(template.count(marker)==1,marker)
        template=template.replace(marker,value)
    return template


def run(record=False):
    files=[ASSETS/f for f in FILES]
    output=DOCS/'index.html'
    extract=Extract()
    data=extract.data()
    page=html(files,data)
    compare(output,page,record)
    summary=dict(bytes=len(page.encode()),tables=extract.totals,documents=len(data['docs']),
          motors=len(data['motors']),comparisons=len(data['costs']['rows']))
    receipt('atlas',[*INPUTS,*files,*extract.used],summary,record,[output])
    print('Revision E review',summary['bytes'],'bytes',summary['documents'],'documents')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
