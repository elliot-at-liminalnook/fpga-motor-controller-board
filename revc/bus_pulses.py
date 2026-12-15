"""Compute DC-link current pulses from balanced, centered three-phase commands."""
from dataclasses import dataclass
import argparse
import math

import numpy as np
from . import drive_heat as dh, actuator
from .held import HERE, EVIDENCE, canonical, data_hash, need, digest
from .baseline import rounded, save, tab

# Switch states in decreasing order of high-side pulse width. Each leg has
# one centered high interval. All-on and all-off both draw zero net current.
UP = np.asarray(((0,0,0),(1,0,0),(1,1,0),(1,1,1),(1,1,0),(1,0,0),(0,0,0)))
GAUSS, WEIGHT = np.polynomial.legendre.leggauss(4)
G = (GAUSS+1.)/2.
W = WEIGHT/2.


@dataclass(frozen=True)
class Operating:
    motor:str
    gear:int
    volts:float
    current:float
    speed:float
    lead:float=.003
    hz:int=60000

    def axis(self):
        k = self.motor
        r = self.lead+dh.TRACE+dh.SENSE[k]+dh.R_ON[k]
        return actuator.Axis(k, reduction=self.gear/actuator.PROF[k]['gear'], series=r, util=.84)

    def polar(self):
        d, q = self.axis().voltage(self.current, self.speed)
        voltage = math.hypot(d, q)
        return 2.*voltage/self.volts, q/voltage if voltage else 1.


def paper_rms(p):
    # Kolar & Round (2006), eq. 28. Here the phase amplitude is peak.
    m, pf = p.polar()
    return p.current * math.sqrt(m*(math.sqrt(3.)/(4.*math.pi)+
                                   pf*pf*(math.sqrt(3.)/math.pi-9.*m/16.)))


def command(p, n):
    need(p.volts>0. and p.hz>0 and p.lead>=0 and p.current>=0., 'Operating point')
    a = p.axis()
    need(a.vbus(p.current, p.speed) <= p.volts, 'Demand outside tested modulation')
    i, theta = dh.balanced(p.current, n)
    d, q = a.voltage(p.current, p.speed)
    phase = q*np.cos(theta)+d*np.sin(theta)
    duty = .5+(phase-(phase.max(axis=1)+phase.min(axis=1))[:,None]*.5)/p.volts
    need(float(duty.min()) >= .08-1e-12 and float(duty.max()) <= .92+1e-12,
         'Insufficient pulse reserve')
    return i, duty


def intervals(i, duty):
    order = np.argsort(-duty, axis=1)
    amps = np.take_along_axis(i,order,axis=1)
    widths = np.take_along_axis(duty,order,axis=1)
    high,mid,low = widths.T
    a, b, c = .5*(1.-high),.5*(high-mid),.5*(mid-low)
    length = np.column_stack((a,b,c,low,c,b,a))
    need(np.min(length)>=0 and float(np.max(abs(length@UP-widths)))<1e-12 and
         np.max(abs(length.sum(axis=1)-1.))<1e-12, 'Pulse intervals')
    values = amps@UP.T
    return amps, widths, length, values


def constant(i, duty):
    _, _, dt, x = intervals(i,duty)
    avg = (i*duty).sum(axis=1)
    need(np.max(abs((dt*x).sum(axis=1)-avg)) < 1.e-10, 'Supply current balance')
    centered = x-avg[:,None]
    variance = np.sum(dt*centered**2,axis=1)
    charge = np.cumsum(dt*centered,axis=1)
    return avg, variance, np.ptp(charge,axis=1)


def periodic(p, n):
    # At each frozen angle, the DC part of winding voltage supplies
    # resistance, back EMF and rotation. Only residual PWM voltage drives
    # this periodic ripple. The neutral floats throughout the calculation.
    axis = p.axis()
    amps, widths, dt, _ = intervals(*command(p,n))
    duration_R_L = axis.Rs/(p.hz*axis.L)
    raw = UP[None,:,:]-widths[:,None,:]
    forcing = (raw-np.mean(raw,axis=2,keepdims=True))*p.volts/axis.Rs
    dz = -np.expm1(-duration_R_L*dt)
    x = np.zeros_like(amps)
    for k in range(7):
        x += (forcing[:,k]-x)*dz[:,k,None]
    x /= -math.expm1(-duration_R_L)
    start = x.copy()
    dc, second, winding, ripple = np.zeros((4,n))
    for k in range(7):
        # Exact exponential inside a segment, quadrature for the moments.
        # Direct integration checks charge and power separately.
        weight = dt[:,k,None]*W
        shifted = -np.expm1(-duration_R_L*dt[:,k,None]*G)
        delta = forcing[:,k]-x
        y = x[:,None,:] + delta[:,None,:]*shifted[:,:,None]
        phase = y+amps[:,None,:]
        source = phase@UP[k]
        dc += (source*weight).sum(axis=1)
        second += (source**2*weight).sum(axis=1)
        winding += ((phase**2).sum(axis=2)*weight).sum(axis=1)
        ripple += ((y**2).sum(axis=2)*weight).sum(axis=1)
        x += delta*dz[:,k,None]
    need(float(np.max(abs(start-x)))<1e-8 and float(np.max(abs(x.sum(axis=1))))<1e-8,
         'Broken periodic solution')
    power = 1.5*p.current*axis.voltage(p.current,p.speed)[1]
    need(float(np.max(abs(ripple + 1.5*p.current**2-winding)))<1e-7 and
         float(np.max(abs(p.volts*dc-power-ripple*axis.Rs)))<1e-7,
         'Missing ripple energy')
    return dc, second, ripple*axis.Rs


def measure(p,n=720):
    current, duty = command(p,n)
    mean, variance, charge = constant(current,duty)
    simple = math.sqrt(float(np.mean(variance)))
    raw, square, extra = periodic(p,n)
    max_rms = float(np.sqrt(np.maximum(square-raw**2,0.)).max())
    # The magnitude during rotation includes both the carrier ripple and
    # the small change in mean draw versus angle. A hold uses the worst angle.
    moving = math.sqrt(max(0.,float(square.mean()-raw.mean()**2)))
    result = max_rms if not p.speed else moving
    m, pf = p.polar()
    return rounded(dict(motor=p.motor, gear=p.gear, volts=p.volts, current=p.current,
        rad_s=p.speed, Hz=p.hz, modulation=m, power_factor=pf, mean_ideal_A=float(mean.mean()),
        formula_A=paper_rms(p), sorted_A=simple, constant_worst_A=float(np.sqrt(variance.max())),
        charge_uC=float(charge.max())*1.e6/p.hz, supply_A=float(raw.mean()),
        capacitor_A=result, ripple_change_A=moving-simple, any_angle_A=max_rms,
        conductor_extra_W=float(extra.mean()), discrepancy_A=simple-paper_rms(p)))


PROFILES = (('P',10),('arm',8),('H',8),('H',12))


def job(motor, gear, volts, load, movement):
    a = actuator.PROF[motor]
    i = a[load] * (8./gear if motor == 'H' else 1.)
    return Operating(motor, gear, volts, i, movement*a['speed'])


def cases():
    for k, gear in PROFILES:
        for v in (22.04,23.2,27.55,29.,29.6,33.6,37.,42.):
            for load in ('continuous','peak'):
                for movement in (-1,0,1):
                    p = job(k,gear,v,load,movement)
                    if p.axis().vbus(p.current,p.speed)>v:
                        yield dict(motor=k,gear=gear,volts=v,current=p.current,rad_s=p.speed,
                                   reason='modulation limit'), False
                        continue
                    case, fine = measure(p), measure(p,2880)
                    case['mesh_A'] = fine['capacitor_A']-case['capacitor_A']
                    case['mesh_worst_A'] = fine['any_angle_A']-case['any_angle_A']
                    need(abs(fine['discrepancy_A'])<.00005 and abs(case['mesh_A'])<.001,
                         'DC-link formula or angular mesh')
                    yield rounded(case), True


def verify(record=False):
    rows, rejected = [], []
    for entry, ok in cases():
        (rows if ok else rejected).append(entry)
    need(len(rows)+len(rejected)==192, 'Pulsation coverage')
    doc = dict(methods={f:digest(HERE/f) for f in ('bus_pulses.py','drive_heat.py',
        'actuator.py','../revb/profiles.json')}, omitted=rejected, numpy=np.__version__,
        table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'bus-pulses.csv',tab(rows),record)
    save(EVIDENCE/'bus-pulses.json',canonical(doc),record)
    print(len(rows),'operating points',len(rejected),'disallowed by voltage',
          'largest mesh delta',max(abs(x['mesh_A']) for x in rows))


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
