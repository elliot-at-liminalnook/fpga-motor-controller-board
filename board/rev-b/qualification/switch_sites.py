"""Map matched switching pulses, including faults, to actual motor components.

Require a complete set of routed networks, traces and charge balance checks.
Keep numerical repeatability separate from electrical limits.
"""
from collections import Counter
from dataclasses import replace
import json
import math

from switch_duty import WORK,sources,dose,fitted,verify,LEGS
from inventory import BOARD,OUT,ROOT,DESIGN,HERE,digest,table,rows,write
from site_switch import TRIALS,MEASURE,stimuli,values,phase_site
from late_trips import tests,rated
from drive_checks import pins
from edge_deck import attempts

METRICS=('maxV','stepExcess_uJ','to1V_ns','on10_ns','peakChannelA')
DRIVER='UCC21750DWR'


def meshes(leg):
    return ['coarse','mid','fine'] if leg in ('AU','AW') else ['coarse','fine']


def verify_driver(part,leg,side):
    nets={x['pin']:x['net'] for x in part['pads'] if x['pin']}
    source=leg+'_SW' if side=='H' else 'GND'
    wanted={'1':source,'2':leg+'_DES'+side,'3':source,'4':leg+'_ON'+side,
            '5':leg+'_FLOAT' if side=='H' else 'DRV15','6':leg+'_OFF'+side,
            '7':leg+'_G'+side,'8':source}
    if (part['mpn']!=DRIVER or part['dnp'] or part['function']!=leg+'.DRV'+side or
        any(nets[k]!=v for k,v in wanted.items())):
        raise ValueError('Wrong driver secondary '+part['ref'])


def disposition(stats,pin):
    """Match the primary component screen and list the 160 V design target separately."""
    flags=[]
    if stats['maxV']>=200.:
        flags.append('drain')
    if max(stats['onGateV'],stats['idleGateV'],-stats['minGateV'])>=20.:
        flags.append('gate')
    if stats['peakIdleA']>1.:
        flags.append('idle')
    flags+=sorted(k for k,v in pin.items() if not v[-1])
    return ' '.join(flags)


def group(event):
    if '_absent' in event:
        return 'omission'
    if event.startswith('late_'):
        return 'rise' if event.endswith('_rise') else 'late'
    if '_sharp' in event or '_loose' in event:
        return 'corner'
    if event[1:3]=='60':
        return 'boost'
    if event[1:3] not in ('15','30'):
        raise ValueError('Invalid event '+event)
    return 'routine'


def pairs(main,late):
    """For a fault comparison keep the intact pulse at identical drive settings."""
    if len(main)!=40 or len(late)!=8:
        raise ValueError('Incomplete site test')
    for k in TRIALS:
        yield 'induction',k+'_fixed',k+'_coupled'
    for name,p in main.items():
        if name.endswith('_absent'):
            original=(name[0]+'60' if '_normal_' in name else name.rsplit('_',2)[0])+'_coupled'
            if (p.missing!=(p.first if '_drive_' in name else p.other) or
                {k:v for k,v in vars(p).items() if k!='missing'}!=vars(main[original])):
                raise ValueError('Invalid gate omission')
            yield 'omission',original,name
        elif name.endswith('_step'):
            lead=name[:-5]
            yield 'resolution',lead if lead.endswith('_absent') else lead+'_coupled',name
        elif name.endswith('_fine'):
            yield 'resolution',name[:-5]+'_step',name
    for name in late:
        k='late_'+name
        if name.endswith('_step'):
            yield 'resolution',k[:-5],k
        else:
            yield 'current',name[0]+('60' if 'normal' in name else '_loose')+'_coupled',k


def select(main,late):
    """Use the tightest scheduled pulse once per operating condition.

    Report numerical drift in a separate table even where a finer pulse exists.
    """
    idx={}
    for kind,a,b in pairs(main,late):
        if kind=='resolution':
            idx[a]=b
    for k in list(main)+['late_'+k for k in late]:
        if not k.endswith('_fixed') and k not in idx:
            yield k


def difference(a,b):
    # Relative change from the more detailed reference. Preserve sign in
    # direct physical quantities. An unresolved turn-off must never count as 0%.
    pct={k+'_pct':abs(100.*(a[k]/b[k]-1.)) if b[k] and (not k.endswith('_ns') or
         min(a[k],b[k])>0.) else None for k in METRICS}
    idle=abs(a['peakIdleA']-b['peakIdleA'])
    return dict(**pct,idle_A=idle,within=all(v is not None and math.isfinite(v) and v<1.
               for v in pct.values()) and idle<.15)


def contrast(leg,kind,left,right,a,b):
    d=difference(a,b)
    return dict(leg=leg,test=kind,first=left,second=right,
                first_V=a['maxV'],second_V=b['maxV'],shift_V=b['maxV']-a['maxV'],
                first_idle_A=a['peakIdleA'],second_idle_A=b['peakIdleA'],
                delta_idle_A=b['peakIdleA']-a['peakIdleA'],
                first_step_ns=a['step_ns'],second_step_ns=b['step_ns'],
                **{k:v for k,v in d.items() if k!='within'},
                numerical_agreement=d['within'] if kind=='resolution' else None)


def load_proof(rev,path,inputs,expected_in,expected_out,**metadata):
    d=json.loads(path.read_text())
    if (d['PCB']!=rev or any(d[k]!=v for k,v in metadata.items()) or
        set(d['inputs'])!={str(v.relative_to(DESIGN)) for v in expected_in} or
        set(d['outputs'])!=set(expected_out)):
        raise ValueError('Wrong site study '+str(path))
    inputs.add(path)
    for base,field in [(DESIGN,'inputs'),(path.parent,'outputs')]:
        for k,v in d[field].items():
            p=base/k
            if digest(p)!=v:
                raise ValueError('Site study content changed '+str(p))
            inputs.add(p)


def net_proof(leg,rev,inputs):
    folder=WORK/('site_'+leg)
    expected=[DESIGN/'fields/site_switch.py']
    for mesh in meshes(leg):
        expected+=[WORK/('site_'+leg+'_'+mesh+'.csv')]
        for name in ['site_fixed_'+mesh,phase_site(leg,mesh)]:
            expected.append(WORK.parent/'loops'/name/(leg+'.json'))
    load_proof(rev,folder/'proof.json',inputs,expected,['network.csv','ac.csv','edges.csv'],
               leg=leg,meshes=meshes(leg),omission=True)


def late_proof(folder,rev,inputs):
    expected=[folder/'phase-limits.json',folder/'phase-limits.csv',
              DESIGN/'fields/late_trips.py',DESIGN/'fields/site_switch.py']
    for leg in LEGS:
        expected.extend([WORK/('late_'+leg+'.csv'),WORK/('site_'+leg+'_fine.csv')])
    load_proof(rev,WORK/'late_edges.json',inputs,expected,['late_edges.csv'],legs=list(LEGS),records=48)


def compare_late(source,events):
    """The high-current summary and site log must name the actual solved time step."""
    subset={(v['leg'],v['event'][5:]):v for v in events if v['event'].startswith('late_')}
    if len(source)!=len(subset) or {(v['leg'],v['event']) for v in source}!=set(subset):
        raise ValueError('Different late switching cases')
    for trial in source:
        t=subset[trial['leg'],trial['event']]
        if (trial['backend']!=t['backend'] or int(trial['retries'])!=t['retries'] or
            float(trial['amp_A'])!=t['phase_A'] or any(float(trial[k])!=t[k] for k in
                ('requested_ns','step_ns','bus_V',*MEASURE))):
            raise ValueError('Different late switching result '+t['leg']+' '+t['event'])


def retries(path,p,stats):
    request=list(attempts(p))
    count=stats['retries']
    if count<0 or count>=len(request) or request[count]!=(stats['backend'],stats['step_ns']):
        raise ValueError('Solver selection differs from retry count')
    files=[]
    for backend,step in request[:count]:
        stem=f'failed-{backend}-{step:g}ns'
        log=path/(stem+'.log')
        circuit=path/(stem+'.cir')
        if not circuit.is_file() or 'timestep too small' not in log.read_text().lower():
            raise ValueError('Missing time-step failure '+stem)
        files.extend([log,circuit])
    return files


def waveform(path,cases,inputs):
    stored=values(path,cases)
    # values() reconstructs each deck, including its inductance matrix, and
    # checks raw transient digests. Record the files again for final readback.
    for key in cases:
        inputs.update(retries(path/key,cases[key],stored[key]))
        for filename in ('result.json','input.cir','wave.dat','run.log'):
            inputs.add(path/key/filename)
    return stored


def device_dose(dev,p,stats,branches,mode):
    hz=20000 if mode in ('routine','boost') else 0
    r=dose(dev,p,stats,branches,hz)
    if not hz:
        for k in ('rate_Hz','rms_A','repeat_W','comparison_Hz'):
            r[k]=None
    return r


def event_rows(parts,leg,event,mesh,p,stats,chosen,drivers,devices):
    mode=group(event)
    driver=pins(dict(stats,bias=p.bias))
    absent=getattr(p,'missing','')
    omitted=parts[leg+'.GX'+absent]['ref'] if absent else ''
    row=dict(leg=leg,event=event,mesh=mesh,mode=mode,selected=chosen,omitted=omitted,
             board=p.board,phase_A=p.amp,bus_V=p.bus,step_ns=stats['step_ns'],requested_ns=p.step,
             backend=stats['backend'],retries=stats['retries'],relative=p.reltol,drive=p.drive,bias=p.bias,active=p.first,
             **{k:stats[k] for k in MEASURE},maxKCL_mA=1000.*stats['maxKCLA'],
             idle_loss_uJ=stats['idleChannel_uJ'],idle_above_1A_ns=stats['idleAbove1A_ns'],
             above_160=stats['maxV']>160.,flags=disposition(stats,driver))
    if chosen:
        base=dict(leg=leg,event=event,mode=mode,omitted=omitted,bus_V=p.bus,phase_A=p.amp)
        for k,(lo,high,span,ok) in sorted(driver.items()):
            part=parts[leg+'.DRV'+k[-1]]
            verify_driver(part,leg,k[-1])
            drivers.append(dict(**base,ref=part['ref'],mpn=part['mpn'],output=k,
                       pin={'ON':'4','OFF':'6','CL':'7'}[k[:-1]],min_V=lo,max_V=high,
                       bias_V=(15.275 if k[-1]=='H' else 15.39)*p.bias,excursion_ns=span,
                       peak_A=stats[k+'_peakA'],within=ok))
        branches=sources(p)
        for dev in fitted(leg,p):
            part=parts[leg+'.'+dev.key]
            verify(part,dev,leg)
            if omitted==part['ref']:
                if dev.key!='GX'+absent or p.gate_components(absent)[1]!=1.e8:
                    raise ValueError('Wrong omitted component')
                continue
            devices.append(dict(**base,ref=part['ref'],mpn=part['mpn'],role=dev.key,
                           **device_dose(dev,p,stats,branches,mode)))
    return row


def study(leg,rev,inputs,parts,thresholds,events,comparisons,drivers,devices):
    net_proof(leg,rev,inputs)
    late=dict(tests(leg,rated(leg,thresholds)[1]))
    main=dict(stimuli(leg,'fine',omit=True))
    chosen=set(select(main,late))
    resolved={}
    for mesh in meshes(leg):
        cases=dict(stimuli(leg,mesh,omit=True))
        path=WORK/('site_'+leg+'_'+mesh)
        resolved[mesh]=waveform(path,cases,inputs)
        for k,p in cases.items():
            chosen_here=mesh=='fine' and k in chosen
            events.append(event_rows(parts,leg,k,mesh,p,resolved[mesh][k],chosen_here,drivers,devices))
    combined={**resolved['fine']}
    stressed=waveform(WORK/('late_'+leg),late,inputs)
    both=dict(main)
    for k,p in late.items():
        name='late_'+k
        combined[name]=stressed[k]
        both[name]=p
        events.append(event_rows(parts,leg,name,'fine',p,stressed[k],name in chosen,drivers,devices))
    for mode,a,b in pairs(main,late):
        p,q=both[a],both[b]
        if mode=='resolution' and (p.step<=q.step or replace(q,step=p.step,reltol=p.reltol)!=p):
            raise ValueError('Unmatched solver test '+b)
        if mode=='current' and replace(p,amp=q.amp)!=q:
            raise ValueError('Unmatched current test '+b)
        c=contrast(leg,mode,a,b,combined[a],combined[b])
        if mode=='resolution' and c['second_step_ns']>=c['first_step_ns']:
            # Retries may already have decreased a requested starting step.
            c['numerical_agreement']=False
        comparisons.append(c)
    for mesh in meshes(leg)[:-1]:
        for k in TRIALS:
            name=k+'_coupled'
            comparisons.append(contrast(leg,'mesh',mesh+'_'+name,'fine_'+name,
                resolved[mesh][name],resolved['fine'][name]))


def report(rev,events,comparisons,drivers,devices):
    if len(events)!=448 or len(drivers)!=936 or len(devices)!=3060:
        raise ValueError('Incomplete device pulse coverage')
    checks=Counter(q['test'] for q in comparisons)
    expected=dict(induction=60,resolution=72,mesh=80,omission=60,current=36)
    if checks!=expected:
        raise ValueError('Missing switch comparison')
    modes={}
    for mode in ('routine','boost','corner','late','rise','omission'):
        a=[r for r in events if r['selected'] and r['mode']==mode]
        worst=max(a,key=lambda r:r['maxV'])
        modes[mode]=dict(count=len(a),worst=worst['leg']+' '+worst['event'],peak_V=worst['maxV'],
              idle_A=max(t['peakIdleA'] for t in a),above_160=sum(t['above_160'] for t in a),
              flagged=sum(bool(t['flags']) for t in a))
        print(mode,modes[mode])
    failed=[v['leg']+' '+v['second'] for v in comparisons if v['numerical_agreement'] is False]
    print(len(failed),'numerical differences in 72 refinements')
    return dict(board_sha256=rev,events=len(events),comparisons=checks,modes=modes,
        numerical_differences=failed,driver_checks=len(drivers),device_checks=len(devices),
        failed_attempts=sum(v['retries'] for v in events),retried_events=sum(v['retries']>0 for v in events),
        scope='One pulse, six separate phase positions. 20 kHz comparison at 50.4 V for intact cases only. '
              'A fixed phase current does not model a short-circuit interruption or coupled motor motion.')


def run(folder):
    source=folder/'board.json'
    rev=digest(BOARD)
    if json.loads((folder/'reconciliation.json').read_text())['board_sha256']!=rev:
        raise ValueError('Wrong board inventory')
    parts={r['function']:r for r in json.loads(source.read_text()).values() if r['function']}
    thresholds=rows(folder/'phase-limits.csv')
    inputs={source,HERE/'switch_sites.py',HERE/'switch_duty.py',DESIGN/'fields/link_caps.py',
            *[DESIGN/'fields'/(n+'.py') for n in ('edge_deck','edge_measure','edge_sweep','device',
                      'drive_cases','drive_checks','winding_spice','induction','loops')]}
    late_proof(folder,rev,inputs)
    files={name:[] for name in ('site-events','site-comparisons','site-drivers','site-devices')}
    for leg in LEGS:
        print('Checking',leg,flush=True)
        study(leg,rev,inputs,parts,thresholds,*files.values())
    compare_late(rows(WORK/'late_edges.csv'),files['site-events'])
    data=report(rev,*files.values())
    data['inputs']={str(p.relative_to(ROOT)):digest(p) for p in sorted(inputs)}
    data['files']={}
    for name,items in files.items():
        path=folder/(name+'.csv')
        table(path,items)
        data['files'][path.name]=digest(path)
    write(folder/'switch-sites.json',data)


if __name__=='__main__':
    run(OUT/'live')
