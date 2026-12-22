"""Separate gate reference motion, the main power loop and two forms of damping."""
from . import damp as d
from .damp import (st,check,cc,circuit,pe,patch,product,gate_grid,
                   get_context,line,argparse,receipt,EVIDENCE,replace)
from dataclasses import dataclass
import numpy as np
INPUTS=[*d.INPUTS,d.__file__,__file__,EVIDENCE/'damp.json','docs/rev-e/RETURN-PATH-TEST.md']


@dataclass(frozen=True)
class Treatment:
    name:str
    pad:float=25.
    snubber:float=0.
    resistance:float=1.
    driver_R:float=5.6


OPTIONS=(Treatment('plain'),Treatment('pad',175.),Treatment('power',snubber=1000.,resistance=1.5),
         Treatment('both',175.,1000.,1.5),Treatment('four',driver_R=4.7))


def trials():
    for loop,L,amps,how in product((.8,3.),(.025,.05,.10,.15,.23),(-72.,-.75,56.),OPTIONS):
        yield (loop,L,amps,how,50.,'ngspice')
        if loop==3. and L in (.05,.15)and amps==-72.:
            yield (loop,L,amps,how,25.,'ngspice')
            yield (loop,L,amps,how,25.,'xyce')


def solve(args):
    loop,shared,amps,option,dt,solver=args
    z=replace(d.WIDE,loop=loop,common=shared,ohms=option.driver_R)
    proto=pe.mode(z.volts)
    mode=replace(proto,corner=replace(proto.corner,pf=option.pad),
            rc_pf=option.snubber,rc_R=option.resistance)
    meta=dict(outer=loop,share=shared,amps=amps,action=option.name,tick=dt,run=solver)
    notes=[];wave=[]
    capture=st.em.capture
    def listen(*args,**kw):
        data,parts=capture(*args,**kw)
        sign=0 if data['first_pin_V']<data['second_pin_V']else 1
        trace=parts[sign]
        pin=np.array([trace['hpin']-trace['pole'],trace['lpin']])
        which,k=np.unravel_index(pin.argmin(),pin.shape)
        lead='h' if which==0 else 'l'
        base=trace['pole'] if which==0 else 0.
        def sample(x):
            return [pin[which,x],(trace['s'+lead]-base)[x],trace['gate_'+lead.upper()][x],
                (trace['g'+lead]-trace['s'+lead])[x],trace['pole'][x],trace['shared_'+lead.upper()][x]]
        terms='driver_V shift_V gate_I gate_V switch_V power_I'.split()
        # Gate lead drops across the external resistor and gate lead inductance.
        voltage=pin[which]-(trace['g'+lead]-base)
        gate_I=trace['gate_'+lead.upper()]
        slope=np.gradient(gate_I,trace['t']*1.e9)
        val=voltage[k]-z.ohms*gate_I[k]-mode.corner.gate*slope[k]
        current=trace['shared_'+lead.upper()]
        sh=(trace['s'+lead]-base)[k]
        check(abs(pin[which,k]-data['pin_min_V'])<2.e-6,'probe mismatch')
        ns=trace['t']*1.e9
        depth=np.maximum(0.,-.3-pin[which])
        notes.append(dict(at_ns=ns[k]-data['before'],which=lead,up=int(sign==0),
                below_ns=st.ev.d.above(ns,-pin[which],.3),
                area_mVns=1000.*np.trapezoid(depth,ns),gate_diff_V=val,
                check_V=sh-z.common*np.gradient(current,ns)[k],**dict(zip(terms,sample(k)))))
        if dt==50. and amps==-72. and shared in (.025,.05,.15,.23):
            ix=np.flatnonzero((ns>=ns[k]-25)&(ns<=ns[k]+55.))
            for j in ix:
                wave.append(dict(meta,t_ns=ns[j]-data['before'],side=lead,**dict(zip(terms,sample(j)))))
        return data,parts
    with patch.object(pe,'mode',lambda _:mode),patch.object(st.em,'capture',listen):
        _,answer,issue=st.event((z,amps,dt,solver))
    attempt=dict(meta,done=int(bool(answer)),error=issue)
    if not answer:return attempt,None,[]
    check(z.loop==answer['loop']and z.common==answer['common'] and
          option.snubber==answer['snub_pf']and option.pad==answer['output_pf'],'wrong parameters')
    return attempt,dict(meta,**answer,**notes[0]),wave


def check_pairs(results):
    outputs=[]
    for a in results:
        if a[-1]!='xyce':continue
        for test,name in [((25.,'ngspice'),'solver'),((50.,'ngspice'),'step')]:
            b=(*a[:4],*test)
            if b not in results:continue
            x=results[a] if name=='solver' else results.get((*a[:4],25.,'ngspice'))
            if x is None:continue
            y=results[b]
            gap={k:abs(x[k]-y[k])for k in line.LIMIT}
            flags=[k for k,v in gap.items()if v>line.LIMIT[k]]
            if x['issues']!=y['issues']:flags.append('result')
            outputs.append(dict(method=name,action=a[3].name,common=a[1],disagree=' '.join(flags),**gap))
    return outputs


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tasks=list(trials())
    notes=[];results={};traces=[]
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        with get_context('fork').Pool(workers)as pool:
            for i,(arg,(msg,value,shots))in enumerate(zip(tasks,pool.imap(solve,tasks),strict=True),1):
                notes.append(msg)
                if value:results[arg]=value
                traces+=shots
                if i%10==0:print(i,len(tasks),len(results),flush=True)
    pairs=check_pairs(results)
    saved=cc.write('shared_gate',[('attempts',notes,False),('edges',list(results.values()),True),
                      ('traces',traces,True),('compared',pairs,False)],record)
    receipt('shared_gate',INPUTS,dict(tool=tool,solves=len(results),requested=len(tasks),
                               comparisons=len(pairs),samples=len(traces)),record,saved)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
