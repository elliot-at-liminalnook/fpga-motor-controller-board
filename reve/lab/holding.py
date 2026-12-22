"""Apply actual inertia and speed derating to the landing and loss of power."""
import argparse
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import csv
import ctypes as ct
import numpy as np

from . import transfer as h
from .transfer import a,l,t,check,DT,cc,receipt
from .arrest import ROOT,EVIDENCE,OUT,F64,build,digest

RANGE=ROOT/'reve/reference/cobot.csv'
INPUTS=[*h.INPUTS,h.__file__,__file__,'reve/lab/shoe.hpp',RANGE,
        'docs/rev-e/HOLD-TEST.md','reve/reference/arrest.tsv',EVIDENCE/'arrest-sources.json']
LOG=('first last max_rpm first_rpm joules high slides locked wander power demand error minimum '
     'stationary raised').split()
VARIANTS={'normal':(1.,1.,0.),'hot':(.8,1.,0.),'more':(1.75,1.,0.),
          'delayed':(1.,1.5,0.),'driver':(1.,1.,.005),'lost':(0.,1.,0.),
          'instant':(1.,0.,0.),'fine':(1.,1.,0.),'combo':(.8,1.5,.005)}
WORK=None


def sizes():
    with RANGE.open() as f:
        return [{k:float(v) for k,v in a.items()} for a in csv.DictReader(f)]


def library():
    source,base=a.sc.d.generate(high=True,early=True)
    full=source.parent/'shoe.cpp'
    full.write_text(source.read_text()+'\n#include "../../lab/rotary.hpp"\n#include "../../lab/shoe.hpp"\n')
    lib,compiled=build('shoe',[full],shared=True)
    old,meta=a.library()
    bracket=ct.CDLL(str(lib)).brake_run
    bracket.argtypes=old[1].argtypes+[F64,ct.c_int,F64,ct.c_int]
    bracket.restype=ct.c_int
    return (*old,bracket),dict(brake=compiled,source=base,program=digest(full),landing=meta)


def setup(enc,lot,device,m,g,s,c,d,scatter):
    x,z,r,cfg=a.bench(enc,lot,device,m,g,s,'base',scatter)
    r=replace(r,mass=r.mass+d['kg'],rotor=r.rotor+d['inertia_micro']*1.e-6)
    if c=='power':cfg=replace(cfg,power=300)
    if c=='standing':cfg=replace(cfg,power=5000)
    if c=='freeze':cfg=replace(cfg,frozen=300)
    return x,z,r,cfg


def cut_at(ep,voter):
    vote,code,taps=a.observe(voter,ep,a.packets(ep))
    if vote>=0 and vote+1<ep.n:return vote+1,'monitor',code
    if ep.end=='power':return ep.n,'power',0
    return -1,ep.end,ep.reason


def brake(fn,ep,cut,d,condition):
    factor,clock,lag=VARIANTS[condition]
    delay=clock*.001*d['t11_ms']+lag
    rise=clock*.001*(d['t1_ms']-d['t11_ms'])
    cfg=np.array([d['nominal_Nm'],d['rpm_full'],d['rpm_mid'],d['max_rpm'],delay,rise,factor])
    state=np.empty(len(LOG))
    def call(*args):
        return fn(*args,cfg,len(cfg),state,len(LOG))
    policy=replace(h.NO_ASSIST,substeps=8,slices=800) if condition=='fine' else h.NO_ASSIST
    stop,w=a.withdraw(call,ep,cut,policy)
    check(np.isfinite(state).all(),'brake results')
    return stop,w,dict(zip(LOG,state,strict=True))


def score(tag,ep,cut,d,condition,result):
    x,z,r,s=ep.pack
    stop,w,b=result
    pos=ep.wave
    rpm_start=max(abs(pos['rotor_rate'][:cut]))*30./np.pi
    rpm=max(rpm_start,b['max_rpm'])
    hold=r.mass*l.G*r.reach/r.gear
    capability=d['nominal_Nm']*VARIANTS[condition][0]
    force=capability>=hold
    within=rpm<=d['max_rpm'] and b['joules']<=d['single_J'] and not b['error']
    gap=float(b['first'])*1.e3 if b['first']>=0. else -1.
    contact=bool(np.all(w['z'][-800:]>0.))
    end=max(abs(w['up'][-800:]))
    terminal=bool(contact and len(w['up'])>=800 and end<.03)
    stopped=bool(stop==0 and force and within and b['stationary']>=.04-1.e-9)
    accepted=bool(stopped and terminal)
    check(b['joules']>=-1.e-7 and abs(w['body_loss'][-1]-b['joules'])<1.e-7,
          'brake dissipation')
    peak=float(max(w['force']))
    whole=max(max(pos['peak_load'][:cut]),peak)
    return dict(**tag,condition=condition,cut=cut,trip_ms=cut*DT*1000.,limit=stop,
        reached=int(not stop),held=int(stopped),rest=int(terminal),qualified=int(accepted),
        first_ms=gap,stop_ms=(1000.*b['last'] if b['last']>=0. else ''),
        elapsed_ms=1000.*DT*len(w['z']),quiet_ms=1000.*b['stationary'],
        RPM=rpm,first_rpm=b['first_rpm'],hot_speed=b['minimum'],
        pure=int(force),reserve_Nm=capability-hold,load_Nm=hold,speed_ok=int(within),
        work_J=b['joules'],power_W=b['power'],brake_Nm=b['high'],sliding_ms=b['slides']*1.e3,
        reopened_ms=b['raised']*1.e3,
        start_mm=1000.*pos['compression'][cut-1],worst_mm=1000.*max(w['stroke']),
        end_mm=1000.*w['stroke'][-1],wander_mm=1000.*b['wander'],ground_N=peak,
        full_N=whole,flag=int(peak>h.IMPACT),reaction_N=max(w['reaction']),
        v_end=1000.*end,contact=int(contact),high_V=max(w['high']),peak_A=max(w['current']),
        dissipation_J=w['heat'][-1],residual_J=max(abs(w['mechanical'])),electric_J=max(abs(w['electric'])))


def tryout():
    (drive,free,watch,enc,pad),meta=library()
    for m,g in [('M83',6),('D63',12),('D50',16)]:
        for d in sizes():
            ep=a.simulate(drive,setup(enc,'development',9660,m,g,1.2,'power',d,False))
            cut,origin,_=cut_at(ep,watch)
            v=brake(pad,ep,cut,d,'normal')
            row=score({},ep,cut,d,'normal',v)
            print(m,g,d['size'],*[round(float(row[k]),3) for k in
                ('limit','held','rest','work_J','worst_mm','ground_N','v_end','reopened_ms')],flush=True)


if __name__=='__main__':tryout()
