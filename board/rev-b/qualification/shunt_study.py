"""Combine distributed contacts with the existing phase and branch thresholds."""
import argparse
from collections import defaultdict
from dataclasses import asdict
import math
from pathlib import Path
import sys

from inventory import DESIGN,ROOT,BOARD,digest,table,write,rows
from part_evidence import LIVE,HERE,need,sets,read,verify_sha,index

sys.path.insert(0,str(DESIGN/'fields'))
from metal import Cache,CACHE,FOLDER,LEGS
from shunt_contact import one,trials,SHUNT,SAC
from metrology import limits

ALL=(*LEGS,'IN')
MPN='CSS2H-2512R-L500F'
TARGET=SHUNT*1000.
STEP=FOLDER/'dc/0.05/rails/branch-trip.csv'
SENSE=FOLDER/'dc/0.07/sense.csv'
SUMMARY='shunt'
TRIM='cold'
ALLOY=dict(maker='AIM Solder',document='REL22 high-reliability lead-free solder alloy',
           source='https://www.aimsolder.com/wp-content/uploads/rel22_lead_free_solder_alloy_tds.pdf',
           revision='PDF dated 2025-08-11. Table on p1, column SAC305.',
           sha256='02ea573da7172e8935b6c0bab8b2490bd888ea5f4b5a36d6fe18d7a280e9bf62',
           value_uOhm_m=.132,scope='Bulk material comparison. No in-situ resistivity or joint thickness supplied.')


def baseline(rev):
    samples=rows(SENSE)
    need(len(samples)==2*len(LEGS) and all(v['PCB']==rev and float(v['Mesh'])==.07 for v in samples),
         'Stale phase inputs')
    phase=index([v for v in samples if v['Case']=='upper'],'Leg')
    sets(phase,LEGS,'Phase inputs')
    source=[v for v in rows(STEP) if v['Comparator']=='LM2901BIPWR']
    need(len(source)==114 and all(d['PCB']==rev for d in source),'Check branch cases')
    inputs={k:(float(v['Positive_A']),float(v['Negative_A'])) for k,v in phase.items()}
    # Branch hot limits already include gain errors. The phase case is
    # nominal with the higher local return load from sense.py.
    inputs['IN']=min(float(v['PosMin_A']) for v in source),max(float(v['NegMax_A']) for v in source)
    return inputs


def combine(records,trip):
    a,b=records
    key=a['key']
    need((a['side'],b['side'])==(1,2) and all(a[k]==b[k] for k in ('key','ref','trial','h_mm','foil_C')),
          'Crossed shunt rows')
    pos,neg=trip
    need(pos>0. and neg<0.,'Reversed comparator limits')
    add=a['pickup_uOhm']+b['pickup_uOhm']
    effective=TARGET+add
    # A conservative lower bound for the branch threshold magnitude when
    # the original hot range already includes current-sensor tolerances.
    # If the added drop opposes the signal, use the larger denominator
    # resistance for the least favorable ratio instead.
    shift=math.copysign(limits(100.).shunt,add) if key=='IN' else 0.
    gain=1.+add/(TARGET*(1.-shift))
    if min(gain,effective)<=0.:
        raise ValueError('Wrong shunt direction')
    return dict(key=key,ref=a['ref'],mpn=MPN,path=b['path'] if key=='IN' else a['path'],
                trial=a['trial'],h_mm=a['h_mm'],foil_C=a['foil_C'],
                first_uOhm=a['pickup_uOhm'],second_uOhm=b['pickup_uOhm'],added_uOhm=add,
                effective_uOhm=effective,reading_error_pct=100*add/TARGET,
                apparent_at_60_A=60.*effective/TARGET,extra_at_60_mV=.06*add,
                joint_60_mW=.001*60.**2*(a['joint_uOhm']+b['joint_uOhm']),
                uniform_pair_uOhm=a['uniform_uOhm']+b['uniform_uOhm'],
                original_pos_A=pos,original_neg_A=neg,positive_A=pos/gain,negative_A=neg/gain,
                above_60_A=bool(min(pos,-neg)/gain>60.))


def compare(fine,prior):
    need(fine['h_mm']<prior['h_mm'],'No refinement')
    need(all(fine[k]==prior[k] for k in ('key','ref','path','trial')),'Unmatched refinement')
    return dict(mesh_change_uOhm=abs(fine['effective_uOhm']-prior['effective_uOhm']),
                mesh_change_A=max(abs(fine[i]-prior[i]) for i in ('positive_A','negative_A')),
                mesh_joint_mW=abs(fine['joint_60_mW']-prior['joint_60_mW']))


def report(dataset,trip,keys,steps):
    rows=[]
    for key in keys:
        take=[r for r in dataset if r['key']==key]
        groups=defaultdict(list)
        for p in take:
            groups[p['trial'],p['h_mm'],p['side']].append(p)
        for case in sorted({p['trial'] for p in take}):
            for h in steps:
                for a in groups[case,h,1]:
                    for b in groups[case,h,2]:
                        rows.append(combine((a,b),trip[key]))
    lookup={(q['key'],q['trial'],q['h_mm'],q['path']):q for q in rows}
    need(len(lookup)==len(rows),'Repeated terminal pair')
    summary=[]
    for q in rows:
        if q['h_mm']!=steps[-1]:
            continue
        key,trial,path=q['key'],q['trial'],q['path']
        reference_paths=[r for r in rows if r['key']==key and r['trial']==TRIM and r['h_mm']==steps[-1]]
        # Calibrate with the average of both leg feeds, or the far branch
        # pair. Never change the analog comparator in this sensitivity test.
        if key=='IN':
            reference_paths=[r for r in reference_paths if r['path']=='far']
        need(len(reference_paths)==(1 if key=='IN' else 2),'Missing calibration reference')
        scale=sum(v['effective_uOhm'] for v in reference_paths)/len(reference_paths)
        prev=lookup[key,trial,steps[-2],path]
        cur=dict(**q,**compare(q,prev),trim_uOhm=scale,
                 residual_60_A=60.*(q['effective_uOhm']/scale-1.))
        summary.append(cur)
    return rows,summary


def run(keys,steps,out,cases):
    rev=digest(BOARD)
    need(2<=len(steps) and all(x>y>0. for x,y in zip(steps,steps[1:])),'Use successively smaller meshes')
    need(len(set(keys))==len(keys) and set(keys)<=set(ALL),'Unknown leg')
    need(SAC==ALLOY['value_uOhm_m'],'Wrong SAC305 resistivity')
    data=read(LIVE/'board.json')
    ref_map={r['function'].split('.')[0]:r for r in data.values() if r['mpn']==MPN}
    sets(ALL,ref_map,'Shunt inventory')
    need(all(not p['dnp'] and p['value']=='0.5m 1%' for p in ref_map.values()),'Check shunt suffix and value')
    book=read(HERE/'maker-sources.json')['bourns_css2h-2512']
    verify_sha(ROOT/book['path'],book['sha256'])
    alloy=read(HERE/'maker-sources.json')['aim-rel22']
    need(alloy['url']==ALLOY['source'] and alloy['sha256']==ALLOY['sha256'],'Changed solder assumption')
    verify_sha(ROOT/alloy['path'],alloy['sha256'])
    for q in ref_map.values():
        pads=index(q['pads'],'pin')
        sets(pads,['1','2','3','4'],'Shunt pins')
        for pin in ['1','2']:
            p=pads[pin]
            need(p['shape']=='RECT' and p['xywh'][2:]==[1.8,3.4] and p['paste_margin_mm']==[0.,0.]
                 and p['mask_margin_mm']>=0. and {'F.Cu','F.Mask','F.Paste'}<=set(p['layers']),
                 'Contact model requires full openings')
        need(all(pads[i]['layers']==['F.Cu'] for i in ('3','4')),'Check sense solder openings')
    inputs=[HERE/'shunt_study.py',HERE/'maker-sources.json',ROOT/book['path'],ROOT/alloy['path'],LIVE/'board.json',SENSE,STEP,
            CACHE,*[DESIGN/'fields'/(n+'.py') for n in ('metal','loads','sheets','mesh','shunt_contact',
                'sense','metrology','trip_study')]]
    initial={str(p.relative_to(ROOT)):digest(p) for p in inputs}
    trips=baseline(rev)
    c=Cache()
    contacts=[]
    for key in keys:
        for h in steps:
            for n in (1,2):
                block=one(c,key,n,h,cases)
                need(all(t['ref']==ref_map[key]['ref'] for t in block),'Wrong shunt contact')
                contacts.extend(block)
    rows,summary=report(contacts,trips,keys,steps)
    need(len(summary)==len(cases)*sum(4 if k=='IN' else 2 for k in keys),'Missing current paths')
    need(digest(BOARD)==rev and all(digest(ROOT/k)==v for k,v in initial.items()),'Shunt inputs changed')
    changes={f:max(v[f] for v in summary) for f in ('mesh_change_uOhm','mesh_change_A','mesh_joint_mW')}
    defects=sum(not q['above_60_A'] for q in summary)
    print('Paired',len(summary),'changes',changes,'at or below 60 A',defects)
    for k in keys:
        group=[t for t in summary if t['key']==k]
        span=lambda f:[round(fun(v[f] for v in group),6) for fun in (min,max)]
        print(k,'added µΩ',span('added_uOhm'),'positive A',span('positive_A'),'calibration A',span('residual_60_A'))
    bundle={'shunt-contacts.csv':contacts,'shunt-cases.csv':rows,'shunt-gain.csv':summary}
    out.mkdir(parents=True,exist_ok=True)
    for name,tbl in bundle.items():
        table(out/name,tbl)
    # A 1 µΩ numerical uncertainty consumes 0.2% of a 500 µΩ shunt.
    # Keep unconverged trials recorded and distinct from product ratings.
    stable=bool(changes['mesh_change_uOhm']<=1. and changes['mesh_change_A']<=.20)
    write(out/'shunt.json',dict(board_sha256=rev,inputs=initial,files={f:digest(out/f) for f in bundle},
         alloy=ALLOY,assumptions=[asdict(p) for p in cases],meshes=steps,changes=changes,refinement_ok=stable,
         paths_per_trial=len(summary)//len(cases),trip_alerts=defects,
         scope='Ideal metal at each flat terminal, distributed joint, static board conduction. No package spreading, fillet or dynamic effects.'))
    if not stable:
        raise ValueError('Refine the distributed contact calculation')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--legs',nargs='+',choices=ALL,default=ALL)
    p.add_argument('--h',nargs='+',type=float,default=[.10,.05])
    p.add_argument('--out',type=Path)
    p.add_argument('--quick',action='store_true')
    a=p.parse_args()
    if not a.out and (tuple(a.legs)!=ALL or a.quick):
        p.error('Use --out folder for a partial study')
    run(a.legs,a.h,a.out or LIVE,trials()[:2] if a.quick else trials())
