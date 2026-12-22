"""Cross-check shutdown calculations with independently solved three-lead circuits."""
import argparse
from contextlib import contextmanager
from math import cos,sin,tau
from unittest.mock import patch

import numpy as np
from revc import spice,upstream

from . import passive as m,coast_compare as cc
from .records import check,receipt,OUT

INPUTS=[*m.INPUTS,spice.__file__,upstream.__file__,__file__,'docs/rev-e/CUT-TEST.md']
OUTPUT=['V(bus)','V(cap)','I(Vsense)','I(Lu)','I(Lv)','I(Lw)','V(u)','V(v)','V(w)']


@contextmanager
def solvers():
    with patch.object(spice,'WORK',OUT),patch.object(upstream,'WORK',OUT):
        info,_=spice.validate()
        yield info


def unpack(x):
    need=x['Lq']==x['Lu'] and not x['switching']
    check(need,'pole state or motor not supported')
    volts=[x[k] for k in 'UVW']
    check(all(v==0. or v==x['bus'] for v in volts),'need fixed pole voltages')
    return volts


def signal(x,j):
    direction=x['angle']-tau*j/3
    current=x['q']*cos(direction)-x['u']*sin(direction)
    terms=[(1,1.,0.)]+[(k,x['h'+str(k)],x['p'+str(k)]) for k in (3,5,7,11,13)]
    return current,terms,direction


def circuit(x,path,cap_scale=1.):
    # Lumped symmetric pole capacitance split between both power devices.
    # The ideal drive vanishes at t=0. Only unidirectional legs remain.
    volts=unpack(x)
    lines=[f"Cdc cap 0 {path.Cdc:.15g} IC={x['bus']:.15g}",
           f'Rdc sense cap {path.esr:.15g}','Vsense bus sense 0','Rref star 0 1e9']
    for j,k in enumerate('uvw'):
        cm=x['cap']*.5*cap_scale
        current,terms,direction=signal(x,j)
        values='+'.join(f'{gain:.15g}*cos(({order*direction+offset:.15g})+'
                        f"({x['omega']*x['pole']*order:.15g})*time)"
                        for order,gain,offset in terms)
        lines.extend([f'Cl{k} {k} 0 {cm:.15g} IC={volts[j]:.15g}',
           f"Ch{k} bus {k} {cm:.15g} IC={x['bus']-volts[j]:.15g}",
           f"L{k} {k} r{k} {x['Lq']:.15g} IC={current:.15g}",
           f"R{k} r{k} e{k} {x['R']:.15g}",
           f"Be{k} e{k} star V={{({x['omega']*x['K']/1.5:.15g})*({values})}}"])
        for i,(pos,neg) in enumerate(((k,'bus'),('0',k))):
            lines.append(f"B{k}{i} {pos} {neg} I={{max(V({pos},{neg})-{x['diode']:.15g},0)/{path.slope:.15g}}}")
    return '\n'.join(lines)


def solve(x,path,us,step,scale,xyce):
    raw=circuit(x,path,scale)
    samples,log=spice.solve('terminal after cutoff',raw,OUTPUT,us*1.e-6,step*1.e-9,xyce,
                            method='gear',reltol=1.e-5)
    a=np.array(samples)
    a=a[a[:,0]>0.]
    t,bus,cap,i=a[:,:4].T
    currents=a[:,4:7]
    kcl=np.max(abs(np.sum(currents,axis=1)))
    peak=np.max(abs(currents),axis=1)
    tail=max(t[peak>.01],default=0.)
    torque=np.zeros_like(t)
    for j in range(3):
        _,terms,direction=signal(x,j)
        u=direction+x['pole']*x['omega']*t
        g=sum(y*np.cos(k*u+z) for k,y,z in terms)
        torque+=x['K']*g*currents[:,j]/1.5
    impulse=np.trapezoid(torque,t)
    negative=np.trapezoid(np.maximum(-torque,0.),t)
    check(kcl<1.e-5 and np.isfinite(a).all(),'invalid transient')
    r=dict(terminal_V=max(bus),cap_V=cap[-1],dc_A=max(i),phase_A=max(peak),
           signed_uNs=1.e6*impulse,neg_uNs=1.e6*negative,tail_us=1.e6*tail,
           last_A=peak[-1],kcl_nA=kcl*1.e9,lo_Nm=min(torque))
    return r,log


def cases():
    for x in m.snapshots():
        if x['Lq']!=x['Lu'] or x['switching']:continue
        if x['delay_us']==.5 and x['episode'] in ('frozen','neg_stale','small_gain'):
            yield x,20,1.
        if x['delay_us']==.5 and x['episode']=='frozen' and x['motor'] in ('D50','BW'):
            yield x,10,1.
            yield x,5,1.
            yield x,20,.25
            yield x,20,4.


def run(record=False):
    path=m.Circuit()
    binary,info=m.library()
    fn=m.connect(binary)
    rows=[]
    receipts=[]
    with solvers() as sources:
        for x,step,scale in cases():
            tag=f"{x['motor']}_{x['episode']}_{step}_{scale:g}"
            print(tag,flush=True)
            u,_=m.study(fn,x,3.125e-9)
            us=max(30,round(u['tail_s']*1.e6)+25)
            ref=dict(terminal_V=u['terminal_V'],cap_V=u['cap_V'],dc_A=u['dc_A'],
                  phase_A=u['phase_A'],signed_uNs=u['shaft_Nms']*1.e6,
                  neg_uNs=u['negative_Nms']*1.e6,tail_us=u['tail_s']*1.e6,
                  last_A=u['last_A'],kcl_nA=0.,lo_Nm=u['min_Nm'])
            pair=[]
            for xy in (False,True):
                z,proof=solve(x,path,us,step,scale,xy)
                receipts.append(dict(tag=tag,**proof))
                pair.append(z)
            ng,xy=pair
            between=abs(ng['terminal_V']-xy['terminal_V'])
            diff=max(abs(t['terminal_V']-ref['terminal_V']) for t in pair)
            amps=abs(ng['dc_A']-xy['dc_A'])
            rows.append(dict(case=tag,motor=x['motor'],episode=x['episode'],scale=scale,
                nF=x['cap']*1.e9*scale,ns=step,us=us,
                match=int(between<=.020 and diff<=.050),
                matching_current=int(amps<=max(.1,.01*max(ng['dc_A'],xy['dc_A']))),
                rail_mV=1.e3*diff,solver_mV=1.e3*between,delta_A=amps,
                **{p+'_'+k:v for p,o in zip(('ref','ng','xy'),(ref,ng,xy),strict=True)
                   for k,v in o.items()}))
    check(len(rows)>=15,'missing circuit checks')
    files=cc.write('shutdown',[('spice',rows,False)],record)
    receipt('shutdown_spice',INPUTS,dict(program=info,solvers=sources,decks=receipts),
            record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
