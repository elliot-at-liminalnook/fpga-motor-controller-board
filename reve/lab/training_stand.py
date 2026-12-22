"""Stimulus and observation conversion for the restrained geared-joint proposal."""
from dataclasses import replace
import numpy as np
from . import microslip as m
from ..controller import condition as fit
from ..controller.identify import Refusal
from .microslip import j,check

STEPS=(0.,.92,.12,.8,.47,.72,.2,.76,.18,.87,.36,.73,.15)
WIDTH=640
N=len(STEPS[1:])*WIDTH
INPUTS=[*m.INPUTS,__file__,'reve/controller/condition.py','reve/controller/identify.py',
        'docs/rev-e/MESH-TEST.md']


def program(bias,sign,steps=STEPS):
    # Smooth force requests. Disable compensation during this exercise.
    # Deliberately keep the outer command below the standing test load.
    x=np.arange(WIDTH)*j.T
    t=WIDTH*j.T-.006
    u=np.clip((x-.005)/t,0.,1.)
    mask=(u>0.)&(u<1.)
    groups=np.asarray(steps)
    start=groups[:-1,None]*sign*bias
    delta=np.diff(groups)[:,None]*sign*bias
    def flat(a):return np.ravel(a)
    return np.column_stack([flat(start+delta*(u*u*(3.-2.*u))),
                 flat(delta*6.*u*(1.-u)/t),flat(delta*6.*(1.-2.*u)*mask/t**2)])


def sampled(z,kt,gear,restrained=True,scale_checked=True):
    n=len(z['feedback'])
    return fit.Sweep(j.T*np.arange(n),z['delivered']*(kt*gear),
                   z['estimated'],z['feedback'],z['age'],z['output'],
                   not np.any(z['reason']),restrained,scale_checked)


def measure(fn,x,s,model,sign=None,stream=53451):
    if sign is None:sign=s.sign
    law=replace(s,n=N,condition='preloaded',sign=sign,amplitude=.001*s.bias_scale)
    command=program(s.bias_scale,sign)
    z=m.execute(fn,x,law,model,j.FOLLOW,command,adc_stream=stream)
    return z,sampled(z,x.d.m.K,s.gear)


def evaluate(read,bias,ridge=.001):
    try:
        a=fit.learn(read,bias,ridge)
    except Refusal as e:return None,str(e)
    return a,a.warning()


def info(x,s,model,z,r,label):
    reason=np.flatnonzero(z['reason'])
    count=int(reason[0]) if len(reason) else len(z['reason'])
    est,problem=r
    return dict(index=x.index,task=s.task,motor=s.name,condition=s.condition,
            sign=s.sign,gear=s.gear,eta=s.eta,efficiency=s.loss,**vars(model),
            observation=label,stiffness=s.stiffness,steps=count,
            cause=int(z['reason'][count]) if len(reason) else 0,
            movement=float(np.ptp(z['output'])),stretch=float(max(abs(z['stretch']))),
            attempts=int(est is not None),proposed=int(not problem),issue=problem,
            slope=est.ratio if est else '',weight=sum(est.weights) if est else '',
            training=est.training if est else '',validation=est.validation if est else '',
            cross=est.cross if est else '',command_gap=est.command_gap if est else '',
            residual=est.residual if est else '',zero=est.zero if est else '',
            stroke=est.stroke if est else '',peak_A=max(z['peak']),peak_Nm=max(abs(z['top'])),
            friction_J=z['released_J'][-1],mechanical_J=max(abs(z['update'])))
