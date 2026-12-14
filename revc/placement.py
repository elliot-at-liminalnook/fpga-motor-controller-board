"""Screen chip cost and register timing. No hardware image, pins or programming."""
from pathlib import Path
from functools import lru_cache
import json
import tempfile
import sys
import subprocess as sp
import argparse
from .formal_run import suite
from .upstream import IMPORT,isolate
from .spice import PINS
from .baseline import tab,save
from .held import WORK,HERE,EVIDENCE,digest,need,canonical,data_hash

MANIFEST=HERE/'reference/pnr.json'
PIN='5ac128a673e66fca4df2dfd4e9281e7b36d6ab7056b4c5b9fb5d1b1f05bb2a6a'
TOP=json.loads(MANIFEST.read_text())['top'][0]
TOOL='/nix/store/'+TOP+'/bin/nextpnr-ice40'
SOURCES=['pulse_guard.sv','guard_pins.sv']


@lru_cache(maxsize=1)
def packages(prepare=False):
    for key in ('provenance.py','nix_runtime.py'):
        need(digest(IMPORT/key)==PINS[key] and not (IMPORT/key).is_symlink(),'Verifier mismatch')
    need(digest(MANIFEST)==PIN,'Unpinned dependencies')
    code="""import sys,json
from pathlib import Path
sys.path.append(sys.argv[1])
import nix_runtime as v
root=Path(sys.argv[2])/'pnr'
v.CACHE=root/'cache'
v.STORE=root/'store'
prepare=sys.argv[4]=='1'
mounts=v.runtime(Path(sys.argv[3]),prepare=prepare,fetch=prepare)
print(json.dumps({dest:str(path) for dest,path in mounts.items()}))
"""
    paths=sp.check_output([sys.executable,'-I','-B','-c',code,str(IMPORT),str(WORK),
                           str(MANIFEST),str(int(prepare))],text=True)
    ro={k:Path(v) for k,v in json.loads(paths.splitlines()[-1]).items()}
    need(set(ro)=={'/nix/store/'+k for k in json.loads(MANIFEST.read_text())['packages']},
         'Runtime mismatch')
    return ro

CHIPS=(('lp384','cm49'),('hx1k','vq100'),('up5k','sg48'))
SEEDS=range(1,21)
CLOCK=51
SYNTH='read_verilog -sv '+' '.join(SOURCES)+'; synth_ice40 -top guard_pins -json map.json; check -assert'


def route(wd,ro,dev,pkg,seed):
    out=wd/'result.json'
    out.unlink(missing_ok=True)
    args=[TOOL,'--json','map.json','--'+dev,'--package',pkg,'--freq',str(CLOCK),'--threads','1',
          '--seed',str(seed),'--timing-allow-fail','--report',out.name]
    log=isolate(args,wd,ro)
    d=json.loads(out.read_text())
    ((key,f),)=d['fmax'].items()
    need('monitor_clk' in key and f['constraint']==CLOCK and f['achieved']>0,'Monitor clock')
    paths={}
    for row in d['critical_paths']:
        def node(k):
            return 'pins' if row[k]=='<async>' else 'clk'
        paths[node('from')+'_to_'+node('to')+'_ns']=round(sum(e['delay'] for e in row['path']),4)
    need(len(paths)==4 and abs(1000./f['achieved']-paths['clk_to_clk_ns'])<0.002,'Critical paths')
    util=d['utilization']
    io=util['SB_IO']['used']
    used=util['ICESTORM_LC']
    need(io==24 and used['used']>0,'Incomplete monitor interface')
    need('Program finished normally' in log.stderr,'Incomplete routing')
    return dict(chip=dev,package=pkg,seed=seed,logic_cells=used['used'],device_cells=used['available'],
                io=io,clock_target_MHz=CLOCK,maximum_MHz=round(f['achieved'],4),
                met=int(f['achieved']>=CLOCK),**paths)


def run(record=False):
    ro=packages()
    with tempfile.TemporaryDirectory(dir=WORK,prefix='ice-') as root:
        wd=Path(root)
        meta=dict(pins=PIN,upstream='https://github.com/YosysHQ/nextpnr',license='ISC',
                  credit='YosysHQ, Claire Wolf, David Shah and contributors. iCE40 via Project IceStorm.',
                  changes='None',sources={f:digest(HERE/'rtl'/f) for f in SOURCES},
                  runner=digest(Path(__file__)),command=SYNTH)
        ver=isolate([TOOL,'--version'],wd,ro)
        meta['version']=(ver.stderr+ver.stdout).strip()
        need('0.11.1' in meta['version'],'Solver version')
        for file in SOURCES:
            (wd/file).write_bytes((HERE/'rtl'/file).read_bytes())
        with suite() as (mnt,env,info):
            meta['synthesis']=[p for p in info['packages'] if p['name'] in ('yosys','abc')]
            isolate(['yosys','-Q','-T','-p',SYNTH],wd,mnt,env=env)
        meta['json_sha256']=digest(wd/'map.json')
        results=[]
        for dev,pkg in CHIPS:
            rows=[route(wd,ro,dev,pkg,i) for i in SEEDS]
            results.extend(rows)
            lim=[r['maximum_MHz'] for r in rows]
            print(dev,len(rows),'seeds',sum(r['met'] for r in rows),'met frequency',
                  min(lim),max(lim),'MHz',flush=True)
    data=tab(results)
    meta['report']=data_hash(data.encode())
    save(EVIDENCE/'placement.csv',data,record)
    save(EVIDENCE/'placement.json',canonical(meta),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    arg=parser.add_mutually_exclusive_group()
    arg.add_argument('--record',action='store_true')
    arg.add_argument('--prepare',action='store_true',help='fetch and verify pinned NixOS store paths')
    a=parser.parse_args()
    if a.prepare:
        print('Verified',len(packages(True)),'runtime objects')
    else:
        run(a.record)
