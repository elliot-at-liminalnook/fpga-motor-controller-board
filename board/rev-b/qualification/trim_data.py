"""Replay each intact shunt geometry at fixed board temperatures.

Use the independent 60 °C grid as a held-out point. Reuse the original
100 °C and reference 20 °C values only after checking all solver inputs.
"""
from dataclasses import asdict,replace

from inventory import BOARD,ROOT,digest,rows,table,write
from part_evidence import HERE,LIVE,need,read,verify_sha,sets
from shunt_study import ALL,combine
from shunt_contact import trials,one
from metal import Cache

PHASES=tuple(k for k in ALL if k!='IN')
TEMP=(20.,60.,100.)
PATHS=('lower','upper')
STEPS=(.10,.05)


def geometries():
    return [p for p in trials() if not p.remove and p.label!='cold']


def points(cache,leg,raw):
    values={}
    for src in raw:
        if src['key']!=leg or src['trial'].startswith('lost_'):
            continue
        geom='reference' if src['trial']=='cold' else src['trial']
        k=geom,float(src['foil_C']),float(src['h_mm']),src['path']
        need(k not in values,'Duplicate source condition')
        values[k]=float(src['added_uOhm'])
    for h in STEPS:
        for temp in TEMP[:2]:
            tests=[replace(p,copper_C=temp) for p in geometries() if (p.label,temp,h,'upper') not in values]
            a,b=[one(cache,leg,n,h,tests) for n in (1,2)]
            for y in b:
                for x in a:
                    if x['trial']!=y['trial']:
                        continue
                    q=combine((x,y),(68.,-68.))
                    k=q['trial'],temp,h,q['path']
                    need(k not in values,'Duplicate solve')
                    values[k]=q['added_uOhm']
    expected={(p.label,t,h,a) for p in geometries() for t in TEMP for h in STEPS for a in PATHS}
    sets(values,expected,'Full thermal paths for '+leg)
    result=[]
    for label,t,h,path in sorted(values):
        if h==STEPS[-1]:
            coarse=values[label,t,STEPS[0],path]
            fine=values[label,t,h,path]
            need(coarse>0. and fine>0.,'Reversed electrode term')
            result.append(dict(leg=leg,geometry=label,temperature_C=t,path=path,coarse_uOhm=coarse,
                               fine_uOhm=fine,difference_uOhm=abs(fine-coarse)))
    return result


def run():
    rev=digest(BOARD)
    metadata=read(LIVE/'shunt.json')
    need(rev==metadata['board_sha256'] and metadata['refinement_ok'] and
         metadata['assumptions']==[asdict(p) for p in trials()] and tuple(metadata['meshes'])==STEPS,
         'Check source grids and contacts')
    for rel,sha in metadata['inputs'].items():
        verify_sha(ROOT/rel,sha)
    old=LIVE/'shunt-cases.csv'
    verify_sha(old,metadata['files'][old.name])
    inputs={str(p.relative_to(ROOT)):digest(p) for p in [HERE/'trim_data.py',old,LIVE/'shunt.json']}
    raw=rows(old)
    result=[]
    c=Cache()
    for leg in PHASES:
        result.extend(points(c,leg,raw))
    need(len(result)==324,'Missing held-out temperatures')
    high=max(v['difference_uOhm'] for v in result)
    need(rev==digest(BOARD),'Check board revision')
    dst=LIVE/'trim-temperature.csv'
    table(dst,result)
    write(LIVE/'trim-temperature.json',dict(board_sha256=rev,inputs=inputs,files={dst.name:digest(dst)},
        max_change_uOhm=high,meshes_mm=STEPS,temperatures_C=TEMP,geometries=[g.label for g in geometries()],
        scope='Same intact contact at three foil temperatures. No junction spreading, aging, fillets or solder temperature coefficient.'))
    print('Temperature replay',len(result),'points. Largest mesh shift in µΩ',high)
    need(high<=1.,'Refine contact regions')


if __name__=='__main__':
    run()
