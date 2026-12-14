"""Compare the location and age of a force measurement on one output."""
from dataclasses import dataclass,replace
import argparse
from . import joint
from .held import EVIDENCE,HERE,canonical,digest,need
from .baseline import tab,rounded,save

KEYS=joint.KEYS+'measured sensor_peak first latest since action adjustment failed delivered'.split()
EXTRA=(*joint.EXTRA,'plant/loadcell.hpp')

@dataclass(frozen=True)
class Touch(joint.Trial):
    task:str='hold'
    periods:int=2000
    event:int=623
    bump:float=.20
    path:int=2
    gain:float=.8
    cap:float=.4
    noise_uv:float=.37
    bias_nm:float=0.
    ratio:float=1.
    latency:int=720
    disconnect:int=-1

    @property
    def sensitivity(self):return 3000. if self.profile=='P' else 100.
    @property
    def threshold(self):
        return max(.005*self.rating,6*self.noise_uv/self.sensitivity)
    def line(self):
        need(self.path in (0,1,2) and self.profile in ('P','H') and -1.<=self.gain<=1.
             and self.noise_uv>=0 and 0<=self.latency<5000,'Measurement profile')
        inputs=(self.path,self.gain,self.cap*self.rating,self.threshold,1 if self.profile=='P' else 50,
                self.sensitivity,self.noise_uv,self.bias_nm,self.ratio,self.latency,self.disconnect)
        return super().line().strip()+' '+' '.join(map(str,inputs))+'\n'


def batch(cases):
    raw,meta=joint.exercise(cases,label='tactile',bench='tools/tactile.cpp',extra=EXTRA)
    meta['runner_extra']=digest(HERE/'tactile.py')
    meta['table']=KEYS
    return raw,meta


def hold_group(profile='H'):
    t=Touch(profile,label='output')
    yield replace(t,label='quiet',path=0,bump=0.)
    yield replace(t,label='encoders',path=0)
    yield replace(t,label='internal',path=1,gain=.5)
    yield t
    yield replace(t,label='gap_encoders',path=0,gap_deg=.33)
    yield replace(t,label='gap_internal',path=1,gain=.5,gap_deg=.33)
    yield replace(t,label='no_gap_match',path=1,gain=.8)
    yield replace(t,label='gap_match',path=1,gain=.8,gap_deg=.33)
    yield replace(t,label='gap_output',gap_deg=.33)
    yield replace(t,label='yield',gain=-.5)
    yield replace(t,label='positive_offset',bias_nm=.001 if profile=='P' else .1,bump=0.)
    yield replace(t,label='dropped',disconnect=(t.event+100)*1800)

def assess(c,rows,base=None):
    x=joint.score(c,rows,'a')
    other=joint.score(c,rows,'b')
    f=rows[-1]
    need(all(r['delivered']<=r['frame']*.36+1.e-5 for r in rows),'Impossible sample count')
    need(f['delivered']>0 and all(r['adjustment']==0 for r in rows if r['frame']<=c.event
                                 and c.bias_nm==0 and c.task=='hold' and c.path!=1),
         'False contact indication')
    if c.disconnect>=0:
        need(f['failed']>=c.disconnect and f['failed']-c.disconnect<=7501
             and f['adjustment']==0.,'Stale force term survived')
    def elapsed(value):
        return (value-c.event*1800)/36. if value>=0 else ''
    def changed(names):
        if base is None:return ''
        marker=next((a['frame'] for a,b in zip(rows[c.event:],base[c.event:],strict=True)
                     if any(a['a_'+name]!=b['a_'+name] for name in names)),None)
        return (marker-c.event)*50. if marker is not None else ''
    if base:
        need(all(a['a_output']==b['a_output'] and a['a_accepted']==b['a_accepted']
                 for a,b in zip(rows[:c.event],base[:c.event],strict=True)),
             'Torque replay started on a different trajectory')
    hit=f['hit']
    speed=moment=energy=0.
    if c.task=='wall' and hit>0.:
        import math
        # Last 50 us record before touch. The force law's damping term
        # gives an instantaneous opposing torque at first penetration.
        before=rows[max(0,int(hit*joint.RATE)-1)]
        speed=before['a_w']
        moment=2*c.damping*math.tau*c.wall*c.p['inertia']*speed
        energy=.5*.9*c.p['inertia']*c.mass*speed**2
        need(x['contact_peak_Nm']>=moment*.97,'Impact below entry damping force')
    return rounded(dict(trial=c.key,mode=c.task,profile=c.profile,
        location=('none','gear','tool')[c.path],gain=c.gain,cap_Nm=c.cap*c.rating,
        applied_ms=c.event/20.,disturbance_Nm=c.bump*c.rating,gap_deg=c.gap_deg,
        offset_Nm=c.bias_nm,threshold_Nm=c.threshold,noise_mNm_rms=1000.*c.noise_uv/c.sensitivity,
        live=x['live'],companion=other['live'],flags=x['flags'],off_ms=x['off_ms'],
        sensor_us=elapsed(f['first']),applied_us=elapsed(f['action']),
        commanded_by_us=changed(['command']),accepted_by_us=changed(['accepted']),
        changed_duty_by_us=changed(['u','v','z']),sensed_peak_Nm=f['sensor_peak'],
        invalid_ms=joint.ms(f['failed']),output_peak_mrad=x['peak_error_mrad'],
        displacement_mrad=1000.*min(r['a_output'] for r in rows),
        torque_peak_Nm=x['torque_peak_Nm'],winding_peak_A=x['winding_peak_A'],
        end_mrad=1000.*f['a_output'],final_rms_mrad=x['end_rms_mrad'],
        work_mJ=-1000.*f['a_external'],net_mJ=1000.*f['a_dc'],
        contact_peak_Nm=x['contact_peak_Nm'],hit_ms=x['hit_ms'],
        plateau_Nm=x['contact_plateau_Nm'],approach_rad_s=speed,
        damping_Nm=moment,incident_J=energy))


def scheduled(c,path_delay=0.):
    # All relative alignments of the continuous conversion and motion
    # task for an ideal step applied directly at the instrument.
    from .stiffness import kernel1235
    import math
    need(c.bump>0. and c.threshold<c.bump*c.rating and c.path==2,'No detectable direct step')
    n=0.;i=0
    for weight in kernel1235():
        n+=weight
        if n*c.bump*c.rating>c.threshold:break
        i+=1
    # 36 MHz clock. Last input sampled on ticks 5000,10000,....
    # The sample i modulator clocks before that tick must include
    # the new input. Adjust for rounding the sample to a system tick.
    wait=int(math.floor(i*625/16))
    latencies=[]
    for t in range(math.lcm(5000,18000)):
        arrived=((t+wait)//5000+1)*5000+c.latency
        read=((arrived+17999)//18000)*18000
        latencies.append((read-t)/36.+path_delay)
    return rounded(dict(case=c.key,step_Nm=c.bump*c.rating,threshold_Nm=c.threshold,
        tap=i,conversion_bus_us=c.latency/36.,after_input_us=path_delay,
        orientations=len(latencies),min_us=min(latencies),mean_us=sum(latencies)/len(latencies),
        max_us=max(latencies),outside_1ms=sum(a>1000. for a in latencies)))

def contact_group(profile):
    t=Touch(profile,label='contact',gain=0.,task='wall',bump=0.,periods=4560)
    yield t
    yield replace(t,label='contact_yield',gain=-.8,cap=.9)
    if profile!='H':return
    yield replace(t,label='hard',wall=100.)
    yield replace(t,label='hard_yield',wall=100.,gain=-.8,cap=.9)
    yield replace(t,label='slow',wall=100.,T=.136,acceleration=.25,periods=7280)
    yield replace(t,label='slow_soft',wall=100.,T=.136,acceleration=.25,bandwidth=6.,periods=7280)
    yield replace(t,label='slow_pad',wall=25.,T=.136,acceleration=.25,bandwidth=6.,periods=7280)
    yield replace(t,label='soft_yield',wall=25.,T=.136,acceleration=.25,bandwidth=6.,periods=7280,
                  gain=-.8,cap=.9)
    yield replace(t,label='slowest',wall=100.,T=.272,acceleration=.0625,bandwidth=6.,periods=12720)
    yield replace(t,label='slowest_yield',wall=100.,T=.272,acceleration=.0625,bandwidth=6.,periods=12720,
                  gain=-.8,cap=.9)
    yield replace(t,label='refine',wall=100.,steps=3,periods=1500)


def compare(cases):
    raw,meta=batch(cases)
    results=[]
    traces={}
    for c,rows in joint.split(cases,raw,KEYS):
        if c.task=='hold':
            base='gap_encoders' if c.gap_deg else 'encoders'
            compare_to=None if c.path==0 or c.bias_nm!=0. else traces[base]
        else:
            base={'contact_yield':'contact','hard_yield':'hard','soft_yield':'slow_pad',
                  'slowest_yield':'slowest'}.get(c.label,'')
            compare_to=traces.get(base)
        if c.label in ('encoders','gap_encoders','contact','hard','slow_pad','slowest'):
            traces[c.label]=rows
        unit=replace(c,label='touch_'+c.label)
        fingerprint=joint.save_trace(unit,rows)
        item=assess(c,rows,compare_to)
        item['compare_to']=c.profile+'_'+base if compare_to is not None else ''
        item['hash']=fingerprint
        results.append(item)
        print(c.key,item['live'],item['changed_duty_by_us'],item['output_peak_mrad'],item['contact_peak_Nm'],
              item['invalid_ms'],flush=True)
    return results,meta


def verify(record=False):
    table=[];meta=[];delays=[]
    for p in ('H','P'):
        for size in (1.,.2,.02,.008):
            for delay in (0.,75.,150.):
                delays.append(scheduled(Touch(p,label='direct',bump=size),delay))
        for generator in (hold_group,contact_group):
            out,info=compare(list(generator(p)))
            table+=out;meta.append(info)
    refs={r['trial']:r for r in table}
    need(len(refs)==len(table) and refs['H_output']['displacement_mrad']>
         refs['H_encoders']['displacement_mrad'],'Missing correction')
    need(refs['H_positive_offset']['applied_us']<0 and refs['H_dropped']['invalid_ms']>0,
         'Force channel negative tests')
    need(refs['H_gap_internal']['sensor_us']>refs['H_internal']['sensor_us'] and
         refs['H_hard']['invalid_ms']!='','Clearance or range check')
    need(abs(refs['H_hard']['contact_peak_Nm']-refs['H_refine']['contact_peak_Nm'])<2.,
         'Contact solver time refinement')
    save(EVIDENCE/'interaction.csv',tab(table),record)
    save(EVIDENCE/'touch-delay.csv',tab(delays),record)
    save(EVIDENCE/'interaction.json',canonical(dict(groups=meta,sensor=digest(HERE/'stiffness.py'))),record)
    print(len(refs),'force scenarios.',len(delays),'timing sweeps.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
