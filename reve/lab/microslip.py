"""End-to-end joint fixture with selectable friction memory and its own energy balance."""
from dataclasses import dataclass, replace
import ctypes as ct
import numpy as np

from . import joint as j, joint_cases as basic
from .joint import Setting as S,check,b,sc,d,cc,receipt,cohort
from .records import ROOT,EVIDENCE,digest,OUT

SOURCE='reve/lab/preslip.hpp'
INPUTS=[*basic.INPUTS,__file__,SOURCE,EVIDENCE/'friction-sources.json']
EXTRA=['contact_Nm','stored_J','released_J','residual_Nm']
OUTPUT=j.SIGNALS+EXTRA


@dataclass(frozen=True)
class Friction:
    shape:str='dry'
    spread:float=.1
    idle:float=.0
    damping:float=.0
    asym:float=.0
    motor_gain:float=1.

    def pack(self,s):
        return np.asarray([('dry','stop','dahl').index(self.shape),self.spread,self.idle,s.bias_scale,
                           self.damping,self.asym,self.motor_gain],dtype=float)


def generated(code=None):
    helper='' if code is None else code.header
    substitute='' if code is None else code.inject
    text=(ROOT/'reve/lab/joint_axis.hpp').read_text()
    def edit(look,change):
        nonlocal text
        check(text.count(look)==1,look)
        text=text.replace(look,change)
    edit('#pragma once','#include "../../lab/preslip.hpp"\n'+helper)
    edit('#include "rotary.hpp"','#include "../../lab/rotary.hpp"')
    edit('#include "../controller/effort.h"','#include "../../controller/effort.h"')
    edit('#include "../../revc/plant/effort.hpp"','#include "../../../revc/plant/effort.hpp"')
    edit('#include "../../revc/plant/trim.hpp"','#include "../../../revc/plant/trim.hpp"')
    edit('#include "joint_reference.hpp"','')
    edit('effort::Stand body{};', 'microslip::Stand body{};')
    edit('rotor_work,electrical;',
         'rotor_work,electrical,contact_Nm,stored_J,released_J,residual_Nm;')
    edit('explicit Stand(Trial settings):v(settings)',
         'explicit Stand(Trial settings,const double* memory_profile):v(settings)')
    edit('body.setup(s);','''need(memory_profile!=nullptr,"memory");
        body.p={memory_profile[0],memory_profile[1],memory_profile[2],
                memory_profile[3],memory_profile[4],memory_profile[5]};
        s.motor_gain=memory_profile[6];
        body.setup(s);''')
    edit('out.electrical=energy;','''out.electrical=energy;
        out.contact_Nm=body.bank.mean;
        out.stored_J=body.bank.elastic;
        out.released_J=body.bank.lost;
        out.residual_Nm=body.bank.max_error;''')
    edit('int joint_task(', 'int moving_mesh(')
    edit('int size,\n               const double *command', 'int size,const double *memory_profile,\n               const double *command')
    edit('Stand joint(rotary::load<joined::Trial>(t,size));',
         'Stand joint(rotary::load<joined::Trial>(t,size),memory_profile);'+substitute)
    if code is not None:
        for line,change in code.edits:edit(line,change)
    return text


def connection(name='joint_slip'):
    p=ct.CDLL(str(OUT/'bin'/(name+'.so'))).moving_mesh
    p.argtypes=[ct.POINTER(d.Buffers),b.F64,ct.c_int,b.F64,b.F64,ct.c_int,ct.c_int,b.F64,ct.c_int]
    p.restype=ct.c_int
    return p,sc.wire.connect()


def build(name='joint_slip',code=None):
    src,orig=sc.d.generate(high=True,early=True)
    full=src.parent/(name+'.cpp')
    full.write_text(src.read_text()+'\n'+generated(code))
    _,meta=d.build(name,[full],shared=True)
    _,wire=sc.wire.library()
    return *connection(name),dict(compiler=meta,base=orig,compiled=digest(full),wire=wire)


def execute(p,x,s,model,ctrl,command=None,adc_stream=0,extra=()):
    check(x.b.motor==s.name and x.b.Rgain==s.temp and x.b.power==s.scale,'machine')
    script=j.schedule(s) if command is None else np.require(command,dtype='f8',requirements='C')
    check(script.shape==(s.n,3) and np.all(np.isfinite(script)),'outer input')
    inp=j.pack(x,s,ctrl)
    if adc_stream:
        inp[20]=cohort.rng(x.lot,x.index,'noise',adc_stream).integers(1,2**32)
    payload=np.asarray(extra,dtype=float)
    check(payload.ndim==1 and np.all(np.isfinite(payload)),'additional model fields')
    material=np.r_[model.pack(s),len(payload),payload]
    data=d.package(x,s.drive,s.n)
    if adc_stream:
        # Use separate reader errors in commissioning and evaluation on
        # a given installation. Retain the actual head and clock phase.
        stream=cohort.rng(x.lot,x.index,'observer',adc_stream)
        data.owners[1][-1][:,0]=stream.normal(0.,x.d.plant.sensor.sigma,len(data.owners[1][-1]))
        data.seed=int(stream.integers(1,2**63))
    z=np.full((s.n,len(OUTPUT)),np.nan)
    rc=p(ct.byref(data),inp,len(inp),material,script,len(script),3,z,len(OUTPUT))
    check(rc==0 and np.all(np.isfinite(z)),('joint fixture',s,x.index,model,ctrl,rc))
    out=dict(zip(OUTPUT,z.T,strict=True))
    if model.shape!='dry':
        check(np.max(abs(out['update']))<1.e-9 and min(np.diff(out['released_J']))>=-1.e-13
            and min(out['stored_J'])>=0. and np.max(out['residual_Nm'])<1.e-10,'energy closure')
    return out


def record(x,s,model,ctrl,z):
    row=j.statistics(x,s,ctrl,z)
    return dict(**row,**vars(model),stiffness=s.stiffness,rotor=s.rotor,loss=s.loss,drag=s.drag,
        gain_read=s.gain,gain_field=s.scale,zero_read=s.zero,rate=s.delay,
        store_max=max(z['stored_J']),friction_J=z['released_J'][-1],max_traction=max(abs(z['contact_Nm'])),
        solve_error=max(z['residual_Nm']),parts=s.parts)


def exercise():
    fn,codec,_=build()
    with j.extended():
        s=S('H')
        x=j.arrange(codec,'development',8600,s,True)
        for m in [Friction(),Friction('stop'),Friction('dahl')]:
            for ctrl in [j.LEGACY,j.LINE,basic.DRY]:
                z=execute(fn,x,s,m,ctrl)
                r=record(x,s,m,ctrl,z)
                print(m.shape,ctrl.name,r['first'],r['total_pct'],r['mechanical_J'],r['friction_J'])


if __name__=='__main__':exercise()
