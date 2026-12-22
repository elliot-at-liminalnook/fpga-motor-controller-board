"""Cross-check signed wire energy and clamp time with independent circuits."""
import argparse
from itertools import product
from . import ktt as k,freewheel as f
from .ktt import check,o,np,cc,receipt

INPUTS=[*k.INPUTS,k.__file__,f.__file__,__file__,cc.__file__,
        'reve/reference/branch.tsv','docs/rev-e/INTERRUPT-TEST.md']
TRIALS=((-99.,0.,.00205,1.812),(-84.,8.,.015,2.282),
        (-20.,42.,.04,4.2),(38.,42.,.00205,2.23),(100.,8.,.015,2.282))


def circuit(amps,supply,R,uH,T,quick,xyce):
    part=f.Limit.suppressor(T,quick)
    L=uH*1.e-6
    ref=f.tail(amps,supply,R,L,part)
    # Extend the conducting diode just past zero to find the crossing.
    threshold=part.positive if amps>0. else -part.negative
    slope=part.slope if amps>0. else part.rise
    body=f"""Vsrc left 0 {supply:.13g}
Rwire left line {R:.13g}
Lfeed line leg {L:.13g} IC={amps:.13g}
Rclamp leg end {slope:.13g}
Vdiode end 0 {threshold:.13g}
"""
    # Upper bound from the minimum possible opposing voltage, independent
    # of the exponential calculation being checked.
    span=abs(L*amps/(threshold-supply))
    v,log=o.spice.solve('E signed separation',body,['V(leg)','I(Lfeed)'],
                           span*1.03,span*.001,xyce,method='gear',reltol=1.e-7)
    t,terminal,line=np.asarray(v).T
    stop=np.flatnonzero(amps*line<=0.)
    check(len(stop)>0 and stop[0]>1,'missing zero crossing')
    j=stop[0]
    duration=t[j-1]-line[j-1]*(t[j]-t[j-1])/(line[j]-line[j-1])
    # Add the initial values explicitly for solvers starting a little late.
    grid=np.r_[0.,t[:j],duration]
    voltage=np.r_[threshold+slope*amps,terminal[:j],threshold]
    current=np.r_[amps,line[:j],0.]
    heat=np.trapezoid(voltage*current,grid)
    wire=np.trapezoid(R*current**2,grid)
    source=np.trapezoid(supply*current,grid)
    row=dict(solver=log['solver'],T=T,quick=int(quick),I=amps,V=supply,R=R,uH=uH,
        us=duration*1.e6,before=threshold+slope*amps,lead=wire,sink=heat,supply=source,
        initial=ref['initial'],residual=ref['initial']+source-wire-heat)
    for name,v in (('duration',duration),('sink',heat),('wire',wire)):
        error=abs(v/ref[name]-1.)
        check(error<=.01,(name,error))
        row.update({name+'_error':error})
    return row,log


def run(record=False):
    data=[];logs=[]
    with k.solvers()as solvers:
        for job,temp,quick,xyce in product(TRIALS,[25.,125.],[True,False],[False,True]):
            item,log=circuit(*job,temp,quick,xyce)
            check(not log['warnings'],log)
            data.append(item);logs.append(log)
    files=cc.write('lead_check',[('signed',data,False)],record)
    receipt('lead_check',INPUTS,dict(tools=solvers,checks=logs),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
