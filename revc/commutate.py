"""A single measured-direction transition of two nonlinear devices.

The electrical source, layout and driver are explicit hypotheses. The same
functions handle either direction of motor current and either gate changing.
Only the local, checked EPC2361 model supplies charge and channel data.
"""
from dataclasses import dataclass,replace,asdict
import math
import numpy as np
from . import device_model,spice
from .held import need

# Export only the values needed by the independent terminal-power checks.
OUTPUT=['V(dh)','V(sw)','V(sh)','V(sl)','V(gh)','V(gl)',
        'V(ihg)','V(ihs)','V(ilg)','V(ils)','V(hcmd)','V(lcmd)',
        'I(Vsource)','I(Lbus)','I(Lsharedh)','I(Lsharedl)','I(Lgateh)','I(Lgatel)']
SIGNALS='t drain pole sh sl gh gl ihg ihs ilg ils uh ul source_A bus_A shared_H shared_L gate_H gate_L'.split()


@dataclass(frozen=True)
class Edge:
    up:bool=True
    current:float=30.
    rail:float=48.
    loop:float=.8       # total nH in the switching loop, including both source returns
    common:float=.05    # nH per source shared with its own driver loop
    gate:float=1.       # additional inductance in each gate circuit, nH
    series:float=.010   # ohms, single lumped resistance in power feed
    hf:float=8.         # shunt loss across the feed inductance, ohms. 0 excludes
    boost:float=5.
    lower:float=5.
    pull:float=1.7      # effective driver plus series resistance, ohms
    sink:float=.87
    temp:float=25.
    slew:float=1.       # ns for the ideal drive signal
    gap:float=10.       # ns between start of turn-off and start of turn-on
    before:float=12.
    after:float=100.
    snub_pf:float=0.
    snub_ohm:float=1.
    step_ps:float=40.
    solver:str='ngspice'
    reltol:float=1.e-5

    @property
    def end(self):return self.before+self.gap+self.slew+self.after
    def check(self):
        need(self.solver in ('ngspice','xyce') and 0.<self.common<self.loop/2. and
             self.gate>0. and self.series>0. and self.hf>=0. and self.pull>0. and self.sink>0. and
             0.<self.slew<self.gap and self.after>20. and self.before>5. and
             0.<self.lower<=6. and 0.<self.boost<=6. and 5.<self.rail<110. and
             self.snub_pf>=0. and self.snub_ohm>0. and .5<=self.step_ps<=200. and
             abs(self.current)<=150. and 1.e-10<self.reltol<=1.e-3,
             'Switching case outside test space')

    def drive(self,prefix,reference,on):
        # A changing Thevenin resistance combines the two command paths.
        # Draw the driver supply from an ideal floating or grounded rail.
        instant=self.before+(self.gap if on else 0.)
        t=f'{instant:.12g}n';u=f'{instant+self.slew:.12g}n'
        # A rounded breakpoint a fraction of a femtosecond before the
        # transient stop can force ngspice below its minimum step. Keep
        # the trailing constant segment beyond the observation window.
        e=f'{self.end+1.:.12g}n'
        start=int(not on);stop=int(on)
        ref=reference
        v=self.boost if prefix=='h' else self.lower
        voltage=f'V({prefix}cmd)'
        at=f'V({prefix}out,{ref})' if ref!='0' else f'V({prefix}out)'
        resistance=f'({self.sink:.12g}+({self.pull-self.sink:.12g})*{voltage})'
        return [f'Vcommand{prefix} {prefix}input 0 PWL(0 {start} {t} {start} {u} {stop} {e} {stop})',
                f'Rcommand{prefix} {prefix}input {prefix}cmd 1k',
                f'Ccommand{prefix} {prefix}cmd 0 .1p',
                f'Bdrive{prefix} {ref} {prefix}out I={{ ({v:.12g}*{voltage}-{at})/{resistance} }}',
                f'Lgate{prefix} {prefix}out g{prefix} {self.gate:.12g}n']

    def body(self):
        self.check()
        m=device_model.Model(self.temp)
        # Make the internal gate and source voltages visible for checking.
        # The temporary nodes remain distinct for the two devices.
        line='.subckt studied gatein drainin sourcein'
        model=m.deck(self.solver=='xyce')
        need(model.count(line)==1,'Unexpected terminals')
        parts=[model.replace(line,line+' gate drain source'),
               f'Vsource dc 0 {self.rail:.12g}',
               f'Rfeed dc feed {self.series:.12g}',
               f'Lbus feed dh {self.loop-2*self.common:.12g}n',
               f'Lsharedh sh sw {self.common:.12g}n',
               f'Lsharedl sl 0 {self.common:.12g}n',
               f'Iload sw 0 {self.current:.12g}',
               'Xupper gh dh sh ihg ihd ihs studied',
               'Xlower gl sw sl ilg ild ils studied']
        parts.extend(self.drive('h','sw',self.up))
        parts.extend(self.drive('l','0',not self.up))
        # Start Newton iteration near the already conducting switch.
        # .nodeset supplies guesses only. The DC solution remains free.
        sw=-self.current*.001 if self.up else self.rail-self.current*(self.series+.001)
        rail=self.rail if self.up else self.rail-self.current*self.series
        lh=self.lower if self.up else 0.
        hh=sw+(0. if self.up else self.boost)
        hint=dict(sw=sw,sh=sw,sl=0.,dh=rail,feed=rail,ihg=hh,ihd=rail,ihs=sw,
                  ilg=lh,ild=sw,ils=0.,gh=hh,gl=lh,hout=hh,lout=lh,
                  hcmd=int(not self.up),lcmd=int(self.up))
        parts.append('.nodeset '+' '.join(f'V({k})={v:.12g}' for k,v in hint.items()))
        if self.hf:parts.append(f'Rhf feed dh {self.hf:.12g}')
        if self.snub_pf:
            for key,drain,src in [('h','dh','sh'),('l','sw','sl')]:
                parts.extend([f'Rsnub{key} {drain} n{key} {self.snub_ohm:.12g}',
                              f'Csnub{key} n{key} {src} {self.snub_pf:.12g}p'])
        return '\n'.join(parts)


def run(test):
    data,meta=spice.solve('two nonlinear switches',test.body(),OUTPUT,
                  test.end*1.e-9,test.step_ps*1.e-12,test.solver=='xyce',
                  initial=False,method='gear',reltol=test.reltol)
    z=dict(zip(SIGNALS,np.array(data).T,strict=True))
    t=z['t']*1.e9
    need(t[0]<test.before-2 and t[-1]>=test.end-1.e-5,'Time range')
    need(np.max(np.diff(t))<1.01*test.step_ps*.001,'Peak sample spacing')
    return z,meta


def crossing(t,x,value,start):
    choices=np.flatnonzero((t[1:]>start)&(x[1:]>=value)&(x[:-1]<value))
    if not len(choices):return math.nan
    k=choices[0]
    return float(t[k]+(t[k+1]-t[k])*(value-x[k])/(x[k+1]-x[k]))


def timing(t,y,start,up,rail):
    # Use fixed thresholds relative to the drive bus here. The reference
    # comparison also measures relative to the two settled levels.
    z=y if up else rail-y
    a=crossing(t,z,.10*rail,start)
    b=crossing(t,z,.90*rail,start)
    need(math.isfinite(a+b) and b>a,'Did not switch through 10–90 percent')
    return a,b


def report(test,z):
    t=z['t']*1.e9
    vh=z['gh']-z['sh'];vl=z['gl']-z['sl']
    ih=z['ihg']-z['ihs'];il=z['ilg']-z['ils']
    high=z['drain']-z['sh'];low=z['pole']-z['sl']
    start=test.before
    a,b=timing(t,z['pole'],start,test.up,test.rail)
    rising=ih if test.up else il
    falling=il if test.up else ih
    # Gate strength is evaluated at the pin and internally. The internal
    # voltages depend on resistors in the vendor model.
    active=t>start+test.gap
    order=np.where(active,falling,-np.inf)
    state=z['pole']/test.rail
    need(abs(state[0]-int(not test.up))<.09 and abs(state[-1]-int(test.up))<.09,
         'Wrong initial or final state')
    # With a constant external current the net power from the rail and
    # floating drive sources can be priced independently of device currents.
    y=-test.rail*z['source_A']-test.current*z['pole']
    g=test.boost*z['uh']*z['gate_H']+test.lower*z['ul']*z['gate_L']
    total=y+g
    # Compare the power entering both devices, series resistor and
    # optional snubbers with the external balance on an entire cycle.
    delta_L=.5e-3*((test.loop-2*test.common)*(z['bus_A'][-1]**2-z['bus_A'][0]**2)+
            test.common*sum(z[k][-1]**2-z[k][0]**2 for k in ('shared_H','shared_L'))+
            test.gate*sum(z[k][-1]**2-z[k][0]**2 for k in ('gate_H','gate_L')))
    switch_energy=np.trapezoid(total,t)*.001
    feed=-z['source_A']
    offboard=test.series*feed**2+test.hf*(feed-z['bus_A'])**2
    upper=high*feed+vh*z['gate_H']
    lower=low*(feed-test.current)+vl*z['gate_L']
    control=sum((test.sink+(test.pull-test.sink)*u)*i**2
                for u,i in [(z['uh'],z['gate_H']),(z['ul'],z['gate_L'])])
    internal=np.trapezoid(upper+lower+offboard+control,t)*.001
    error=internal+delta_L-switch_energy
    leak=max(max(abs(z['shared_H']-z['gate_H']-feed)),
             max(abs(z['shared_L']-z['gate_L']-feed+test.current)))
    need(leak<.002 and abs(error)<.04,'Terminal balance '+str((leak,error)))
    # Characterize the remaining ringing rather than silently discarding
    # a transition that has not settled by the end of the observation.
    tail=t>test.end-10.
    return dict(begin_ns=a-start,end_ns=b-start,edge_ns=b-a,phase_min_V=min(z['pole']),
          phase_max_V=max(z['pole']),overshoot_V=max(z['pole'])-test.rail if test.up else -min(z['pole']),
          drain_V=max(max(high),max(low)),upper_V=max(high),lower_V=max(low),
          gmax_V=max(max(vh),max(vl)),gmin_V=min(min(vh),min(vl)),
          inner_max_V=max(max(ih),max(il)),inner_min_V=min(min(ih),min(il)),
          rebound_V=max(order),both_gate_V=max(np.minimum(falling,rising)),
          peak_bus_A=max(abs(z['source_A'])),gate_A=max(max(abs(z['gate_H'])),max(abs(z['gate_L']))),
          start_W=total[0],upper_W=upper[0],lower_W=lower[0],
          upper_uJ=np.trapezoid(upper,t)*.001,lower_uJ=np.trapezoid(lower,t)*.001,
          path_uJ=np.trapezoid(offboard,t)*.001,external_gate_uJ=np.trapezoid(control,t)*.001,
          end_W=total[-1],rail_uJ=np.trapezoid(y,t)*.001,drive_uJ=np.trapezoid(g,t)*.001,
          external_uJ=switch_energy,magnetic_uJ=delta_L,span_last_V=np.ptp(z['pole'][tail]),
          span_last_A=np.ptp(z['source_A'][tail]),switch_ns=start+test.gap,
          balance_A=leak,balance_nJ=error*1000.)
