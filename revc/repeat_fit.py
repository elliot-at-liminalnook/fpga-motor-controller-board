"""Place the first and smaller repetition checkers on the same three device families."""
from pathlib import Path
import json
import tempfile
import argparse
import re
from . import placement as p
from .held import HERE,WORK,EVIDENCE,digest,data_hash,canonical,need
from .baseline import save,tab,rounded

SOURCES=('repeat_clock.sv','repeat_guard.sv','repeat_short.sv','repeat_two.sv')
CLOCK=96


def config(small,two):
    parts=[SOURCES[0],SOURCES[1]]
    if small:parts.append(SOURCES[2])
    if two:parts.append(SOURCES[3])
    top='repeat_two' if two else 'repeat_guard'
    flags='-DCOMPACT ' if small else ''
    return f'read_verilog -sv {flags}'+(' '.join(parts))+f'; synth_ice40 -top {top} -json map.json; check -assert'


def place(wd,ro,chip,pkg,seed,simple,two):
    out=wd/'routed.json'
    out.unlink(missing_ok=True)
    args=[p.TOOL,'--json','map.json','--'+chip,'--package',pkg,'--freq',str(CLOCK),
          '--threads','1','--seed',str(seed),'--timing-allow-fail','--report',out.name]
    result=dict(chip=chip,package=pkg,counters='offset' if simple else 'ordinary',
                motors=2 if two else 1,seed=seed,clock_MHz=CLOCK)
    try:
        log=p.isolate(args,wd,ro)
    except RuntimeError as e:
        # Record the known utilization failures on the smallest device.
        # All other execution errors abort.
        hit=re.search(r'Failed to expand region .* of (\d+) ICESTORM_LCs',str(e))
        if not hit and "Unable to find legal placement for cell" in str(e):
            hit=re.search(r'ICESTORM_LC:\s+(\d+)/\s+384',str(e))
        if chip!='lp384' or hit is None:raise
        return dict(**result,status='placement failed',cells=int(hit.group(1)),available=384,
                    pins='',max_MHz='',reserve_pct='',logic_pct='',timing=0,margin=0)
    data=json.loads(out.read_text())
    ((signal,clock),)=data['fmax'].items()
    need('monitor_clk' in signal and clock['constraint']==CLOCK and clock['achieved']>0 and
         'Program finished normally' in log.stderr,'Clock or routing')
    actual=clock['achieved']
    cells=data['utilization']['ICESTORM_LC']
    count,total=cells['used'],cells['available']
    io=data['utilization']['SB_IO']['used']
    need(io==(34 if two else 18) and count>0,'Pruned pins or logic')
    # Retain 20% of the period for a slower final route and 20% of cells.
    reserve=100*(1-CLOCK/actual)
    logic=100*(1-count/total)
    cost=next(z for z in data['critical_paths'] if '<async>' not in (z['from'],z['to']))
    need(abs(sum(z['delay'] for z in cost['path'])-1000/actual)<.002,'Critical path mismatch')
    return rounded(dict(**result,status='routed',cells=count,available=total,pins=io,
            max_MHz=actual,reserve_pct=reserve,logic_pct=logic,timing=int(actual>=CLOCK),
            margin=int(min(reserve,logic)>=20)))


def verify(record=False):
    ro=p.packages()
    results=[]
    synth=[]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        wd=Path(tmp)
        for name in SOURCES:(wd/name).write_bytes((HERE/'rtl'/name).read_bytes())
        version=p.isolate([p.TOOL,'--version'],wd,ro)
        release=(version.stderr+version.stdout).strip()
        need('0.11.1' in release,'Unexpected place and route version')
        with p.suite() as (mnt,env,ctx):
            for simple,two in ((False,False),(True,False),(True,True)):
                script=config(simple,two)
                p.isolate(['yosys','-Q','-T','-p',script],wd,mnt,env=env)
                synth.append(dict(command=script,netlist=digest(wd/'map.json')))
                for part,pkg in p.CHIPS:
                    if (not simple or two) and part!='hx1k':continue
                    rows=[place(wd,ro,part,pkg,seed,simple,two) for seed in p.SEEDS]
                    results+=rows
                    print(part,simple,two,'routes',sum(r['status']=='routed' for r in rows),
                          'timing',sum(r['timing'] for r in rows),'reserve',sum(r['margin'] for r in rows),
                          'cells',rows[0]['cells'],flush=True)
    need(len(results)==100 and any(r['motors']==2 and r['timing'] for r in results),'Routing coverage')
    tool=dict(credit='YosysHQ, Claire Wolf, David Shah and contributors. iCE40 via Project IceStorm.',
            upstream='https://github.com/YosysHQ/nextpnr',license='ISC',changes='None',
            version=release,pins=p.PIN,packages=[x for x in ctx['packages'] if x['name'] in ('yosys','abc')])
    info=dict(tool=tool,builds=synth,sources={name:digest(HERE/name) for name in
               ('repeat_fit.py','placement.py',*('rtl/'+x for x in SOURCES))},
               table=data_hash(tab(results).encode()))
    save(EVIDENCE/'repeat-fit.csv',tab(results),record)
    save(EVIDENCE/'repeat-fit.json',canonical(info),record)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    verify(a.parse_args().record)
