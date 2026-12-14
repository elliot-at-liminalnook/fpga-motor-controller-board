"""Reconcile assembled gain and switching studies with each named active circuit."""
from collections import Counter,defaultdict
from part_evidence import need,read,rows,sets,grouped,index,number


def repeat_trim(e):
    import phase_trim as t
    data=read(e.folder/'phase-trim.json')
    mapping={leg:t.connections(leg,e.parts) for leg in t.PHASES}
    need(data['mapping']==mapping,'Recheck phase input placement')
    sense=index([r for r in rows(t.SENSE) if r['Case']=='upper'],'Leg')
    sets(sense,t.PHASES,'Return errors')
    need(all(q['PCB']==e.rev for q in sense.values()),'Wrong copper revision')
    bias={k:500.*float(s['ADC_A']) for k,s in sense.items()}
    values=list(t.evaluate(rows(e.folder/'trim-temperature.csv'),bias))
    summary=list(t.summary(values))
    for file,items in [('trim-scores',values),('trim-summary',summary)]:
        for raw,calc in zip(rows(e.folder/(file+'.csv')),items,strict=True):
            need(raw=={k:str(v) for k,v in calc.items()},'Wrong trim '+file)
    e.trim_summary={(r['scenario'],r['strategy']):r for r in summary if r['scope']=='midpoint'}
    e.trim={}
    for leg,refs in mapping.items():
        def maximum(trial,strategy):
            chosen=[r for r in values if r['leg']==leg and r['scenario']==trial and
                    r['strategy']==strategy and r['held_out']]
            need(len(chosen)==18,'Missing held-out cases')
            return (max(r['abs60_A'] for r in chosen),max(abs(r['zero_mA']) for r in chosen))
        cold,_=maximum('contact','cold')
        two,_=maximum('contact','endpoints')
        _,bow=maximum('curved','endpoints')
        explanation=(f"{leg} at 60 °C across 18 modeled current paths. At ±60 A, a simulated cold calibration "
                    f"leaves up to {cold:.3f} A of error from the joints and current path. Calibrating at 20 and 100 °C "
                    f"leaves {two:.3f} A. A separate curved drift case leaves {bow:.1f} mA at zero. "
                    "No board calibration has been measured or applied. Filtering and sampled noise are separate.")
        for ref in refs.values():
            need(ref not in e.trim,'Input belongs to two phases')
            e.trim[ref]=explanation
    need(len(e.trim)==30,'Phase input coverage')


def unique_entries(records,fields):
    result={}
    for row in records:
        key=tuple(row[k] for k in fields)
        need(key not in result,'Duplicate entry '+str(key))
        result[key]=row
    return result


def verify_link(row,src,part):
    need(all(src[k]==row[k] for k in ('event','leg','phase_A','bus_V','mode','omitted'))
         and part['ref']==row['ref'] and part['mpn']==row['mpn'] and not part['dnp']
         and row['ref']!=row['omitted'],'Wrong dose or terminal association '+row['ref'])


def verify_phase(e,leg,limits,events,devices,drivers):
    import switch_sites as x
    parts={v['function']:v for v in e.parts.values() if v['function']}
    late=dict(x.tests(leg,x.rated(leg,limits)[1]))
    main=dict(x.stimuli(leg,'fine',omit=True))
    selected=set(x.select(main,late))
    expected={(leg,mesh,k):p for mesh in x.meshes(leg) for k,p in x.stimuli(leg,mesh,omit=True)}
    expected.update({(leg,'fine','late_'+k):p for k,p in late.items()})
    sets({k for k in events if k[0]==leg},expected,'Missing phase events '+leg)
    for key,p in expected.items():
        _,mesh,name=key
        row=events[key]
        tries=list(x.attempts(p))
        idx=int(row['retries'])
        need(0<=idx<len(tries) and tries[idx]==(row['backend'],float(row['step_ns'])),
             'Changed solver or attempt count '+name)
        need(float(row['requested_ns'])==p.step and float(row['relative'])==p.reltol and
             float(row['drive'])==p.drive and float(row['bias'])==p.bias,
             'Wrong step, tolerance or gate stimulus '+name)
        absent=getattr(p,'missing','')
        ref=parts[leg+'.GX'+absent]['ref'] if absent else ''
        use=mesh=='fine' and name in selected
        need(row['omitted']==ref and row['mode']==x.group(name) and row['selected']==str(use)
             and row['board']==p.board and float(row['phase_A'])==p.amp and float(row['bus_V'])==p.bus and
             row['active']==p.first and float(row['maxKCL_mA'])<1. and row['above_160']==str(float(row['maxV'])>160.),
             'Wrong site pulse '+name)
        if not use:
            continue
        if ref:
            e.absent[ref].append(row)
        for dev in x.fitted(leg,p):
            part=parts[leg+'.'+dev.key]
            x.verify(part,dev,leg)
            if ref==part['ref']:
                continue
            record=devices.pop((leg,name,dev.key))
            verify_link(record,row,part)
            if row['mode'] in ('routine','boost'):
                need(record['rate_Hz']=='20000' and record['rms_A']!='','Missing repetition comparison')
            else:
                need(all(record[k]=='' for k in ('rms_A','rate_Hz','repeat_W','comparison_Hz')),
                     'Fault treated as a repetition rate')
            e.site[part['ref']].append(record)
        for side in 'HL':
            part=parts[leg+'.DRV'+side]
            x.verify_driver(part,leg,side)
            for stem,pin in [('ON','4'),('OFF','6'),('CL','7')]:
                r=drivers.pop((leg,name,stem+side))
                verify_link(r,row,part)
                ok=float(r['min_V'])>=-5. and float(r['max_V'])<=float(r['bias_V'])+5. and float(r['excursion_ns'])<100.
                need(r['pin']==pin and r['within']==str(ok),'Incorrect driver limit or pin '+part['ref'])
                e.pinwave[part['ref']].append(r)


def check_resolution(r,events):
    """Count a time refinement only if the second solved step actually decreased."""
    from math import isfinite
    pair=[]
    for side in ('first','second'):
        trial=events[r['leg'],'fine',r[side]]
        need(all(float(r[side+suffix])==float(trial[key]) for suffix,key in
               (('_step_ns','step_ns'),('_V','maxV'),('_idle_A','peakIdleA'))),
               'Refinement differs from the solved pulse')
        pair.append(trial)
    a,b=pair
    first,last=float(a['step_ns']),float(b['step_ns'])
    delta=abs(float(b['peakIdleA'])-float(a['peakIdleA']))
    accepted=0.<last<first and delta<.15
    for key in ('maxV','stepExcess_uJ','to1V_ns','on10_ns','peakChannelA'):
        x,y=float(a[key]),float(b[key])
        valid=y!=0. and (not key.endswith('_ns') or min(x,y)>0.)
        change=abs(100.*(x/y-1.)) if valid else None
        recorded=r[key+'_pct']
        need((change is None and not recorded) or (recorded and float(recorded)==change),
             'Incorrect pulse refinement '+key)
        accepted=accepted and change is not None and isfinite(change) and change<1.
    need(r['numerical_agreement']==str(accepted),'Incorrect refinement result')
    return last<first


def paired_gate_trials(events,legs):
    """Use the same +72 A electrical conditions in each half of the comparison."""
    pairs=[]
    grid=[]
    for leg in legs:
        fitted,opened,fine=(events[leg,'fine',name] for name in
                            ('p_loose_step','p_loose_drive_absent_step','p_loose_drive_absent_fine'))
        coarse,detailed=(events[leg,k,'p_loose_coupled'] for k in ('coarse','fine'))
        need(coarse['step_ns']==detailed['step_ns'] and not (coarse['omitted'] or detailed['omitted']),
             'Changed time step or population in grid comparison '+leg)
        grid.append(100.*abs(float(coarse['maxV'])/float(detailed['maxV'])-1.))
        for q in (fitted,opened,fine,coarse,detailed):
            need(q['leg']==leg and q['active']=='H' and (q is coarse or q['board']==fitted['board']) and
                 float(q['phase_A'])==72. and float(q['bus_V'])==60.3 and
                 float(q['drive'])==.6 and float(q['bias'])==1.04,
                 'Changed physical conditions in gate comparison '+leg)
        need(not fitted['omitted'] and opened['omitted'] and opened['omitted']==fine['omitted']
             and float(fitted['step_ns'])==float(opened['step_ns'])==.25 and
             float(fine['step_ns'])==.125 and float(fitted['relative'])==float(opened['relative']),
             'Gate comparison needs matched steps and one open capacitor '+leg)
        pairs.append((fitted,opened,fine))
    def span(i):
        values=[float(group[i]['maxV']) for group in pairs]
        return f'{min(values):.2f}–{max(values):.2f}'
    peaks=[float(row[2]['maxV']) for row in pairs]
    return span(0),span(1),span(2),max(grid),sum(p>160 for p in peaks),sum(p>200 for p in peaks)


def verify_switching(e):
    import switch_sites as x
    e.sites=read(e.folder/'switch-sites.json')
    def table(name):
        return rows(e.folder/('site-'+name+'.csv'))
    events=unique_entries(table('events'),('leg','mesh','event'))
    devices=unique_entries(table('devices'),('leg','event','role'))
    drivers=unique_entries(table('drivers'),('leg','event','output'))
    limits=rows(e.folder/'phase-limits.csv')
    e.site=defaultdict(list)
    e.absent=defaultdict(list)
    e.pinwave=defaultdict(list)
    for leg in x.LEGS:
        verify_phase(e,leg,limits,events,devices,drivers)
    need(not devices and not drivers and len(e.site)==120 and len(e.absent)==12 and len(e.pinwave)==12,
         'Incomplete or foreign switching record')
    need(all(len(v)==5 for v in e.absent.values()),'Gate fault coverage')
    for mode,summary in e.sites['modes'].items():
        vals=[r for r in events.values() if r['mode']==mode and r['selected']=='True']
        need(len(vals)==summary['count'] and max(float(r['maxV']) for r in vals)==summary['peak_V']
             and max(float(r['peakIdleA']) for r in vals)==summary['idle_A']
             and sum(bool(r['flags']) for r in vals)==summary['flagged'],'Wrong site summary '+mode)
    need(e.sites['failed_attempts']==sum(int(v['retries']) for v in events.values()) and
         e.sites['retried_events']==sum(int(v['retries'])>0 for v in events.values()),
         'Missing earlier time-step failures')
    e.gate_comparison=paired_gate_trials(events,x.LEGS)
    comp=table('comparisons')
    need(e.sites['comparisons']==Counter(r['test'] for r in comp),'Wrong comparison counts')
    resolutions=unique_entries([r for r in comp if r['test']=='resolution'],('leg','second'))
    need(Counter(k[0] for k in resolutions)=={key:12 for key in x.LEGS},'Wrong time step coverage')
    e.same_steps=[r for r in resolutions.values() if not check_resolution(r,events)]
    need(e.sites['numerical_differences']==[r['leg']+' '+r['second'] for r in comp if
         r['test']=='resolution' and r['numerical_agreement']=='False'],'Missing time step errors')
    e.drift=grouped([r for r in comp if r['test']=='resolution' and r['numerical_agreement']=='False'],'leg')


def peak(group,column):
    candidates=[g for g in group if g[column]!='']
    return max(candidates,key=lambda g:float(g[column]))


def installed(e,ref):
    rows_here=e.site.get(ref) or e.pinwave.get(ref)
    if not rows_here:
        return '',False
    normal=[r for r in rows_here if r['mode'] in ('routine','boost')]
    if ref in e.pinwave:
        q=peak(normal,'peak_A')
        hi=peak(normal,'max_V')
        low=min(float(x['min_V']) for x in normal)
        fails=sum(x['within']=='False' for x in normal)
        return (f" Six fitted 50.4 V pulses at ±15, 30 and 60 A. Output voltages span "
                f"{low:.2f} to {float(hi['max_V']):.2f} V. Peak {number(q['peak_A'])} A on pin {q['pin']}. "
                f"{fails} output excursions fail the transient screen.",bool(fails))
    q=peak(normal,'peak_A')
    hi=peak(normal,'peak_V')
    specific='peak terminal voltage' if hi['mpn']!='IPT067N20NM6ATMA1' else 'peak drain voltage'
    failed=any('outside transistor' in g['flags'] or 'over nominal voltage' in g['flags'] or
               'reversed polarity' in g['flags'] or 'idle switch' in g['flags'] for g in normal)
    return (f" Six 50.4 V pulses at ±15, 30 and 60 A with induced copper currents. "
            f"Peak magnitude {number(q['peak_A'])} A, {specific} {number(hi['peak_V'])} V. "
            "These are separate extrema.",failed)


def failures(e,ref):
    items=e.site.get(ref) or e.pinwave.get(ref)
    if not items:
        return '',False
    concerns=False
    text=''
    if ref in e.absent:
        absent=e.absent[ref]
        q=peak(absent,'maxV')
        max_idle=float(peak(absent,'peakIdleA')['peakIdleA'])
        text+=(f" Five pulses with {ref} open give up to {float(q['maxV']):.1f} V across a transistor and "
               f"{max_idle:.2f} A through the idle channel.")
        concerns=any(r['flags'] or r['above_160']=='True' for r in absent)
    stressed=[v for v in items if v['mode'] not in ('routine','boost')]
    if ref in e.pinwave:
        fail=[r for r in stressed if r['within']=='False']
        q=peak(stressed,'max_V')
        text+=(f" Output peak {number(q['max_V'])} V on pin {q['pin']}. "
               f"{len(fail)} of {len(stressed)} stressed pin tests exceed the transient screen.")
        concerns|=bool(fail)
    else:
        q=peak(stressed,'peak_V')
        stress=('open '+q['omitted']) if q['omitted'] else ('intact '+q['mode'])
        text+=f" Highest stress voltage {number(q['peak_V'])} V at {q['phase_A']} A, {q['bus_V']} V bus, {stress}."
        concerns|=any('outside transistor' in g['flags'] or 'over nominal voltage' in g['flags'] or
                      'reversed polarity' in g['flags'] or 'idle switch' in g['flags'] for g in stressed)
    miss=len(e.drift.get(items[0]['leg'],[]))
    if miss:
        unchanged=sum(r['leg']==items[0]['leg'] for r in e.same_steps)
        text+=f" This phase has {miss} unresolved time step comparison"+("s." if miss!=1 else ".")
        if unchanged:
            text+=f" The solver used equal or larger steps in {unchanged}."
        text+=" Keep the estimates provisional."
    return text,concerns
