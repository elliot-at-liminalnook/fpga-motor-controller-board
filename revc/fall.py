"""Predict movement of the two sides of a compliant connection after power loss."""
import argparse
from dataclasses import dataclass,replace,asdict
import subprocess as sp
from math import degrees,radians,sqrt,tau,isfinite
from .held import HERE,ROOT,EVIDENCE,canonical,need,digest
from .native import compile_native
from .support import Case,TABLE,PROFILES,travel,optimal,tab,rounded,save


@dataclass(frozen=True)
class Trial:
    key:str
    c:Case
    K:float=4000.
    zeta:float=.1
    gap_deg:float=.1
    engaged:bool=True
    cos_gravity:bool=True
    horizon_ms:int=500
    trace:bool=False

    @property
    def damp(self):
        return 2*self.zeta*sqrt(self.K*self.c.Jr*self.c.Jo/(self.c.Jr+self.c.Jo))

    def line(self,us,trace_us=0):
        c=self.c
        # Upper speed band must be checked against the actual slip.
        _,dynamic,delay,ramp,_=c.capacities()
        need(us>0 and 1000%us==0 and self.horizon_ms>=50,'Precision')
        fields=[self.key,us*1e-6,self.horizon_ms*.001,c.Jr,c.Jo,c.gravity,c.balance,
                -c.initial if c.gravity<c.balance else c.initial,self.K,self.damp,
                radians(self.gap_deg),int(c.disconnected),int(self.cos_gravity),
                int(c.output),int(self.engaged),dynamic,delay,ramp,trace_us]
        return ' '.join(map(str,fields))+'\n'


def fixtures():
    for gear in (8,12):
        c=Case(gear=gear)
        def job(key,test,**kw):
            return Trial('H'+str(gear)+'_'+key,test,**kw)
        yield job('plain',c,trace=True)
        yield job('slow',replace(c,variant='slow'),trace=True)
        yield job('half',replace(c,balance=8.64))
        yield job('loaded',replace(c,preload=True),trace=True)
        yield job('unloaded_teeth',replace(c,preload=True),engaged=False,gap_deg=.33,trace=True)
        yield job('moving',replace(c,initial=12.),trace=True)
        yield job('fastest_rise',replace(c,hot=1.75,time_scale=.8,initial=12.),trace=True)
        yield job('broken',replace(c,preload=True,disconnected=True),horizon_ms=200,trace=True)
        yield job('brake_under_load',replace(c,output=True,disconnected=True,preload=True),horizon_ms=200)
        yield job('broken_balanced',replace(c,preload=True,disconnected=True,balance=8.64),horizon_ms=200)
        yield job('reverse',replace(c,balance=8.64,gravity=0.,output_fraction=.5),trace=True)
        yield job('opposite',replace(c,balance=8.64,gravity=0.))
        yield job('larger',replace(c,size=100))
        yield job('larger_fast',replace(c,size=100,initial=12.))
        for mode,ms,scale in (('mean',0.,1.),('late',3.,1.2)):
            base=replace(c,delay_ms=ms,time_scale=scale)
            s,_,_=optimal(base,.5)
            for direction,j in (('down',replace(base,balance=.9*s)),('up',replace(base,gravity=0.,
                                                          balance=1.1*s,output_fraction=.5))):
                for K in (500.,4000.,20000.):
                    for gap in (0.,.1,.33):
                        key=f'{mode}_{direction}_{int(K)}_{round(100*gap)}'
                        yield job(key,j,K=K,gap_deg=gap,trace=K==4000. and gap==.1)
    for size in (120,140):
        c=Case(size,12,disconnected=True,output=True)
        for key,changes in [('rest',{}),('preloaded',dict(preload=True)),('speed',dict(initial=12.)),
                     ('intact',dict(disconnected=False)),('slow',dict(variant='slow'))]:
            yield Trial(f'classic{size}_'+key,replace(c,**changes),trace=key=='rest')
    arm=Case(60,8,'arm',3.2)
    yield Trial('arm',arm,trace=True)
    yield Trial('arm_weak',replace(arm,size=50))
    yield Trial('arm_gear_loss',replace(arm,disconnected=True),horizon_ms=200)
    yield Trial('arm_independent',replace(arm,disconnected=True,output=True,size=90))
    yield Trial('arm_independent_loaded',replace(arm,preload=True,disconnected=True,output=True,size=90))
    for factor,speed in ((1.,0.),(1.,5.),(.05,0.),(.05,.01)):
        a=replace(arm,disconnected=True,output=True,size=90,gravity=3.2*factor,initial=speed)
        yield Trial(f'rigid_{factor}_{speed}',a,cos_gravity=False)


def execute(trials,us,binary,trace=False):
    lines=''.join(t.line(us,1000 if trace and t.trace else 0) for t in trials)
    out=sp.check_output(['nice','-n','12',str(binary)],cwd=binary.parent,text=True,input=lines,timeout=40)
    results={}
    traces=[]
    index={t.key:t for t in trials}
    need(len(index)==len(trials),'Unique scenarios')
    for row in out.splitlines():
        tag,key,*a=row.split()
        c=index[key].c
        a=list(map(float,a))
        need(all(map(isfinite,a)),'Non-finite '+key)
        if tag=='T':
            t,q,w,x,v,link,b,r,d=a
            traces.append(rounded(dict(case=key,ms=t*1e3,joint_deg=degrees(q),joint_rad_s=w,
                        motor_deg=degrees(x*c.gear),rotor_rad_s=v*c.gear,
                        link_Nm=link,available_Nm=b,work_J=r,damper_J=d)))
            continue
        need(tag=='R' and key not in results,'Unknown or duplicate result')
        peak,tm,last,w,v,speed,link,r,d,e0,ef,res,error,cross,q10,q20,q50=a
        rigid=travel(c)
        rpm=speed*c.gear*60/tau
        band='valid'
        if c.disconnected and not c.output:
            band='isolated'
        elif c.output:
            band='output reference'
        elif rpm>=c.f['first_rpm']:
            band='speed range check'
        results[key]=dict(signed_peak_deg=degrees(peak),at_peak_ms=tm*1000,last_deg=degrees(last),
              rad_s=w,motor_rad_s=v*c.gear,motor_rpm_max=rpm,band=band,link_peak_Nm=link,
              brake_work_J=r,damping_J=d,start_J=e0,end_J=ef,energy_residual_J=res,
              max_abs_energy_error_J=error,over_degree_ms=cross*1e3 if cross>=0 else '',
              q10_deg=degrees(q10),q20_deg=degrees(q20),q50_deg=degrees(q50),
              rigid_deg=rigid if isfinite(rigid) else '')
    need(set(results)==set(index),'Missing result')
    return results,traces


def run():
    trials=list(fixtures())
    binary,info=compile_native('fall',HERE/'tools/fall.cpp',[HERE/'plant/link.hpp'])
    coarse,_=execute(trials,20,binary)
    mid,_=execute(trials,10,binary)
    fine,traces=execute(trials,5,binary,True)
    rows=[]
    for t in trials:
        k=t.key
        f=fine[k]
        params=asdict(t)
        params.update(params.pop('c'))
        def delta(a,b,field='signed_peak_deg'):
            return abs(a[k][field]-b[k][field])
        rows.append(rounded(dict(**params,C=t.damp,**f,coarse_to_mid_deg=delta(coarse,mid),
                        mid_to_fine_deg=delta(mid,fine),mid_to_fine_Nm=delta(mid,fine,'link_peak_Nm'))))
    return rows,traces,info


def verify(record=False):
    rows,traces,info=run()
    names={r['key']:r for r in rows}
    for r in rows:
        k=r['key']
        need(r['mid_to_fine_deg']<.002 and r['mid_to_fine_Nm']<.05 and
             r['max_abs_energy_error_J']<5e-6 and r['brake_work_J']>=0.
             and r['damping_J']>=-1e-9 and r['band']!='speed range check','Refine or inspect '+k)
        if k.startswith('rigid_'):
            need(abs(r['signed_peak_deg']-r['rigid_deg'])<2e-6,'Rigid check '+k)
    peak=lambda k:names[k]['signed_peak_deg']
    for gear in ('H8_','H12_'):
        need(abs(peak(gear+'half')+peak(gear+'opposite'))<1.e-6,'Reversal')
        need(peak(gear+'loaded')==0. and peak(gear+'unloaded_teeth')>.33,'Take up load')
        need(peak(gear+'broken')>90. and peak(gear+'brake_under_load')>5.,'Isolate shaft')
    for size in ('120','140'):
        need(peak('classic'+size+'_preloaded')==0. and peak('classic'+size+'_rest')>1.,'Closure')
    info.update(inputs={p.name:digest(p) for p in [HERE/'fall.py',HERE/'support.py',TABLE,PROFILES]},
                scope='Virtual hinge after loss of motor torque, no powered credit or physical rating.',
                microseconds=[20,10,5],trace_period_us=1000)
    save(EVIDENCE/'fall.csv',tab(rows),record)
    save(EVIDENCE/'fall.json',canonical(info),record)
    save(EVIDENCE/'support-motion.csv',tab(traces),record)
    print(len(rows),'mechanical cases at three resolutions,',len(traces),'trace samples')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
