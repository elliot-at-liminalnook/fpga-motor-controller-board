"""Replay an ideal branch and test series inductance on procurable damping values."""
from contextlib import contextmanager
from inspect import getsource
from . import shared_gate as g
from .shared_gate import (d,st,check,cc,circuit,pe,patch,product,gate_grid,np,
                   get_context,line,argparse,receipt,EVIDENCE,replace,dataclass)
from . import price_drivers as prices
from .crest import tables
D=st.ev.d
INPUTS=[*g.INPUTS,g.__file__,__file__,*prices.INPUTS,prices.__file__,prices.CATALOG,
    EVIDENCE/'shared_gate.json',EVIDENCE/'shared_gate-edges.csv.gz',EVIDENCE/'price_drivers.json',
    EVIDENCE/'returns-sources.json','reve/reference/returns.tsv','docs/rev-e/NETWORK-TEST.md']


@dataclass(frozen=True)
class Load:
    L:float
    R:float=2.
    C:float=1000.
    pad:float=25.


def trials():
    for main,common,amps in product((.8,3.),(.025,.05,.10,.15,.23),(-72.,-.75,56.)):
        base=replace(d.WIDE,label='match',loop=main,common=common,ohms=5.6)
        yield base,Load(0.,1.5),amps,50.,'ngspice'
    conditions=[
       st.Run('motor','split',42.,5.25,4.1,common=.1,gap=-8.),
       st.Run('brake','split',47.,5.25,5.2,loop=2.,common=.23,gap=-8.),
       st.Run('cold','dc',55.,5.25,5.25,loop=3.,common=.17,t=0.,gap=-8.),
       st.Run('worst','split',55.,5.25,5.25,loop=3.,common=.23,gap=-8.),
       st.Run('tight','split',55.,5.25,5.25,loop=.8,common=.05,gap=-8.)]
    for z,ext,amps in product(conditions,(0.,.5,1.,2.,5.),(-72.,-.75,56.,72.)):
        v=replace(z,ohms=5.6)
        yield v,Load(ext),amps,50.,'ngspice'
        if ext in (1.,5.):
            for e in (-1,1):
                f=Load(ext,2.+.14*e,1000.-50*e,10. if e<0 else 85.)
                yield replace(v,ohms=5.6*(1.+e*.01)),f,amps,50.,'ngspice'
        if ext==2. and amps in (-72.,-.75,56.):
            for engine in ('ngspice','xyce'):yield v,Load(ext),amps,25.,engine


@contextmanager
def circuit_case(z,q):
    default=pe.mode(z.volts)
    mode=replace(default,corner=replace(default.corner,pf=q.pad),rc_pf=q.C,rc_R=q.R)
    original=D.c.Edge.body
    def body(test):
        base=original(test)
        if not q.L:return base
        for leg in 'hl':
            key=f'Csnub{leg} n{leg} '
            check(base.count(key)==1,'missing snubber')
            base=base.replace(key,f'Lwire{leg} n{leg} c{leg}node {q.L:g}n\nCsnub{leg} c{leg}node ')
        return base
    taps=['V(chnode)','V(clnode)','I(Lwireh)','I(Lwirel)']if q.L else []
    signals=['capH','capL','indH','indL']if q.L else []
    report=D.report
    if q.L:
        # Charge the stored energy of both added inductors. Keep the old
        # resistor current measurement on their terminal side.
        src=getsource(report)
        for old,new in [
            ("gap(z['nh']-z['sh'])","gap(z['capH']-z['sh'])"),
            ("gap(z['nl']-z['sl'])","gap(z['capL']-z['sl'])"),
            ("error=energy(",f"magnet+=.5e-3*{q.L}*(gap(z['indH'])+gap(z['indL']))\n    error=energy(")]:
            check(src.count(old)==1,'energy calculation changed')
            src=src.replace(old,new)
        local={}
        exec(compile(src,'<gate energy>','exec'),vars(D),local)
        report=local['report']
    with patch.object(pe,'mode',lambda _:mode),patch.object(D.c.Edge,'body',body),\
          patch.object(D,'EXTRA',D.EXTRA+taps),patch.object(D,'SIGNAL',D.SIGNAL+signals),\
          patch.object(D,'report',report):
        yield


def details(data,pulses,q):
    metrics=[]
    for side,source,drain,sn,cap,ind in (('h','sh','drain','nh','capH','indH'),
                                           ('l','sl','pole','nl','capL','indL')):
        samples=[];energies=[]
        for trace in pulses:
            v=trace[cap if q.L else sn]-trace[source]
            amps=(trace[drain]-trace[sn])/q.R
            t=trace['t']
            if q.L:
                check(np.max(abs(amps-trace[ind]))<.002,'series continuity')
            joules=np.trapezoid(q.R*amps*amps,t)
            # Independent terminal power, subtract endpoint capacitor and inductor storage.
            work=np.trapezoid((trace[drain]-trace[source])*amps,t)
            cost=.5*q.C*1.e-12*(v[-1]**2-v[0]**2)+.5*q.L*1.e-9*(amps[-1]**2-amps[0]**2)
            residual=abs(work-cost-joules)
            err=abs(np.trapezoid(amps,t)-q.C*1.e-12*(v[-1]-v[0]))
            top=np.max(abs(amps))
            peak=q.R*top*top
            samples.append((top,np.max(abs(v)),joules*1.e6,peak,1.e9*joules/peak,
                            residual*1.e9,err*1.e9))
            energies.append(joules)
        metrics.append([sum(energies)*60.e3,*np.max(samples,axis=0)])
    a,b=np.array(metrics)
    check(abs((a[0]+b[0])-.06*data['snub_uJ'])<1.e-6,'power sum')
    return dict(zip(('res_W','res_A','cap_V','pulse_uJ','instant_W','width_ns',
                      'energy_residual_nJ','charge_residual_nC'),np.maximum(a,b),strict=True))


def solve(job):
    z,q,amps,step,solver=job
    more={}
    capture=st.em.capture
    def listen(*args,**kw):
        r,shots=capture(*args,**kw)
        more.update(details(r,shots,q))
        return r,shots
    with circuit_case(z,q),patch.object(st.em,'capture',listen):
        meta,row,err=st.event((z,amps,step,solver))
    tag=dict(meta,L_nH=q.L,R_ohm=q.R,C_pF=q.C,pad=q.pad)
    request=dict(tag,solved=int(bool(row)),problem=err)
    if row:
        limits=dict(cap_high=int(more['cap_V']>100.),credible=int(
            more['energy_residual_nJ']<5. and more['charge_residual_nC']<.2))
        row.update(tag,**more,**limits)
        row['numerical_screen']=int(row['inside'] and not row['cap_high']and row['credible'])
    return request,row


def compare(complete):
    records=[]
    original=tables('shared_gate-edges')
    for job,result in complete.items():
        z,q,current,step,solver=job
        if z.label=='match':
            row,=[r for r in original if r['action']=='power' and r['tick']=='50.0'
              and float(r['share'])==z.common and float(r['outer'])==z.loop and float(r['amps'])==current]
            check(all(str(result[k])==row[k]for k in ('up_hash','down_hash','pin_min_V','shared_peak_A')),
                'nominal branch drift')
        if solver!='xyce':continue
        pairs=[('solver',(25.,'xyce')),('step',(50.,'ngspice'))]
        m=complete.get((z,q,current,25.,'ngspice'))
        for name,f in pairs:
            n=complete.get((z,q,current,*f))
            if not m or not n:continue
            limits=dict(line.LIMIT,res_W=.005,res_A=.1,cap_V=.25)
            diffs={k:abs(m[k]-n[k])for k in limits}
            errors=[k for k in limits if diffs[k]>=limits[k]]
            if m['numerical_screen']!=n['numerical_screen']:errors.append('decision')
            records.append(dict(label=z.label,current=current,measure=name,issue=' '.join(errors),**diffs))
    return records


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tasks=list(trials())
    evidence=[];complete={}
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        with get_context('fork').Pool(workers)as pool:
            for i,(job,(case,value)) in enumerate(zip(tasks,pool.imap(solve,tasks),strict=True),1):
                evidence.append(case)
                if value:complete[job]=value
                if i%15==0:print(i,len(complete),case['problem'],flush=True)
    rows=compare(complete)
    outputs=cc.write('package_damping',[('runs',evidence,False),('results',list(complete.values()),True),
                     ('pairs',rows,False)],record)
    receipt('package_damping',INPUTS,dict(tool=tool,requested=len(tasks),complete=len(complete),
               pairs=len(rows)),record,outputs)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
