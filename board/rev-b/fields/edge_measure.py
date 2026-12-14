"""Measure die and component stress. Charge and energy in nC and nJ internally."""
import numpy as np
from dataclasses import replace

from edge_deck import Pulse,Transistor,WORK,run,winding,ROOT,table
from device import stored,CGS,GD,DS


def edges(a,t,threshold,rising=True):
    s=1 if rising else -1
    y=(a-threshold)*s
    first,=np.nonzero((y[:-1]<0.)&(y[1:]>=0.))
    return t[first]-(t[first+1]-t[first])*y[first]/(y[first+1]-y[first])


def device_power(p,w,tag):
    d=p.power if tag==p.first or p.idle is None else p.idle
    v,g=w[tag+'v'],w[tag+'gate']
    pad=w.get(tag+'pad',0.)
    ig=(pad-g)/d.rg
    t=w['t']
    channel=v*w[tag+'channel']
    diode=-v*w[tag+'diode']
    gate=ig**2*d.rg
    external=v*w[tag+'fet']+pad*ig
    # The nonlinear capacitances are conservative two-terminal elements.
    # Include the internal gate loss. A negative diode term during
    # extraction with forward voltage is allowed. Keep it signed.
    def energy(k):
        return (stored(DS,v[k])*d.ds+stored(GD,v[k]-g[k])*d.gd+.5*CGS*d.gs*g[k]**2)
    error=np.trapezoid(external-channel-diode-gate,t)-(energy(-1)-energy(0))
    reference=np.trapezoid(abs(external)+abs(channel)+abs(diode)+gate,t)
    assert min(channel)>-1.e-5,(tag,min(channel))
    return channel,diode,gate,abs(error),reference


def measure(p,w):
    t=w['t']
    a,b=p.first,p.other
    on=t<p.fall
    first=t<p.start*.7
    stable=(t>=p.fall-40.)&(t<=p.fall-20.)
    assert first.sum()>2 and stable.sum()>2 and on.sum()>5
    names=winding(p)['names']
    drives=names[len(w['c_nF']):]
    caps=names[:len(w['c_nF'])]
    feed=sum(w['i'+tag] for tag in caps if not tag.startswith('SN'))
    ih=w.get('iSNH',0.)
    il=w.get('iSNL',0.)
    entering=-p.amp if p.phase else w['dump']
    upstream=max(-p.amp,0.) if p.phase else w['dump']
    phase=w['Hfet']+il+entering-w['Lfet']-ih
    dc=w['feed']+feed+ih-w['Hfet']-upstream
    residual=max(abs(phase).max(),abs(dc).max())
    assert residual<.001,residual
    assert abs(w['dc'][first]-p.bus).max()<.001
    if p.phase:
        assert abs(w[b+'diode'][first]-abs(p.amp)).max()<.002
    else:
        assert max(abs(w['dump'][first]))<.005
    info=dict(maxV=max(w['Hv'].max(),w['Lv'].max()),
              upperV=max(w['Hv']),lowerV=max(w['Lv']),
              turnOnV=max(w['Hv'][on].max(),w['Lv'][on].max()),
              turnOffV=max(w['Hv'][~on].max(),w['Lv'][~on].max()),
              dcMaxV=w['dc'].max(),dcMinV=w['dc'].min(),
              onGateV=w[a+'gate'].max(),idleGateV=w[b+'gate'].max(),
              idlePadV=w[b+'pad'].max() if p.phase else 0.,
              minGateV=min(w['Hgate'].min(),w['Lgate'].min()),
              idleMinV=min(w[b+'gate']),idlePadMinV=min(w[b+'pad']) if p.phase else 0.,
              peakChannelA=max(w[a+'channel']),peakIdleA=max(w[b+'channel']),
              peakBodyA=max(w[b+'diode']),reverseA=max(-w[b+'diode']),
              reverse_nC=np.trapezoid(np.maximum(0.,-w[b+'diode'][on]),t[on]),
              clampA=max(abs(w['iCL'+b])) if p.phase else 0.,
              settledA=np.mean(w[a+'channel'][stable]),settledV=np.mean(w[a+'v'][stable]),
              maxKCLA=residual,step_ns=w['step_ns'],method=p.method,backend=w['backend'],
              reltol=p.reltol,retries=w['retries'],n=len(t))
    for tag,label in [(a,'active'),(b,'idle')]:
        ch,diode,gate,err,den=device_power(p,w,tag)
        info[label+'Channel_uJ']=np.trapezoid(ch,t)*.001
        info[label+'Body_uJ']=np.trapezoid(diode,t)*.001
        info[label+'Gate_uJ']=np.trapezoid(gate,t)*.001
        info[label+'EnergyError_nJ']=err
        info[label+'EnergyError_pct']=100.*err/max(den,1.)
        if tag==a:
            info['turnOn_uJ']=np.trapezoid(ch[on],t[on])*.001
            info['stepExcess_uJ']=info[label+'Channel_uJ']-np.mean(ch[stable])*p.width*.001
            info['turnOff_uJ']=np.trapezoid(ch[~on],t[~on])*.001
        info[label+'Slew_V_ns']=max(abs(np.diff(w[tag+'v'])/np.diff(t)))
        for key in ('fet','diode','channel'):
            current=w[tag+key]
            info[tag+key+'_I2us']=np.trapezoid(current**2,t)*.001
            info[tag+key+'_peakA']=abs(current).max()
        info[tag+'gate_minV']=w[tag+'gate'].min()
        info[tag+'gate_maxV']=w[tag+'gate'].max()
        info[tag+'v_minV']=w[tag+'v'].min()
    first_high=edges(w[a+'gate'],t,p.power.threshold)
    last_low=edges(w[a+'gate'],t,p.power.threshold,False)
    low_one=edges(w[a+'gate'],t,1.,False)
    a_on=edges(w[a+'v'],t,p.bus*.1,False)
    a_off=edges(w[a+'v'],t,p.bus*.90)
    near=edges(w[a+'v'],t,p.bus*.50,False)
    far=edges(w[a+'v'],t,p.bus*.50)
    near=near[(near>=p.start)&(near<p.fall)]
    far=far[far>=p.fall]
    info['width50_ns']=(far[0]-near[0]) if len(far) and len(near) else -1.
    info['on50_ns']=near[0]-p.start if len(near) else -1.
    info['off50_ns']=far[0]-p.fall if len(far) else -1.
    info['baseline_W']=np.mean(w[a+'v'][stable]*w[a+'channel'][stable])
    info['idleForward_W']=np.mean(-w[b+'v'][first]*w[b+'diode'][first])
    info['idlePositive_nC']=np.trapezoid(np.maximum(0.,w[b+'channel']),t)
    info['idleAbove1A_ns']=np.trapezoid((w[b+'channel']>1.).astype(float),t)
    if info['width50_ns']>0.:
        info['activeEdge_uJ']=info['activeChannel_uJ']-info['width50_ns']*info['baseline_W']*.001
        info['idleEdge_uJ']=info['idleBody_uJ']-(p.stop-info['width50_ns'])*info['idleForward_W']*.001
    info['idleExternal_Vmax']=np.max(w[b+'v']-w[b+'gate'])
    info['gateOn_ns']=first_high[0]-p.start if len(first_high) else -1.
    info['gateOff_ns']=last_low[-1]-p.fall if len(last_low) else -1.
    info['to1V_ns']=low_one[-1]-p.fall if len(low_one) else -1.
    info['on10_ns']=a_on[0]-p.start if len(a_on) else -1.
    high=a_off[a_off>p.fall]
    info['off90_ns']=high[0]-p.fall if len(high) else -1.
    diode_zero=edges(w[b+'diode'],t,0.,False)
    if p.phase and len(diode_zero):
        zero=diode_zero[0]
        i=w[b+'diode']
        info['reverseSlope_A_ns']=(np.interp(zero-2.,t,i)-np.interp(zero+2.,t,i))/4.
    imbalance=[]
    for tag,c,r in zip(caps,w['c_nF'],w['r_mOhm']):
        v=w['v'+tag]
        j=w['i'+tag]
        # Voltage defined with positive terminal first. Port current
        # enters the negative terminal during discharge.
        delta=np.trapezoid(j,t)
        imbalance.append(abs(delta+c*(v[-1]-v[0]))/max(1.,np.trapezoid(abs(j),t)))
        info[tag+'_peakA']=max(abs(j))
        info[tag+'_peakV']=max(abs(v))
        info[tag+'_minV']=v.min()
        info[tag+'_charge_nC']=delta
        info[tag+'_uJ']=np.trapezoid(j*j,t)*r*1.e-6
        info[tag+'_I2us']=np.trapezoid(j*j,t)*.001
    info['capError_pct']=100*max(imbalance)
    for tag in drives:
        j=w['i'+tag]
        info[tag+'_peakA']=max(abs(j))
        info[tag+'_charge_nC']=np.trapezoid(j,t)
        info[tag+'_I2us']=np.trapezoid(j*j,t)*.001
    if p.phase:
        for tag in 'HL':
            for name,se in [('ON',p.on),('OFF',p.off),('CL',0.)]:
                # Physical output before its external series resistor,
                # referred to the modeled driver return.
                k=name+tag
                pin=w['out'+k]+se*w['i'+k]
                info[k+'_outMaxV']=pin.max()
                info[k+'_outMinV']=pin.min()
                bias=(15.275 if tag=='H' else 15.39)*p.bias
                mask=(pin<-.3)|(pin>bias)
                crossings=np.diff(np.r_[0,mask.astype(int),0])
                left=np.where(crossings>0)[0]
                right=np.where(crossings<0)[0]-1
                info[k+'_outer_ns']=max(t[right]-t[left],default=0.)
                if p.pin_clips:
                    info[k+'_clipA']=max(0.,pin.max()-bias-.6,-pin.min()-.6)/.3
            if p.extra_nf:
                v=w['vGX'+tag]
                j=w['iGX'+tag]
                info['GX'+tag+'_vpk']=abs(v).max()
                info['GX'+tag+'_chargeError_nC']=abs(np.trapezoid(j,t)+p.gate_components(tag)[0]*(v[-1]-v[0]))
    if not p.phase:
        # Both driver paths exit through one brake gate resistor. Add
        # currents before squaring, including their overlap at each edge.
        # A^2 ns × 0.001 = A^2 µs, and A^2 µs × ohm = µJ.
        j=w['iON']+w['iOFF']
        info['RG_I2us']=np.trapezoid(j*j,t)*.001
        info['RG_peakA']=max(abs(j))
        info['RG_uJ']=p.dump_drive*info['RG_I2us']
        info['loadI']=max(w['dump'])
        j=w['dump']
        info['load_uJ']=p.dump*np.trapezoid(j*j,t)*.001
        info['loadEndA']=j[-1]
        info['remain_uJ']=.0005*p.load_nh*j[-1]**2
        # Check terminal energy on the brake resistor and its leads.
        power=j*w['Hv']
        error=np.trapezoid(power-p.dump*j*j,t)-.5*p.load_nh*(j[-1]**2-j[0]**2)
        info['cableError_pct']=abs(error)*100./max(1.,np.trapezoid(abs(power),t))
        # At turn-off the positive terminal of the RL load is the DC
        # link. Its return swings just above the link during circulation.
        # Compare the late conducting current with the solution for a
        # constant driver voltage and a linear resistance.
        r=p.dump+p.power.resistance(12.*p.bias,60.)
        on_time=p.width-info['on50_ns']-30.
        info['linearLoadA']=(p.bus/r)*(-np.expm1(-r*on_time/p.load_nh))
        info['lateLoadA']=np.mean(j[stable])
        info['linearLoadError_pct']=100.*abs(info['lateLoadA']/info['linearLoadA']-1.)
    assert all(np.isfinite(x) for x in info.values() if not isinstance(x,str))
    return info


def brief(info):
    keys=['maxV','idleGateV','peakIdleA','peakChannelA','reverseA','stepExcess_uJ',
          'activeEnergyError_pct','idleEnergyError_pct','capError_pct']
    return np.array([info[k] for k in keys])


def trial(p,name):
    w=run(p,WORK/name)
    f=measure(p,w)
    print(name,w['backend'],round(w['runtime'],2),'s, Vpk, idle V/A, peak and reverse A, µJ, errors%',
          np.round(brief(f),5),flush=True)
    return f


if __name__=='__main__':
    for k in ['diffuse','sharp']:
        for amp in (60.,-60.):
            for f in (10.,0.):
                trial(Pulse(amp=amp,power=Transistor.case(k),freeze=f,step=1.),f'first_{k}_{amp}_{f}')
    trial(Pulse(leg='D1',amp=0.,bus=60.3,width=3000.,tail=1600.,step=1.),'brake1')
