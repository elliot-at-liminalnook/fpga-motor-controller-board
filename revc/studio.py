"""Assemble a self-contained decision review from tested Revision C motion traces."""
import argparse
import csv
import io
import json
import math

from .held import HERE,ROOT,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save

ASSETS=HERE/'studio'
DEST=ROOT/'docs/rev-c/decision.html'
META=EVIDENCE/'studio.json'
FILES=('page.html','style.css','plots.js','motion.js','market.js','study.js','test.js')
ARMS=('ms','h','e','z','goal','force','seen','hi','ei','hq','eq','onh','one','ph','pe','power','bh','be','planX','planZ')
SPEED=('ms','speed','volts','ask','i','source','peak','on')
PROGRESS=(
    ('slow_old','Slow · dead force sensor'),
    ('slow_blind','Slow · 25% motion backup'),
    ('slow_blind_70','Slow · 70% motion backup'),
    ('sweep_blind_70','Steady · 70% motion backup'),
    ('slow_loaded_70','Slow · backup with 250 g extra'),
    ('slow_soft','Slow · soft wall, dead sensor'),
    ('slow_end','Slow · wall near the end'),
    ('slow_free_heavy_70','No wall · 750 g extra'),
    ('fast_blind','Fast · dead sensor and backup'))

CLIPS={
    'progress':('progress',PROGRESS),
    'motion':('routed-arm',(
        ('region_normal','Near the shoulder · 97 ms'),
        ('central-mcu_normal','Central cabinet · 97 ms'),
        ('local_normal','On the motors · 97 ms'),
        ('region_fast','Near the shoulder · 68 ms'),
        ('local_fast','On the motors · 68 ms'),
        ('central-mcu_fast','Central cabinet · 68 ms'))),
    'impact':('approach',(
        ('fast_24','Fast reach · wall at 24 mm'),
        ('short_24','Short reach · wall at 24 mm'),
        ('short_30','Short reach · wall at 30 mm'),
        ('sweep_24','Steady approach · wall at 24 mm'),
        ('slow_24','Slow approach · wall at 24 mm'),
        ('sweep_12','Steady approach · closer wall'),
        ('sweep_36','Steady approach · farther wall'),
        ('slow_36','Slow approach · farther wall'),
        ('sweep_slow_sensor','Steady approach · 4 ms delay'),
        ('sweep_rigid','Steady approach · stiff wall'),
        ('sweep_missing','Steady approach · dead sensor'))),
    'loss':('arm-loss',(
        ('base_lowering','Lowering · all brakes'),
        ('light_lowering','Lowering · faster backup'),
        ('base_lifting','Lifting · all brakes'),
        ('base_top','Upper hold · all brakes'),
        ('base_late','Lowering · delayed cutoff'),
        ('base_broken','Lowering · main shafts separated'),
        ('light_broken','Separated · faster backup'),
        ('base_slow','Lowering · slow brake response'),
        ('base_open','Lowering · brakes unavailable'))),
    'speed':('speed-limit',(
        ('fixed_24_control','24 rad/s · original control'),
        ('fixed_24_four','24 rad/s · early stop'),
        ('fixed_30_four','30 rad/s · early stop'),
        ('step_24_control','Supply drop · original control'),
        ('step_24_four','Supply drop · early stop'),
        ('step_24_late','Supply drop · 1 ms delay'),
        ('work_12_60_four','12 rad/s · 60 A request')))}
SCANS=('both','late','failed','severed','severed_late','spare_failed','slow')


def encode(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')


def read(name,meta):
    src=EVIDENCE/(name+'.csv')
    raw=src.read_bytes()
    records=csv.DictReader(io.StringIO(raw.decode()))
    need(records.fieldnames and len(set(records.fieldnames))==len(records.fieldnames),'Headers '+name)
    result=[]
    def parse(x):
        need(x is not None,'Short record')
        if x=='':return None
        try:y=float(x)
        except ValueError:return x
        need(math.isfinite(y),'Non-finite review field')
        return int(y) if y.is_integer() else y
    for row in records:
        need(None not in row,'Extra column')
        result.append({k:parse(v) for k,v in row.items()})
    need(result,'Empty motion source')
    meta[name]=dict(rows=len(result),sha256=data_hash(raw))
    return result


def xy(h,e):
    return (240.*math.cos(h)+160.*math.cos(h+e),
            240.*math.sin(h)+160.*math.sin(h+e))


def compact(row,velocity,volts):
    def value(x,d=4):
        y=round(x,d)
        return int(y) if y==int(y) else y
    if velocity:
        return [row['ms'],value(row['speed']),row['volts'],row['requested_A'],
            value(row['winding_A']),value(row['source_W'],3),value(row['peak_A']),row['enabled']]
    _,z=xy(row['H_q'],row['arm_q'])
    ref=[value(k) for k in xy(row['H_target'],row['arm_target'])] if 'H_target' in row else [None,None]
    need(abs(z-row['z_mm'])<5.e-5,'Hand geometry')
    return [row['ms'],value(row['H_q'],7),value(row['arm_q'],7),value(row['z_mm']),
        value(row['goal_mm']),value(row['force_N']),row['seen_N'],
        value(row['H_mean']),value(row['arm_mean']),value(row['H_request_uA']*.000001),
        value(row['arm_request_uA']*.000001),row['H_active'],row['arm_active'],
        value(row['H_peak']),value(row['arm_peak']),value(volts*(row['H_dc']+row['arm_dc']),3),
        value(row['mainH_heat']+row['backH_heat'],6),value(row['mainE_heat']+row['backE_heat'],6),*ref]


def coherent(section,key,row,samples):
    need(len(samples)>100 and samples[0]['ms']==.05 and
         all(.0<b['ms']-a['ms']<=.250001 for a,b in zip(samples,samples[1:])),
         'Missing or reordered sample '+key)
    if section=='speed':
        need(0.<=.05*row['frames']-samples[-1]['ms']+.000001<.251 and
             all(s['enabled'] in (0,1) and s['requested_A']==row['amp'] for s in samples),
             'Incomplete speed trial')
        first=next((s['ms'] for s in samples if s['stop']),-1)
        need((first==-1 and row['first_stop']==-1) or abs(first-(row['first_stop']+1)*.05)<1.e-6,
             'Speed shutdown moved')
        need(max(r['peak_A'] for r in samples)<=row['max_phase_A']+.00001,'Speed extrema')
        return
    need(abs(row['frames']*.05-samples[-1]['ms'])<1.e-6,'Truncated recording')
    for axis in ('H','arm'):
        first=next((s for s in samples if s[axis+'_stop']!=0),None)
        k=row[axis+'_stop']
        need((first is None and k==-1) or (first is not None and abs(first['ms']-.05*(k+1))<1.e-6),
             'Missing stop event '+key+' '+axis)
        need(all(s[axis+'_active'] in (0,1) for s in samples),'Unknown permission')
    if section=='motion':
        errors=[math.dist(xy(s['H_q'],s['arm_q']),xy(s['H_target'],s['arm_target'])) for s in samples]
        need(abs(max(errors)-row['tip_peak_mm'])<.001 and abs(errors[-1]-row['tip_end_mm'])<.0001,
             'Two-dimensional path mismatch')
    if section in ('impact','progress'):
        need(max(s['force_N'] for s in samples)==row['force_N'],'Peak impact omitted')
        need((row['contact']==-1 and row['force_N']==0) or
             any(abs(s['ms']-.05*(row['contact']+1))<1.e-6 for s in samples),'Contact event omitted')
    if section=='loss':
        start=xy(row['h0_rad'],row['e0_rad'])
        motion=max(math.dist(start,xy(s['H_q'],s['arm_q'])) for s in samples if s['ms']>row['cut_ms'])
        need(abs(start[1]-row['initial_z_mm'])<.00001 and abs(motion-row['hand_motion_mm'])<.001,
             'Wrong displacement from cutoff pose')
        need(all(not(s['H_active'] or s['arm_active']) for s in samples if s['ms']>row['cut_ms']+1.e-6),
             'Drive after interruption')
        need(all(abs(samples[-1][m+'_heat']-row[m+'_heat_J'])<1.e-6
                 for m in ('mainH','mainE','backH','backE')),'Brake work omitted')


def streams(inputs):
    groups={}
    for name,(source,clips) in CLIPS.items():
        key='tag' if name=='speed' else 'case'
        stats=read(source+'-results',inputs)
        summary={q[key]:q for q in stats}
        need(len(summary)==len(stats),'Duplicate case')
        raw=read(source+'-traces',inputs)
        entries=[]
        for label,display in clips:
            data=[s for s in raw if s['case']==label]
            result=summary[label]
            coherent(name,label,result,data)
            volts=result.get('supply_V',26.1)
            entries.append(dict(id=label,name=display,result=result,
                   points=[compact(q,name=='speed',volts) for q in data]))
        groups[name]=entries
    groups['impact'].extend(groups.pop('progress'))
    return groups


def scan(inputs):
    rows=read('cut-scan-grid',inputs)
    peaks=read('cut-scan-peaks',inputs)
    data={}
    for label in SCANS:
        grid=[]
        for prefix in ('base','light'):
            tag=prefix+'_'+label
            r=[s for s in rows if s['case']==tag]
            expected=[s for s in peaks if s['case']==tag and s['metric']=='hand_motion_mm']
            need(len(r)==1068 and len(expected)==1 and
                 all(abs(t['at_ms']-12.05-j*.25)<1.e-6 for j,t in enumerate(r)),'Scan timestamps')
            actual=max(r,key=lambda s:s['hand_motion_mm'])
            need((expected[0]['time_ms'],expected[0]['maximum'])==
                 (actual['at_ms'],actual['hand_motion_mm']),'Wrong maximum')
            grid.append([round(t['hand_motion_mm'],4) for t in r])
        data[label]=grid
    need(len(rows)==len(data)*2136,'Missing shutdown group')
    return data


def orders(inputs):
    table=read('installed-choice-programs',inputs)
    quotes={}
    for row in table:
        key='/'.join((row['custom'],row['alternative'],str(row['axes'])))
        current=quotes.setdefault(key,[])
        need(len(current)+1==row['robots'] and row['axes'] in (24,48),'Volume order '+key)
        a,b,price,tie=[row[k] for k in ('custom_USD','buy_USD','market_adapter_USD','recurring_tie_USD')]
        need(abs((b-a)/row['axes']-(price-tie))<.0001,'Inconsistent market adjustment')
        current.append((a,b,price,tie))
    need(set(quotes)=={f'{a}/{b}/{n}' for a in ('region','region-star','pair')
             for b in ('buy','buy-near','buy-n1') for n in (24,48)} and
         all(len(cases)==100 for cases in quotes.values()),'Missing order size')
    return quotes


def assemble():
    inputs={}
    groups=streams(inputs)
    records=dict(arm=ARMS,speed=SPEED,groups=groups,sweep=scan(inputs),
        hardware=read('routed-arm-inventory',inputs),contacts=read('routed-arm-contacts',inputs),
        refinement=read('arm-loss-refinement',inputs),agreement=read('cut-scan-agreement',inputs),
        search=read('approach-results',inputs),orders=orders(inputs))
    need(len(records['hardware'])==4 and len(records['contacts'])==32 and
         len(records['agreement'])==58 and len(records['search'])==40,'Report coverage')
    source=data_hash(canonical(inputs).encode())
    records['revision']=source[:12]
    total=sum(len(z['points']) for group in groups.values() for z in group)
    files={s:(ASSETS/s).read_text() for s in FILES}
    html=files['page.html']
    for label,data in (('DATA',encode(records)),('STYLE',files['style.css']),
              ('PROGRAM','\n'.join(files[k] for k in ('plots.js','motion.js','market.js','study.js')))):
        key='<!--'+label+'-->'
        need(html.count(key)==1 and '</script>' not in data,'Unsafe template insertion')
        html=html.replace(key,data)
    need('<!--' not in html and 'https:' not in html and
         all(token not in html for token in ('fetch(','XMLHttpRequest','WebSocket','eval(','innerHTML=location','<iframe','<form ','<base ')),'Standalone page')
    receipt=dict(inputs=inputs,revision=source,template={k:digest(ASSETS/k) for k in FILES},
             script=digest(HERE/'studio.py'),probe=digest(HERE/'studio_probe.py'),
             launcher=digest(HERE/'view_probe.py'),quotes=sum(len(values) for values in records['orders'].values()),
             sha256=data_hash(html.encode()),recordings=sum(map(len,groups.values())),
             samples=total,cut_trials=2136*len(SCANS),order={k:[e['id'] for e in v] for k,v in groups.items()})
    return html,receipt


def verify(record=False):
    page,meta=assemble()
    save(DEST,page,record)
    save(META,canonical(meta),record)
    print(meta['recordings'],'motion recordings,',meta['samples'],'samples,',meta['cut_trials'],'cuts,',
          meta['revision'][:12])


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--record',action='store_true')
    verify(**vars(arg.parse_args()))
