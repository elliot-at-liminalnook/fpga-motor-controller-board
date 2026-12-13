"""Supply feedback check against the actual resistor and capacitor choices.

LM5013 SNVSCB3 pp11-12, 20 eqs. 16-18. LM5164 SNVSAU4D pp10-11 and
19 eqs. 24-26. This is a two-capacitor linear filter driven by ideal PWM
in continuous conduction, with no loop or internal IC noise model.
"""
from itertools import product
import re
import numpy as np
from scipy.linalg import expm

from design import circuit,OUT,table


def number(s):
    m=re.fullmatch(r'([0-9]+)([MRKnpum])([0-9]*)',s.split()[0])
    assert m,s
    return float(m[1]+'.'+m[3])*dict(R=1,M=1e6,K=1e3,n=1e-9,p=1e-12,u=1e-6,m=1e-3)[m[2]]


def parameters(c,name):
    def read(k):
        return number(c.parts[name+'.'+k].value)
    return {n:read(n) for n in ('TOP','BOT','INJ','RIP','CP','RON')}


def amplitude(vin,d,ron=1.,ca=1.,cb=1.,ra=1.,vo=1.):
    # Signs relative to the DC output and bias. The ideal source is
    # high at VIN - VOUT and low at -VOUT. No injected DC.
    rh,rl=d['TOP'],d['BOT']
    rp=1/(1/rh+1/rl)
    vb=1.2*vo
    out=vb*(1+rh/rl)
    f=out*2.5e9/(d['RON']*ron)
    assert out<vin
    ton=out/vin/f
    r=d['INJ']*ra
    a=d['RIP']*ca
    b=d['CP']*cb
    ct=np.array([[a+b,-b],[-b,b]])
    M=-np.linalg.solve(ct,np.diag([1/r,1/rp]))
    hi=np.array([vin-out,0.])
    lo=np.array([-out,0.])
    u=expm(M*ton)
    v=expm(M*(1/f-ton))
    eye=np.eye(2)
    # Solve the steady state just before switch-on, then evaluate turn-off.
    first=np.linalg.solve(eye-v@u,v@(eye-u)@hi+(eye-v)@lo)
    second=u@(first-hi)+hi
    close=v@(second-lo)+lo
    assert max(abs(first-close))<1e-10
    # Integrating the average current ramp by hand (TI's sizing rule).
    hand=(vin-out)*ton/(r*a)
    exact=second[1]-first[1]
    # Estimate DC error if the comparator triggers at the lower apex.
    dc=out-first[1]*(1+rh/rl)
    return dict(kHz=f/1e3,ramp_mV=hand*1e3,fb_mV=exact*1e3,low_mV=first[1]*1e3,
                high_mV=second[1]*1e3,nominal_V=out,valley_to_DC_V=dc)


def screen(candidates=False):
    c=circuit()
    rows=[]
    for name,old in [('DRV',536e3),('SAFE',453e3)]:
        d=parameters(c,name)
        checks=[('first',old)]
        if candidates:
            checks+=[('study',i*1000) for i in (301,316,332,348,365,383,402)]
        else:
            checks.append(('layout',d['INJ']))
        for mark,r in checks:
            config={**d,'INJ':r}
            data=[]
            for vin in [24,36,48,50.4,60.3]:
                for p in [(1.,)*5,*product([.9,1.1],[.9,1.1],[.95,1.05],[.99,1.01],[.98,1.02])]:
                    # ±10% applied to effective on-time covers more than
                    # just the programming resistor. This is a sensitivity
                    # test, not an IC guarantee. Likewise output bias ±2%.
                    a=amplitude(vin,config,*p)
                    data.append((vin,p,a))
                    rows.append([name,mark,int(r),vin,*p,*[round(x,7) for x in a.values()]])
            normal=[a for v,p,a in data if v<=50.4]
            floor=min(a['fb_mV'] for a in normal)
            ceil=max(a['fb_mV'] for a in normal)
            high=max(a['valley_to_DC_V'] for a in normal)
            error=max(abs(a['fb_mV']/a['ramp_mV']-1) for _,_,a in data)
            print('%-4s %-6s %3dk  24V hand %.3f / filter %.3f mV   sweep %.3f to %.3f mV, DC max %.3f V, hand diff %.2f%%'%
                  (name,mark,r/1e3,data[0][2]['ramp_mV'],data[0][2]['fb_mV'],floor,ceil,high,100*error))
            assert error<=.055, 'outside triangular ramp approximation'
            if name=='DRV' and mark=='first':
                case=data[0][2]
                assert 10.53<case['ramp_mV']<10.57 and case['fb_mV']<12
            if name=='SAFE' and mark=='first':
                assert 13.26<data[0][2]['ramp_mV']<13.29 and floor<12
            if mark=='layout':
                assert floor>=12,(name,floor)
                assert high< {'SAFE':13.8,'DRV':16.55}[name],(name,high)
    if not candidates:
        table(OUT/'electrical/buck-ripple.csv',
              'Supply Study Ra_ohm Input_V tON_ratio Ca_ratio Cb_ratio Ra_ratio Vbias_ratio '+' '.join(a),rows)


if __name__=='__main__':
    import sys
    screen('--study' in sys.argv)
