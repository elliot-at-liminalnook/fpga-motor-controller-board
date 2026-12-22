"""Interrupt one on-state without waiting for the other gate to change."""
from . import discharge as d
from .discharge import (st,product,replace,patch,circuit,gate_grid,check,cc,argparse,
             np,get_context,receipt,EVIDENCE)
F=st.ev.d
INPUTS=[*d.INPUTS,d.__file__,__file__,EVIDENCE/'discharge.json','docs/rev-e/BOTH-OFF-TEST.md',
        'reve/reference/drivers.tsv',EVIDENCE/'drivers-sources.json']
SCENES=[
    (42.,125.,.8,.1,5.25,4.10,10.,'split'),
    (47.,85.,1.4,.20,5.25,5.20,15.,'load'),
    (55.,0.,3.,.23,5.25,5.25,25.,'dc'),
    (55.,30.,2.,.27,5.25,4.22,10.,'split'),
    (55.,125.,3.,.23,5.25,5.25,100.,'slow')]


class Fall(F.Driven):
    def drive(self,prefix,reference,on):
        lines=super().drive(prefix,reference,on)
        if on:
            check('PWL(0 0' in lines[0],'unexpected starting transistor')
            lines[0]=f'Vcommand{prefix} {prefix}input 0 0'
        return lines


def jobs():
    for params in product(d.r.RESISTANCE,range(len(SCENES)),(.99,1.01),(True,False),
                         (-72.,-56.,-25.,25.,56.,72.)):
        _,i,error,up,amps=params
        yield (*params,50.,'ngspice')
        if error>1 and abs(amps)==72. and (i==1 or up==(amps<0)):
            for solver in ('ngspice','xyce'):
                yield (*params,25.,solver)


def acquire(job):
    r,i,error,up,amps,step,engine=job
    v,t,loop,share,low,high,pad,shape=SCENES[i]
    base=st.pe.mode(v)
    case=replace(base,r=r*error,corner=replace(base.corner,driver='projected',loop=loop,common=share,
               temp=t,pf=pad,boost=high,lower=low))
    part=Fall(**vars(replace(case.task(amps),up=up,step_ps=step,solver=engine,after=310.)))
    pull,sink=st.curves('load'if shape=='slow'else shape)
    if shape=='slow':sink=sink.strength(.60)
    with patch.object(F,'paths',lambda _:(pull,sink)):
        z,_=F.run(part)
    t=z['t']*1.e9-part.before
    check(t[-1]>300 and max(abs(z['uh' if up else 'ul']))<1.e-7 and
         min(z['ul'if up else 'uh'][:3])>.99 and max(z['ul'][-3:])+max(z['uh'][-3:])<1.e-6,'veto')
    check(np.max(abs(z['shared_H']-z['gate_H']+z['source_A']))<.003 and
          np.max(abs(z['shared_L']-z['gate_L']+z['source_A']+amps))<.003,'terminal currents')
    model=F.device(part.temp)
    h,l=[F.channel(model,*[z['i'+k+j]for j in 'gds'])for k in 'hl']
    check(abs((l if up else h)[0]-(-amps if up else amps))<.05,'initial current mismatch')
    check(abs(h[-1]-min(amps,0))<.1 and abs(l[-1]-min(-amps,0))<.1,'passive transfer')
    y=np.maximum(h,l)
    positive=(up==(amps<0.))
    hot=np.flatnonzero((t>=0.)&(y>1.))
    off=0. if not len(hot)else t[hot[-1]]+step*.001
    a=z['hpin']-z['pole']
    b=z['lpin']
    margin=min(.3+min(a),.3+min(b),.3+high-max(a),.3+low-max(b))
    min_sw=min(z['pole'])
    max_sw=max(z['pole'])
    vds=max(max(z['drain']-z['sh']),max(z['pole']-z['sl']))
    vgs=max(max(z['gh']-z['sh']),max(z['gl']-z['sl']))
    gate_min=min(min(z['gh']-z['sh']),min(z['gl']-z['sl']))
    shared=max(np.minimum(h,l))
    pins=int(margin>=0 and min_sw>=-5 and max_sw<=90 and 0<=min_sw+high and max_sw+high<=100
             and vds<100 and vgs<=6. and gate_min>=-4.)
    return dict(positive=int(positive),last_ns=off,total_ns=off+70.,spare_ns=249.-off-70.,
        previous=int(off+70<=120.),within=int(off+70<=249.),pins=pins,
        headroom_V=margin,min_V=min_sw,top_V=max_sw,vds=vds,vgs=vgs,gate_min=gate_min,
        remaining_A=h[-1]+l[-1],feed_A=-z['source_A'][-1],simultaneous_A=max(0.,shared),
        max_forward=max(y[t>=0.]),resurgent=int(any(np.diff((y[t>=0.]>1.).astype(int))>0)))


def trial(job):
    r,i,error,up,amps,step,engine=job
    v,t,loop,share,low,high,pad,shape=SCENES[i]
    meta=dict(R=r,scene=i,error=error,lower=int(up),A=amps,ps=step,engine=engine,
              V=v,C=t,nH=loop,common=share,upper=high,bottom=low,pad=pad,sink=shape)
    try:result=acquire(job)
    except (RuntimeError,ValueError)as exc:return dict(**meta,completed=0,why=type(exc).__name__),None
    return dict(**meta,completed=1,why=''),dict(**meta,**result)


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    todo=list(jobs())
    logs=[];records={};paired=[]
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==d.line.SETUP['device'],'device')
        with get_context('fork').Pool(workers)as pool:
            for i,(z,(log,data))in enumerate(zip(todo,pool.imap(trial,todo),strict=True)):
                logs.append(log)
                if data:records[z]=data
                if i%30==29:print(i+1,len(records),flush=True)
    for job in todo:
        if job[-1]!='xyce':continue
        q=job[:-2]
        for name,key in [('step',(*q,50.,'ngspice')),('solver',job)]:
            a=records.get((*q,25.,'ngspice'));b=records.get(key)
            delta={};bad=[]
            for p,tol in [('last_ns',.2),('headroom_V',.01),('min_V',.25),('top_V',.25),('vds',.25),
                    ('vgs',.25),('gate_min',.25),('previous',0.),('within',0.),('pins',0.)]:
                val=abs(a[p]-b[p])if a and b else ''
                if val==''or val>tol:bad.append(p)
                delta[p]=val
            paired.append(dict(R=q[0],scene=q[1],low=int(q[3]),A=q[4],test=name,issues=' '.join(bad),**delta))
    out=cc.write('both_off',[('log',logs,True),('events',list(records.values()),True),
                ('compare',paired,False)],record)
    receipt('both_off',INPUTS,dict(tool=tool,jobs=len(todo),solved=len(records),pairs=len(paired)),record,out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
