"""Time-domain check of an isolated three-wire motor and diode bridge."""
import argparse
from dataclasses import dataclass,replace,asdict
from math import sqrt,cos,sin,radians,tau,isfinite
import subprocess as sp
from .island import Island,PROFILES,envelope,RAIL
from .baseline import save,tab,rounded
from .held import HERE,EVIDENCE,need,digest,canonical
from .native import compile_native


@dataclass(frozen=True)
class Sample:
    name:str
    a:Island
    angle:float=0.
    current:str='two'
    losses:bool=True
    trace:bool=False
    horizon_us:int=500
    start:float|None=None

    @property
    def initial(self):
        # Voltage addition during comparator propagation is an imposed ceiling.
        # We then simulate only the passive interval from this initial condition.
        a=self.a
        return a.trip+a.i*a.dt/a.c if self.start is None else self.start

    @property
    def phases(self):
        i=self.a.i
        if self.current=='two':
            return 0.,-i,i
        if self.current=='positive':
            return 0.,i,-i
        if self.current=='zero':
            return 0.,0.,0.
        p=radians(self.angle)
        q=-i if self.current=='regen' else i
        return tuple(-q*sin(p-k*tau/3) for k in range(3))

    def row(self,ns,trace_ns):
        a=self.a
        path=0.003 if self.losses else 0.
        wire=a.axis.R if self.losses else 1.e-9
        diode=(.005,.7) if self.losses else (0.,0.)
        need(self.current in ('positive','two','zero','regen','drive'),'Initial current')
        args=[self.name,ns*1.e-9,self.horizon_us*1000//ns,trace_ns//ns if self.trace else 0,
              a.gear,a.K,a.axis.poles,wire,a.L,path,*diode,a.w,radians(self.angle),
              *self.phases,a.c,a.esr,self.initial,a.budget]
        return ' '.join(map(str,args))+'\n'


def jobs():
    for job,gear in [('H',8),('H',12),('arm',8),('P',10)]:
        for cells in RAIL:
            a=Island(job,gear,cells)
            name=job+str(gear)+'_'+str(cells)+'_'
            for mode in ['two','regen','drive']:
                angles=range(0,360,15) if mode=='two' else (0,15,30,45)
                for angle in angles:
                    yield Sample(name+mode+str(angle),a,angle,mode,trace=angle==0 and cells==8)
            for latency in (0.,20.,50.):
                yield Sample(name+'delay'+str(int(latency)),replace(a,latency_us=latency))
            yield Sample(name+'lossless',replace(a,override_esr_mohm=0.),losses=False)
            yield Sample(name+'rest',replace(a,ratio=0.,override_esr_mohm=0.),losses=False)
            if job=='H':
                yield Sample(name+'extra',replace(a,added_uH=20.),trace=cells==8)
                yield Sample(name+'680',replace(a,override_uF=680.),trace=cells==8)
                yield Sample(name+'double',replace(a,ratio=2.))
                yield Sample(name+'48A',replace(a,override_A=48.))
    for speed in (1.,2.,3.,4.,5.):
        for volts in (23.2,33.6,38.):
            a=Island('H',12,8,0.,speed)
            yield Sample(f'spin_{speed}_{volts}',a,current='zero',start=volts,
                         horizon_us=4000,trace=volts==33.6 and speed>=3.)


def execute(trials,ns,binary,tracing=False):
    index={t.name:t for t in trials}
    need(len(index)==len(trials) and 1000%ns==0,'Unique samples and subdivision')
    inp=''.join(t.row(ns,(1000 if t.start is None else 10000) if tracing else 0) for t in trials)
    out=sp.check_output(['nice','-n','12',str(binary)],cwd=binary.parent,text=True,input=inp,timeout=90)
    results={}
    traces=[]
    for line in out.splitlines():
        tag,name,*r=line.split()
        t=index[name]
        a=t.a
        r=list(map(float,r))
        need(all(map(isfinite,r)),'Numerics '+name)
        if tag=='T':
            at,cap,rail,amps,u,v,w,mag=r
            traces.append(rounded(dict(case=name,us=1.e6*at,cap_V=cap,terminal_V=rail,dc_in_A=amps,
                                       phase_u_A=u,phase_v_A=v,phase_w_A=w,field_mJ=1.e3*mag)))
            continue
        need(name not in results and tag=='R','Result '+name)
        (end,vmax,amps,phase,mag0,mag1,losses,esr,shaft,floating,err,tail,ti,tv,above,
                     diode,copper,kcl,rise)=r
        bound=envelope(a.trip,a.emf,a.c,a.i,a.J,a.dt,a.esr) if t.start is None else float('inf')
        need(not isfinite(bound) or vmax<bound+.002,'Above isolation envelope '+name)
        need(kcl<1e-8 and err<1.e-8 and abs(rise-.5*a.c*(end*end-t.initial*t.initial))<1e-9,
             'Electrical energy failed '+name)
        if name.endswith('rest'):
            need(abs(end-sqrt(t.initial**2+2*a.J/a.c))<.001,'Lossless storage '+name)
        results[name]=dict(peak_terminal_V=vmax,final_cap_V=end,peak_dc_A=amps,peak_phase_A=phase,
              initial_mJ=mag0*1e3,final_mJ=mag1*1e3,dc_gain_mJ=rise*1e3,
              diode_mJ=diode*1e3,copper_mJ=copper*1e3,loss_mJ=losses*1e3,esr_mJ=esr*1e3,
              shaft_mJ=shaft*1e3,ambiguous_uJ=floating*1e6,max_error_nJ=err*1e9,
              last_10mA_us=tail*1e6,peak_I_us=ti*1e6,peak_V_us=tv*1e6,over_us=above*1e6,
              limit_V=a.budget,bound_V=bound if isfinite(bound) else '',
              flag='above budget' if vmax>a.budget else 'below in trial')
    need(set(results)==set(index),'Missing time simulations')
    return results,traces


def run():
    binary,info=compile_native('coast',HERE/'tools/coast.cpp',[HERE/'plant/motor.hpp',HERE/'plant/charge.hpp'])
    trials=list(jobs())
    first,_=execute(trials,100,binary)
    second,_=execute(trials,50,binary)
    third,traces=execute(trials,25,binary,True)
    rows=[]
    for t in trials:
        name=t.name
        r=third[name]
        params=asdict(t)
        params.update(params.pop('a'))
        def diff(x,y,k):
            return abs(x[name][k]-y[name][k])
        rows.append(rounded(dict(**params,start_V=t.initial,peak_line_V=t.a.emf,
              effective_uF=t.a.c*1e6,esr_mohm=t.a.esr*1e3,**r,
              coarse_mid_mV=diff(first,second,'peak_terminal_V')*1000.,
              mid_fine_mV=diff(second,third,'peak_terminal_V')*1000.,
              mid_fine_A=diff(second,third,'peak_dc_A'))))
    return rows,traces,info


def verify(record=False):
    rows,traces,info=run()
    for r in rows:
        need(r['mid_fine_mV']<.05 and r['mid_fine_A']<.1 and abs(r['ambiguous_uJ'])<.2,
             'Refinement '+r['name'])
    get={r['name']:r for r in rows}
    for name in ('H12_8_two0','H12_8_delay20','H12_8_extra','H12_8_680'):
        need((get[name]['flag']=='above budget')==(name in ('H12_8_extra','H12_8_delay20')),
             'Reference rail behavior changed')
    need(get['spin_1.0_33.6']['peak_dc_A']==0. and get['spin_4.0_33.6']['peak_terminal_V']>60.,
         'Externally driven isolation')
    info.update(inputs={p.name:digest(p) for p in [HERE/'coast.py',HERE/'island.py',HERE/'actuator.py',PROFILES]},
                scope='Prescribed speed, isolated capacitor, passive bridge after worst imposed delay rise.',
                dt_ns=[100,50,25])
    save(EVIDENCE/'coast.csv',tab(rows),record)
    save(EVIDENCE/'coast-trace.csv',tab(traces),record)
    save(EVIDENCE/'coast.json',canonical(info),record)
    print(len(rows),'passive bridge cases,',len(traces),'samples,',
          sum(r['flag']=='above budget' for r in rows),'above study limits')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
