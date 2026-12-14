"""Load both drain and gate driver with the as-wired detectors."""
from dataclasses import replace
from case_xyce import batch,load_csv,translate,verdict,PCB,sha


def case_keys():
    for sign in ('p','n'):
        for name,corner in [('normal','study'),('normal_full','study'),('sharp','coupling'),
                            ('weak','leak'),('loose','cold'),('loose','late')]:
            label=f'{sign}_{name}'
            for lead in ((0,) if label.endswith('_full') else (0,4,12)):
                yield label,corner,lead


def cases():
    from detect_joint import first
    pulses=dict(first())
    for key in case_keys():
        yield key,pulses[key[0]]


def translate_joint(raw,cols,p):
    c=[v.replace('i(v.xoc','i(xoc').replace('.vtest',':vtest').replace('.vsink',':vsink')
       .replace('.sense',':sense') for v in cols.values()]
    code=translate(raw,c,1.e-5,1.e-8)
    step=.1 if p.amp>0 else -.1
    op=('.options nonlin continuation=1\n.options loca stepper=0 predictor=0 '
        f'stepcontrol=1 conparam=Iphase initialvalue={step} maxvalue={max(0,p.amp)} '
        f'minvalue={min(0,p.amp)} initialstepsize={step} minstepsize=0.00001 '
        'maxstepsize=5 maxsteps=100 maxnliters=200 aggressiveness=1.0\n')
    return code.replace('.options timeint',op+'.options timeint'),c


def limits(q,bias):
    hits=[]
    for t,v in [('H',15.275),('L',15.39)]:
        if q[t+'min_V']<-.30:
            hits.append(t+' negative')
        for tag,bound in [('max_V',v*bias+.30),('reverse_V',200.),('DS_mA',625.),('terminal_mA',625.),('NEG_mA',300.)]:
            if q[t+tag]>bound:
                hits.append(t+' '+tag)
    if q['above_ns']>=50.:
        hits.append('filter')
    if q['peak_V']>160.:
        hits.append('switching')
    return hits


MODELS=[('joint','Two-way detector loading','Detector lead sensitivity'),
        ('junction','Diode junction loading','Internal capacitance lead sensitivity')]


def compare(r,q,bias):
    errors=[k for k,limit in [('peak_V',max(.25,.01*r['peak_V'])),
                 ('channel_uJ',max(1.,.02*r['channel_uJ'])),
                 ('Lmin_V',.010),('Hmin_V',.010),('Hmax_V',.025),('Lmax_V',.025)]
            if abs(r[k]-q[k])>limit]
    for tag in 'HL':
        for kind,absolute,relative in [('terminal_mA',5.,.05),('forward_nC',.025,.02),('back_nC',.025,.02)]:
            k=tag+kind
            if abs(r[k]-q[k])>max(absolute,relative*abs(r[k])):
                errors.append(k)
    errors.extend('classification '+f for f in sorted(set(limits(q,bias))^set(limits(r,bias))))
    return errors


def trial(job,env,model,study,leads):
    junction=model=='junction'
    import detect_joint as j
    data={}
    paired={}
    parts=j.check_parts()
    for (name,corner,lead),pulse in cases():
        key=f'{model}_{name}_{corner}_{lead}'
        path=job.work/key
        path.mkdir()
        p=replace(pulse,pin_pf=5.,step=.5,scale=8.,reltol=1.e-5)
        c=j.actual(corner,parts)
        raw,cols,cap=j.deck(p,c,lead,junction)
        if sha(PCB) not in raw:
            raise ValueError('Changed board during coupled study')
        code,labels=translate_joint(raw,cols,p)
        (path/'input.cir').write_text(raw)
        (path/'xyce.cir').write_text(code)
        print('ngspice comparison',key,flush=True)
        dest=path/'paired'
        paired[key]=j.solve(p,c,lead,dest,junction)
        job.retain(*sorted(dest.glob('*/input.cir')),*sorted(dest.glob('*/run.log')))
        if paired[key] is not None:
            job.retain(dest/paired[key]['selected']/'wave.dat')
        data[key]=(p,c,cols,cap,labels,lead)
    assert len(data)==32 and set(paired)==set(data)
    missing=[k for k,v in paired.items() if v is None]
    batch(job,env,list(data),separate=True)
    checks={}
    flags=[]
    mismatch=[]
    for key,(p,c,cols,cap,labels,lead) in data.items():
        samples=load_csv(job.work/key,labels,p.stop*1.e-9)
        q=j.evaluate(p,c,cols,cap,samples)
        r=paired.get(key)
        checks[key]=dict(xyce=q,ngspice=r,lead_nH=lead)
        if r is not None:
            errors=compare(r,q,p.bias)
            if errors:
                mismatch.append(key)
                checks[key]['errors']=errors
        flags.extend(key+' '+f for f in limits(q,p.bias))
    worst=max(abs(row['xyce']['peak_V']-checks[k.rsplit('_',1)[0]+'_0']['xyce']['peak_V'])
              for k,row in checks.items())
    low=min(row['xyce'][t+'min_V'] for row in checks.values() for t in 'HL')
    high=max(row['xyce'][t+'max_V'] for row in checks.values() for t in 'HL')
    pulse=max(row['xyce'][t+'terminal_mA'] for row in checks.values() for t in 'HL')
    job.case(study,'failed execution' if missing else verdict(not mismatch),
             f'32 coupled Xyce tests, {32-len(missing)} compared with ngspice, {len(mismatch)} disagreements. '
             '30 frozen at 10 MHz, two with frequency dependence. '
             f'{len(missing)} unresolved ngspice cases.',rows=checks,different=mismatch,missing=missing)
    job.case(leads,verdict(not flags),
             f'Xyce extremes. Pin {low:.4f} to {high:.4f} V. Diode terminal peak {pulse:.1f} mA. '
             f'0, 4 and 12 nH. Switch peak shift up to {worst:.3f} V vs zero lead. '
             f'{len(flags)} voltage, current or filter flags. Conduction and lead estimates only.',
             flags=flags)
    return checks

def compare_placement(outer,inner):
    diffs={}
    for key,r in outer.items():
        a=r['xyce']
        b=inner['junction'+key[len('joint'):]]['xyce']
        row={}
        for metric,threshold in (('peak_V',.25),('channel_uJ',1.),('min_V',.010),('max_V',.025),
                                 ('terminal_mA',5.),('forward_nC',.025),('back_nC',.025)):
            relative={'peak_V':.01,'channel_uJ':.02,'terminal_mA':.05,'forward_nC':.02,'back_nC':.02}
            for tag in ([''] if metric in ('peak_V','channel_uJ') else 'HL'):
                k=tag+metric
                row[k]=dict(change=b[k]-a[k],tolerance=max(threshold,abs(a[k])*relative.get(metric,0.)))
        diffs[key]=row
    return diffs


def combined(job,env):
    direct,internal=[trial(job,env,*m) for m in MODELS]
    diffs=compare_placement(direct,internal)
    flags=[key+' '+metric for key,row in diffs.items()
           for metric,value in row.items() if abs(value['change'])>value['tolerance']]
    def worst(k,tags='HL'):
        return max(abs(row[t+k]['change']) for row in diffs.values() for t in tags)
    job.case('Capacitance placement',verdict(not flags),
             'Xyce matched pairs. Move the sense capacitance inside 1 ohm and include 0.1 fF at each body diode. '
             f"Max shifts {worst('peak_V',['']):.3f} V in switch peak, {worst('min_V')*1000:.2f} mV in pin minimum, "
             f"{worst('terminal_mA'):.2f} mA in diode peak. {len(flags)} exceed comparison bands. "
             'Sensitivity only. Both placements use simplified diode models.',flags=flags,difference=diffs)
    from xyce_refine import refine
    refine(job,env)
