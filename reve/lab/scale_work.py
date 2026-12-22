"""Change only the torque scale and the time allowed to converge."""
import argparse
from dataclasses import dataclass,replace
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from . import moment as fixture
from .moment import q,cc,j,m,host,check,receipt,EVIDENCE

w=q.w
INPUTS=[*fixture.INPUTS,fixture.__file__,__file__,EVIDENCE/'moment.json']
BLOCK=4000   # 200 ms, ten cycles
LOT='confirmation'
CASES=range(8750,8762)
NAME='load_standard'


@dataclass(frozen=True)
class Scale:
    label:str
    zero:float=0.
    gain:float=1.
    settle:bool=False
    changed:float=0.
    fixture_ok:bool=True


class Named:
    header=w.Named.header
    inject=w.Named.inject
    edits=[]
    for tag,value in w.Named.edits:
        # Append data to the isolated material profile, after the existing entries.
        value=value.replace('memory_profile[7]==23.', 'memory_profile[7]==25.')
        edits.append((tag,value))
    edits.extend([
        ('double pitch=0.;','double pitch=0., scale_zero=0.,scale_gain=1.;'),
        ('body.setup(s);','''body.setup(s);
        int terms=int(memory_profile[7]);
        need(terms==2 || terms==25,"scale header");
        scale_zero=memory_profile[6+terms];
        scale_gain=memory_profile[7+terms];
        need(scale_gain>.94 && scale_gain<1.06 && std::abs(scale_zero)<.01*v.span,"scale values");'''),
        # Existing independent withdrawal still sees the original signal.
        ('if(v.law==0.) {','link=(link-scale_zero)/scale_gain; if(v.law==0.) {')
    ])


def programs(s,k,index):
    a,*_=fixture.installation(s,'paired',LOT,index,k)
    d,*_=fixture.installation(s,'rough',LOT,index,k)
    _,_,service,*_=fixture.installation(s,'repair',LOT,index,k)
    yield Scale('as_received')
    yield Scale('tare',a.zero)
    yield Scale('single',a.zero,a.single)
    yield Scale('pair',a.zero,a.slope,fixture_ok=not a.issues)
    yield Scale('rough',d.zero,d.slope,fixture_ok=not d.issues)
    yield Scale('moved',a.zero,a.slope,changed=service.new_zero,fixture_ok=False)
    yield Scale('received_long',settle=True)
    yield Scale('pair_long',a.zero,a.slope,settle=True,fixture_ok=not a.issues)
    # Exact correction is an external upper comparison. Never fit to it.
    yield Scale('perfect',s.zero,s.gain,fixture_ok=False)


def playback(native,x,s,p,advice,option,scale):
    current=replace(s,zero=s.zero+scale.changed)
    original=j.schedule(s)
    if scale.settle:
        rest=np.tile([s.sign*s.bias,0.,0.],(BLOCK,1))
        script=np.vstack([original[:1200],rest,original[1200:]])
        current=replace(current,n=len(script))
    else:script=original
    details=advice.payload(option.law,option.weight)
    extra=(*details,scale.zero,scale.gain)
    z=m.execute(native,x,current,p,option.law,script,adc_stream=54003,extra=extra)
    score=j.statistics(x,current,option.law,z)
    error=z['reaction'][-j.SCORE:]
    t=j.T*(np.arange(j.SCORE)+s.n-j.SCORE+.5)-.06
    err=error-current.sign*current.tone*np.sin(2.*np.pi*50.*t)
    ac=float(np.std(err)/current.tone*np.sqrt(2.)*100.)
    dc=score['bias_Nm']/current.tone*np.sqrt(2.)*100.
    check(abs(ac**2+dc**2-score['total_pct']**2)<1.e-5*max(1.,score['total_pct']**2),
          'fixed error decomposition')
    ok=bool(score['accepted']) and score['peak_load_Nm']<=1.2*(current.bias+current.tone)
    verdict=dict(**score,increment_pct=ac,mean_pct=dc,
        pass_tone=int(ok and score['fundamental_pct']<=50.),pass_increment=int(ok and ac<=50.),
        pass_absolute=int(ok and score['total_pct']<=50.))
    return verdict,z


def run_device(i,base,actual,codec):
    station=[];campaign=[];traces=[]
    group=list(q.g.conditions())
    inventory={}
    for k in q.TASKS:
        _,s,shape=group[k]
        s,shape=q.site(LOT,i,k,s,shape)
        s=replace(s,condition='small')
        tag=dict(lot=LOT,index=i,spec=k)
        if s.name not in inventory:inventory[s.name]=j.arrange(codec,LOT,i,s,not s.real)
        x=inventory[s.name]
        _,_,advice,_=w.measure(base,x,s,shape)
        if not x.d.accepted:
            advice=w.Advice(None,None,'','Verify pole count, phase and encoder calibration first.')
        # Keep every refused installation and stopped alternative.
        ruling,probes,attempts=q.one_grade(base,x,s,shape,advice,'standard',
                                          dict(**tag,stress='standard',motor=s.name))
        eligible=ruling['fraction']<=.55
        station.append(dict(**ruling,admitted=int(eligible)))
        if not ruling['winner'] or ruling['joint_stopped']:continue
        choice=next(c for c in q.qualify(advice,s) if c.ident==ruling['winner'])
        standard=next(z for z in attempts if z['pick'])
        for mode in programs(s,k,i):
            report,z=playback(actual,x,s,shape,advice,choice,mode)
            if mode.label=='as_received':
                check(all(standard[key]==value for key,value in report.items()
                          if key in standard),'scale-free replay')
            campaign.append(dict(spec=k,name=mode.label,zero=mode.zero,slope=mode.gain,
                       extra_ms=200*int(mode.settle),station_ok=int(mode.fixture_ok),admitted=int(eligible),
                       selected=choice.ident,sensor_error=s.zero+mode.changed,base_gain=s.gain,**report))
            if i in (8750,8751) and k in (0,2,5,11,25,37,40):
                frames=len(z['target'])
                for t in range(0,frames,8):
                    traces.append(dict(index=i,spec=k,mode=mode.label,tick=t,
                       sensor_Nm=z['feedback'][t],true_Nm=z['reaction'][t],goal_Nm=z['target'][t],
                       input_A=z['delivered'][t],time_ms=.05*t))
    print(i,len(station),len(campaign),sum(d['pass_absolute'] for d in campaign),flush=True)
    return station,campaign,traces


def summary(data):
    for tag,group in cc.group(data,['name']):
        def n(k):return sum(z[k] for z in group)
        def med(k):return float(np.median([abs(z[k]) for z in group]))
        yield dict(**tag,count=len(group),admitted=n('admitted'),passing=n('pass_absolute'),
           incremental=n('pass_increment'),first=n('pass_tone'),without_stop=n('accepted'),
           within_fixture=n('station_ok'),kept=sum(z['pass_absolute'] and z['admitted'] for z in group),
           rms=med('total_pct'),increment=med('increment_pct'),dc=med('mean_pct'),
           fundamental=med('fundamental_pct'),heat=med('copper_J'))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    base,decoder,setup=w.build()
    proxy,_,command=m.build(NAME,Named)
    with j.extended(),ThreadPoolExecutor(workers) as pool:
        data=list(pool.map(lambda i:run_device(i,base,proxy,decoder),CASES))
    station,rows,trace=[sum(x,[]) for x in zip(*data,strict=True)]
    files=cc.write('load_standard',[('station',station,True),('changes',rows,True),
                 ('results',list(summary(rows)),False),('signals',trace,True)],record)
    receipt('load_standard',INPUTS,dict(probe=setup,experiment=command,devices=list(CASES),
               attempted=len(station),trials=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
