"""Use the same force task with two different executed current loops."""
from dataclasses import dataclass,replace,asdict
from statistics import fmean
import math
import argparse
from . import ranges,delivery,acquired,integrated,m4drive,advance
from .held import EVIDENCE,WORK,HERE,need,canonical,data_hash,digest
from .baseline import rounded,save,tab

FIELDS=('axis frame target_Nm requested_Nm q_A sensed_A peak_A motor_Nm gear_Nm load_Nm '
        'load_max_Nm signal_Nm indicated_Nm rotor_rad rotor_rad_s output_rad output_rad_s '
        'energy_gap_J task_stop reason score trimmed active fault supply_J encoder quantized service instructions transitions wire_A source_word '
        'electric_gap_J link_gap_J winding_J electronics_J iu iv iw vu vv vw '
        'hu hv hw lu lv lw').split()
BOARD=(*delivery.FILES,'plant/dynamometer.hpp','plant/trim.hpp','plant/witness.hpp')
SUMMARY='rotor_rad output_rad output_rad_s q_A sensed_A motor_Nm gear_Nm load_Nm signal_Nm requested_Nm'.split()
RATE=20000


@dataclass(frozen=True)
class Exercise:
    motor:str='H'
    label:str='unloaded'
    weight:float=.5
    amplitude:float=.2
    gap:float=0.
    wall:float=0.
    loss:bool=True
    force:bool=True
    guard:int=7
    event:str='ok'
    frames:int=3200
    stage:int=2000
    hz:int=50
    refinement:int=1
    drag:float=0.
    silent:bool=False

    @property
    def p(self):return ranges.PROF[self.motor]
    @property
    def rating(self):
        return self.p['continuous']*self.p['kt']*self.p['gear']*self.p['eff']
    @property
    def key(self):return self.motor+'_'+self.label
    @property
    def rig(self):return ranges.Rig(self.motor,steps=self.refinement)
    @property
    def window(self):return 1600

    def task(self,axis):
        need(self.event in ('ok','invert','missing','half','common') and self.key.isidentifier() and (not self.silent or self.event=='invert')
            and self.frames>=self.stage+40 and self.frames<=3500 and self.frames-self.window>=1200
            and self.window*self.hz%RATE==0 and self.amplitude>0. and self.refinement>=1,'Invalid load task')
        f=1 if axis==0 else -1
        span,sensitivity={'P':(1.,3000.),'arm':(15.,300.),'H':(50.,100.)}[self.motor]
        args=[2 if self.force else 0,self.guard if self.force else 0,
              f*self.weight*self.rating,f*self.amplitude*self.rating,
              self.gap,self.wall,.37 if self.force else 0.,int(self.loss),self.drag*self.rating,
              span,sensitivity,self.event if not axis else 'ok',self.stage,self.hz]
        return ' '.join(map(str,args))+'\n'

    def fpga(self):
        r=self.rig.params()
        c=advance.coefficient(r['Kt'],r['volts'])
        return f'{self.key} {self.rig.line(integrated.SPEC)} {self.frames} {c} {int(self.silent)}\n'+self.task(0)+self.task(1)

    def arm(self):
        # One processor per axis. The replays are sequential and are not
        # a network synchronization or shared bus test.
        trial=m4drive.Run(self.motor,self.key,0.,0.,n=7,feed=2,shift=1680,steps=self.refinement,
                           frames=self.frames,origin=self.stage)
        spec=trial.line().split(' ',1)[1]
        return ''.join(f'{self.key} 2 {a} ok '+spec+self.task(a) for a in (0,1))

    def reference(self,k,a):
        x=max(0.,min(1.,(k-100)/700))
        ramp=3*x*x-2*x**3
        tone=math.sin(math.tau*(k-1200)*self.hz/RATE) if k>=1200 else 0.
        return (1.-2.*a)*self.rating*(self.weight*ramp+self.amplitude*tone)


def cases():
    for m in ('P','arm','H'):
        baseline=Exercise(m,'rigid',loss=False,force=False)
        yield baseline
        yield Exercise(m,'preloaded')
        yield Exercise(m,'small',amplitude=ranges.TINY[m]/ranges.PROF[m]['continuous'])
    yield Exercise('H','play',weight=0.,gap=.33)
    yield Exercise('H','spring',wall=25.)
    # Keep the original write omission as a counterexample. The processor
    # does not use this strobe, so its repeated case acts as a control.
    yield Exercise('H','silent',event='invert',silent=True)
    yield Exercise('H','inverted',event='invert')
    yield Exercise('H','missing',event='missing')
    yield Exercise('H','half',event='half')
    yield Exercise('H','common',event='common')
    yield Exercise('H','rigid_fine',loss=False,force=False,refinement=2)


def trace(cases,output,one):
    lines=iter(output.splitlines())
    for case in cases:
        data=[[],[]]
        for i in range(case.frames*2):
            a,k=divmod(i,case.frames) if one else (i%2,i//2)
            label,*words=next(lines).split()
            r=dict(zip(FIELDS,map(float,words),strict=True))
            need(label==case.key and a==r['axis'] and k==r['frame'] and all(map(math.isfinite,r.values())),
                 'Actuation record order')
            need(abs(r['target_Nm']-case.reference(10*(k//10),a))<1.e-9,'Profile phase or scale')
            if case.guard&1 and case.force and k>=2 and r['task_stop']<0:
                target=case.reference(10*((k-2)//10),a)
                scale=case.p['eff']
                effort=r['requested_Nm']
                need(abs(effort)*scale<=abs(target)+1.e-9 and abs(effort)+1.e-9>=scale*abs(target)
                     and effort*target>=-1.e-12,'Force request exceeded envelope')
                unit=1.e-6 if one else case.p['span']/32768.
                ideal=target/(case.p['gear']*case.p['kt']*unit)
                source=int(r['source_word'])
                need(abs(ideal-source)<=.500001,'Rounded target disagrees')
                sent=round(r['wire_A']/unit)
                need(abs(r['wire_A']/unit-sent)<.0001,'Noninteger transmitted effort')
                need(abs(sent)*round(10*scale)<=10*abs(source) and sent*source>=0,
                     'Correction at transmitted resolution')
            need(abs(sum(r['i'+j] for j in 'uvw'))<1.e-7,'Phase continuity')
            need(all(0.<=r['h'+j]<=1.00000001-r['l'+j] and r['l'+j]>=0.
                     for j in 'uvw'),'Incompatible switch durations')
            data[a].append(r)
        for a,stream in enumerate(data):yield case,a,stream
    need(next(lines,None) is None,'Trailing dynamometer rows')


def tone(c,a,rows):
    # Reconstruct the intended continuous target and compare physical
    # load force at the midpoints of the actual 50 us current frames.
    sign=1.-2.*a
    tail=rows[-c.window:]
    amp=c.amplitude*c.rating
    intended=sign*c.weight*c.rating
    data=[r['load_Nm'] for r in tail]
    angles=[math.tau*c.hz*(r['frame']+.5-1200)/RATE for r in tail]
    y=fmean(data)
    ss=2*fmean(v*math.sin(x) for v,x in zip(data,angles,strict=True))
    cs=2*fmean(v*math.cos(x) for v,x in zip(data,angles,strict=True))
    mag=math.hypot(ss,cs)/amp
    deg=math.degrees(math.atan2(sign*cs,sign*ss)) if mag>1e-8 else ''
    residual=math.sqrt(fmean((v-y-ss*math.sin(x)-cs*math.cos(x))**2 for v,x in zip(data,angles,strict=True)))
    rms=math.sqrt(fmean((v-intended-sign*amp*math.sin(x))**2 for v,x in zip(data,angles,strict=True)))
    return dict(mean_Nm=y,error_Nm=y-intended,gain=mag,angle_deg=deg,rms_Nm=rms,other_Nm=residual)


def stats(c,a,rows,one):
    start=next((k for k,r in enumerate(rows) if r['active']),-1)
    off=next((k for k,r in enumerate(rows) if k>start and not r['active']),-1)
    need(start>=0 and (off<0 or all(not r['active'] for r in rows[off:])),c.key+' restart')
    last=rows[-1]
    change=c.event!='ok' and a==0
    mark=int(last['task_stop'])
    peak=max(r['peak_A'] for r in rows)
    combined=max(r['service']+r['instructions'] for r in rows)
    need(bool(combined)==one,'Missing processor execution')
    status='stopped' if off>=0 or mark>=0 else 'undetected' if change else 'running'
    return rounded(dict(case=c.key,axis=a,controller='Arm' if one else 'FPGA',
                 duration_ms=c.frames*.05,input=c.event if change else 'ok',
                 target_Nm=(1.-2.*a)*c.weight*c.rating,amplitude_Nm=c.amplitude*c.rating,
                 start_ms=start*.05,off_ms='' if off<0 else off*.05,
                 outer_stop_ms='' if mark<0 else mark*.05,
                 from_injection_ms='' if not change or mark<0 else (mark-c.stage)*.05,
                 to_off_ms='' if mark<0 or off<0 else (off-mark)*.05,
                 reason=int(last['reason']),controller_flag=int(last['fault']),
                 result=status,peak_A=peak,max_abs_Nm=max(r['load_max_Nm'] for r in rows),
                 max_stretch_rad=max(abs(r['rotor_rad']-r['output_rad']) for r in rows),
                 max_speed_rad_s=max(abs(r['output_rad_s']) for r in rows),
                 max_gap_J=max(abs(r['energy_gap_J']) for r in rows),
                 electrical_J=max(abs(r['electric_gap_J']) for r in rows),
                 coupling_J=max(abs(r['link_gap_J']) for r in rows),
                 end_winding_J=last['winding_J'],end_electronics_J=last['electronics_J'],
                 peak_wire_A=max(abs(r['wire_A']) for r in rows),
                 last_switch_ms=.05*max((int(r['frame'])+1 for r in rows if
                       any(r[side+j] for side in 'hl' for j in 'uvw')),default=0),
                 slow_frames=sum(r['encoder']==2 for r in rows),trimmed=int(last['trimmed']),
                 sensor_ratio=last['score'],rounded_limits=int(last['quantized']),supply_J=last['supply_J'],
                 max_edges=int(max(r['transitions'] for r in rows)) if one else '',
                 max_sequential=int(combined) if one else '',**tone(c,a,rows)))


def execute(batch,one):
    need(len(batch)==len(set(c.key for c in batch)),'Duplicated experiment')
    if one:
        output,meta=acquired.program(''.join(c.arm() for c in batch))
    else:
        design=integrated.logic(True,integrated.SPEC)
        output,meta=ranges.execute('dynamic','tools/dyno.cpp',''.join(c.fpga() for c in batch),
                         spec=integrated.SPEC,extra=BOARD,rtl=design,
                         timeout=max(450,int(sum(c.frames for c in batch)/50)))
    meta.update(load_driver=digest(HERE/'dyno.py'),protocol=[asdict(c) for c in batch])
    return output,meta


def measure(batch,one):
    output,meta=execute(batch,one)
    key='dyno-arm' if one else 'dyno-fpga'
    (WORK/(key+'.txt')).write_text(output)
    rows=[]
    for c,a,block in trace(batch,output,one):
        r=stats(c,a,block,one)
        rows.append(r)
        print(key,r['case'],a,r['result'],r['reason'],r['controller_flag'],r['off_ms'],
              r['gain'],r['angle_deg'],r['peak_A'],flush=True)
    return rows,meta


def constraints(batch,rows,one):
    items={(r['case'],r['axis']):r for r in rows}
    need(len(items)==len(rows)==2*len(batch),'Missing or duplicate load exercise')
    for c in batch:
        for a in range(2):
            r=items[c.key,a]
            need(r['peak_wire_A']<=c.p['peak']+1.e-8 and
                 max(r['electrical_J'],r['max_gap_J'])<1.e-7 and r['coupling_J']<2.e-6,
                 'Actuation or balance '+c.key)
            if a or c.event=='ok':
                if c.key=='P_rigid' and not one:
                    need(r['result']=='stopped' and r['controller_flag']==1,
                         'Review light joint deflection')
                else:need(r['result']=='running','Unexpected stop '+c.key)
            elif c.event=='common':
                need(r['result']=='undetected','Review simultaneous gain loss')
            else:
                need(r['result']=='stopped' and r['from_injection_ms']!=''
                     and r['from_injection_ms']>=0 and r['to_off_ms']!=''
                     and r['to_off_ms']>=0,'Task fault missed '+c.key)
                delay=r['last_switch_ms']-r['outer_stop_ms']
                if c.silent and not one:need(4.9<=r['to_off_ms']<=5.,'Missing old strobe failure')
                else:need(r['to_off_ms']<=.05 and delay<=.100001,
                          'Late removal of switching '+c.key+' '+str(delay))
    for a in range(2):
        base=items['H_rigid',a]
        other=items['H_rigid_fine',a]
        for k,tol in [('gain',.001),('angle_deg',.05),('peak_A',.05),('max_abs_Nm',.01)]:
            need(abs(base[k]-other[k])<tol,'Refinement mismatch '+k)
        need(items['H_play',a]['max_abs_Nm']>25.,'Revisit reversal impact')


def verify(record=False):
    batch=list(cases())
    evidence=[]
    for one in (False,True):
        rows,meta=measure(batch,one)
        constraints(batch,rows,one)
        evidence.append(('dyno-arm' if one else 'dyno-fpga',rows,meta))
    for key,rows,meta in evidence:
        summary=tab(rows)
        meta.update(report=data_hash(summary.encode()))
        save(EVIDENCE/(key+'.csv'),summary,record)
        save(EVIDENCE/(key+'.json'),canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
