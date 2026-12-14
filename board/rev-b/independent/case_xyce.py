"""Matched switching, fault pin, brake supply and rail checks with open-source Xyce."""
from dataclasses import asdict, replace
import re
import subprocess
import sys
from provenance import HERE, DESIGN, PCB, read, sha
from isolate import launch
from nix_runtime import XYCE, PREFIX, runtime

METHOD=('Sandia Xyce 7.10.0 open-source release, signed NixOS serial build, unmodified. '
        'The adapter adds expression braces, a 10⁻²¹ F CJO term to activate diode transit charge, '
        'a phase current ramp for the DC operating point where needed, and Xyce solver commands. '
        'Both solvers use the same component equations and coupled impedances. '
        'Both solvers test identical imposed drain traces and separate two-way loading. Regulator sources '
        'are prescribed ramps or current limits. Neither simulator proves silicon survival.')
F=DESIGN/'fields'
ART=DESIGN/'out'/'fields'
LOCK=HERE/'xyce-runtime.json'
EXE=PREFIX+XYCE+'/bin/Xyce'
EDGE_NAMES=('normal','sharp','old','loose','weak')


def inputs():
    fields=('metal loads sheets loops division loop_basis winding_spice induction rail_result '
            'rail_budget guard_screen brake_spice inrush device edge_deck edge_measure edge_sweep '
            'drive_cases desat boost_screen detect_fitted detect_joint fault_supply trip_spice trip_study').split()
    return [HERE/'xyce_batch.py',HERE/'xyce_joint.py',HERE/'xyce_refine.py',HERE/'nix_runtime.py',LOCK,ART/'metal.zip',
            *[ART/'loops'/n/'AU.json' for n in ['eddy','eddy_tall']],
            *[F/(k+'.py') for k in fields],
            *[DESIGN/(k+'.py') for k in ('bridge design buck supply link module safety feedback network catalog').split()]]


def validate(record):
    if record.get('runtime')!=read(LOCK)['packages']:
        raise ValueError('No matching Xyce build')
    runtime(LOCK)
    validate_matrix(record)


def validate_matrix(record):
    from xyce_joint import case_keys,MODELS
    for model,study,leads in MODELS:
        pair,=[x for x in record['cases'] if x['name']==study]
        expected={f'{model}_{label}_{corner}_{lead}' for label,corner,lead in case_keys()}
        if set(pair['rows'])!=expected or len(expected)!=32:
            raise ValueError('Incomplete detector matrix')
        missing={k for k,v in pair['rows'].items() if v['ngspice'] is None}
        if missing!=set(pair['missing']) or (missing and pair['status']!='failed execution'):
            raise ValueError('Missing detector rows incorrectly classified')
        mismatch={k for k,v in pair['rows'].items() if v.get('errors')}
        if mismatch!=set(pair['different']) or (not missing and pair['status']!=verdict(not mismatch)):
            raise ValueError('Mismatched detector rows incorrectly classified')
        lead,=[x for x in record['cases'] if x['name']==leads]
        if lead['status']!=verdict(not lead['flags']):
            raise ValueError('Detector result conflicts with recorded flags')
    cap,=[x for x in record['cases'] if x['name']=='Capacitance placement']
    if len(cap['difference'])!=32 or cap['status']!=verdict(not cap['flags']):
        raise ValueError('Missing or inconsistent capacitance check')
    from xyce_refine import validate
    validate(record)


def translate(text,columns,relative,absolute,*,method='gear',transit=True):
    """Translate only our own restricted transient decks. Preserve all physical elements."""
    prefix,opts=text.split('.options',1)
    segment=opts.split('.control',1)[0]
    tran=next(s for s in segment.splitlines() if s.startswith('.tran '))
    if not columns or 'uic' in tran.lower() or method not in ('gear','trap'):
        raise ValueError('Unsupported transient')
    body=[]
    for i,s in enumerate(prefix.splitlines()):
        if i>0 and re.match('^[Bb]',s):
            match=re.fullmatch(r'(\w+\s+\S+\s+\S+\s+[VIvi]=)(.+)',s)
            if not match:
                raise ValueError('Unrecognized behavioral card '+s)
            s=match[1]+'{'+match[2]+'}'
        # None of these runs uses UIC. ngspice initializes capacitors
        # from the DC solution. Xyce otherwise forces explicit ICs,
        # introducing a singular voltage loop for two detector capacitors.
        if s.startswith('C') and ' ic=' in s:
            s=re.sub(r' ic=[+-]?[0-9.eE+-]+$','',s)
            if ' ic=' in s:
                raise ValueError('Unknown capacitor initialization')
        # Xyce 7.10 N_DEV_Diode.C computes TT * Id only for nonzero CJO.
        # The control deliberately preserves the omitted-CJO failure.
        if transit and s.startswith('.model ') and ' tt=' in s and 'cjo=' not in s.lower():
            s=s.replace(' tt=',' cjo=1e-21 tt=')
        body.append(s)
    return '\n'.join([*body,
        f'.options timeint method={method} reltol={relative:g} abstol={absolute:g} maxord=2',
        tran,'.print tran format=csv precision=15 '+' '.join(columns),'.end',''])


def load_csv(folder,columns,end):
    import numpy as np
    path=folder/'xyce.cir.csv'
    with path.open() as f:
        first=f.readline().strip().upper()
    expected=','.join(['TIME',*columns]).upper()
    if first!=expected:
        raise ValueError(f'Missing or reordered fields {first[:120]} vs {expected[:120]}')
    a=np.loadtxt(path,delimiter=',',skiprows=1,ndmin=2)
    if (a.shape[1]!=1+len(columns) or len(a)<2 or not np.isfinite(a).all() or
        (np.diff(a[:,0])<=0.).any() or abs(a[-1,0]-end)>max(1.e-13,end*1.e-8)):
        raise ValueError(f'Invalid Xyce series in {folder.name}, ended at {a[-1,0]} s')
    return a.T


def batch(job,env,names,*,separate=False):
    print('Simulating',len(names),'matched Xyce transients, starting with',names[0],flush=True)
    try:
        launch(job.tool,['/adapter/xyce_batch.py',*names],job.work,directory='/work',
               mounts=env,env={'XYCE':EXE,'LD_LIBRARY_PATH':''},output=job.log,timeout=1200)
    except subprocess.CalledProcessError:
        job.log.flush()
        job.retain(job.work/'log.txt')
        raise RuntimeError((job.work/'log.txt').read_text().splitlines()[-1]) from None
    for name in names:
        folder=job.work/name
        job.retain(*[folder/k for k in ('input.cir','xyce.cir','xyce.log','xyce.cir.csv')])
        if not separate:
            job.retain(folder/'run.log',folder/'wave.dat')


def verdict(ok):
    return 'pass' if ok else 'disagreement'


def ramps(job,env):
    from brake_spice import Case,prepare,actual,OLD
    from winding_spice import run_spice
    from inrush import capacitance
    from rail_budget import stages
    import numpy as np
    items={}
    cols='v(vcc) v(ref) v(vmon) v(call) v(gate)'.split()
    for label,config in [('former',OLD),('board',actual())]:
        for bank in (1,2):
            for name,us,link,scale in [('start',2000.,50.4,1.),('fast',12./.175,50.4,1.13),
                                       ('regen',2000.,60.,1.)]:
                key=f'{label}_{bank}_{name}'
                setup=Case(key,12.,us,link,bank,scale,step=.15 if us>300 else .025)
                text=prepare(setup,config)
                folder=job.work/key
                t=run_spice(text,folder)
                (folder/'xyce.cir').write_text(translate(text,cols,1.e-6,1.e-9))
                items[key]=(config,setup,t.T)
    controls={}
    for rail,current in [('DRV15',1.2),('SAFE12',1.75),('5V',2.),('3V3',1.)]:
        cu=capacitance(rail)
        v=stages[rail].volts
        end=1.1*cu*v/current
        key='charge_'+rail
        # Constant current for the open-loop charge bound. UIC is unnecessary.
        text=f"""Ideal charge screen {rail}, no loads
Iramp 0 cap PWL(0 0 1n {current})
Cstorage cap 0 {cu}u
Rleak cap 0 1e9
.options method=gear reltol=1e-7 maxord=2 abstol=1e-10
.tran .01u {end}u 0 .01u
.control
set wr_singlescale
set numdgt=14
run
wrdata wave.dat v(cap)
quit
.endc
.end
"""
        folder=job.work/key
        t=run_spice(text,folder)
        (folder/'xyce.cir').write_text(translate(text,['v(cap)'],1.e-7,1.e-10))
        controls[key]=(cu,v,current,t.T)
    batch(job,env,[*controls,*items])
    data=[]
    for key,(cu,v,i,p) in controls.items():
        q=load_csv(job.work/key,['v(cap)'],p[0,-1])
        expected=v*cu/i+.0005
        delays=[float(np.interp(v,row[1],row[0])*1.e6) for row in (p,q)]
        data.append(dict(rail=key[7:],volts=v,uF=cu,charge_A=i,analytic_us=expected,ngspice_us=delays[0],
                         xyce_us=delays[1],error_us=max(abs(t-expected) for t in delays)))
    e=max(row['error_us'] for row in data)
    job.case('Supply capacitor charge bounds',verdict(e<.002),
             f'Four rails, maximum difference from C × V / I plus half the 1 ns edge {e*1000:.3f} ns. '
             'Limit 2 ns. Fixed current only. Soft-start, loads and control stability remain open.',rows=data)
    results={}
    for key,(cfg,setup,p) in items.items():
        q=load_csv(job.work/key,cols,p[0,-1])
        def metrics(row):
            t,supply,ref,mon,call,gate=row
            dt=np.diff(t)
            return dict(peak_V=float(max(gate)),active_us=float(np.sum(dt[(gate[1:]>=4.5)&
                         (supply[1:]>=4.5)])*1.e6),ref_V=float(np.interp(cfg.start/setup.slope*1.e-6,t,ref)))
        a,b=metrics(p),metrics(q)
        good=(abs(a['peak_V']-b['peak_V'])<=.03 and abs(a['ref_V']-b['ref_V'])<=.003
              and abs(a['active_us']-b['active_us'])<=.5 and (a['peak_V']>4.5)==(b['peak_V']>4.5))
        results[key]=dict(ngspice=a,xyce=b,pass_comparison=bool(good),input=asdict(setup))
    normal=max(r[t]['active_us'] for k,r in results.items() if 'board' in k and 'regen' not in k
               for t in ('xyce','ngspice'))
    previous=max(r[t]['active_us'] for k,r in results.items() if 'former' in k and 'regen' not in k
                 for t in ('xyce','ngspice'))
    on=min(r[t]['active_us'] for k,r in results.items() if 'board' in k and 'regen' in k
           for t in ('xyce','ngspice'))
    ok=all(v['pass_comparison'] for v in results.values()) and normal==0 and previous>0 and on>0
    job.case('Brake request during SAFE12 startup',verdict(ok),
             f'At 50.4 V the former circuit falsely drives a gate for up to {previous:.2f} µs. '
             f'The present board reaches {normal:.3f} µs. At 60 V both brake commands appear. '
             'Both banks, 2 ms and 68.57 µs ramps. Allow 0.5 µs width, 30 mV gate and 3 mV reference.',rows=results)



def edge_metrics(p,wave):
    from edge_measure import edges
    import numpy as np
    t=wave['t']
    a,b=p.first,p.other
    start=t<p.fall
    stable=(t>=p.fall-40.)&(t<=p.fall-20.)
    current=wave[a+'channel']
    active=wave[a+'v']
    at=edges(active,t,p.bus*.1,False)
    bt=edges(active,t,p.bus*.90)
    near=edges(active,t,p.bus*.50,False)
    far=edges(active,t,p.bus*.50)
    on=float(near[(near>=p.start)&(near<p.fall)][0])
    off=float(far[far>=p.fall][0])
    energy=np.trapezoid(current*active,t)
    voltage=np.maximum(wave['Hv'],wave['Lv'])
    initial=t<p.start*.70
    if np.max(abs(wave[b+'diode'][initial]-abs(p.amp)))>.002:
        raise ValueError('Freewheel current differs by over 2 mA')
    if not np.allclose(wave['Hv'][initial]+wave['Lv'][initial],p.bus,atol=.001,rtol=0.):
        raise ValueError('Incorrect DC supply during freewheel')
    return {k:float(x) for k,x in dict(upperV=max(wave['Hv']),lowerV=max(wave['Lv']),
        turnOnV=max(voltage[start]),turnOffV=max(voltage[~start]),
        idleGateV=max(wave[b+'gate']),peakIdleA=max(wave[b+'channel']),peakChannelA=max(current),
        on10_ns=at[0]-p.start,off90_ns=bt[bt>p.fall][0]-p.fall,
        activeEdge_uJ=(energy-(off-on)*np.mean((active*current)[stable]))*.001).items()}


def edge_errors(a,b):
    def close(k,absolute,rel=0.):
        return abs(a[k]-b[k])<=max(absolute,abs(a[k])*rel)
    errors=[k for k in ('upperV','lowerV','turnOnV','turnOffV') if not close(k,.25,.01)]
    errors.extend(k for k in ('on10_ns','off90_ns') if not close(k,2.,.02))
    for k,ma,rel in [('idleGateV',.05,0.),('peakIdleA',.10,.10),
                     ('peakChannelA',.5,.02),('activeEdge_uJ',1.,.02)]:
        if not close(k,ma,rel):
            errors.append(k)
    if any((max(a['upperV'],a['lowerV'])>=v)!=(max(b['upperV'],b['lowerV'])>=v)
           for v in (160.,200.)):
        errors.append('voltage classification')
    return errors


def switching(job,env):
    from edge_deck import build,run as ng
    from drive_cases import first
    cases={}
    for name,pulse in first():
        if not name.endswith('_full') or name[2:-5] not in EDGE_NAMES:
            continue
        if sha(PCB) not in build(pulse)[0]:
            raise ValueError('Wrong geometry in switching test')
        print('ngspice',name,flush=True)
        root=job.work/name
        text,vec,_,_=build(pulse)
        names=['Hv','Lv','Hgate','Lgate','Hchannel','Lchannel','Hdiode','Ldiode']
        cols=[vec[n] for n in names]
        w=ng(pulse,root)
        code=translate(text,cols,1.e-5,1.e-8)
        if 'loose' in name:
            # Solve the initial freewheel operating point by continuation on
            # Iphase. No alteration to current during the transient.
            step=.1 if pulse.amp>0 else -.1
            op=('.options nonlin continuation=1\n.options loca stepper=0 predictor=0 '
                f'stepcontrol=1 conparam=Iphase initialvalue={step} maxvalue={max(0,pulse.amp)} '
                f'minvalue={min(0,pulse.amp)} initialstepsize={step} minstepsize=0.00001 '
                'maxstepsize=5 maxsteps=100 maxnliters=200 aggressiveness=1.0\n')
            code=code.replace('.options timeint',op+'.options timeint')
        (root/'xyce.cir').write_text(code)
        cases[name]=(pulse,names,cols,w)
    if len(cases)!=2*len(EDGE_NAMES):
        raise ValueError('Missing pulse type or polarity')
    batch(job,env,list(cases))
    records={}
    for name,(p,names,cols,w) in cases.items():
        raw=load_csv(job.work/name,cols,p.stop*1.e-9)
        x=dict(zip(['t',*names],raw,strict=True))
        x['t']*=1.e9
        a,b=edge_metrics(p,w),edge_metrics(p,x)
        records[name]=dict(ngspice=a,xyce=b,errors=edge_errors(a,b),settings=asdict(p))
    for key in EDGE_NAMES:
        pairs={k:v for k,v in records.items() if k[2:-5]==key}
        def peak(which):
            return max(max(v[which]['upperV'],v[which]['lowerV']) for v in pairs.values())
        v,w=peak('ngspice'),peak('xyce')
        missed=sorted({e for val in pairs.values() for e in val['errors']})
        status=not missed and (key!='old' or min(v,w)>200.)
        p=cases['p_'+key+'_full'][0]
        job.case('A-U '+key+' with both polarities',verdict(status),
                 f'{p.bus:g} V and ±{p.amp:g} A. Peaks {v:.2f} V ngspice and {w:.2f} V Xyce. '+
                 ('Both exceed 200 V. ' if min(v,w)>200. else '')+
                 ('Differences in '+', '.join(missed)+'.' if missed else 'All selected comparisons within tolerance.'),
                 rows=pairs)
    return cases


def detector(job,env,switches):
    from desat import corners,analyse,check_parts,output
    from detect_fitted import actual,estimate
    from edge_measure import edges
    import numpy as np
    fitted=check_parts()
    items={}
    cols='v(drain) v(des) v(sense) i(Vtest) i(Vsink) v(active)'.split()
    def include(key,case,t,v,start,fall,stationary=False,drive=None):
        folder=job.work/key
        reference=analyse(case,t,v,start,fall,folder,steady=stationary,drive=drive)
        deck=(folder/'input.cir').read_text()
        x=translate(deck,cols,1.e-5,1.e-8)
        x=re.sub(r'(?m)^\.tran 0\.5n (\S+) 0 0\.5n$',r'.tran 0.25n \1 0 0.25n',x)
        (folder/'xyce.cir').write_text(x)
        items[key]=(reference,case,start,fall,float(t[-1]),stationary)
    def make(key,topology):
        if topology=='fitted':
            return actual(key,fitted)
        return replace(corners()[key],remote='' if topology=='local' else 'NZ')
    for topology in ('local','remote','fitted'):
        for corner in ('study','early','hot'):
            case=make(corner,topology)
            end=100.+(estimate(case) if case.assist else case.flat())+200.
            include(topology+'_fixed_'+corner,case,[0.,end],[60.3,60.3],100.,end+50.,True)
        for pol in ('p','n'):
            for name,which,examples in [('normal','idle',('study','cold','coupling')),
                                        ('normal','active',('study',)),
                                        ('loose','idle',('cold',)),
                                        ('weak','active',('early','leak'))]:
                p,_,_,w=switches[pol+'_'+name+'_full']
                active=which=='active'
                when=(p.start,p.fall) if active else (p.stop+500.,p.stop+1000.)
                for example in examples:
                    c=make(example,topology)
                    key='_'.join((topology,pol,name,which,example))
                    tag=p.first if active else p.other
                    include(key,c,w['t'],w[tag+'v'],*when,drive=output(p,w,tag) if c.assist else None)
    batch(job,env,list(items))
    values={}
    for key,(p,c,start,fall,end,fixed) in items.items():
        ns,drain,pin,node,sense,clamp,en=load_csv(job.work/key,cols,end*1.e-9)
        ns*=1.e9
        hit=edges(pin,ns,c.threshold)
        above=(ns>=start)&(ns<=fall)&(pin>=c.threshold)
        transitions=np.diff(np.r_[0,above.astype(int),0])
        left=np.flatnonzero(transitions>0)
        right=np.flatnonzero(transitions<0)-1
        q=dict(maxV=float(max(pin)),minV=float(min(pin)),anodeMinV=float(min(node)),
               anodeMaxV=float(max(node)),crosses_ns=float(hit[0]-start) if len(hit) else -1.,
               above_ns=float(max(ns[right]-ns[left],default=0.)))
        mismatches=[k for k in ('minV','maxV','anodeMinV','anodeMaxV')
                    if abs(q[k]-p[k])>.01]
        for k in ('crosses_ns','above_ns'):
            if (q[k]<0)!=(p[k]<0) or abs(q[k]-p[k])>max(2.,.001*abs(p[k])):
                mismatches.append(k)
        if abs(np.loadtxt(job.work/key/'wave.dat',max_rows=1)[2]-pin[0])>.0002:
            mismatches.append('starting pin voltage')
        if (q['minV']<-.30)!=(p['minV']<-.30) or (q['above_ns']>=50.)!=(p['above_ns']>=50.):
            mismatches.append('detector limit classification')
        exact=estimate(c) if fixed else None
        if fixed and max(abs(x['crosses_ns']-exact) for x in (p,q))>max(1.,exact*.001):
            mismatches.append('two-capacitor solution')
        values[key]=dict(ngspice={k:float(p[k]) for k in q},xyce=q,case=asdict(c),
                         failed=mismatches,analytic_ns=exact)
    for code,title in [('local','Control. Clamps at the pin'),('remote','Control. Clamps beyond 1 kΩ'),
                       ('fitted','Board. 3.9 kΩ charge path, 330 pF, BAV21WS')]:
        selected={k:v for k,v in values.items() if k.startswith(code)}
        study=selected[code+'_p_normal_idle_study']
        low=min(v[t]['minV'] for v in selected.values() for t in ('ngspice','xyce'))
        delay=max(v[t]['crosses_ns'] for k,v in selected.items() for t in ('ngspice','xyce') if '_fixed_' in k)
        bad=[k for k,v in selected.items() if v['failed']]
        job.case(title,verdict(not bad),
                 f"Idle low-side detector at +60 A and 50.4 V reaches {study['ngspice']['minV']:.4f} V "
                 f"and {study['xyce']['minV']:.4f} V. Lowest across {len(selected)} cases {low:.4f} V. "
                 f"Longest constant-drain delay {delay/1000:.3f} µs. {len(bad)} solver disagreements. "
                 "Treat −0.30 V as the lower limit.",rows=selected)
    job.data['protection_note']='Numerical agreement can reproduce an unsafe voltage. No fault survival claim.'


def run(job):
    sys.path.insert(0,str(DESIGN))
    sys.path.insert(0,str(F))
    try:
        env=runtime(LOCK)
    except FileNotFoundError as exc:
        job.case('Signed runtime','skipped',str(exc))
        return
    job.data['runtime']=read(LOCK)['packages']
    job.data['ngspice']=subprocess.check_output(['ngspice','-v'],text=True).strip()
    version=job.work/'version.txt'
    with version.open('w') as log:
        launch(job.tool,[EXE,'-v'],job.work,run_python=False,mounts=env,output=log,
               env={'LD_LIBRARY_PATH':''},directory='/work')
    job.retain(version)
    if '7.10.0-opensource' not in version.read_text():
        raise ValueError('Unrecognized Xyce build')
    diffusion(job,env)
    ramps(job,env)
    switches=switching(job,env)
    detector(job,env,switches)
    unpowered(job,env)
    from xyce_joint import combined
    combined(job,env)



def diffusion(job,env):
    """Compare the exact integral of transit charge to a matched zero-TT diode."""
    from winding_spice import run_spice
    import numpy as np
    text="""One reverse pulse, all four diodes receive the same voltage
Bcommand in 0 V=.25-.55*tanh((time-10.5n)/.5n)
Vbase in base 0
Vzero in bare 0
Vtiny in tiny 0
Vmore in more 0
Dref base 0 fixed
Dtest bare 0 omit
Dsmall tiny 0 small
Dmore more 0 more
.model fixed D(is=1e-10 n=1.5 tnom=27)
.model omit D(is=1e-10 n=1.5 tnom=27 tt=42n)
.model small D(is=1e-10 n=1.5 tnom=27 tt=42n cjo=1e-21)
.model more D(is=1e-10 n=1.5 tnom=27 tt=42n cjo=1e-18)
.options method=gear reltol=1e-7 maxord=2 abstol=1e-11
.tran .005n 24n 0 .005n
.control
set wr_singlescale
set numdgt=15
run
wrdata wave.dat i(Vbase) i(Vzero) i(Vtiny) i(Vmore)
quit
.endc
.end
"""
    key='diode_control'
    p=job.work/key
    ng=run_spice(text,p).T
    cols='i(Vbase) i(Vzero) i(Vtiny) i(Vmore)'.split()
    (p/'xyce.cir').write_text(translate(text,cols,1.e-5,1.e-8,transit=False))
    batch(job,env,[key])
    xy=load_csv(p,cols,24.e-9)
    def result(wave):
        t,ref,*variants=wave
        expect=42.*(ref[0]-ref[-1])
        q=[float(np.trapezoid(ref-v,t)*1.e9) for v in variants]
        return dict(expected_nC=float(expect),default_nC=q[0],sentinel_nC=q[1],larger_nC=q[2],
                    ratio=[float(v/expect) for v in q])
    a,b=map(result,[ng,xy])
    ok=(min(a['expected_nC'],b['expected_nC'])>1. and abs(b['expected_nC']/a['expected_nC']-1.)<.002
        and max(abs(v-1.) for v in [*a['ratio'],*b['ratio'][1:]])<.002 and abs(b['ratio'][0])<.001)
    job.case('Transit charge positive and negative controls',verdict(ok),
             f"For 42 ns × change in forward current, expect {a['expected_nC']:.4f} nC. "
             f"With CJO omitted, ngspice and Xyce give {a['default_nC']:.4f} and {b['default_nC']:.4f} nC. "
             f"Xyce gives {b['sentinel_nC']:.4f} nC at 10⁻²¹ F and {b['larger_nC']:.4f} nC at 10⁻¹⁸ F.",
             ngspice=a,xyce=b)
    if not ok:
        raise ValueError('Transit charge calibration failed')

def unpowered(job,env):
    """Compare fast back-drive, a slow ramp and hot leakage at zero supply."""
    from fault_supply import powerless
    from desat import check_parts
    from boost_screen import candidate
    from detect_fitted import actual
    cols=['v(des)','v(sense)','v(gate)']
    items={}
    fitted=check_parts()
    for version,case in [('before',candidate('cold',*fitted)),('fitted',actual('cold',fitted))]:
        for name,rise,leak in [('step',10.,0.),('slow',1.e6,0.),('leak',1.e5,15.),('extreme',1.e5,100.)]:
            key='inactive_'+version+'_'+name
            folder=job.work/key
            d=powerless(case,rise,folder,leak_uA=leak)
            # Use the same settings as the other detector runs. At tighter
            # settings Xyce 7.10 is unable to advance through the 10 ns edge.
            translated=translate((folder/'input.cir').read_text(),cols,1.e-5,1.e-8)
            (folder/'xyce.cir').write_text(translated)
            items[key]=(d,(60100.+2*rise)*1.e-9)
    batch(job,env,list(items))
    paired={}
    for key,(ref,end) in items.items():
        _,pin,_,gate=load_csv(job.work/key,cols,end)
        q=dict(low_V=float(min(pin)),high_V=float(max(pin)),gateMax_V=float(max(gate)))
        delta=max(abs(q[k]-ref[k]) for k in q)
        flag=q['high_V']>.30 or q['low_V']<-.30
        ok=delta<.005 and flag==(ref['above'] or ref['below'])
        paired[key]=dict(ngspice=ref,xyce=q,max_error_V=delta,same=bool(ok))
    bad=[key for key,v in paired.items() if not v['same']]
    expected=[paired['inactive_'+suffix]['xyce']['high_V'] for suffix in
              ('before_step','fitted_step','fitted_slow','fitted_leak','fitted_extreme')]
    okay=not bad and min(expected[0],expected[4])>.3
    job.case('VDD absent. Diode capacitance and injected current',verdict(okay),
             f'Both solvers use a free external gate with no internal clamp. 60.3 V in 10 ns, '
             f'5 pF vs 1.5 pF gives {expected[0]:.3f} vs {expected[1]:.3f} V in Xyce. '
             f'1 ms ramp {expected[2]:.3f} V. 100 µs ramp with 15 and 100 µA gives '
             f'{expected[3]:.3f} and {expected[4]:.3f} V. The last stress exceeds 0.30 V. '
             f'{len(bad)} differences beyond 5 mV or opposite limit classifications. '
             'These cases omit Miller injection.',rows=paired)
