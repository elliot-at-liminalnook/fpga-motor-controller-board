"""Independent steady-state equations for an energized driver and both power switches."""
from dataclasses import asdict,replace
from functools import lru_cache
import math
import re
import numpy as np
from scipy.optimize import root
from . import driven as drv,edge_map,edge_check
from .held import need


def solve(t):
    pull,sink=drv.paths(t.driver)
    model=drv.device(t.temp)
    parts=model.passives
    source=t.current
    predicted=edge_check.reference(t)
    initial=[0. if t.up else source,predicted[0 if t.up else 1],
             0. if t.up else t.boost,t.lower if t.up else 0.,0.,0.]
    def kcl(y,report=False):
        feed,v,pinH,pinL,igH,igL=map(float,y)
        rail=t.rail-feed*t.series
        residual=[]
        data=dict(sw=v,sh=v,sl=0.,dh=rail,feed=rail,hpin=pinH+v,lpin=pinL,
                  hrail=t.boost+v,lrail=t.lower)
        for leg,high,exposed,vs,vd,di,pin,ig,supply in (
                ('h',not t.up,t.pull if not t.up else t.sink,v,rail,feed,pinH,igH,t.boost),
                ('l',t.up,t.pull if t.up else t.sink,0.,v,feed-source,pinL,igL,t.lower)):
            # ig includes the intrinsic gate leakage and the convergence
            # shunts in the supplied transistor model. The channel sees
            # the potential after source, drain and gate resistance.
            gate=pin-ig*exposed
            g=gate-ig*parts['rg']
            d=vd-vs-di*parts['rd']
            s=(di+ig)*parts['rs']
            inside=model.values(g,d,s)
            a=inside['ggsdiode']+(g-s)/parts['rcgsconv']
            b=inside['ggddiode']+(g-d)/parts['rcgdconv']
            channel=inside['gswitch']+(d-s)/parts['rcsdconv']
            drive=pull.current(supply-pin) if high else -sink.current(pin)
            residual.extend((channel-b-di,a+b-ig,drive-ig))
            data.update({'i'+leg+'d':vs+d,'i'+leg+'g':vs+g,'i'+leg+'s':vs+s,
                         leg+'out':vs+gate,'g'+leg:vs+gate})
        return data if report else residual
    ans=root(kcl,initial,tol=1.e-11)
    error=max(map(abs,kcl(ans.x)))
    # The residual is a stronger criterion than a progress flag at
    # machine precision. Reject a solution on a different DC branch.
    need(error<2.e-8 and abs(ans.x[1]-initial[1])<.02 and
         abs(ans.x[0]-initial[0])<.01,'Coupled DC solution '+str(error))
    return kcl(ans.x,True),tuple(map(float,ans.x)),float(error)


@lru_cache(maxsize=1600)
def hints(t):
    return solve(t)[0]


class Coupled(drv.Driven):
    def body(self):
        deck=super().body()
        pins=hints(replace(self,after=360.,solver='ngspice',step_ps=50.))
        rest=dict(pins)
        def hint(m):
            name=m.group(1)
            return f'V({name})={rest.pop(name):.16g}' if name in rest else m.group(0)
        deck=re.sub(r'V\((\w+)\)=[^\s]+',hint,deck)
        need(set(rest)=={'hrail','lrail'},'Unknown nodes for coupled DC')
        deck+='\n.nodeset '+' '.join(f'V({n})={v:.16g}' for n,v in sorted(rest.items()))
        # Prefer direct Newton with a larger DC iteration budget, then
        # continuation in the sources. Retain every solver warning.
        if self.solver=='ngspice':
            deck+='\n.options itl1=300 gminsteps=0 srcsteps=1'
        return deck


class Alternative(drv.Driven):
    def body(self):
        # Keep the original nominal guesses. Cross-check the actual
        # operating point against solve() separately. Use the SPICE3
        # continuation rule only if the initial Newton solve needs help.
        return super().body()+('\n.options gminsteps=2' if self.solver=='ngspice' else '')


class Retry(edge_map.Mode):
    def task(self,i):return Alternative(**asdict(super().task(i)))


def seeded(m):
    return Retry(**vars(m))
