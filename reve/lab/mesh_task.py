"""Exercise calibration and the unprivileged bounded optional force mode."""
from dataclasses import replace,dataclass
import numpy as np

from . import training_stand as t
from .training_stand import fit,m,j,check,Refusal

INPUTS=[*t.INPUTS,__file__,'reve/controller/material.h']
VECTORS=('legacy','preview','dry','interval','memory')
MATERIAL=j.Profile('memory',law=3,us=420.,gate=.0002)
INTERVAL=replace(MATERIAL,name='interval')


class Named:
    header='#include "../../controller/material.h"'
    inject=''
    edits=[
      ('EJStore memory{};', 'EJStore memory{}; EMMemory surfaces{}; EMFit layer{};'),
      ('v.law<=2','v.law<=3'),
      ('if(v.law==2.)','if(v.law==2. || v.law==3.)'),
      ('if(ej_update(&p,&m,&memory)){','''if(v.law==3.?
                    em_move(&p,&m,&layer,&surfaces,&memory):
                    ej_update(&p,&m,&memory)){'''),
      ('h=dt/v.parts;', '''h=dt/v.parts;
        if(v.law==3.){
            need(memory_profile[7]==23.,"incomplete calibration");
            layer.bias=float(memory_profile[8]);
            layer.ratio=float(memory_profile[9]);
            for(int i=0;i<EM_SIZE;i++)layer.weight[i]=float(memory_profile[10+i]);
            layer.beta=float(memory_profile[28]);
            layer.gain=float(memory_profile[29]);
            need(memory_profile[30]==1. || memory_profile[30]==2.,"kind");
            layer.kind=unsigned(memory_profile[30]);
        }''')
    ]


def build():
    return m.build('mesh_task',Named)


@dataclass(frozen=True)
class Advice:
    model:fit.Correction|None
    drive:fit.Branch|None
    choice:str
    warning:str

    def describe(self):
        d=self.drive
        a=self.model
        return dict(branch=d.beta if d else '',center=d.center if d else '',
             held=d.rms if d else '',bound=d.maximum if d else '',
             choice=self.choice,warning=self.warning,
             **{'f'+str(i):float(a.weights[i]) if a is not None else ''
                for i in range(18)})

    def payload(self,policy,amount=1.):
        if policy.law!=3:return ()
        check(policy.name in ('interval','memory') and self.model and self.drive,
              'no fit for controller')
        # Diagnostic runs compare both laws with the same bounded input.
        # Only a separate gate decides whether to suggest either.
        weights=self.model.weights if policy.name=='memory' else (0.,)*18
        return (self.model.bias,self.model.ratio,*weights,
               self.drive.beta if policy.name=='interval' else 0.,amount,
               1 if policy.name=='interval' else 2)


def advise(a,bias,ridge=.001):
    try:
        curve=fit.learn(a,bias,ridge)
        branch=fit.branch(a,bias)
        policy,warning=fit.gate(curve,branch)
        return Advice(curve,branch,policy,warning)
    except Refusal as e:return Advice(None,None,'',str(e))


def measure(fn,x,s,model,stream=53451,sign=None):
    z,a=t.measure(fn,x,s,model,sign=sign,stream=stream)
    r=advise(a,s.bias_scale)
    p=t.info(x,s,model,z,(r.model,r.warning),'standard')
    return z,a,r,dict(**p,**r.describe())


def methods(r):
    yield from (j.LEGACY,j.LINE,m.basic.DRY)
    if r.model and r.drive:
        yield INTERVAL
        yield MATERIAL


def trace(fn,x,s,plant,policy,r,level=1.,stream=53481,command=None):
    return m.execute(fn,x,s,plant,policy,command=command,adc_stream=stream,
                     extra=r.payload(policy,level))


def evaluate(fn,x,s,plant,policy,r,level=1.,stream=53481):
    z=trace(fn,x,s,plant,policy,r,level,stream)
    row=m.record(x,s,plant,policy,z)
    return z,dict(**row,choice=r.choice,applied_gain=level,
          selected=int(policy.name==r.choice and not r.warning))


def exercise():
    fn,codec,_=build()
    with j.extended():
        for s in (m.S('P',stiffness=220.),m.S('H')):
            x=j.arrange(codec,'development',8600,s,True)
            for case in (m.Friction(),m.Friction('stop'),m.Friction('dahl')):
                _,_,r,sample=measure(fn,x,s,case)
                print(s.task,case.shape,sample['choice'],sample['warning'],sample['weight'],
                    sample['branch'],sample['validation'],sample['held'],flush=True)
                for mode in ('preloaded','small'):
                    e=replace(s,condition=mode)
                    rows=[evaluate(fn,x,e,case,c,r)[1] for c in methods(r)]
                    print(mode,' '.join('%s:%s'%(u['policy'],round(u['total_pct'],2)
                        if u['accepted'] else 'stop'+str(u['first'])) for u in rows),flush=True)


if __name__=='__main__':exercise()
