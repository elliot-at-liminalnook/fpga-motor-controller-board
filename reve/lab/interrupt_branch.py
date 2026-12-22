"""Record where circuit agreement stops supporting either switch or driver."""
from dataclasses import replace,asdict
from hashlib import sha256
import argparse
import subprocess
from . import open_pair as m
from .open_pair import k,np,o,check,cc,receipt
from .records import EVIDENCE
from .land_trials import columns

INPUTS=[o.cc.__file__,"reve/lab/land_trials.py",*m.INPUTS,m.__file__,__file__,'docs/rev-e/LOCAL-TEST.md']


def cases():
    for negative in (True,False):
        nominal=m.Open(storage='internal') if negative else m.Open(
                  storage='internal',amps=38.,volts=42.)
        for fmt in ('supplier','terminal','drain'):
            yield replace(nominal,tag=fmt,storage=fmt),2
        yield nominal,2
        yield replace(nominal,tag='fine',step=.125),2
        yield replace(nominal,tag='published',aux=False),2
        yield replace(nominal,tag='hot',temp=125.),2
        for u in (.5,5.,10.,20.):
            yield replace(nominal,tag='loop'+str(u),nH=u),2 if u==20. else 1
        for v in (.68,10.):
            yield replace(nominal,tag='gate'+str(v),rg=v),1
        yield replace(nominal,tag='return',li=8.),2
        if not negative:
            yield replace(nominal,tag='slower',slow=True,temp=125.),2
        for added in (10.,47.,100.,220.):
            yield replace(nominal,tag='add'+str(added),nF=added),2 if added==100 else 1
            yield replace(nominal,tag='long'+str(added),nF=added,nH=20.),2 if added==100 else 1
        for q in (47.,100.):
            yield replace(nominal,tag='bad'+str(q),temp=125.,slow=True,
                    nF=q,nH=20.,li=8.,aux=False),2
    yield m.Open(tag='ordered',storage='internal',volts=42.,amps=-20.),2


def first_order(t,voltage,tau):
    # Integrate the pin response exactly on each linear interpolation interval.
    # At each breakpoint the RC derivative is continuous. Its extreme value
    # on that interval is at one of the endpoints.
    state=voltage[0]
    previous=voltage[0]
    values=[state]
    for v,delta in zip(voltage[1:],np.diff(t),strict=True):
        h=delta/tau
        if h>0.:
            rise=-np.expm1(-h)
            lag=1.-rise/h if h>1.e-4 else h*(.5-h*(1./6.-h/24.))
            state+=rise*(previous-state)+lag*(v-previous)
        values.append(state)
        previous=v
    return np.array(values)


def check_pins(t,z):
    data={}
    for lead in ('a','b'):
        for tau in (1.e-6,1.e-5):
            v=z[lead]
            y=first_order(t,v,tau)
            speed=max(abs((v-y)/tau))*1.e-6
            data[lead+'_rate_'+str(round(tau*1.e6))]=speed
            if tau==1.e-5:
                data[lead+'_supply_min']=min(y)
                data[lead+'_supply_max']=max(y)
                data[lead+'_source_min']=min(y-z['x'])
                data[lead+'_source_max']=max(y-z['x'])
    return data


def test(p,step,xyce):
    label='xyce' if xyce else 'ngspice'
    try:
        rec,t,z,log=m.read(p,xyce)
    except (ValueError,RuntimeError,subprocess.TimeoutExpired)as fail:
        message=str(fail)
        # Preserve failed attempts without embedding transient machine paths
        # or any source-model lines in the report.
        typ=('step' if 'imestep too small' in message else
             'runtime' if isinstance(fail,RuntimeError) else
             'timeout' if isinstance(fail,subprocess.TimeoutExpired) else 'output')
        print('incomplete',p.tag,label,typ,flush=True)
        return dict(**asdict(p),solver=label,completed=0,reason=typ),[],dict(
          model=sha256(m.deck(p,xyce).encode()).hexdigest(),failure=typ)
    check(log['solver']==label and not log['warnings'] and abs(rec['first']-p.amps)<.5,
          (label,p.tag,log['warnings']))
    rec.update(completed=1,reason='',**check_pins(t,z))
    rec['block']=max(rec['ds_a_max'],rec['ds_b_max'])
    rec['sink_check']=int(rec['pull']<=4.)
    rec['veto_pin']=int(rec['x_min']>=-30. and rec['x_max']<=100.
                 and rec['pin_min']>=-.3 and rec['pin_max']<=16.)
    rec['slope_ok']=int(min(rec['a_rate'],rec['b_rate'])<=60.)
    rec['block_check']=int(rec['block']<=100.)
    rec['gate_check']=int(max(rec['ga_max'],rec['gb_max'],-rec['ga_min'],-rec['gb_min'])<=20.)
    rec['charge_uJ']=.5*max(.2,p.nF)*42.**2*.001
    rec['power_mJ']=rec['a_mJ']+rec['b_mJ']
    series=[]
    if p.tag in ('base','loop20.0','long100.0','bad100.0','hot','published'):
        points=np.arange(0.,p.limit+.01,step)
        trace={u:np.interp(points*1.e-9,t,y)for u,y in z.items()}
        series=[dict(solver=label,tag=p.tag,amps=p.amps,time_ns=s,
                 **{k:v[j]for k,v in trace.items()})for j,s in enumerate(points)]
    return rec,series,log


def evaluate(data):
    summary=[]
    for tags,group in cc.group(data,['tag','amps']):
        valid=[row for row in group if row['completed']]
        extra=dict(executed=len(group),solved=len(valid),comparison='incomplete')
        if len(valid)==len(group)==2:
            x,y=group
            dv=abs(x['block']-y['block'])
            above=abs(x['power_mJ']/y['power_mJ']-1.)
            extra.update(delta_V=dv,delta_percent=100.*above,
                   comparison='agree' if dv<=1. and above<=.05 else 'disagree')
        elif len(valid)==len(group):extra['comparison']='single'
        summary.append(dict(**tags,**extra))
    return summary


def run(record=False):
    data=[];logs=[];details=[]
    with k.solvers()as tools:
        for p,n in cases():
            for solver in (False,True)[:n]:
                rec,series,log=test(p,.5,solver)
                data.append(rec);logs.append(log);details+=series
                print(len(data),p.tag,p.amps,rec.get('block'),rec.get('pin_min'),flush=True)
    summary=evaluate(data)
    files=cc.write('interrupt_branch',[
             ('runs',columns(data),False),('summary',columns(summary),False),
             ('waves',details,True)],record)
    receipt('interrupt_branch',INPUTS,dict(logs=logs,tools=tools,attempts=len(logs),
             solved=sum(r['completed']for r in data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
