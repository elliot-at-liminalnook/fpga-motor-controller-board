"""Compare a tighter process to disposable wider TI signal lands.

Read the current filled board. Keep tracks and all other lands in place.
Every geometry modification is made on a deep copy in memory.
"""
from collections import defaultdict
from copy import deepcopy
import math
import sys
from zipfile import ZipFile

import shapely as s

from adjacent import pads
from inventory import DESIGN,digest,table,write
from lead_pose import (ADC,PHY,TVS,ALT,TRIALS,check,risk_sites,rows,LIVE,ROOT,HERE,BOARD,
                       need,read,verify_sha,sets)
from lead_position import observations
from stencil import metrics,outline

EXTRA=(0.,.025,.04,.05)
SITES=('U1910','U2010','U2401','U2402')


def wider(part,pins,delta):
    target=deepcopy(part)
    copper,stencil=pads(target)
    for i in pins:
        pad=copper[i]
        need(pad is stencil[i] and pad['shape']=='ROUNDRECT','Edit the aperture separately')
        w,h=pad['xywh'][2:]
        axis=2 if w<h else 3
        need(0.<=delta<.11 and .19<=min(w,h)<=.24,'Unexpected trial or signal geometry')
        pad['xywh'][axis]=round(pad['xywh'][axis]+delta,6)
    return target


def top(cache,parts):
    bounds={ref:(a['x']-4.,a['y']-4.,a['x']+4.,a['y']+4.) for ref,a in parts.items()}
    copper={k:{} for k in bounds}
    holes={k:[] for k in bounds}
    with ZipFile(cache.path) as z:
        for net,v in cache.nets.items():
            shape=s.from_wkb(z.read(str(v['id'])+'/0.wkb'))
            for ref,a in parts.items():
                g=s.clip_by_rect(shape,*bounds[ref])
                if not g.is_empty:
                    need(g.is_valid,'Copper clip '+ref+' '+net)
                    copper[ref][net]=g
                for x,y,d,*_ in v['barrels']:
                    if math.dist((x,y),(a['x'],a['y']))<5.:
                        holes[ref].append((net,s.Point(x,y),d/2.))
    return copper,holes


def clearances(board,part,metal,holes,pins,trial):
    ref=part['ref']
    copper,stencil=pads(part)
    proposed={i:outline(g,part['deg']) for i,g in copper.items()}
    all_masks={}
    for r,p in board.items():
        if r==ref:
            p=part
        for n,pad in enumerate(p['pads'],1):
            if ('F.Mask' in pad['layers'] and math.dist((pad['x'],pad['y']),(part['x'],part['y']))<6.):
                all_masks[r+'.'+(pad['pin'] or 'extra'+str(n))]=outline(pad,p['deg'],pad['mask_margin_mm'])
    base=pads(board[ref])[1]
    for i in pins:
        pad=copper[i]
        g=proposed[i]
        own=pad['net']
        if trial==0.:
            need(metal[own].buffer(.00101).covers(g),'Missing fitted metal')
        name=ref+'.'+str(i)
        aperture=all_masks[name]
        tracks=[(g.distance(m),net) for net,m in metal.items() if net!=own]
        others=[(g.distance(o),copper[j]['net']) for j,o in proposed.items() if copper[j]['net']!=own]
        cg,net=min(tracks+others)
        mg,neighbor=min((aperture.distance(shape),r) for r,shape in all_masks.items() if r!=name)
        clearance=min((g.distance(pt)-radius for k,pt,radius in holes if k!=own),default=None)
        opening=min((aperture.distance(pt)-radius for _,pt,radius in holes),default=None)
        record=metrics(stencil[i])
        initial=metrics(base[i])
        yield dict(ref=ref,mpn=part['mpn'],pin=i,net=own,added_width_mm=trial,signal_mm=min(pad['xywh'][2:]),
                   copper_mm=cg,other_net=net,mask_web_mm=mg,neighbor=neighbor,
                   to_hole_mm=clearance,mask_to_drill_mm=opening,
                   more_print_pct=100*(record['area_mm2']/initial['area_mm2']-1.),
                   ratio_100um=record['ratio_100um'],ratio_125um=record['ratio_125um'])


def evaluate(board,part,pins,delta,spec,metal,holes):
    target=wider(part,pins,delta)
    findings=list(clearances(board,target,metal,holes,pins,delta))
    # Check adjacent AND widened leads against all the changed pads.
    limits=list(observations(target,spec))
    radius=min(v['other_gap_mm'] for v in limits if v['trial']=='study')
    local=min(v['own_radius_mm'] for v in limits if v['trial']=='study' and v['pin'] in pins)
    selected=['study'] if delta else ['study','local20','local30','tight']
    loads={k:TRIALS[k] for k in selected}
    values=[]
    for k,r in pins.items():
        for pkg in ((TVS,ALT) if spec['package']==TVS else (spec['package'],)):
            values.extend(check(target,k,pkg,float(r['at_min_width_mm']),80,trials=loads,modes=['primary']))
    summaries=[]
    for mode in selected:
        for pkg in sorted({r['package'] for r in values}):
            group=[r for r in values if r['trial']==mode and r['package']==pkg]
            need(len(group)==8*len(pins),'Missing option coverage')
            row=min(group,key=lambda r:r['common_mm2'])
            def misses(k):
                return len({r['pin'] for r in group if r[k+'_mm2']<=1.e-11})
            def low(f):
                return min(t[f] for t in findings if t[f] is not None)
            summaries.append(dict(ref=part['ref'],mpn=part['mpn'],package=pkg,added_width_mm=delta,
                  trial=mode,conditions=len(group),pins=len(pins),
                  min_metal_mm=low('copper_mm'),min_web_mm=low('mask_web_mm'),
                  min_hole_mm=low('to_hole_mm'),min_opening_mm=low('mask_to_drill_mm'),
                  more_print_pct=max(t['more_print_pct'] for t in findings),
                  ratio_100um=low('ratio_100um'),min_common_mm2=row['common_mm2'],
                  mask_misses=misses('window'),paste_misses=misses('print'),common_misses=misses('common'),
                  study_A_own_radius_mm=local,study_A_other_gap_mm=radius))
    return findings,summaries


def run():
    sys.path.insert(0,str(DESIGN/'fields'))
    from metal import Cache
    rev=digest(BOARD)
    c=Cache()
    inputs=[BOARD,c.path,DESIGN/'fields/metal.py',BOARD.with_suffix('.kicad_pro'),
       *[HERE/(k+'.py') for k in ('lead_pose','lead_position','lead_options','stencil','adjacent','alignment','ti')],
       *[LIVE/(k+'.json') for k in ('board','lead-positions','lead-poses')]]
    for record in ('lead-positions','lead-poses'):
        e=read(LIVE/(record+'.json'))
        need(e['board_sha256']==rev,'Stale position artwork')
        for key,sha in e['files'].items():
            verify_sha(LIVE/key,sha)
            inputs.append(LIVE/key)
    cfg=read(BOARD.with_suffix('.kicad_pro'))['board']['design_settings']['rules']
    need(cfg['min_clearance']==.15 and cfg['min_hole_clearance']==.25,'Review design limits')
    board=read(LIVE/'board.json')
    parts={r:board[r] for r in SITES}
    specs={v['mpn']:{k:(float(val) if k.endswith('_mm') else val) for k,val in v.items()}
           for v in rows(LIVE/'lead-frames.csv')}
    metal,holes=top(c,parts)
    contacts=defaultdict(dict)
    for r in risk_sites(rows(LIVE/'lead-positions.csv')):
        contacts[r['ref']][int(r['pin'])]=r
    sets(contacts,parts,'Lead trial sites')
    trials=[]
    outcomes=[]
    for ref,part in parts.items():
        for delta in EXTRA:
            checks,summary=evaluate(board,part,contacts[ref],delta,specs[part['mpn']],metal[ref],holes[ref])
            trials.extend(checks)
            outcomes.extend(summary)
    files={}
    need(len(trials)==224 and len(outcomes)==35,'Missing option or duplicate')
    for tag,items in [('lead-metal',trials),('lead-options',outcomes)]:
        dst=LIVE/(tag+'.csv')
        table(dst,items)
        files[dst.name]=digest(dst)
    for r in outcomes:
        if r['trial']=='study':
            print(r['ref'],r['package'],r['added_width_mm'],'metal / mask µm, paste %, primary other µm, misses, common mm2',
                  round(r['min_metal_mm']*1000,2),round(r['min_web_mm']*1000,2),round(r['more_print_pct'],2),
                  round(r['study_A_other_gap_mm']*1000,2),r['common_misses'],round(r['min_common_mm2'],7))
    need(rev==digest(BOARD),'Board changed during alternatives')
    write(LIVE/'lead-options.json',dict(board_sha256=rev,inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},
           files=files,scope='Disposable signal-land edits over current fill. Geometry screen only. No refill or release.'))


if __name__=='__main__':
    run()
