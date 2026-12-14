"""Quantify the known-zero assumption before learning current offsets."""
import argparse
import math
import subprocess as sp
from . import ranges,native
from .baseline import tab,save,rounded
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest


def cases():
    for label in ('P','arm','H'):
        d=ranges.Rig(label).params()
        for corner in ('nominal','slow'):
            L=d['L_uH']*1.e-6*(1.5 if corner=='slow' else 1.)
            R=d['R']*(.65 if corner=='slow' else 1.)
            target=d['span']*.000125
            critical=1.5*target*R/(d['Kt']*d['gear'])
            for load,speed,phi in [('wire',0.,90),('open',0.,90),('angle',0.,0),
                                  ('creep',2*critical,90),('driven',ranges.PROF[label]['speed'],90)]:
                for step in ((1,2) if load in ('open','angle') else (1,)):
                    case=f'{label}_{corner}_{load}_{step}'
                    values=(R,L,d['Kt'],d['gear'],d['nF']*1e-9,d['volts'],d['span']*.9,
                            target,math.radians(phi),speed,int(load in ('wire','creep')),step)
                    yield case,label,corner,load,step,critical,values


def run():
    jobs=list(cases())
    data=''.join(case+' '+' '.join(map(str,args))+'\n' for case,*_,args in jobs)
    source=HERE/'tools/residual.cpp'
    program,info=native.compile_native('residual',source,
        [HERE/'plant/motor.hpp',HERE/'plant/charge.hpp'])
    raw=sp.check_output(['nice','-n','12',str(program)],cwd=program.parent,text=True,
                        input=data,timeout=240)
    info.update(driver=digest(HERE/'residual.py'),stimulus=data_hash(data.encode()),raw=data_hash(raw.encode()))
    rows=[]
    for job,line in zip(jobs,raw.splitlines(),strict=True):
        name,motor,corner,load,step,speed,inputs=job
        R,L,_,_,_,_,peak,budget,_,w,_,_=inputs
        tag,*words=line.split()
        need(tag==name,'Unexpected discharge case')
        n,dt,reference,last,at,twice,end,worst,residual,stored=map(float,words)
        need(abs(reference-L/R*math.log(peak/budget))<1e-12,'RL interval')
        if load=='wire':
            need(worst<peak*5e-8 and abs(last-reference)<2*dt,'Passive circuit equation')
        rows.append(rounded(dict(case=tag,motor=motor,corner=corner,model=load,refinement=step,
            turns_rad_s=w,ambiguous_speed_rad_s=speed,threshold_mA=budget*1000,
            L_uH=L*1e6,R_mOhm=R*1000,start_A=peak,step_ns=dt*1e9,steps=int(n),
            decay_ms=reference*1000,last_high_ms=last*1000,after_decay_mA=at*1000,
            after_twice_mA=twice*1000,final_mA=end*1000,maximum_error_A=worst,
            residual_J=residual,stored_J=stored)))
    return rows,info


def verify(record=False):
    rows,info=run()
    need(len(rows)==42,'Winding cases')
    for j,r in enumerate(rows):
        need(abs(r['residual_J'])<1.e-9,'Winding energy residual')
        if r['refinement']==2:
            base=rows[j-1]
            need(base['case'][:-1]==r['case'][:-1] and
                 abs(base['last_high_ms']/r['last_high_ms']-1.)<.01,'Discharge convergence')
        if r['model']=='creep':
            need(1.9<r['final_mA']/r['threshold_mA']<2.1,'Unobserved rotation')
        if r['model'] in ('open','angle'):
            need(r['after_decay_mA']<r['threshold_mA'],'Recheck zero timing model')
    report=tab(rows)
    for r in rows:
        if r['corner']=='slow' and r['refinement']==1:
            print(*[r[k] for k in ('case','decay_ms','last_high_ms','after_decay_mA','final_mA','residual_J')])
    info.update(report=data_hash(report.encode()))
    save(EVIDENCE/'decay.csv',report,record)
    save(EVIDENCE/'decay.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
