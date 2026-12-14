"""Signed radial DC load flow for a robot. One edge includes both conductors."""
from dataclasses import dataclass
from math import sqrt, isfinite
from .held import need


@dataclass(frozen=True)
class Flow:
    voltage:tuple
    amps:tuple
    watts:tuple
    source_w:float
    loads:tuple
    iterations:int


def point(v,r,p):
    """High-voltage solution of P=I(V-IR), including regeneration."""
    need(v>0 and r>=0 and v*v>=4.*p*r,'No static supply solution')
    i=2.*p/(v+sqrt(v*v-4.*p*r))
    return v-r*i,i


class Tree:
    def __init__(self,parent):
        # In topological order. -1 is ideal source.
        self.parent=tuple(parent)
        need(parent and all(-1<=p<i and isinstance(p,int) for i,p in enumerate(parent)),
             'Supply must be acyclic')
        self.n=len(parent)
        self.up=tuple(reversed([(i,p) for i,p in enumerate(parent) if p!=-1]))
        self.source=tuple(i for i,p in enumerate(parent) if p==-1)

    def solve(self,v,r,p,tol=1e-10):
        """Fixed powers or voltage-dependent loads evaluated at the nodes."""
        n=self.n
        need(len(r)==n and v>0. and min(r)>=0 and all(map(isfinite,r)),'Feed data')
        voltage=[v]*n
        fun=callable(p)
        if not fun:
            need(len(p)==n and all(map(isfinite,p)),'One power per node')
        for it in range(150):
            load=p(voltage) if fun else p
            need(len(load)==n,'Load vector length')
            amps=[w/u for w,u in zip(load,voltage)]
            for i,par in self.up:
                amps[par]+=amps[i]
            new=[0.]*n
            for i,par in enumerate(self.parent):
                new[i]=(new[par] if par!=-1 else v)-amps[i]*r[i]
            need(min(new)>0. and all(map(isfinite,new)),'Voltage collapsed')
            error=max(abs(u-w) for u,w in zip(new,voltage))
            voltage=new
            if error<tol:
                break
        else:
            raise ValueError('No converged high-voltage feed solution')
        supply=sum(amps[i] for i in self.source)*v
        losses=[i*i*z for i,z in zip(amps,r)]
        need(abs(supply-sum(load)-sum(losses))<=max(1.e-6,abs(supply)*1e-9),'DC power balance')
        return Flow(tuple(voltage),tuple(amps),tuple(losses),supply,tuple(load),it+1)
