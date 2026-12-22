"""Branch from the observed optical vote into a passive three-mass descent."""
from . import rack as r, arrest as coast
from .rack import g,s,l,ct,patch,np,product,ROOT,OUT,EVIDENCE,receipt,json,check,argparse
import gzip
import csv

INPUTS=[*r.INPUTS,r.__file__,coast.__file__,__file__,'reve/lab/passive.cpp','reve/lab/heave.hpp',
    'reve/lab/rack_stop.hpp','docs/rev-e/RACK-STOP-TEST.md',EVIDENCE/'rack.json',
    EVIDENCE/'rack_fresh.json',EVIDENCE/'rack_fresh-cases.csv.gz']
CHOSEN=tuple(json.loads((EVIDENCE/'rack.json').read_text())['results']['selected'])
OLD=r.inject
FOLLOW=None
FRESH=range(13520,13552)
CASES=dict(bare=(0,0,0,1),quick=(40,4000,300,1),later=(200,4000,300,1),
           delayed=(600,4000,300,1),firm=(40,12000,440,1),fine=(40,4000,300,4))


def include(text):
    modify=s.f.a.changed
    origin=(ROOT/'reve/lab/heave.hpp').read_text()
    # Extend the existing passive energy solver to carry the plate and
    # the spring state. Keep all electrical and mechanical work checks.
    coastcode=modify(origin.split('extern "C" int heave_run(')[0],
        ('#pragma once',''),
        ('#include "passive.cpp"','#include "../../lab/passive.cpp"'),
        ('#include "landing.hpp"','#include "../../lab/toe.hpp"'),
        ('using land::Physical;','using Physical=land::Three;'),
        ('volts,resistance,Lq,Lu;', 'volts,resistance,Lq,Lu,plate,speed;'),
        ('p.initial=p.energy();','p.plate=u.plate; p.speed=u.speed; p.initial=p.energy();'),
        ('Series a{p.x.body,p.x.foot,','Series a{p.x.body,p.plate,'))
    return modify(OLD(text),
             ('namespace land {',coastcode+'\n#include "../../lab/rack_stop.hpp"\nnamespace land {'),
             ('permit.physical(i,','rack_stop::store(i,model,electric,path);\n        permit.physical(i,'))


def start():
    global FOLLOW
    with patch.object(r,'inject',include):info=r.setup()
    FOLLOW=ct.CDLL(str(OUT/'bin/arrival.so')).follow
    a,b,p=ct.c_int,ct.c_double,ct.c_void_p
    FOLLOW.argtypes=[a,a,b,b,a,p,a,p,p,a]
    FOLLOW.restype=a
    return info


def follow(x,warning,name):
    cut=warning['stamp']+1
    wait,k,c,refinement=CASES[name]
    size=len(coast.TAIL)
    result=np.empty((l.N-cut,size))
    tail=np.empty(12)
    stop=ct.c_int(-1)
    n=FOLLOW(cut,wait,k,c,refinement,result.ctypes.data,size,ct.byref(stop),tail.ctypes.data,len(tail))
    check(0<n<=l.N-cut and (n==l.N-cut or stop.value>0)and np.isfinite(result[:n]).all()
          and np.isfinite(tail).all(),('passive tail',x['i'],x['freeze'],name,n))
    w=dict(zip(coast.TAIL,result[:n].T,strict=True))
    energy,magnetic,line,initial,C,esr,m,deep,long,balance,force,strain=tail
    oe=max(abs(w['energy']+w['drag']+w['foot_loss']+w['spring']-w['external']-
         w['rotor_J']-w['slip']-energy))
    ee=max(abs(w['store']+w['discrete']+w['heat']+w['rotor_J']+w['winding']-magnetic))
    check(oe<1.e-7 and ee<1.e-8 and balance<1.e-7,'post-vote energy')
    valid=k>0 and wait<n
    resting=w['anchor'][-1]+m*l.G/k if valid else 1.
    static=valid and -.005<=resting<=.065
    final=max(abs(w['up'][-800:]))
    contact=n>=800 and np.all(w['z'][-800:]>0.)
    caught=not stop.value and static and contact and final<.03
    ground=max(max(w['force']),max(x['load'][:cut]))
    impact=ground>g.t.LIMIT
    plate_limit=max(deep,long)>.022
    index=x['i']
    tag=dict(index=index,freeze=x['freeze'],action=name)
    score=dict(**tag,cut=cut,active_ms=cut*.05,ms=wait*.05,stiffness=k,damping=c,n=n,
       stop=stop.value,eq_mm=resting*1.e3 if valid else '',room=int(static),contact=int(contact),
       end_mm_s=final*1.e3,captured=int(caught),peak_N=ground,impact=int(impact),plate=int(plate_limit),
       clear=int(caught and not impact and not plate_limit),peak_mm=max(w['stroke'])*1.e3,
       start_mm=x['um'][cut-1]*.001,below_mm=deep*1.e3,above_mm=long*1.e3,
       peak_support_N=max(abs(w['load'])),power_W=max(w['pad_power']),energy_J=w['body_loss'][-1],
       required_J=max(w['body_loss']+w['spring']),stroke_mm=max(w['stroke']-w['anchor'][-1])*1.e3 if valid else '',
       initial_V=initial,cap_uF=C*1.e6,esr_mOhm=esr*1.e3,line_A=line,dc_V=max(w['high']),
       amp=max(w['current']),tail_us=max(w['tail'])*1.e6,check_mech=oe,check_el=ee,
       numerical_J=max(w['discrete']),err_work_J=max(abs(w['slip'])),force_error=force)
    series=[]
    if index in (13520,13521)and name!='fine':
        for j in range(n):
            if j<20 or not j%10 or j+1==n:
                series.append(dict(**tag,frame=j+cut,**{key:w[key][j]for key in
                    'stroke up z force load high current spring body_loss'.split()}))
    return score,series


def observation(i,freeze):
    original=r.b.run_one
    trace={}
    def tap(*args):
        y,a=original(*args)
        trace['load']=a['load']
        return y,a
    with patch.object(r.b,'run_one',tap):
        x=r.exposure(i,freeze,'confirmation')
    x.update(trace)
    warning=r.inspect(x,'base',*CHOSEN)[0]
    return x,warning


def evaluate(pair):
    x,warning=observation(*pair)
    key=dict(index=pair[0],freeze=pair[1],stamp=warning['stamp'],
             angle=warning['angle'],by_angle=warning['covers'],early=warning['false'],
             stroke=warning['stroke'],by_stroke=warning['travel'])
    if warning['stamp']<0 or warning['false']:
        return [dict(**key,action='refused')],[]
    results=[];series=[]
    for label in CASES:
        row,trace=follow(x,warning,label)
        results.append({**key,**row})
        series+=trace
    return results,series


def confirm():
    with gzip.open(EVIDENCE/'rack_fresh-cases.csv.gz','rt')as stream:
        expected=[y for y in csv.DictReader(stream)if int(y['index'])in (13460,13461)
            and y['variant']=='base' and int(y['freeze'])>0]
    check(len(expected)==10,'previous trials')
    count=0
    for row in expected:
        _,actual=observation(int(row['index']),int(row['freeze']))
        check(set(row)==set(actual),'previous fields')
        for k,v in actual.items():
            check((v==row[k] if isinstance(v,str) else float(row[k])==v),('changed',k,v,row[k]))
            count+=1
    return count


def totals(rows,keys):
    out=[]
    for tag,section in g.p.cc.group(rows,keys):
        section=list(section)
        counts={key:sum(y[key]for y in section)for key in
                'room contact captured impact plate clear'.split()}
        bounds={k:max(y[k]for y in section)for k in
                'peak_N peak_mm below_mm above_mm peak_support_N power_W energy_J required_J amp dc_V tail_us check_mech check_el numerical_J err_work_J force_error'.split()}
        out.append(dict(**tag,n=len(section),**counts,over=sum(y['stop']>0 for y in section),
            lost=sum(y['stop']==2 for y in section),**bounds))
    return out


def run(workers=1,record=False):
    meta=start()
    compared=confirm()
    jobs=list(product(FRESH,r.HOLD[2:]))
    rows,trace=s.a.collect(jobs,evaluate,workers)
    active=[row for row in rows if row['action']!='refused']
    keys=list(dict.fromkeys(k for y in rows for k in y))
    rows=[{k:y.get(k,'')for k in keys}for y in rows]
    totals_by=totals(active,['action'])
    pairs=totals(active,['freeze','action'])
    files=g.p.cc.write('rack_stop',[('cases',rows,True),('signals',trace,True),
        ('summary',totals_by,False),('times',pairs,False)],record)
    receipt('rack_stop',INPUTS,dict(tools=meta,selection=CHOSEN,reference_fields=compared,
        refused=len(rows)-len(active),physical=len(jobs),responses=len(active)),record,files)
    for row in totals_by:
        print(row['action'],row['n'],row['captured'],row['clear'],row['dc_V'])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
