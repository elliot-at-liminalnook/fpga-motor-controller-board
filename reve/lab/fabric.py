"""Run the C study's pinned FPGA tools in a dedicated local E directory."""
from contextlib import contextmanager
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile
from unittest.mock import patch

from revc import build as vl,placement as pn,formal_run as fr,upstream as up

from .records import OUT,ROOT,check,digest

RTL=ROOT/'reve/controller/rtl'
LAB=ROOT/'reve/lab'
INPUTS=[__file__,vl.__file__,pn.__file__,fr.__file__,up.__file__,pn.MANIFEST,
        'revc/held.py',fr.ABC,*(up.IMPORT/f for f in ('sources.json','logic-packages.txt',
                                             'python-packages.txt','nix_runtime.py','provenance.py'))]
VARIANTS={
    'up5k':('ice40',['--up5k','--package','sg48']),
    'hx1k':('ice40',['--hx1k','--package','vq100']),
    'hx8k':('ice40',['--hx8k','--package','ct256']),
    '25k':('ecp5',['--25k','--package','CABGA256','--speed','6','--lpf-allow-unconstrained']),
    '12k':('ecp5',['--12k','--package','CABGA256','--speed','6','--lpf-allow-unconstrained'])}


def version():
    return dict(pins=vl.PINS,executables=vl.versions(),source='https://github.com/verilator/verilator',
                license='LGPL-3.0 or Artistic-2.0',authors='Wilson Snyder and contributors',
                change='Unmodified tool, custom experiments and harness only')


def compile_model(top,sources,test,flags=(),headers=()):
    target=vl.Target(top,tuple(RTL/name for name in sources),LAB/test,tuple(flags),
                     tuple(ROOT/name for name in headers))
    with patch.object(vl,'WORK',OUT):
        return vl.compile_top(top,target)


def simulate(exe,*args,timeout=120):
    cmd=['nice','-n','12',str(exe),*map(str,args)]
    r=sp.run(cmd,cwd=exe.parent,env=vl.environment(),timeout=timeout,stdin=sp.DEVNULL,
             capture_output=True,text=True)
    check(r.returncode==0,'simulation failed '+str(r.returncode)+' '+(r.stdout+r.stderr)[-1200:])
    return r.stdout


@contextmanager
def logic():
    OUT.mkdir(exist_ok=True)
    with patch.object(up,'WORK',OUT),fr.suite() as ctx:
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            v=up.isolate(['bash','-ec','yosys -V; abc -c version; z3 --version'],
                         Path(tmp),ctx[0],env=ctx[1]).stdout.splitlines()
        ctx[2]['versions']=v
        yield ctx


def plant(sources):
    return '\n'.join((RTL/p).read_text() for p in sources)


def proof(cases,tag):
    with logic() as ctx:
        root=OUT/'proofs'
        root.mkdir(exist_ok=True)
        fresh=Path(tempfile.mkdtemp(prefix=tag+'-',dir=root))
        print('Proof scratch',fresh,flush=True)
        rows=[fr.run_case(ctx,x,fresh) for x in cases]
        return rows,ctx[2]


def map_core(job,ctx,top,files,device,options='',flags=''):
    family,_=VARIANTS[device]
    job.mkdir(exist_ok=True,parents=True)
    (job/'map.json').unlink(missing_ok=True)
    names=[]
    for file in files:
        check(re.fullmatch(r'[A-Za-z0-9_]+\.sv',file),'unexpected input')
        (job/file).write_bytes((RTL/file).read_bytes())
        names.append(file)
    command=(f'read_verilog -sv {flags} '+' '.join(names)+
             f'; synth_{family} -top {top} {options} -json map.json; check -assert')
    log=up.isolate(['yosys','-Q','-T','-p',command],job,ctx[0],env=ctx[1],timeout=300)
    (job/'synth.log').write_text(log.stdout+log.stderr)
    return dict(command=command,mapped=digest(job/'map.json'))


def placement(job,ro,device,rate,seed):
    family,target=VARIANTS[device]
    binpath=pn.TOOL.replace('ice40',family)
    out=job/f'report-{device}-{seed}.json'
    out.unlink(missing_ok=True)
    args=[binpath,'--json','map.json',*target,'--freq',str(rate),'--threads','1','--seed',str(seed),
          '--timing-allow-fail','--report',out.name]
    log=up.isolate(args,job,ro,timeout=480)
    (job/f'{device}-{seed}.log').write_text(log.stdout+log.stderr)
    check('Program finished normally' in log.stderr,'missing route')
    data=json.loads(out.read_text())
    ((name,clock),)=data['fmax'].items()
    check(clock['constraint']==rate and clock['achieved']>0 and 'clk' in name,'wrong clock')
    used=data['utilization']
    groups=['TRELLIS_COMB','TRELLIS_FF','DP16KD','MULT18X18D','TRELLIS_IO'] if family=='ecp5' else [
           'ICESTORM_LC',None,'ICESTORM_RAM','ICESTORM_DSP','SB_IO']
    summary={}
    valid=True
    for name,key in zip(('logic','ff','ram','dsp','io'),groups,strict=True):
        u=used.get(key,dict(used=0,available=0))
        cnt=int(u['used']);limit=int(u['available'])
        summary.update({name:cnt,name+'_total':limit})
        if name!='io' and cnt>.8*limit:valid=False
    paths={}
    for row in data['critical_paths']:
        def source(k):return 'pin' if row[k]=='<async>' else 'reg'
        label=source('from')+'_'+source('to')+'_ns'
        paths[label]=round(sum(u['delay'] for u in row['path']),4)
    check(abs(paths['reg_reg_ns']-1000./clock['achieved'])<.003,'floor path')
    paths={k+'_ns':paths.get(k+'_ns','') for k in ('reg_reg','pin_reg','reg_pin','pin_pin')}
    warnings=[v for v in log.stderr.splitlines() if 'Warning:' in v]
    return dict(chip=device,seed=seed,screen_MHz=rate,achieved_MHz=round(clock['achieved'],4),
                resources=int(valid),timing=int(clock['achieved']>=rate),
                screen=int(valid and clock['achieved']>=rate),**summary,**paths,
                warnings=len(warnings))


def place(tag,top,files,devices,rate,seeds,options=None,flags=''):
    ro=pn.packages()
    options=options or {}
    rows=[];builds={}
    with logic() as ctx:
        for device in devices:
            family,_=VARIANTS[device]
            job=OUT/'route'/tag/family
            if family not in builds:
                builds[family]=map_core(job,ctx,top,files,device,options.get(family,''),flags)
            for seed in seeds:
                r=placement(job,ro,device,rate,seed)
                print(tag,device,seed,r['achieved_MHz'],r['logic'],r['ram'],r['io'],r['screen'],flush=True)
                rows.append(r)
    info=dict(versions=ctx[2]['versions'],tools=ctx[2]['packages'],builds=builds,
        pnr=dict(closure=pn.PIN,project='https://github.com/YosysHQ/nextpnr',release='0.11.1',
         license='ISC',authors='Claire Wolf, David Shah and contributors',change='unmodified',
         devices={key:VARIANTS[key] for key in devices}))
    return rows,info
