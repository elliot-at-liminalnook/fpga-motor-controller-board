"""Matched line with known delay and attenuation in the lossless limit."""
from clock_edge import solve,ladder,crossing
from clock_net import project
import numpy as np

assert project((5,2),(0,0),(10,0))==(5,0)
assert project((-5,2),(0,0),(10,0))==(0,0)
assert project((11,2),(0,0),(10,0))==(10,0)
# 1 ns line, equal source and termination, smooth 2 ns transition.
length=100.
model=dict(source='in',pads=['in','out'],edges=[['in','out','F.Cu',length,.15]])
errors=[]
for count in (10,20,40):
    dt=.05*10/count
    cap,branches,src=ladder(model,length/count,50,.01,0.)
    cap[src]-=.003
    assert abs(cap.sum()-.02)<1e-12
    assert abs(sum(l for _,_,l,_ in branches)-50)<1e-10
    branches=[(u,v,l,0.) for u,v,l,_ in branches]
    t=np.arange(0,6,dt)
    def step(t):
        return (1-np.cos(np.pi*np.clip(t/2,0,1)))/2
    wave,residual=solve(cap,branches,src,step(t),dt,50,(1,50))
    error=abs(wave[:,1]-step(t-1)/2).max()
    errors.append(error)
    mid,=crossing(t,wave[:,1],.25)
    assert abs(mid-2)<.01
    print(count,'sections, peak error V',error,'midpoint ns',mid,'residual nJ',residual)
assert errors[2]<errors[1]<errors[0] and errors[2]<.002
print('PASS matched line')

from clock_edge import retrace
assert retrace([0,3.3,0])==0.
assert abs(retrace([0,1.7,1.3,3.3,1.5,2.,0])-.7)<1e-12
assert abs(retrace([0,3.3,0,3.3,0])-1.32)<1e-12
assert retrace([0,.95,.4,3.3,2.4,2.8,0])==0.
print('PASS continuous threshold band including overlapping retraces')
