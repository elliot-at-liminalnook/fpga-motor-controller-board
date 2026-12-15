"""Half-bridge with finite current drive and explicit rail and terminal accounting."""
import ast
from dataclasses import dataclass,replace
from functools import lru_cache
import math
import numpy as np
from . import commutate as c,driver_curve as iv,device_model as dev,spice
from .held import need

EXTRA=['V(ihd)','V(ild)','V(hpin)','V(lpin)','V(hout)','V(lout)','I(Vdch)','I(Vdcl)']
SIGNAL='ihd ild hpin lpin hout lout high_supply low_supply'.split()
PROFILES=('upi','static','loaded','weak','strong','sinkweak','pullweak')


@lru_cache(maxsize=8)
def paths(driver):
    need(driver in PROFILES,'Driver variant')
    parts=iv.reuse('upi' if driver=='upi' else 'ti')
    if driver in ('upi','static'):return parts
    factors={'loaded':tuple(p.duration()/ns for p,ns in zip(parts,(3.5,2.3))),
             'weak':(.85/parts[0].current(5.),2./parts[1].current(5.)),
             'strong':(2.4/parts[0].current(5.),4.3/parts[1].current(5.))}
    factors.update(sinkweak=(factors['strong'][0],factors['weak'][1]),
                   pullweak=(factors['weak'][0],factors['strong'][1]))
    return tuple(p.strength(q) for p,q in zip(parts,factors[driver]))


@dataclass(frozen=True)
class Driven(c.Edge):
    # Only external resistance is added to the nonlinear driver. TI
    # has one output and uPI exposes separate charge/discharge paths.
    driver:str='loaded'
    boost:float=4.6
    lower:float=5.
    pull:float=.5
    sink:float=.5
    slew:float=.55
    output_pf:float=25.

    def drive(self,prefix,reference,on):
        need(self.driver=='upi' or self.pull==self.sink,'LMG1210 uses one output')
        need(.5<=self.output_pf<=200.,'Local output capacitance estimate')
        pull,sink=paths(self.driver)
        p=prefix
        vcc=self.boost if p=='h' else self.lower
        u='V('+p+'cmd)'
        ref=reference
        source=pull.expression(f'V({p}rail,{p}pin)')
        voltage=f'V({p}pin,{ref})' if ref!='0' else f'V({p}pin)'
        discharge=sink.expression(voltage)
        r=f'({self.sink:.12g}+({self.pull-self.sink:.12g})*{u})'
        earlier=super().drive(p,ref,on)
        return earlier[:3]+[
            f'Vdc{p} {p}rail {ref} {vcc:.12g}',
            f'Bpull{p} {p}rail {p}pin I={{ {u}*{source} }}',
            f'Bsink{p} {p}pin {ref} I={{ (1.-{u})*{discharge} }}',
            f'Cpad{p} {p}pin {ref} {self.output_pf:.12g}p',
            f'Bres{p} {p}pin {p}out I={{ V({p}pin,{p}out)/{r} }}',earlier[-1]]

    def body(self):
        deck=super().body()
        high=self.rail if not self.up else 0.
        h=high+(0. if self.up else self.boost)
        l=self.lower if self.up else 0.
        return deck+f'\n.nodeset V(hpin)={h:.10g} V(lpin)={l:.10g}'


def run(test):
    names=c.SIGNALS+SIGNAL
    outputs=c.OUTPUT+EXTRA
    if test.snub_pf:
        outputs+=['V(nh)','V(nl)']
        names+=['nh','nl']
    rows,meta=spice.solve('nonlinear gate paths',test.body(),outputs,test.end*1.e-9,
           test.step_ps*1.e-12,test.solver=='xyce',initial=False,method='gear',reltol=test.reltol)
    z=dict(zip(names,np.array(rows).T,strict=True))
    t=z['t']*1.e9
    need(t[0]<test.before-2. and t[-1]>test.end-1.e-5 and
         np.max(np.diff(t))<1.01*test.step_ps*.001,'Driven transient coverage')
    return z,meta


def channel(model,g,d,s):
    # Evaluate the channel branch separately so that displacement current
    # in a changing capacitor is not mistaken for simultaneous conduction.
    volt=dict(gate=g,drain=d,source=s)
    def evaluate(x):
        if isinstance(x,ast.Name):return model.get(x.id)
        if isinstance(x,ast.Constant):return float(x.value)
        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.USub):return -evaluate(x.operand)
        if isinstance(x,ast.BinOp):
            return dev.OPS[type(x.op)][1](evaluate(x.left),evaluate(x.right))
        if isinstance(x,ast.Compare) and len(x.ops)==1:
            return dev.OPS[type(x.ops[0])][1](evaluate(x.left),evaluate(x.comparators[0]))
        need(isinstance(x,ast.Call),'Model operation')
        op=x.func.id
        if op=='v':return volt[x.args[0].id]-volt[x.args[1].id]
        fn={'choose':np.where,'exp':np.exp,'log':np.log}[op]
        return fn(*(evaluate(a) for a in x.args))
    kind,tree=model.branches['gswitch']
    need(kind=='cur','Channel')
    # Only the selected branch must be finite. The reverse branch
    # may overflow when evaluated at the forward blocking voltage.
    with np.errstate(over='ignore',invalid='ignore',divide='ignore'):
        y=evaluate(tree)
    need(np.isfinite(y).all(),'Nonfinite channel current')
    return y

@lru_cache(maxsize=12)
def device(temp):
    return dev.Model(temp)


def above(t,v,level):
    # Integrate linearly interpolated time above a limit. One switching
    # event can include several separate ringing peaks.
    x=v[:-1]-level
    y=v[1:]-level
    active=(x>0.)&(y>0.)
    crossed=(x>0.)^(y>0.)
    dt=np.diff(t)
    return float(dt[active].sum()+np.sum(dt[crossed]*
               np.maximum(x[crossed],y[crossed])/np.abs(x[crossed]-y[crossed])))


def report(test,z):
    # Terminal currents point into the positive-voltage terminal for
    # passive elements. Energies use microjoules, times in nanoseconds.
    t=z['t']*1.e9
    def energy(x):return np.trapezoid(x,t)*.001
    def gap(x):return x[-1]**2-x[0]**2
    vh=z['gh']-z['sh'];vl=z['gl']-z['sl']
    sigh=z['ihg']-z['ihs'];sigl=z['ilg']-z['ils']
    high=z['drain']-z['sh'];low=z['pole']-z['sl']
    pinh=z['hpin']-z['pole'];pinl=z['lpin']
    feed=-z['source_A']
    bus=z['bus_A']
    ih=z['gate_H'];il=z['gate_L']
    load=test.current
    initial=z['pole'][0]/test.rail
    final=z['pole'][-1]/test.rail
    need(abs(initial-int(not test.up))<.09 and abs(final-int(test.up))<.09,'Initial or ending state')
    start=test.before
    a,b=c.timing(t,z['pole'],start,test.up,test.rail)
    rise,fall=(sigh,sigl) if test.up else (sigl,sigh)
    leak=max(max(abs(z['shared_H']-ih-feed)),max(abs(z['shared_L']-il-feed+load)))
    need(leak<.003,'Current discrepancy '+str(leak))
    if test.snub_pf:
        bH=(z['drain']-z['nh'])/test.snub_ohm
        bL=(z['pole']-z['nl'])/test.snub_ohm
        cap=.5e-6*test.snub_pf*(gap(z['nh']-z['sh'])+gap(z['nl']-z['sl']))
    else:
        bH=np.zeros_like(t);bL=np.zeros_like(t);cap=0.
    rd=test.snub_ohm*(bH*bH+bL*bL)
    rh=test.sink+(test.pull-test.sink)*z['uh']
    rl=test.sink+(test.pull-test.sink)*z['ul']
    series=rh*ih*ih+rl*il*il
    lower=low*(feed-load-bL)+vl*il
    upper=high*(feed-bH)+vh*ih
    loss=test.series*feed**2+test.hf*(feed-bus)**2
    # Compute the energy from the two drive supplies and subtract the
    # power that leaves at the driver pins. Account for pad storage.
    gates=-test.boost*z['high_supply']-test.lower*z['low_supply']
    pad=.5e-6*test.output_pf*(gap(pinh)+gap(pinl))
    drive=gates-(pinh*ih+pinl*il)
    rail=test.rail*feed-load*z['pole']
    magnet=.5e-3*((test.loop-2*test.common)*gap(bus)+
                  test.common*(gap(z['shared_H'])+gap(z['shared_L']))+
                  test.gate*(gap(ih)+gap(il)))
    error=energy(upper+lower+rd+series+loss+drive-rail-gates)+magnet+cap
    need(abs(error)<.040,'Energy discrepancy '+str(error))
    # This calculation uses channel currents, excluding terminal charges.
    model=device(test.temp)
    h=channel(model,z['ihg'],z['ihd'],z['ihs'])
    l=channel(model,z['ilg'],z['ild'],z['ils'])
    short=np.maximum(np.minimum(h,l),0.)
    k=np.argmax(short)
    peak=np.argmax(np.maximum(h,l))
    active=t>start+test.gap
    tail=t>test.end-10.
    # Estimate the worst signed slopes over half a nanosecond as well
    # as the instantaneous sampled slope to expose narrow ringing.
    dv=np.abs(np.diff(z['pole'])/np.diff(t))
    window=(np.interp(t+.5,t,z['pole'])-z['pole'])/.5
    result=dict(begin_ns=a-start,end_ns=b-start,edge_ns=b-a,phase_min_V=min(z['pole']),
          phase_max_V=max(z['pole']),overshoot_V=max(z['pole'])-test.rail if test.up else -min(z['pole']),
          drain_V=max(max(high),max(low)),upper_V=max(high),lower_V=max(low),
          gmax_V=max(max(vh),max(vl)),gmin_V=min(min(vh),min(vl)),
          inner_max_V=max(max(sigh),max(sigl)),inner_min_V=min(min(sigh),min(sigl)),
          pin_above_V=max(max(pinh)-test.boost,max(pinl)-test.lower),
          pin_min_V=min(min(pinh),min(pinl)),
          rebound_V=max(fall[active]),both_gate_V=max(np.minimum(rise,fall)),
          peak_bus_A=max(abs(feed)),gate_A=max(max(abs(ih)),max(abs(il))),
          peak_channel_A=max(max(abs(h)),max(abs(l))),forward_peak_A=max(h[peak],l[peak]),
          other_channel_A=min(h[peak],l[peak]),shared_peak_A=short[k],
          shared_nC=np.trapezoid(short,t),bus_at_max_A=feed[peak],
          snub_peak_A=max(max(abs(bH)),max(abs(bL))),
          slope_V_ns=max(dv),half_ns_V_ns=max(abs(window)),
          start_W=rail[0]+gates[0],end_W=rail[-1]+gates[-1],
          high_supply_nC=-np.trapezoid(z['high_supply'],t),
          low_supply_nC=-np.trapezoid(z['low_supply'],t),
          external_uJ=energy(rail+gates),magnetic_uJ=magnet,snub_cap_uJ=cap,pad_uJ=pad,
          span_last_V=np.ptp(z['pole'][tail]),span_last_A=np.ptp(feed[tail]),
          high_100_ns=above(t,high,100.),low_100_ns=above(t,low,100.),
          high_120_ns=above(t,high,120.),low_120_ns=above(t,low,120.),
          high_pin_ns=above(t,-pinh,.5)+above(t,pinh,test.boost+.5),
          low_pin_ns=above(t,-pinl,.5)+above(t,pinl,test.lower+.5),
          balance_A=leak,balance_nJ=1000.*error)
    for name,x in (('upper',upper),('lower',lower),('driver',drive),('external',series),
                   ('snub',rd),('feed',loss),('input',rail),('supply',gates)):
        label=name if name!='external' else 'gate_resistor'
        result[label+'_W']=x[0]
        result[label+'_uJ']=energy(x)-(pad if name=='driver' else 0.)
    return result
