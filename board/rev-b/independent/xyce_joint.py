"""Load both drain and gate driver with the as-wired detectors."""
from dataclasses import replace
from case_xyce import batch,load_csv,translate,verdict,PCB,sha

# Explicit paired scope. The initial sparse ngspice screen stalled on 22 other
# cases. See DETECTOR.md. Xyce runs the entire lead and polarity study.
PAIRED={('p_normal','study',0),('p_normal','study',4),('p_loose','late',0),
        ('p_sharp','coupling',0),('p_weak','leak',0),('p_weak','leak',4),
        ('n_loose','cold',0),('n_loose','late',0),('n_sharp','coupling',0),
        ('p_normal_full','study',0)}


def cases():
    from detect_joint import first
    pulses=dict(first())
    for sign in ('p','n'):
        for name,corner in [('normal','study'),('normal_full','study'),('sharp','coupling'),
                            ('weak','leak'),('loose','cold'),('loose','late')]:
            label=f'{sign}_{name}'
            for lead in ((0,) if label.endswith('_full') else (0,4,12)):
                yield (label,corner,lead),pulses[label]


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


def combined(job,env):
    import detect_joint as j
    data={}
    paired={}
    parts=j.check_parts()
    for (name,corner,lead),pulse in cases():
        key=f'joint_{name}_{corner}_{lead}'
        path=job.work/key
        path.mkdir()
        p=replace(pulse,pin_pf=5.,step=.5,scale=8.,reltol=1.e-5)
        c=j.actual(corner,parts)
        raw,cols,cap=j.deck(p,c,lead)
        if sha(PCB) not in raw:
            raise ValueError('Changed board during coupled study')
        code,labels=translate_joint(raw,cols,p)
        (path/'input.cir').write_text(raw)
        (path/'xyce.cir').write_text(code)
        if (name,corner,lead) in PAIRED:
            print('ngspice comparison',key,flush=True)
            if (name,corner,lead)==('p_weak','leak',4):
                p_ng=replace(p,step=.3,method='trap',reltol=5.e-6)
            else:
                p_ng=p
            paired[key]=j.run(p_ng,c,lead,path/'paired')
            job.retain(*(path/'paired'/item for item in ['run.log','input.cir','wave.dat']))
        data[key]=(p,c,cols,cap,labels,lead)
    assert len(data)==32 and len(paired)==10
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
            errors=[k for k,limit in [('peak_V',max(.25,.01*r['peak_V'])),
                         ('channel_uJ',max(1.,.02*r['channel_uJ'])),
                         ('Lmin_V',.010),('Hmin_V',.010),('Hmax_V',.025),('Lmax_V',.025)]
                    if abs(r[k]-q[k])>limit]
            if errors:
                mismatch.append(key)
                checks[key]['errors']=errors
        for t in 'HL':
            if (q[t+'min_V']<-.30 or q[t+'max_V']>(15.275 if t=='H' else 15.39)*p.bias+.30
                or q[t+'reverse_V']>200. or q[t+'DS_mA']>625. or q[t+'NEG_mA']>300.):
                flags.append(key+' '+t)
        if q['above_ns']>=50. or q['peak_V']>160.:
            flags.append(key+' switching')
    worst=max(abs(row['xyce']['peak_V']-checks[k.rsplit('_',1)[0]+'_0']['xyce']['peak_V'])
              for k,row in checks.items())
    low=min(row['xyce'][t+'min_V'] for row in checks.values() for t in 'HL')
    high=max(row['xyce'][t+'max_V'] for row in checks.values() for t in 'HL')
    pulse=max(row['xyce'][t+'DS_mA'] for row in checks.values() for t in 'HL')
    job.case('Two-way detector loading',verdict(not mismatch),
             f'32 coupled Xyce tests, 10 compared with ngspice, {len(mismatch)} disagreements. '
             '30 frozen at 10 MHz, two with frequency dependence. 22 single-solver cases '
             'after time step failures in the earlier ngspice screen.',rows=checks,different=mismatch)
    job.case('Detector lead sensitivity',verdict(not flags),
             f'Xyce only across the full set. Pin {low:.4f} to {high:.4f} V. Diode peak {pulse:.1f} mA. '
             f'0, 4 and 12 nH. Switch peak shift up to {worst:.3f} V vs zero lead. '
             f'{len(flags)} voltage, current or filter flags. Conduction and lead estimates only.',
             flags=flags)
