"""Screen industrial gearbox bounds and two independent output sensor signal chains."""
import argparse
import csv
import math
from . import ranges
from .held import HERE,EVIDENCE,digest,canonical,need
from .baseline import save,tab,rounded

GEAR=HERE/'reference/planetary.csv'
ARCMIN=math.pi/10800.
SERIAL=31.5e-6
LIMIT=364*21600/65536. # rotor angle in arcminutes


def catalog():
    with GEAR.open() as f:
        for row in csv.DictReader(f):
            tag='PLE'+row.pop('frame')
            yield tag,{k:float(v) for k,v in row.items()}


def planetary():
    for label in ('P','arm','H'):
        p=ranges.PROF[label]
        g=p['gear'];gain=g*p['kt']*p['eff']
        peak=gain*p['peak']
        tiny=gain*ranges.TINY[label]
        # Absolute worst difference error, rounded independently to the
        # nearest count. Fixed registration and sensor errors are excluded.
        quant=.5*21600*(1./(4096*g)+1./65536)
        motion=p['speed']*SERIAL/ARCMIN
        for name,d in catalog():
            if g!=d['gear']:continue
            low=d['K_Nm_arcmin_low'];high=d['K_Nm_arcmin_high']
            headroom=LIMIT/g-d['lash_arcmin_max']/2-motion-quant
            yield rounded(dict(job=label,frame=name,kg_low=d['kg_low'],kg_high=d['kg_high'],
                continuous_Nm=gain*p['continuous'],peak_Nm=peak,small_Nm=tiny,
                continuous_rating_Nm=d['continuous_Nm'],max_rating_Nm=d['maximum_Nm'],
                torque_screen='within' if peak<=d['maximum_Nm'] and
                     gain*p['continuous']<=d['continuous_Nm'] else 'exceeds',
                input_reflected_fraction_low=d['input_kgcm2_low']*1.e-4*g*g/p['inertia'],
                input_reflected_fraction_high=d['input_kgcm2_high']*1.e-4*g*g/p['inertia'],
                K_low_Nm_rad=low/ARCMIN,K_high_Nm_rad=high/ARCMIN,
                rotation_half_play_arcmin=d['lash_arcmin_max']/2,
                rotation_flex_max_arcmin=peak/low,rotation_timing_arcmin=motion,
                rotation_count_arcmin=quant,allowance_arcmin=LIMIT/g,
                angle_margin_arcmin=headroom-peak/low,
                quant_torque_low_Nm=low*quant,quant_torque_high_Nm=high*quant,
                uncertainty_steps_low=low*quant/tiny,uncertainty_steps_high=high*quant/tiny,
                K_for_one_step_Nm_rad=tiny/(quant*ARCMIN),
                K_for_peak_Nm_rad=peak/(headroom*ARCMIN) if headroom>0 else 'impossible'))


def comb(n,order):
    # Transfer function of each box filter at the modulator rate.
    f=[1.]
    for _ in range(order):
        result=[0.]*(len(f)+n-1)
        for i,v in enumerate(f):
            for j in range(n):result[i+j]+=v/n
        f=result
    return f


def kernel1235(rate=7200):
    need(rate in (4800,7200),'Unsupported filter')
    a=comb(64,5)
    ratio=14400//rate
    b=[0.]*(len(a)+(ratio-1)*64)
    for shift in range(ratio):
        for i,v in enumerate(a):b[i+shift*64]+=v/ratio
    need(abs(sum(b)-1.)<1.e-12 and max(abs(x-y) for x,y in zip(b,b[::-1]))<1.e-14,
         'Converter impulse response')
    return b


def frontend():
    # These are signal comparisons only. A six-axis calibration matrix
    # requires all channels and changes the noise and cross-axis error.
    for task,sensor,fs,signal,zero,hyst,drift in [
        ('P','K6D27-equivalent',1.,.6,1.5,.001,.001),('H','TS110a',50.,1.,.05,.001,.0001)]:
        p=ranges.PROF[task]
        step=ranges.TINY[task]*p['kt']*p['gear']*p['eff']
        for adc,Vdd,Vexc,rate,sigma in [('ADS131M02',3.,5.,4000,1.20),
                 ('ADS131M02',3.3,2.5,4000,1.20),('ADS131M02',3.3,2.5,8000,1.69),
                 ('ADS1235',5.,5.,4800,.32),('ADS1235',5.,5.,7200,.37)]:
            diff=Vexc*(signal+zero)/1000
            top=(Vexc+diff)*.5
            if adc=='ADS131M02':
                upper=Vdd-1.8
                lower=-1.3
                max_v=1.2/128.
                delay=1.5*(4096000/rate-1)/4096000.
                channels=2
            else:
                upper=Vdd-.3-diff*31./2.
                lower=.3+diff*31./2.
                max_v=(Vdd-.6)/128.
                impulse=kernel1235(rate)
                delay=sum(i*x for i,x in enumerate(impulse))/921600.
                channels=1
            uV_per_Nm=signal*Vexc*1.e3/fs
            yield rounded(dict(task=task,sensor=sensor,adc=adc,parallel=channels,rail_V=Vdd,
                excitation_V=Vexc,rate_sps=rate,gain=128,
                absolute_headroom_V=min(upper-top,Vexc-top-lower),differential_headroom_mV=(max_v-diff)*1.e3,
                step_mNm=1000*step,step_uV=step*uV_per_Nm,noise_uV_rms=sigma,
                noise_mNm_rms=sigma*1000/uV_per_Nm,step_over_rms=step*uV_per_Nm/sigma,
                zero_hysteresis_mNm=1000*hyst*fs,zero_shift_mNm_K=1000*drift*fs,
                digital_delay_us=1.e6*delay,next_update_us=1.e6/rate,
                modeled_us=1.e6*(delay+1./rate)+500+50))


def verify(record=False):
    gears=list(planetary())
    sensors=list(frontend())
    h=next(d for d in gears if d['job']=='H' and d['frame']=='PLE080')
    need(len(gears)==7 and abs(h['quant_torque_low_Nm']-3.55957)<1.e-4
         and h['torque_screen']=='within','Encoder uncertainty')
    need(all(t['K_for_peak_Nm_rad']>t['K_for_one_step_Nm_rad'] for t in gears),'Resolution trade')
    need(all((t['absolute_headroom_V']<0)==(t['rail_V']==3.) for t in sensors),
         'Input voltage test')
    need(abs(sensors[-1]['step_uV']-2.88)<.001 and abs(sensors[-1]['digital_delay_us']-205.62)<.01,
         'Bridge comparison')
    save(EVIDENCE/'planetary.csv',tab(gears),record)
    save(EVIDENCE/'strain.csv',tab(sensors),record)
    save(EVIDENCE/'stiffness.json',canonical(dict(script=digest(HERE/'stiffness.py'),
         catalog=digest(GEAR),profiles=digest(ranges.stage.PROFILES),tiny=ranges.TINY,
         sources=digest(HERE/'reference/load-sources.csv'))),record)
    print(len(gears),'mechanical screens,',len(sensors),'signal paths,',
          sum(t['absolute_headroom_V']<0 for t in sensors),'outside input range.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
