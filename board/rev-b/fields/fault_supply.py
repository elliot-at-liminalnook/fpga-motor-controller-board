"""Fault input during loss of the driver supply.

VDD=0 V with no credit for an internal clamp. A deliberately stiff drain
ramp is imposed on the diode. Screen assumed reverse leakage separately.
The driver is never commanded on. No inference of actual pin current.
"""
from dataclasses import replace
import numpy as np
from desat import ROOT, write, digest, run_spice, drain_trace
from boost_screen import candidate


def powerless(case,trise,path,*,leak_uA=0.,level=60.3,output='free',step=1.):
    # VDD missing. The active output pulldown voltage test does not
    # establish a small-signal characteristic on DESAT or OUTH.
    # Use the external 51R, 10K and 3.3 nF. Omit intrinsic gate C and
    # Miller coupling to isolate injection through this circuit alone.
    if min(trise,level,step)<=0. or output not in ('zero','free'):
        raise ValueError('Unknown supply-loss experiment')
    c=replace(case,current=0.,extra=0.,discharge=1.e11)
    settle=30000.
    t=np.array([0.,100.,100.+trise,100.+trise+settle,
                 100.+2*trise+settle,100.+2*trise+2*settle])
    end=t[-1]
    v=np.array([0.,0.,level,level,0.,0.])
    # Separate source only for the leakage study. Current ramps with
    # voltage. A low-level source at zero voltage would spoil the DC state.
    deck=['DESAT unpowered, capacitor injection and leakage',*drain_trace(t,v),
          *c.cards(end+1.,end+2.,0.),f'Binj 0 sense i={leak_uA}u*v(drain)/{level}',
          'Rout outh gate 51','Rgs gate 0 10k','Cgx gate 0 3.3n']
    if c.assist:
        deck.append(f'Rassist sense outh {c.assist}')
    if output=='zero':
        deck.append('Voff outh 0 0')
    # Use a coarser maximum step over long ramps. Switch-induced spikes
    # are adaptive. The paired tests tighten this limit by a factor of two.
    max_step=step*max(min(trise/30.,100.),2.)
    deck.extend(['.options klu method=gear maxord=2 itl4=150 reltol=1e-6 abstol=1e-13 vntol=1e-8',
                 f'.tran {max_step}n {end:.12g}n 0 {max_step}n','.control','set noaskquit',
                 'set wr_singlescale','set numdgt=15','run','wrdata wave.dat v(des) v(sense) v(gate)',
                 'quit','.endc','.end',''])
    ns,pin,sense,gate=run_spice('\n'.join(deck),path).T
    ns*=1.e9
    assert abs(ns[-1]-end)<.001
    return dict(rise_ns=trise,output=output,leak_uA=leak_uA,level_V=level,
                low_V=min(pin),high_V=max(pin),gateMax_V=max(gate),gateMin_V=min(gate),
                anodeMin_V=min(sense),anodeMax_V=max(sense),
                below=bool(min(pin)<-.30),above=bool(max(pin)>.30))


def supply(folder=ROOT/'unpowered'):
    sha=digest()
    rows=[]
    for name,r,c in [('remote_only',0.,22.),('candidate',3900.,330.),('small',3900.,330.)]:
        for key in ('study','cold','hot'):
            base=candidate(key,r,c)
            if name=='small':
                base=replace(base,sense=min(base.sense,1.50))
            for output in ['free','zero']:
                for edge in [10.,100.,1000.,10000.,100000.,1000000.]:
                    for leak in ([0.,.1,10.,15.,100.] if edge==100000. else [0.]):
                        trace=folder/name/f'{key}-{output}-{edge}-{leak}'
                        d=powerless(base,edge,trace/'base',output=output,leak_uA=leak)
                        if key=='cold' and leak==0.:
                            fine=powerless(base,edge,trace/'half',output=output,leak_uA=leak,step=.5)
                            d['error_V']=max(abs(d[k]-fine[k]) for k in ('high_V','low_V'))
                        rows.append(dict(PCB=sha,design=name,key=key,**d))
            group=[d for d in rows if d['design']==name and d['key']==key and d['output']=='free']
            print(name,key,'free mV vs ns',[(int(d['rise_ns']),d['leak_uA'],round(1000.*float(d['high_V']),2),
                  round(1000.*float(d['low_V']),2)) for d in group],flush=True)
        write(folder/'powerless.csv',rows)
    print('largest timestep difference V',max(d.get('error_V',0.) for d in rows))
    assert max(d.get('error_V',0.) for d in rows)<.005


if __name__=='__main__':
    supply()
