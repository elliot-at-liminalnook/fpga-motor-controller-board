"""Stationary four-sample metering on as-filled rail gradients.

The two ADCs each have one correlated gain and one correlated offset.
Nonlinearity, charge disturbance and quantization vary by channel.
Analog uncertainty groups are rectangular envelopes, not probabilities.
All circuit voltages here are mV except the results returned to the user.
"""
from dataclasses import dataclass
from itertools import product
import argparse
import math

import numpy as np
from metal import Cache,FOLDER,table
from rail_result import states
from rail_budget import stages
from guard_screen import actual,shifted
from meter import decode,calibrated
from meter_study import sample


@dataclass
class Limits:
    resistor:float=0.
    shunt:float=0.
    gain:float=0.
    offset:float=0.   # input-referred mV including CM and supply shifts
    half:float=0.     # split-reference ratio uncertainty
    buffer:float=0.   # mV at each buffer output
    standard:float=0.
    adc_gain:float=0.
    adc_offset:float=0.
    channel:float=0.
    kick_zero:float=0.
    kick_fast:float=0.


def limits(temp=0.,trim=False):
    """Hot and room endpoints. No claim of a guaranteed part limit here.

    'trim' removes initial scale and bias terms only where stated. Keep
    the full amplifier reference uncertainty and common-mode response.
    """
    initial=float(not trim)
    diff=temp
    return Limits(
        resistor=.001*initial+25.e-6*diff,
        shunt=.01*initial+100.e-6*diff,
        gain=.002*initial+2.5e-6*diff,
        offset=.025*initial+.00025*diff+.037+.019,
        half=.001,
        buffer=(2.0 if temp else 1.6)+.16+1.45,
        standard=.0005*initial+float(bool(temp))*(165*6.e-6)+.0001,
        adc_gain=.00075*initial+5.e-6*diff,
        adc_offset=2./4096*initial+5.e-6*diff,
        channel=(1.3+.5)/4096,
        kick_zero=.86,
        kick_fast=.03)


SIGNS=np.array(list(product((-1.,1.),repeat=12))).T


def sweep(op,lim,mode):
    """Use common corner signs for shared errors, including the old duplicate."""
    original,terms=op.readout(False)
    data,check=op.readout(True)
    assert terms==check
    vs,va,vb,ag,bg,ap,bp,link,low=terms
    a5,a6,b5,b6=data
    midpoint=(op.get('3V3','IN.ZH')-op.gnd('IN.ZL',2))*.5
    amps=op.amps
    z,i,v,r,ga,oa,gb,ob,j1,j2,j3,j4=SIGNS
    # Divider attenuation lies between exact opposite resistor endpoints.
    ratio=1.+20.*(1-lim.resistor*v)/(1+lim.resistor*v)
    drop=link*(1./ratio-1./21.)
    dv_i=10.*abs(amps)*((1.+lim.shunt)*(1.+lim.gain)-1)+20.*lim.offset+vs*.5*lim.half
    if lim.buffer:
        dv_i+=lim.buffer+.0001*vs
    ink=dv_i*i
    a5+=z*(midpoint*lim.resistor+lim.kick_zero)/va
    a6+=ink/va
    b5+=(drop+lim.buffer*v)/vb
    if mode=='duplicate':
        b6=original[3]+ink/vb
    else:
        assert mode=='reference'
        b6+=2500.*lim.standard*r/vb
    def channel(x,ref,gain,offset,jitter,slow=False):
        acq=0. if slow else lim.kick_fast/ref
        return x*(1+lim.adc_gain*gain)+lim.adc_offset*offset+(lim.channel+acq)*jitter
    a5=channel(a5,va,ga,oa,j1,True)
    a6=channel(a6,va,ga,oa,j2)
    b5=channel(b5,vb,gb,ob,j3)
    b6=channel(b6,vb,gb,ob,j4)
    assert all((q>0.).all() and (q<1.).all() for q in [a5,a6,b5,b6])
    if mode=='duplicate':
        source=1000.*stages['3V3'].volts
        span_a=source*.5/(1.-a5)
        span_b=span_a*(1.-a6)/(1.-b6)
    else:
        span_a=span_b=2500./b6
        source=span_a*2.*(1.-a5)
    vi=21.*(source+span_b*(b5-1.))*.001
    ii=span_a*(a6-a5)/10.
    di=ii-amps
    dv=vi-link*.001
    dw=vi*ii-.001*link*amps
    # Compare extremes and two interior sign patterns to the scalar reader.
    for ix in {0,303,1571,-1,*[int(np.argmax(abs(z))) for z in (di,dv,dw)]}:
        raw=[t[ix] for t in (a5,a6,b5,b6)]
        if mode=='reference':
            sa,sb,_=calibrated(*raw)
        else:
            sa,sb,_=decode(*raw,source_V=stages['3V3'].volts)
        assert abs(vi[ix]-sa)<1.e-9 and abs(ii[ix]-sb)<1.e-9
    return [q for d in (di,dv,dw) for q in (float(d.min()),float(d.max()))]


def hand():
    # With 3.2 V supplies the old nominal-scale reader overreports every
    # quantity with units of volts by a factor 3.288/3.2 = 1.0275.
    vals=[.5,.5+.60/3.2,48./(21*3.2)]
    first=decode(*vals,vals[1],source_V=3.288)
    other=calibrated(*vals,2.5/3.2)
    assert np.allclose(first[:2],[49.32,61.65],atol=1.e-10,rtol=0.)
    assert np.allclose(other,[48.,60.,3.2],atol=1.e-10,rtol=0.)
    for cap,r,step,target in [(47.,198.,1.84,.86),(2.2,60.,3.465,.03)]:
        value=max(sample(r,cap*f*1.e-9,1.e-6,50.e-6,prior=step,Rs=150.+470.*k)[0]*1000.
                  for f in np.linspace(.5,1.10,31) for k in (.98,1.02))
        print('Acquisition disturbance mV',cap,value)
        assert value<target
    # A 100 °C rise at 100 ppm/K contributes 0.60 A at 60 A.
    assert abs(limits(100.,True).shunt*60.-.6)<1.e-10


def review(h):
    db=Cache()
    sha=db.header['sha256']
    base=FOLDER/'dc'/f'{h:g}'/'rails'
    options=dict(ideal=Limits(),room=limits(),hot=limits(100.),trim_hot=limits(100.,True))
    conf=actual()
    rows=[]
    for op in states(base,sha):
        for edge in (0,-1,1):
            delta=shifted(op,conf,'3V3',edge) if edge else 0.
            op.shift('3V3',delta)
            for profile,lim in options.items():
                for mode in ('duplicate','reference'):
                    errors=sweep(op,lim,mode)
                    rows.append([sha,h,op.case,op.name,edge,mode,profile,op.amps,
                                 op.readout()[1][7]*.001,*errors])
            op.shift('3V3',-delta)
    print('Corner vectors per profile and wiring',SIGNS.shape[1])
    table(base/'meter-corners.csv','PCB Mesh Load Case Supply Wiring Profile Current_A Link_V '
          'Low_A High_A Low_V High_V Low_W High_W',rows)
    results={}
    for p,w in product(options,['duplicate','reference']):
        use=np.array([r[-6:] for r in rows if r[5:7]==[w,p]])
        assert len(use)==72
        value=abs(use).reshape(-1,3,2).max(axis=(0,2))
        print(p,w,'largest absolute errors A V W',np.round(value,6))
        results[p,w]=value
    assert results['ideal','duplicate'][1]>1.
    assert results['ideal','reference'][1]<.20 and results['ideal','reference'][0]<.15
    for p in options:
        assert np.all(results[p,'reference']<results[p,'duplicate'])
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--h',nargs='+',type=float,default=[.07,.05])
    a=p.parse_args()
    hand()
    old=None
    for h in a.h:
        current=review(h)
        if old is not None:
            diff=np.max([abs(current[k]-v) for k,v in old.items()],axis=0)
            print('Last change A V W',diff)
            assert np.all(diff<[.01,.01,1.])
        old=current
