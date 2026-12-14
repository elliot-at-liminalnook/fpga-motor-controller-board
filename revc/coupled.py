"""Couple the electrical predictor and Verilated logic to motulator over local pipes."""
import json
import math
import shutil
from . import upstream as up
from .held import HERE,WORK,HDL,canonical,digest,need
from .trials import PLANT,Runner,config,model,write_config


def run(ticks=36,name='nominal',extra=0.,**kwargs):
    source,pin=up.source('motulator')
    custom=model.target('tools/trial.cpp',
        extra=(*PLANT,'plant/trial.hpp','plant/coupled.hpp','tools/coupler.py'),
        flags=('-CFLAGS',f'-DCOUPLED -DEXCHANGE_TICKS={int(ticks)}'))
    x=Runner(custom=custom,label='coupled')
    cfg=config(**kwargs)
    folder=WORK/'cosim'/x.key/name
    folder.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(HDL[-1],folder/HDL[-1].name)
    write_config(folder/'parameters.txt',cfg)
    (folder/'input.json').write_text(canonical(cfg))
    (folder/'partner.json').unlink(missing_ok=True)
    with up.dependencies('motor-packages.txt',{'python-tqdm'}) as (deps,versions):
        call=up.isolate(['/usr/bin/python3','-I','-B','/adapter.py',str(ticks),str(extra)],
             folder,{'/tool':source,'/deps':deps,'/adapter.py':HERE/'tools/coupler.py',
                     '/machine':x.binary},timeout=360)
        need(not call.stdout and not call.stderr,'Partner output '+call.stdout+call.stderr)
    result=json.loads((folder/'partner.json').read_text())
    trial=x.parse(name,folder,cfg,result['run'])
    need(result['count']*ticks==result['run']['ticks'],'Wrong exchange count')
    need(max(result['max_electrical_angle_closure'])<1.e-8,'Motor and motion phase disagreement')
    metadata=dict(program=x.info,motulator=pin,dependencies=versions,
                  isolation=digest(HERE/'upstream.py'),worker=digest(HERE/'tools/coupler.py'),
                  result=result)
    (folder/'session.json').write_text(canonical(metadata))
    return trial,metadata


if __name__=='__main__':
    case,info=run(periods=200,alter_us=6000,event='reverse')
    print(case.folder)
    print(info['result'])
    print(case.metrics('a',8.))
