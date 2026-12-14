"""Nodal heat equation with exact linear constant-load propagation in SI units."""
from functools import lru_cache
import numpy as np
from scipy.linalg import expm
from .held import need


def laplacian(to_air,links):
    """Heat flow at node j = sum_k G_jk (T_k - T_j) + air_j (Ta - T_j)."""
    a=np.array(to_air,dtype=float)
    need(a.ndim==1 and np.isfinite(a).all() and min(a)>=0,'Ambient conductance')
    g=np.diag(a)
    for i,j,value in links:
        need(i!=j and 0<=min(i,j) and max(i,j)<len(a) and value>=0 and np.isfinite(value),
             'Thermal path')
        g[i,i]+=value
        g[j,j]+=value
        g[j,i]-=value
        g[i,j]-=value
    need(np.linalg.eigvalsh(g)[0]>0,'Thermally isolated mass')
    return g


class Heat:
    """State x in K above a fixed ambient. dx/dt = A x + B losses.

    steady maps constant input watts to the equilibrium temperature vector.
    State-space matrices also permit stable sensor filters with no loading.
    """
    def __init__(self,A,B):
        self.A=np.asarray(A,dtype=float)
        self.B=np.asarray(B,dtype=float)
        need(self.A.ndim==2 and self.A.shape[0]==self.A.shape[1]==self.B.shape[0]
             and self.B.ndim==2,'State dimensions')
        need(np.isfinite(self.A).all() and np.isfinite(self.B).all() and
             np.linalg.eigvals(self.A).real.max()<0,'Thermal runaway or missing connection')
        self.steady=np.linalg.solve(-self.A,self.B)
        need(np.allclose(self.A@self.steady,-self.B,rtol=1e-10,atol=1e-9),'Heat balance')

    @classmethod
    def physical(cls,capacity,to_air,links,inject=None):
        g=laplacian(to_air,links)
        c=np.asarray(capacity,dtype=float)[:,None]
        need(c.shape[0]==len(g) and np.isfinite(c).all() and np.min(c)>0,'Heat capacity')
        b=np.eye(len(g)) if inject is None else np.asarray(inject)
        return cls(-g/c,b/c)

    @lru_cache(maxsize=600)
    def step(self,t):
        need(t>=0.,'Negative pulse length')
        if np.isinf(t):
            return np.zeros_like(self.A),self.steady
        # Exponential of augmented system avoids subtractive cancellation
        # for short heat pulses.
        n,m=self.B.shape
        mat=np.zeros((n+m,n+m))
        mat[:n,:n]=self.A
        mat[:n,n:]=self.B
        s=expm(mat*t)
        return s[:n,:n],s[:n,n:]

    def advance(self,state,watts,t):
        A,B=self.step(float(t))
        return A@state+B@watts

    def periodic(self,durations,loads):
        """Return exact temperatures at all edges of a repeating heat cycle."""
        n=len(self.A)
        need(len(durations)>0 and len(durations)==len(loads) and max(durations)>0,'Empty schedule')
        a=np.eye(n)
        b=np.zeros(n)
        for d,w in zip(durations,loads):
            x,y=self.step(d)
            a,b=x@a,x@b+y@w
        state=np.linalg.solve(np.eye(n)-a,b)
        edges=[state]
        for d,w in zip(durations,loads):
            state=self.advance(state,w,d)
            edges.append(state)
        need(np.allclose(edges[0],edges[-1],rtol=1e-9,atol=1e-8),'Unclosed heat cycle')
        return np.array(edges)
