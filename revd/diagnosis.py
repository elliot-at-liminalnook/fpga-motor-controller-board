"""Commissioning experiment. This module has no actuation interfaces.

observe() synthesizes readouts. decide() receives readouts only. The checks
here estimate information requirements. A self-test is never a safety veto.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from . import assembly as A
from .study import require

READY,SEAT,WIRE,ROUTE,CELL,PAD,DRIVE,FRAME,STOP=range(9)
MESSAGES=[
    'Ready for further simulated checks',
    'Reseat the cartridge and check the sleeve and latch indicators',
    'Check keyed plugs and axis labels, then repeat the direction test',
    'Return the line or rack to the marked track and check the take-up flag',
    'Inspect the load path, refit both sensor mounts and check the plugs',
    'Inspect the pad thickness and replace the removable tip',
    'Verify the gear code and check for a binding motor module',
    'Check frame clearance with the coupon and replace the frame if needed',
    'Keep disabled and investigate inconsistent measurements',
]
TOOLS=('internal','weight','witness','lever','strip')
REFERENCE=.2*9.80665


def observe(batch,z,m,f,s,method):
    """Simulate a test stand. The hidden build does not leave this function."""
    require(method in TOOLS,'procedure')
    key=iter(range(500,620))
    def normal():
        return batch.normal(next(key),renew=True)
    def bit(x,error):
        return x^(batch.u(next(key),renew=True)<error)
    equipped=method in ('witness','lever','strip')
    # Passive readout, before any motion. A missing sensor is an open circuit.
    polarity=1.-2.*f['polarity']
    ob=dict(resistance=4.*m['resistance']*(1.+.025*normal())*np.where(f['shorted'],.14,1.),
            zero=m['zero']+m['drift']+.0004*normal(),
            present=~f['missing'],
            enc_field=np.where(f['sensor_gap'],.21,1.)+.07*normal(),
            adc_test=1.+.006*normal())
    # Idealized signed motor pulse and free sweep, with a direction picked
    # before the experiment. The encoder reports shaft motion, not the printed tip.
    sign=1.-2.*f['reverse']
    phase=1.-2.*f['backwards']
    no_move=f['bind']&((.025+abs(.05*normal()))>.055)
    driven=sign*phase*np.where(no_move,0.,1.)
    torque_scale=A.drives.motor(s.drive).kt/A.drives.motor(s.drive).mpr
    dry=.078*torque_scale*m['gear']+m['extra']+m['pivot']
    break_A=dry*m['motion']/(torque_scale*m['kt'])
    distance=m['stop']/m['motion']
    deadband=m['lash']/m['motion']
    ob.update(direction=driven,break_A=break_A+.003*normal(),
              # Infer motor constant from open circuit terminal voltage
              # divided by encoder speed. Noise includes coasting losses.
              ke=m['kt']+.025*normal(),travel=distance+.000038*normal(),
              reversal=deadband+.000020*normal())
    # Repeatable contact on a printed removable coupon. Only ratios are
    # measured. Tilt and motion conversion share unknown common factors.
    q=polarity*m['beta']
    d=np.maximum(0.,m['preload'])
    ob['tension_signal']=d+.17*normal()
    ob['press']=q*(1.10*m['kt']/m['motion']+normal()*.05)
    ob['stiffness']=m['k1']*m['motion']*q*np.exp(.08*normal())
    ob['compress']=m['face_k']*m['motion']*q*np.exp(.12*normal())
    ob['seat_repeat']=abs(normal()*.000020)+.14*m['settle']
    # Low-bandwidth side check with neighboring support, no synchronous truth.
    ob['side']=np.where(f['stuck_side'],0.,.40)+.020*normal()
    if method!='internal':
        # Two settled readings with common zero and independent acquisition
        # noise. Measure low-force gain using an external mass or weighed kit.
        force=REFERENCE*(1.+z['jig']+.0005*normal())
        def load(v):
            y=q*(v-m['leak']*np.maximum(v-2.5,0.))
            return y+m['nonlin']*(v/7.649)**2+m['memory']+.00020*normal()
        ob['span']=load(force)
        high=force*3.*(1.+z['tool_error']+.003*normal())
        upper=load(high)
        if method in ('lever','strip'):
            ob['high']=upper
    if equipped:
        # Removable registration fixture. Optical edge marks, a mechanical
        # latch indicator, keyed axis identity and a side-force check.
        place=1.+z['tool_error']
        ob.update(axis=bit(~f['swapped'],.0002),
            output_dir=np.sign(sign+normal()*.08),
            flag=(.006*place+.000032*normal())/m['motion'],
            end=m['stop']+.000046*normal(),
            strand=m['preload']+.035*normal(),
            alignment=m['settle']+.000026*normal(),
            # Model a load indicating washer with a broad transition.
            seated=m['clamp']*np.exp(.15*normal()),
            shear_read=np.where(f['stuck_side'],0.,.88)+.030*normal())
        # Geometric witness flags check whether two shoulders are flush.
        # They cannot detect loose diameter or stress below the surface.
        interference=np.minimum(z['first'].min(1),z['second'].min(1))+s.register
        ob['visible_gap']=np.maximum(0.,-interference)+m['settle']+.00002*normal()
        if method=='strip' and s.guide!='pivot':
            # A separate 20 g equivalent transverse test at the free
            # guide, mechanically disconnected from the actuator. A rigid
            # housing with a witness scale or camera measures displacement.
            probe=.1*REFERENCE*(1.+z['jig']+.01*normal())
            ob['deflection']=np.minimum(.0079,probe/m['guide'])+.000060*normal()
    return ob


@dataclass(frozen=True)
class Decision:
    action: np.ndarray
    scale: np.ndarray
    friction: np.ndarray
    play: np.ndarray
    seconds: np.ndarray


def decide(o,method,guide='wide',axial=1.765197):
    """Only signals observable at the chosen station are allowed."""
    require(method in TOOLS,'procedure')
    action=np.zeros_like(o['zero'],dtype=np.int8)
    seconds=np.zeros_like(o['zero'])
    scale=np.ones_like(o['zero'])
    equipped=method in ('witness','lever','strip')
    def gate(bad,code):
        action[(action==READY)&bad]=code
    def spend(seconds_for_stage):
        seconds[action==READY]+=seconds_for_stage
    spend(3.)
    gate(~np.logical_and.reduce([np.isfinite(x) for x in o.values()]),STOP)
    gate(~o['present'],WIRE)
    gate((o['resistance']<1.6)|(o['resistance']>7.)|(o['enc_field']<.55),WIRE)
    gate((abs(o['zero'])>.24)|(abs(o['adc_test']-1.)>.06),CELL)
    if equipped:
        spend(5.)
        gate(~o['axis'],WIRE)
        gate((o['seated']<32.)|(o['seated']>670.)|(o['alignment']>.00025),SEAT)
        gate(o['visible_gap']>.00032,FRAME)
        gate((o['strand']<.13)|(o['strand']>1.4),ROUTE)
        gate(abs(o['shear_read']-.88)>.20,CELL)
    if method!='internal':
        spend(14.)
        gate(abs(o['span']/REFERENCE-1.)>.060,CELL)
        np.divide(REFERENCE,o['span'],out=scale,where=o['span']>.8*REFERENCE)
        if method in ('lever','strip'):
            spend(16.)
            gate(abs(o['high']*scale/(3.*REFERENCE)-1.)>.020,CELL)
        if method=='strip' and guide!='pivot':
            spend(15.)
            # Lower screen uses 0.12 mm allowance for reading error.
            L=.064 if guide=='fold' else .040
            d=o['deflection']
            low=.1*REFERENCE/np.maximum(d+.00012,1.e-6)
            gate((low*L*np.pi**2/12.<abs(axial))|(d<.00092)|(d>.0076),FRAME)
    spend(4.)
    gate(o['direction']<-.5,WIRE)
    gate(o['direction']<.5,SEAT)
    if equipped: gate(o['output_dir']<.5,WIRE)
    gate((o['ke']<.68)|(o['ke']>1.37),DRIVE)
    gate((o['break_A']<.008)|(o['break_A']>.23),DRIVE)
    spend(7.)
    if equipped:
        gate((o['flag']<.00569)|(o['flag']>.00634),DRIVE)
        gate((o['end']<.00808)|(o['end']>.00930),SEAT)
    gate((o['travel']<.00788)|(o['travel']>.00950),DRIVE)
    gate((o['reversal']>.00045)|(o['tension_signal']<.055),ROUTE)
    spend(8.)
    gate((o['side']<.15)|(abs(o['press']*scale-1.10)>.42),CELL)
    gate((o['seat_repeat']>.00012)|(o['stiffness']*scale<640.)|
         (o['stiffness']*scale>6800.),SEAT)
    gate((o['compress']*scale<3400.)|(o['compress']*scale>18500.),PAD)
    # Passes include an allowance for fixed-contact tuning and storage.
    spend(12.)
    return Decision(action,scale,np.clip(o['break_A'],.012,.23),
                    np.clip(o['reversal'],0.,.00047),seconds)


def accepted(m,f,d,w):
    # Scorer sees physical truth only after the decision. Evaluate a 4.5 N
    # gain requirement and the 1 gf target's zero budget separately.
    high=4.5
    err=abs(high*(m['beta']*d.scale-1.))
    usable=m['usable']&(err<=.080)
    # Drift is tared out at commissioning. This test does not permit a
    # replacement for independent protection, functional trials or proof load.
    ready=d.action==READY
    danger=np.logical_or.reduce([f[k] for k in
            ('reverse','polarity','swapped','shorted','snag','backwards','stuck_side','weak')])
    danger|=(m['stop']<.0075)|(m['limit']<=abs(w.axial))|(err>.25)
    return dict(usable=usable,ready=ready,good=usable&ready,miss=~usable&ready,
        hazardous=danger,unsafe=ready&danger,false_hold=usable&~ready)
