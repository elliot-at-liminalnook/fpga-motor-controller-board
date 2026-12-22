"""Recover some opposing effort without excessive command changes."""
from dataclasses import dataclass,asdict,astuple,replace
import ctypes as ct
import json
from unittest.mock import patch
import argparse
from itertools import product
from multiprocessing import get_context
from . import shed_trials as st
from .shed_trials import s,p,q,h,check,SCENES,EVIDENCE,receipt,Group,Policy,np
from .shed import r,f,OUT,ROOT,digest

HEADER='reve/controller/recover.h'
INPUTS=[*st.INPUTS,st.__file__,st.SOURCE,'docs/rev-e/RETURN-TEST.md',__file__,HEADER]
RECEIPT=EVIDENCE/'recover.json'
MOVES=((44700,800),(44900,400),(45000,800),(45300,400))
OPTIONS=tuple(product((25,75,200),(0,1),MOVES))


@dataclass(frozen=True)
class Setting:
    step:int=0
    derivative:int=0


def library():
    base=s.library()
    source=OUT/'shed'
    target=OUT/'recover'
    target.mkdir(exist_ok=True)
    joins={}
    def save(name,text):
        path=target/name
        path.write_text(text)
        joins[name]=digest(path)
    raw=(ROOT/'reve/lab/spill.hpp').read_text()
    src=f.a.changed(raw,('../controller/coasting.h','../../controller/recover.h'),
          ('int policy,knee,width,orientation,bias,delay,bad,at;',
           'int policy,knee,width,orientation,bias,delay,bad,at,step,trend;'),
          ('EBrakeLog log{};', 'EBrakeLog raw{}; ERecover managed{};'),
          ('auto ok=eb_reduce(&log,&plan,&request,&value);',
           'auto ok=g.step?er_brake(&managed,&plan,&request,unsigned(g.step),unsigned(g.trend),&value):'
           'eb_reduce(&raw,&plan,&request,&value);'),
          ('last=log.loss;', 'last=g.step?managed.base.loss:raw.loss;'))
    save('renew.hpp',src)
    for name,sha in base['changed'].items():
        path=source/name
        check(digest(path)==sha,'intercepted branch')
        text=path.read_text()
        if name=='online.hpp':
            text=f.a.changed(text,('"../../lab/spill.hpp"','"renew.hpp"'))
        save(name,text)
    _,compiled=r.build('recover',[target/'trade.cpp'],shared=True)
    return dict(source=base,compiled=compiled,changed=joins)


def connect():
    s.connect()
    program=ct.CDLL(str(OUT/'bin/recover.so'))
    fn=program.e_shared_run
    fn.argtypes=h.LOAD.argtypes;fn.restype=ct.c_int
    h.LOAD=fn
    choose=program.e_choose_spill
    choose.argtypes=s.SET.argtypes;choose.restype=ct.c_int
    s.SET=choose


def early():
    choice=json.loads(st.SOURCE.read_text())['results']['choice']
    check(choice['good'] and choice['rule']==2,'no prior slope')
    return Policy(choice['rule'],choice['knee'],choice['width'])


def proposals():
    old=early()
    for i,sign in [(10230,1),(10234,-1)]:
        for scene,wire in SCENES.items():
            trial=Group(i,'selection',s.PLAN,scene,wire,lead='base')
            yield trial,replace(old,sign=sign),Setting(),False
            for step,extra,(knee,span)in OPTIONS:
                yield trial,Policy(2,knee,span,sign),Setting(step,extra),False


def one(pair):
    index,(trial,mode,spec,trace)=pair
    def select(g):
        data=np.array(astuple(g)+astuple(spec),dtype='i4')
        check(s.SET(data.ctypes.data,len(data))==0,'recovery options')
    # Observe the entire time series before optional decimation.
    with patch.object(s,'request',select):
        result,waves=s.assess(index,trial,mode,True)
    steady=[w for w in waves if 3000<=w['us']<30000]
    actual=np.array([w['torque']for w in steady])
    if len(steady)>10:
        # Continuous torque and an additional high frequency diagnostic.
        # Report the strain measure on the first axis only.
        sine=abs(np.fft.rfft(actual-np.mean(actual)))*np.sqrt(2.)/len(actual)
        f=np.fft.rfftfreq(len(actual),s.DT)
        amp=np.sqrt(np.sum(sine[f>=1000.]**2))
        result.update(scatter=np.std(actual),high_band=amp,peak_step=max(abs(np.diff(actual))))
    else:result.update(scatter='',high_band='',peak_step='')
    result.update(**asdict(spec))
    return result,waves if trace else []


def rank(data):
    groups=[]
    keys=('step','derivative','knee','width')
    for label,items in p.cc.group(data,keys):
        missing=[v for v in items if v['event']=='missing']
        intact=[v for v in items if v['event']=='intact']
        check(len(items)==8 and len(missing)==len(intact)==2,'missing result')
        margin=47.-max(v['maximum']for v in items)
        value=min(v['retained']or 0. for v in missing)
        total=max(v['total_motion']or 0. for v in items)
        passes=sum(v['electrical']for v in items)
        false=sum(v['changed'] for v in intact)
        complete=passes==len(items) and not false and value>=.5 and total<=180.
        groups.append(dict(**label,acceptable=int(complete),passes=passes,spurious=false,
               margin=margin,weakest=value,variation=total,AC=max(r['high_band']for r in missing)))
    def key(t):
        return (-t['acceptable'],-t['passes'],t['spurious'],-t['margin'],-t['weakest'])
    return groups,min([g for g in groups if g['step']],key=key)


def batch(workers,jobs):
    data=[];traces=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for row,wave in pool.imap(one,enumerate(jobs)):
            data.append(row);traces.extend(wave)
            if len(data)%16==0:print(len(data),row['code'],row['event'],row['retained'],flush=True)
    return data,traces


def run(workers=1,record=False):
    check(1<=workers<=4,'worker count')
    info=library()
    connect()
    rows,_=batch(workers,proposals())
    groups,pick=rank(rows)
    print(pick)
    files=p.cc.write('recover',[('cases',rows,False),('options',groups,False)],record)
    receipt('recover',INPUTS,dict(compiler=info,choice=pick),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
