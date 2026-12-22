"""Challenge torque calibration using three gravity and inertia observations."""
from . import disk_cases as dc
from .disk_cases import d,np,replace,fit,product,cc,receipt,Refusal,argparse
from ..controller import gravity as theory

INPUTS=[*dc.INPUTS,dc.__file__,theory.__file__,__file__,'docs/rev-e/PARABOLA-TEST.md',
        d.EVIDENCE/'disk_cases.json']
MASS=.200
G=9.80665
KINDS=('plain','wrong_slot','paired_error','low','far','cut','friction','eccentric','tilt',
       'scale','loose','extra','angle','clock','common_lag','sag','mount','load','narrow')
OPTIONS=('zero','free','shared')
SELECTION=range(12000,12012)
CONFIRM=range(12030,12050)


def physical(lot,i,key,name,j):
    # The fixture hangs below the shaft at +radius. A captured negative
    # position starts at an unstable equilibrium and needs physical support.
    seed=d.scenario(lot,i,key,0)
    parent=seed.true
    z=d.rng(lot,i,'assembly',38400)
    g=d.rng(lot,i,'calibration',38400)
    loc=np.array([-.055,0.,.055])
    if name=='narrow':loc*=.3
    shifted=z.uniform(-1.,1.,3)
    loc+=shifted*(.008 if name in ('far','cut')else .0015)
    if name in ('wrong_slot','paired_error'):loc[2]+=.0027
    r=loc[j]
    weight=MASS*(1.10 if name=='scale'else z.uniform(.995,1.005))
    if name=='loose'and j==2:weight*=.9
    tilt=np.deg2rad(20. if name=='tilt'else z.uniform(-2.,2.))
    gr=weight*G*np.cos(tilt)
    fixed=z.uniform(-.006,.006)
    direction=z.uniform(-.002,.002)
    if name=='mount':direction+=z.uniform(-.02,.02,3)[j]
    if name=='angle':direction+=.06
    gain=.91 if name in ('paired_error','low','cut')else 1.
    if name=='sag':gain*=1.-j*.05
    if name=='eccentric':loc[0]-=.001 # only the projected arm of the mass changes
    center=parent.inertia-MASS*.015**2
    inertia=center+r*r*weight
    if name=='extra' and j==0:inertia+=.00013
    drag=1.+g.uniform(-.04,.04,3)[j]
    if name=='friction' and j==2:drag*=1.70
    # Static sin term and first-order horizontal bias due to fixture tilt.
    gravity=gr*loc[j]+fixed
    load=replace(parent,inertia=inertia,viscous=parent.viscous*drag,sliding=parent.sliding*drag,
              bias=parent.bias+gravity*np.sin(direction),spring=gravity*np.cos(direction),
              excess=.1 if name=='load' else 0.,proxy=parent.proxy*gain)
    return replace(seed,setting=j,name=name,true=load,actual_add=loc[j])


def observe(fn,lot,i,key,kind,style='learn'):
    samples=[];tests=[];stops=[]
    for n in range(3):
        c=physical(lot,i,key,kind,n)
        flag,z=d.simulate(fn,c,style)
        delay=0. if kind=='common_lag'else .00036
        a=fit.align(z['estimated'],d.DT,delay)
        test=fit.Motion(c.key,n,d.DT*(1.04 if kind=='clock'else 1.),z['angle'],a,flag==0)
        samples.append(c)
        tests.append(test)
        stops.append(flag)
    return samples,tests,stops


def study(x,model):
    samples,tests,stops=x
    c=samples[0]
    scale=[s.true.proxy*s.control.K/s.true.K for s in samples]
    goal=max(abs(e-1.)for e in scale)<=.05
    row=dict(lot=c.lot,index=c.identifier,motor=c.motor,case=c.name,model=model,
          x=samples[0].actual_add,y=samples[1].actual_add,z=samples[2].actual_add,
          scale=scale[0],min_scale=min(scale),max_scale=max(scale),normal=int(goal),stop=max(stops),
          condition='',train='',hold='',J1='',J2='',J3='',G1='',G2='',G3='',estimate='',error='',
          reliable=0,admit=0,outcome='unresolved',why='')
    try:
        z=theory.fit_three(tests,model)
        row.update(condition=z.condition,train=z.fitted_error,hold=z.held_error,
                   J1=z.inertia[0],J2=z.inertia[1],J3=z.inertia[2],
                   G1=z.gravity[0],G2=z.gravity[1],G3=z.gravity[2])
        prediction=theory.infer(z.inertia,z.gravity,MASS)
        error=max(abs(prediction/e-1.)for e in scale)
        row.update(estimate=prediction,error=error,reliable=int(error<=.05))
        if max(z.held_error,z.fitted_error)<=.18:
            row.update(outcome='false_alarm' if goal else 'alarm')
        theory.grade(z,MASS)
        row.update(admit=1,outcome='consistent'if goal else'miss')
    except Refusal as exc:row.update(why=str(exc))
    return row


def compare(fn,lot,ids,models,faults):
    out=[]
    for i,k,name in product(ids,d.DESIGNS,faults):
        trial=observe(fn,lot,i,k,name)
        out.extend(study(trial,model)for model in models)
    return out


def scores(rows):
    summary=[]
    for tags,r in cc.group(rows,['model','case']):
        errors=[a['error']for a in r if a['error']!='']
        summary.append(dict(**tags,n=len(r),solved=len(errors),
                    reliable=sum(a['reliable']for a in r),
                    median=np.median(errors)if errors else '',p95=np.quantile(errors,.95)if errors else '',
                    **{event:sum(a['outcome']==event for a in r)
                        for event in ('consistent','miss','false_alarm','alarm','unresolved')}))
    return summary


def run(record=False):
    lib,info=d.library()
    fn=d.connect(lib)
    selected=compare(fn,'selection',SELECTION,OPTIONS,KINDS[:6])
    order=[]
    for method,g in cc.group(selected,['model']):
        order.append(dict(**method,miss=sum(x['outcome']=='miss'for x in g),
                  confirmed=sum(x['reliable'] and x['outcome']=='consistent'for x in g),
                  p95=np.quantile([x['error']for x in g if x['error']!=''],.95)))
    order.sort(key=lambda x:(x['miss'],-x['confirmed'],x['p95']))
    choice=order[0]['model']
    final=compare(fn,'confirmation',CONFIRM,[choice],KINDS)
    files=cc.write('gravity',[('choices',order,False),('search',selected,True),
        ('scores',scores(final),False),('trials',final,True)],record)
    receipt('gravity',INPUTS,dict(compiler=info,chosen=choice,tests=len(final)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
