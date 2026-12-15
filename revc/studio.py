"""Assemble a self-contained decision review from tested Revision C motion traces."""
import argparse
import csv
import io
import json
import math
import re

from .held import HERE,ROOT,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save

ASSETS=HERE/'studio'
DEST=ROOT/'docs/rev-c/decision.html'
META=EVIDENCE/'studio.json'
FILES=('page.html','style.css','plots.js','motion.js','market.js','permission.js','joint.js','study.js','test.js')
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


def scan(inputs,at_end=None):
    rows=read('cut-scan-grid',inputs)
    peaks=read('cut-scan-peaks',inputs)
    data={}
    for label in SCANS:
        grid=[]
        limits=[]
        for prefix in ('base','light'):
            tag=prefix+'_'+label
            r=[s for s in rows if s['case']==tag]
            expected=[s for s in peaks if s['case']==tag and s['metric']=='hand_motion_mm']
            need(len(r)==1068 and len(expected)==1 and
                 all(abs(t['at_ms']-12.05-j*.25)<1.e-6 for j,t in enumerate(r)),'Scan timestamps')
            need(all(t['window_ms']==120 and 0<=t['peak_after_ms']<=120 for t in r),
                 'Bad observation window')
            limits.append(''.join('1' if t['peak_after_ms']==t['window_ms'] else '0' for t in r))
            actual=max(r,key=lambda s:s['hand_motion_mm'])
            need((expected[0]['time_ms'],expected[0]['maximum'])==
                 (actual['at_ms'],actual['hand_motion_mm']),'Wrong maximum')
            grid.append([round(t['hand_motion_mm'],4) for t in r])
        data[label]=grid
        if at_end is not None:at_end[label]=limits
    need(len(rows)==len(data)*2136,'Missing shutdown group')
    return data


def extended_scan(inputs,early):
    records=read('horizon-grid',inputs)
    totals=read('horizon-summary',inputs)
    need(len(records)==14952 and len(totals)==14,'Longer window inventory')
    out={}
    endings={}
    for label in SCANS:
        out[label]=[]
        endings[label]=[]
        for i,prefix in enumerate(('base','light')):
            tag=prefix+'_'+label
            grid=[x for x in records if x['case']==tag]
            summary,=[x for x in totals if x['case']==tag]
            need(len(grid)==1068 and all(abs(row['at_ms']-12.05-j*.25)<1.e-6 and
                 round(row['first_mm'],4)==early[label][i][j] and
                 row['extended_mm']>=row['first_mm'] and 0<=row['extended_peak_ms']<=300
                 for j,row in enumerate(grid)), 'Different initial cuts or shorter movement')
            largest=max(grid,key=lambda x:x['extended_mm'])
            need((largest['at_ms'],largest['extended_mm'])==(summary['cut_ms'],summary['long_max_mm']),
                 'Wrong extended maximum')
            out[label].append([round(r['extended_mm'],4) for r in grid])
            endings[label].append(''.join('1' if r['extended_peak_ms']==300. else '0' for r in grid))
    return out,endings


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


def best_ramp(a,b,cap=9830,change=2400):
    """Minimize the worst integer error on one isolated millisecond.

    For each permitted slope, the farthest points of two constant half
    intervals are among the first and last samples of each half. Center
    their offsets on the closest legal starting code. Break ties by total
    error, then the smaller change and then the lower initial magnitude.
    """
    need(all(type(x) is int for x in (a,b,cap,change)) and max(abs(a),abs(b))<=cap and
         0<change<=2*cap<=26214,'Ramp comparison limits')
    best=None
    for d in range(-change,change+1):
        def offset(k):
            value=(abs(d)*k+10)//20
            return -value if d<0 else value
        residual=(a,a-offset(9),b-offset(10),b-offset(19))
        lo,hi=min(residual),max(residual)
        left,right=max(-cap,-cap-d),min(cap,cap-d)
        for start in {min(right,max(left,(lo+hi+j)//2)) for j in (0,1)}:
            peak=max(hi-start,start-lo)
            if best and peak>best[0]:continue
            values=[start+offset(i) for i in range(20)]
            errors=[abs(x-(a if i<10 else b)) for i,x in enumerate(values)]
            need(peak==max(errors),'Ramp extrema')
            candidate=peak,sum(errors),abs(d),abs(start),d,start,values
            if best is None or candidate<best:best=candidate
    return dict(worst=best[0],authorized=best[-1],end=best[-2]+best[-3])


def permission(inputs):
    cases=read('command-fit-cases',inputs)
    events=read('command-fit-events',inputs)
    traces=read('routed-arm-traces',inputs)
    def units(i,span):return round(i/1.e6*13107.2/span)
    trials=[]
    for key,tag,title in [('start','region_normal','Ordinary lift'),('wall','region_touch','Unexpected wall'),
                          ('backup','slow_blind_70','Silent force sensor')]:
        for axis,span in [('H',80),('arm',40)]:
            case,=[r for r in cases if r['case']==tag and r['axis']==axis]
            if key=='start':
                raw=[next(x[axis+'_request_uA'] for x in traces if x['case']==tag and x['ms']==v)
                     for v in (.05,.55)]
                a,b=(units(x,span) for x in raw)
                time=.5
                need(case['first_incompatible_ms']==0 and a==0 and b==(101 if span==80 else 81),
                     'Startup reports changed')
            else:
                r,=[q for q in events if q['case']==tag and q['axis']==axis]
                raw=[r['prior_uA'],r['requested_uA']]
                a,b=r['previous_code'],r['new_code']
                time=r['trigger_us']/1000.
                need(time%1==.5 and [a,b]==[units(x,span) for x in raw] and r['step']==abs(a-b)
                     and r['old_code_status']==64,'Published step does not match reporting scale')
            joint='shoulder' if span==80 else 'elbow'
            item=best_ramp(a,b)
            need(item['worst']>1,'Recheck example')
            trials.append(dict(id=key+'_'+joint,name=title+' · '+joint,study=tag,
                trigger=time,a=a,b=b,amps=[v/1.e6 for v in raw],**item))
    for change in (3,4):
        trials.append(dict(id='step'+str(change),name='Example · '+str(change)+' steps',study=None,
            trigger=.5,a=0,b=change,amps=None,**best_ramp(0,change)))
    return trials


JOINTS=(('H_preloaded','Heavy · working against a load'),
        ('H_spring','Heavy · springy load'),
        ('H_play','Heavy · loose gears'),
        ('H_small','Heavy · tiny change'),
        ('H_rigid','Heavy · ideal gears'),
        ('arm_preloaded','Intermediate · under load'),
        ('arm_small','Intermediate · tiny change'),
        ('arm_rigid','Intermediate · ideal gears'),
        ('P_preloaded','Finger · under load'),
        ('P_small','Finger · tiny change'))


def joints(inputs):
    summary=read('shortlist-force',inputs)
    traces=read('shortlist-cycles',inputs)
    need(len(summary)==34 and len(traces)==4000,'Joint trial coverage')
    groups=[]
    for name,title in JOINTS:
        case,=[q for q in summary if q['case']==name and q['axis']==0]
        samples=[s for s in traces if s['case']==name]
        need(case['comparable']=='True' and case['fpga_state']==case['arm_state']=='running'
             and len(samples)==400,'Incomplete joint test')
        for j,row in enumerate(samples):
            expected=case['amplitude_Nm']*math.sin(math.pi*(j+.5)/200.)
            need(abs(row['ms']-(j+.5)/20)<1.e-8 and abs(row['goal_Nm']-expected)<5.1e-8,
                 'Wrong joint reference or timestamp')
        for key in ('fpga','arm'):
            values=[s[key+'_Nm'] for s in samples]
            offset=case[key+'_mean_offset_Nm']
            amplitude=case['amplitude_Nm']
            need(amplitude>0 and abs(sum(values)/400.-offset)<1.e-7,'Wrong mean torque')
            rms=case[key+'_rms_Nm']
            phase_error=case[key+'_tone_error_pct']*.01
            residual=case[key+'_residual_Nm']
            need(abs(math.hypot(offset,amplitude*phase_error/math.sqrt(2),residual)-rms)<3.e-6
                 and abs(100*math.sqrt(2.)*rms/amplitude-case[key+'_tracking_error_pct'])<.001,
                 'Wrong total torque error')
            angle=math.radians(case[key+'_angle_deg'])
            peak=case['amplitude_Nm']*case[key+'_gain']
            sin=sum(v*math.sin(math.pi*(j+.5)/200.) for j,v in enumerate(values))/200.
            cos=sum(v*math.cos(math.pi*(j+.5)/200.) for j,v in enumerate(values))/200.
            need(abs(sin-peak*math.cos(angle))<3.e-6 and abs(cos-peak*math.sin(angle))<3.e-6
                 and abs(math.hypot(sin-amplitude,cos)/amplitude-phase_error)<3.e-6,
                 'Wrong joint gain or phase')
        groups.append(dict(id=name,name=title,result=case,
               points=[[s[k] for k in ('ms','goal_Nm','arm_Nm','fpga_Nm')] for s in samples]))
    return groups


def destinations(records):
    names={k:[x['id'] for x in v] for k,v in records['groups'].items()}
    names['layout']=[a['layout'] for a in records['hardware']]
    names['joint']=[a['id'] for a in records['joint']]
    names['permission']=[a['id'] for a in records['permission']]
    routes=[k+'/'+v for k,group in names.items() for v in group]
    need(len(routes)==len(set(routes)) and all(re.fullmatch('[a-z0-9_-]+/[a-zA-Z0-9_-]+',a)
                                               for a in routes),'Invalid trial link')
    return '\n'.join(f'<span hidden id="{a}"></span>' for a in routes)


def assemble():
    inputs={}
    groups=streams(inputs)
    at_end={}
    records=dict(arm=ARMS,speed=SPEED,groups=groups,sweep=scan(inputs,at_end),atEnd=at_end,
        permission=permission(inputs),joint=joints(inputs),
        hardware=read('routed-arm-inventory',inputs),contacts=read('routed-arm-contacts',inputs),
        refinement=read('arm-loss-refinement',inputs),agreement=read('cut-scan-agreement',inputs),
        search=read('approach-results',inputs),orders=orders(inputs))
    records['extended'],records['extendedEnd']=extended_scan(inputs,records['sweep'])
    need(len(records['hardware'])==4 and len(records['contacts'])==32 and
         len(records['agreement'])==58 and len(records['search'])==40,'Report coverage')
    source=data_hash(canonical(inputs).encode())
    records['revision']=source[:12]
    total=sum(len(z['points']) for group in groups.values() for z in group)
    files={s:(ASSETS/s).read_text() for s in FILES}
    html=files['page.html']
    for label,data in (('DATA',encode(records)),('DESTINATIONS',destinations(records)),('STYLE',files['style.css']),
              ('PROGRAM','\n'.join(files[k] for k in ('plots.js','motion.js','market.js','permission.js','joint.js','study.js')))):
        key='<!--'+label+'-->'
        need(html.count(key)==1 and '</script>' not in data,'Unsafe template insertion')
        html=html.replace(key,data)
    need('<!--' not in html and 'https:' not in html and
         all(token not in html for token in ('fetch(','XMLHttpRequest','WebSocket','eval(','innerHTML=location','<iframe','<form ','<base ')),'Standalone page')
    receipt=dict(inputs=inputs,revision=source,template={k:digest(ASSETS/k) for k in FILES},
             script=digest(HERE/'studio.py'),probe=digest(HERE/'studio_probe.py'),
             launcher=digest(HERE/'view_probe.py'),quotes=sum(len(values) for values in records['orders'].values()),
             sha256=data_hash(html.encode()),recordings=sum(map(len,groups.values())),
             examples=len(records['permission']),loads=len(records['joint']),samples=total,cut_trials=2136*len(SCANS),order={k:[e['id'] for e in v] for k,v in groups.items()})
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
