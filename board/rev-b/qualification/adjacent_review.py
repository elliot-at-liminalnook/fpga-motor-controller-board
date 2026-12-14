"""Tie opposing-net geometry to the mounted instance, including the held ZIP."""
from collections import Counter,defaultdict
import math

from adjacent import TRIAL
from adjacent_other import JACK,SHUNT
from adjacent_pose import PHY,DDA,BUCK,DWN,TVS,ADC,pose
from part_evidence import rows,need,sets,read


def bind(board,base,other):
    cases={r for r,p in board.items() if p['mpn'] and p['mpn'] not in ('WIRE_6MM2','TEST_PAD') and not p['board_only']}
    byref=defaultdict(dict)
    for row in base+other:
        ref,trial,pin=row['ref'],row['trial'],row['pin']
        p=board[ref]
        need(row['mpn']==p['mpn'] and trial in TRIAL,'Unexpected adjacent row')
        key=trial,pin
        need(key not in byref[ref],'Repeated physical terminal')
        byref[ref][key]=row
        endpoints={('SH1' if t['xywh'][1]<0 else 'SH2') if t['pin']=='SH' else t['pin']:t['net']
                   for t in p['pads'] if t['pin']}
        gap=float(row['gap_mm'])
        need(math.isfinite(gap) and row['flag']==str(gap<=1.e-9) and int(row['targets'])>0 and
             row['layer'] in ('paste','copper') and endpoints[pin]==row['net'] and
             endpoints[row['other_pin']]==row['other_net'] and row['net']!=row['other_net'],
             'Terminal attribution '+ref+'.'+pin)
    sets(byref,cases,'Mixed geometry cases')
    groups={}
    for ref,items in byref.items():
        p=board[ref]
        pins=Counter('SH1' if t['pin']=='SH' and t['xywh'][1]<0 else 'SH2' if t['pin']=='SH' else t['pin']
                   for t in p['pads'] if t['pin'])
        for name in TRIAL:
            observed=Counter()
            for (trial,pin),r in items.items():
                if trial==name:
                    used=r.get('includes',pin).split()
                    need(used==([pin,str(int(pin)+2)] if p['mpn']==SHUNT else [pin]),'Kelvin grouping '+ref)
                    observed.update(used)
            need(observed==pins,'Incomplete pin set '+ref+' '+name)
        groups[ref]={name:sorted([v for (trial,pin),v in items.items() if name==trial],
                       key=lambda v:(float(v['gap_mm']),v['pin'])) for name in TRIAL}
    return groups


def explain(group):
    n=len(group['center'])
    gaps={key:float(records[0]['gap_mm'])*1.e3 for key,records in group.items()}
    t=group['loose'][0]
    marked=[q for q in group['loose'] if q['flag']=='True']
    limits=t.get('basis','')
    if t['mpn']==JACK:
        limits+=' In the loose trial the envelope adds 25 µm of radius and 100 µm of registration error.'
    desc=(f" Other-net check within the footprint, {n} contact groups. Smallest separation bounds in µm, "
          f"centered {gaps['center']:.1f}, middle {gaps['study']:.1f}, loose {gaps['loose']:.1f}, "
          f"20 µm placement trial {gaps['local20']:.1f}. The loose trial puts pin {t['pin']} "
          f"({t['net']}) closest to {t['layer']} at pin {t['other_pin']} ({t['other_net']}).")
    if limits:
        desc+=' '+limits
    if marked:
        desc+=f' {len(marked)} leads need review. Nonpositive bounds alone do not establish shorts.'
    return desc


def poly(g):
    if g.is_empty or g.area<1.e-11:
        return ''
    need(g.geom_type=='Polygon' and not len(g.interiors),'Unexpected shape in comparison')
    small=g.simplify(1.e-4,preserve_topology=True)
    return ' '.join(f'{x:.5f},{y:.5f}' for x,y in small.exterior.coords)


def example(part,package):
    # One selected pair per component, with identical pin numbers across
    # all processes. Show the closest common patch in the two axial trials.
    lead,target={PHY:(6,5),DWN:(6,5),ADC:(7,17),DDA:(8,9),BUCK:(2,7),TVS:(2,3)}[package]
    events=[]
    for scenario,offset in [('center',False),('tight',True),('study',False),('study',True),
                            ('loose',False),('loose',True),('adjusted',True),('local20',True)]:
        for reading in (['edge','metal'] if package==PHY else ['edge']):
            trials=[v for i in [0,1] for v in pose(part,package,lead,target,TRIAL[scenario],i,reading,
                                                     offset,96,geometry=True)]
            q=max(trials,key=lambda v:(v['other_common_mm2'],-v['gap_common_mm'],v['own_common_mm2']))
            surfaces=q.pop('surfaces')
            need(abs(q['other_common_mm2']-surfaces[-1].area)<1.e-10,'Shown connection')
            events.append(dict(scenario=scenario,relative=offset,**q,polygons=[poly(g) for g in surfaces]))
    return events


def compare(e):
    base=rows(e.folder/'adjacent-pins.csv')
    other=rows(e.folder/'adjacent-other.csv')
    e.spacing=bind(e.parts,base,other)
    e.encounters={}
    e.poses={}
    count=Counter()
    for ref,group in e.spacing.items():
        for trial,records in group.items():
            count[trial]+=sum(v['flag']=='True' for v in records)
        r=group['loose'][0]
        if r['flag']=='True':
            e.encounters[ref]=example(e.parts[ref],r['package'])
    for row in rows(e.folder/'adjacent-poses.csv'):
        p=e.parts[row['ref']]
        need(p['mpn']==row['mpn'] and row['ref'] in e.encounters,'Manufacturer shape '+row['ref'])
        col=row['objective']
        need(float(row['area_delta_mm2'])<2.e-5 and col in ('paste','land','common'),'Invalid polygon')
        if (col=='common' and float(row['other_common_mm2'])>1.e-9 and float(row['own_common_mm2'])>1.e-9):
            e.poses.setdefault(row['ref'],[]).append(row)
    e.contact_risk=dict(contact_groups=sum(len(v['center']) for v in e.spacing.values()),
        named_pads=sum(sum(bool(a['pin']) for a in p['pads']) for p in e.parts.values()),
        per_trial=count,candidates=sorted(e.encounters),simultaneous=sorted(e.poses))
    return e.contact_risk
