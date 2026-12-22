"""Known-answer checks. Run: ../../bin/light python3 -I test_fit.py"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, fit
def rec(seed,noise=0.0):
    r=np.random.default_rng(seed); t=np.arange(0,20,.01); w=r.uniform(.5,1.5); v=np.cos(w*t)*w; a=-np.sin(w*t)*w*w; q=np.sin(w*t)
    i=1.5*np.sin(.37*t+r.uniform(0,6)); s=np.tanh(v/fit.V0)
    F=s*(0.30+0.20*np.abs(i))+0.05*v                 # planted friction, N.m
    return dict(i=i,v=v,a=a,tau=2.0*i-0.03*a-F+noise*r.standard_normal(len(t)),z={k:fit.play(q,k) for k in fit.Z0}),F
A=[rec(k) for k in range(8)]; o=fit.study([x[0] for x in A[:4]],[x[0] for x in A[4:]])
F=np.concatenate([x[1] for x in A[4:]]); hand=np.sqrt(np.mean(F**2))
c,_,_=fit.fit([x[0] for x in A[:4]],'load_stribeck'); assert np.allclose(c[:5],[2,.03,.30,.05,.20],atol=1e-6),c
p=fit.score([x[0] for x in A[4:]],[2*x[0]['i']-.03*x[0]['a'] for x in A[4:]])['rms']
assert abs(p/hand-1)<1e-9                               # error with no friction model = friction itself
B=[rec(k,.1) for k in range(8)]; o=fit.study([x[0] for x in B[:4]],[x[0] for x in B[4:]])
assert abs(o['after_load_stribeck']['rms']-.1)<.005     # residual falls to the planted 0.1 N.m noise
z=fit.play(np.array([0,.01,.02,.02,.015,.01]),.01); assert np.allclose(z,[0,1,1,1,.5,0])  # yields, holds, reverses
print('ok, planted friction rms %.4f recovered'%hand)
