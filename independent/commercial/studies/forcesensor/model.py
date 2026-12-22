#!/usr/bin/env python3
"""Force noise and force-loop speed for cheap sensor electronics. Our calculation and simulation.

bin/light python3 -B studies/forcesensor/model.py       -> studies/forcesensor/model.json

Part 1: datasheet noise -> gram-force at the pad, N.m at an arm joint.
Part 2: fastest stable loop for each way of closing it (frequency response with real delays).
Part 3: the same loops in time, with friction, sampling and noise, against a sudden push.
Everything the controller sees is a delayed, sampled, noisy reading. No hardware was measured.
"""
import ctypes, json, pathlib, subprocess, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
GF = 9.80665e-3  # N
K_B = 1.380649e-23

# --- 1. electronics --------------------------------------------------------------------------
# noise: input-referred volts rms per sample at `rate` (by converter gain where it matters). delay: group
# delay of its filter, s. exc: bridge supply. cm: allowed input voltage (low, high) at the chosen supply.
# drift: offset drift, V per C. ratio: True if a change of bridge supply cancels.
# src = datasheet file in data/raw/forcesensor, page or table.
# STM32G474 single-ended signal-to-noise ratio 66.9 dB typical -> rms counts (DS12288 Rev 6, Table 68)
LSB = 4096/2/np.sqrt(2)/10**(66.9/20)
AVDD = 3.3
# A resistor above the bridge lowers its midpoint: 200 ohm for the 1,090 ohm TAL221, 910 ohm for the 5,000 ohm FSS.
LOWERED = AVDD*1090/1290
M02 = dict(exc=LOWERED, supply=AVDD, cm=(-1.3, AVDD-1.8), drift=300e-9, ratio=False, vref=1.2)
SRC = 'ads131m02.pdf Table 7-1; input limit AVDD - 1.8 V at gain 8 and up, section 6.3; drift section 6.5'
ELECTRONICS = {
 'HX711, 10/s':    dict(noise=50e-9, rate=10, delay=.2, exc=3.3, cm=(1.2, 2.0), src='hx711.pdf p3 Table 2: 50 nV rms, settling 400 ms', est='delay taken as half the settling time'),
 'HX711, 80/s':    dict(noise=90e-9, rate=80, delay=.025, exc=3.3, cm=(1.2, 2.0), src='hx711.pdf p3 Table 2: 90 nV rms, settling 50 ms', est='delay taken as half the settling time'),
 'NAU7802, 320/s': dict(noise=3.3/128/2**19.16*np.sqrt(32), rate=320, delay=2/320, exc=3.3, cm=(1.5, 1.8), src='nau7802.pdf p11: ENOB 19.16 at 10/s only; input 1.5 V inside each rail at gain 128', est='noise scaled by square root of rate; delay of two samples assumed'),
 'ADS1220, 1000/s': dict(noise=.70e-6, rate=1000, delay=.5e-3, exc=3.3, cm=(3.3/4, 3.3*3/4), drift=.08e-6, ratio=True, src='ads1220.pdf Table 7-1, gain 128; input range equations 12-15', est='delay is half the single-cycle conversion'),
 'ADS131M02, 4000/s': dict(M02, noise={8: 2.70e-6, 64: 1.20e-6}, rate=4000, delay=1.5/4000, src=SRC, est='sinc3 filter group delay = 1.5 samples'),
 'ADS131M02, 16000/s': dict(M02, noise={8: 5.42e-6, 64: 2.39e-6}, rate=16000, delay=1.5/16000, src=SRC, est='sinc3 filter group delay = 1.5 samples'),
 # Amplifiers into the drive's own converter, one-pole filter at 1500 Hz. Gain puts 1.1 x full scale at 1.65 V.
 'INA333 into drive converter': dict(amp=(50e-9, 200e-9), rate=30000, band=1500., delay=1/(2*np.pi*1500), exc=3.3, cm=(.1, 3.2), drift=.1e-6, ratio=True, src='ina333.pdf p6: 50 nV/rtHz; stm32g474.pdf Table 68', est='200 nV/rtHz output stage; 1500 Hz filter'),
 'INA818 into drive converter': dict(amp=(8e-9, 80e-9), rate=30000, band=1500., delay=1/(2*np.pi*1500), exc=5., cm=(2., 3.), drift=.4e-6, ratio=False, src='ina818.pdf p6: 8 and 80 nV/rtHz, input 2 V inside each 5 V rail; stm32g474.pdf Table 68', est='1500 Hz filter; bridge on the 5 V rail; output must be clamped to 3.3 V'),
}
# Cells. out: volts per volt at full scale. ohm: bridge output resistance. lag: the cell's own delay, s.
# zero, span: change per 10 C (part of full scale; part of reading). repeat: hysteresis or repeatability, part of full scale.
T221 = dict(unit='gf', ohm=1000., lag=0., zero=.001, span=.001, repeat=.0005, size=(47, 12, 6))
CELLS = {
 'pad, 100 g cell':  dict(T221, out=.6e-3, out_min=.45e-3, full=100, src='tal221.pdf (data/raw/torquecell): 0.6 mV/V'),
 'pad, 500 g cell':  dict(T221, out=.7e-3, out_min=.55e-3, full=500, src='tal221.pdf: 0.7 +/- 0.15 mV/V; drawing 47 x 12 x 6 mm'),
 'pad, 1000 g cell': dict(T221, out=1.0e-3, out_min=.85e-3, full=1000, src='tal221.pdf: 1.0 mV/V'),
 # Honeywell FSS005: 7.2 mV/V/N, zero shift 0.5 mV of 360 mV in 25 C, span shift 5% in 25 C, repeatability 0.2%
 'pad, FSS005 button': dict(unit='gf', out=36e-3, out_min=33e-3, full=5/GF, ohm=5000., lag=.1e-3/2.2, zero=.5/360/2.5, span=.05/2.5, repeat=.002,
        size=(9.14, 5.59, 3.18), src='fss/fss.pdf Table 1 and Figure 2; lag from 0.1 ms typical 10-90% rise (0.5 ms maximum)'),
 'arm joint, 50 N.m': dict(unit='N.m', out=1.0e-3, out_min=1.0e-3, full=50, ohm=1000., lag=0., zero=None, span=None, repeat=None, size=None, src='estimate: a strain-gauged torque arm with 1 mV/V at 50 N.m'),
}
FINGER_MM = 35.


def chain(cell, name, minimum=False):
    """One cell on one set of electronics: noise split into fresh-every-sample and filtered parts, in volts at the bridge."""
    c, e = CELLS[cell], dict(ELECTRONICS[name])
    full_v = c['out']*e['exc']
    v_per = (c['out_min'] if minimum else c['out'])*e['exc']/c['full']
    if 'amp' in e:
        gain = 1.65/1.1/full_v
        e.update(noise=LSB*3.3/4096/gain, slow=float(np.hypot(e['amp'][0], e['amp'][1]/gain)), gain=gain)
    elif isinstance(e['noise'], dict):
        gain = max(g for g in e['noise'] if 1.1*full_v <= e['vref']/g)
        e.update(noise=e['noise'][gain], gain=gain)
    elif full_v > .0128: raise ValueError(f'{cell} overloads {name}')
    j = np.sqrt(4*K_B*300*c['ohm'])
    if 'slow' in e: white, slow = e['noise'], np.hypot(e['slow'], j)
    else: white, slow = np.hypot(e['noise'], j*np.sqrt(e['rate']/2)), 0.
    return dict(e, v_per=v_per, white=white/v_per, density=slow/v_per, slow_rms=slow/v_per*np.sqrt(np.pi/2*e.get('band', 0)), delay=e['delay']+c['lag'])


def input_ok(cell, name, exc=None):
    """Volts of room between either bridge output (at 1.1 x full scale) and the chip's input limits."""
    e = ELECTRONICS[name]
    exc = e['exc'] if exc is None else exc; mid, half = exc/2, .55*CELLS[cell]['out']*exc
    return float(min(mid-half-e['cm'][0], e['cm'][1]-mid-half))


def errors(cell, name, hold, supply=.0025):
    """Slow errors at a held force: cell and electronics, per 10 C and for a 0.25% change of bridge supply."""
    c, e, x = CELLS[cell], ELECTRONICS[name], chain(cell, name)
    return dict(cell=cell, electronics=name, hold=hold, cell_zero_10c=c['zero']*c['full'], cell_span_10c=c['span']*hold, cell_repeat=c['repeat']*c['full'],
                chip_zero_10c=float(10*e['drift']/x['v_per']), supply=0. if e['ratio'] else supply*hold)


def noise_table(fc=100.):
    """rms force noise per sample, and after a one-pole filter at fc Hz."""
    out = []
    for cell, c in CELLS.items():
        for name in ELECTRONICS:
            try: x, y = chain(cell, name), chain(cell, name, True)
            except ValueError: continue
            f = lambda x: float(np.hypot(x['white']*min(1., np.sqrt(np.pi/2*fc/(x['rate']/2))), x['density']*np.sqrt(np.pi/2*fc)))
            out.append(dict(cell=cell, electronics=name, unit=c['unit'], per_sample=float(np.hypot(x['white'], x['slow_rms'])),
                            at_100hz=f(x), at_100hz_weakest_cell=f(y), rate=x['rate'], delay_ms=1e3*x['delay'], input_room_v=input_ok(cell, name)))
    return out


# --- 2. loops --------------------------------------------------------------------------------
# J: moving mass or inertia seen at the output; k: contact (and gear) spring; fric: Coulomb part
# plus share of load; hold: request; push: object movement in 1 ms.
PLANTS = {
 'finger': dict(J=5e-7*(10/.035)**2, k=2000., fric=.00288/.035, share=.0128, hold=100*GF, push=50e-6,
                unit=GF, name='gf', src='bench motor P (0.5 g cm2 rotor estimate, 10:1), 35 mm finger, tendon friction 0.082 N + 1.28% (bench/joints.json); 2 N/mm object from docs/rev-c/force/CUSHION.md b4a9646'),
 'arm': dict(J=3.125e-4*81, k=1/(1/1614+1/(1e4*.16)), fric=.4057, share=.0965, hold=4., push=.0025, unit=1., name='N.m',
             src='bench motor H, 9:1 planetary of bench/joints.json; hand contact 10 N/mm at 0.4 m is our estimate'),
}
CURRENT_HZ = 1000.  # drive current loop, see STATUS.md early result 3
# What closes the loop. period: how often the torque request changes. wait: sample held -> torque request
# in force. shares: how much of the damping the drive makes from real rotor speed; the rest comes from how
# fast the force changes, worked out by whoever closes the loop. Share 0 has no hold on speed in free air.
# 160 us is the emulated median from a complete command to the switches (emulated.json, latency).
SPLIT = (.2, .35, .5, .75, 1.)
HELP, SAME, LATE = 30e-6+120e-6+160e-6, 300e-6+120e-6+160e-6, 1000e-6+120e-6+160e-6
FAST, SLOW = (1500.,), (600., 2500., 6000.)  # force tracker, Hz: motor_position pll_filter_hz in the drive; own code outside
LOOPS = {
 'inside the drive, analog':       dict(period=1/30000, wait=30e-6, shares=(0.,), pll=FAST+(2500.,)),
 # fake encoder: 6 bytes at 3 Mbit/s take 20 us, polled every 100 us (average age 50 us). 2500 is the firmware's limit at 10 kHz.
 'inside the drive, fake encoder': dict(period=1/30000, wait=45e-6+30e-6+50e-6, shares=(0.,), pll=FAST+(2500.,)),
 'helper, 4 kHz, split damping':   dict(period=1/4000, wait=HELP, shares=SPLIT, pll=SLOW),
 'helper, 2 kHz, split damping':   dict(period=1/2000, wait=HELP, shares=SPLIT, pll=SLOW),
 'bus, 1 kHz same cycle, split damping': dict(period=1/1000, wait=SAME, shares=SPLIT, pll=SLOW),
 'bus, 1 kHz one cycle later, split damping': dict(period=1/1000, wait=LATE, shares=SPLIT, pll=SLOW),
 'bus, 200 Hz, split damping':     dict(period=1/200, wait=LATE, shares=SPLIT, pll=SLOW),
 # the two extremes, kept for comparison
 'helper, 4 kHz, force-rate damping only': dict(period=1/4000, wait=HELP, shares=(0.,), pll=SLOW),
 'helper, 4 kHz, speed damping only':      dict(period=1/4000, wait=HELP, shares=(1.,), pll=SLOW[:1]),
 'bus, 1 kHz same cycle, speed damping only': dict(period=1/1000, wait=SAME, shares=(1.,), pll=SLOW[:1]),
}


def gains(p, f, share=0., zeta=.8, integ=.25):
    """(force gain, force-rate damping, rotor-speed damping, integral 1/s). Natural frequency f in contact p.

    integ=.25, zeta=.8 is the rule used in the emulated runs (fsprobe)."""
    w, w0 = 2*np.pi*f, np.sqrt(p['k']/p['J'])
    kp = max(0., p['J']*w*w/p['k']-1); kd = 2*zeta*max(w, w0)*p['J']
    return kp, kd*(1-share), kd*share, integ*w*(1+kp)


def loop(p, l, e, g, knom, s, pll, rotor=1000.):
    """(open loop at the force sensor, open inner speed loop) with fixed gains g designed at contact knom."""
    kp, kf, kv, ki = g
    act = np.exp(-s*20e-6)/(1+s/(2*np.pi*CURRENT_HZ))
    zoh = lambda T: np.exp(-s*T/2)
    # sample age: filter delay + on average half a sensor sample held
    sense = np.exp(-s*e['delay'])*zoh(1/e['rate'])*np.exp(-s*l['wait'])*zoh(l['period'])
    # tracking filters as motor_position.h:832-835: position and speed estimates
    def track(hz):
        w = 2*np.pi*hz/2.48
        return (2*w*s+w*w)/(s+w)**2, w*w/(s+w)**2
    hp, hv = track(pll)
    G = p['k']/(p['J']*s*s+.02*np.sqrt(p['k']*p['J'])*s+p['k'])
    inner = act*kv*s/p['k']*np.exp(-s*33e-6)*track(rotor)[1]*G
    return ((kp+ki/s)*hp+kf*s/knom*hv)*sense*act*G/(1+inner), inner


W = 2*np.pi*np.logspace(-1.5, 4, 700)
SPREAD = (.5, 1., 2.)  # contact stiffness each setting must survive


def stable(L, integrator):
    ph = np.unwrap(np.angle(1+L))
    return abs(ph[-1]-ph[0]-(np.pi/2 if integrator else 0)) < .6


def fastest(p, l, e, ms=2.0, fmax=300.):
    """Setting that rejects disturbances to the highest frequency (at the softest contact), with a
    sensitivity peak <= ms (at least 6 dB and 29 degrees of margin) for half, nominal and double stiffness."""
    best = None
    grid = [f for f in np.geomspace(300, .5, 48) if f <= fmax]
    for pll in l['pll']:
        for share in l['shares']:
            for z in (.5, .8, 1.3, 2.):
                for integ in (.1, .25, .6):
                    for f in grid:
                        g = gains(p, f, share, z, integ)
                        lows, peaks = [], []
                        for m in SPREAD:
                            L, inner = loop(dict(p, k=p['k']*m), l, e, g, p['k'], 1j*W, pll)
                            S = np.abs(1/(1+L))
                            if S.max() > ms or not stable(inner, False) or not stable(L, True): break
                            peaks.append(S.max()); lows.append(W[np.nonzero(S > .707)[0][0]]/2/np.pi)
                            if m == 1.: Ln = L
                        if len(lows) < len(SPREAD):
                            continue
                        if best is None or min(lows) > best['rejects_to_hz_worst']:
                            best = dict(design_hz=float(f), zeta=z, integ=integ, pll=pll, share=share, gains=[float(x) for x in g],
                                        rejects_to_hz=float(lows[1]), rejects_to_hz_worst=float(min(lows)),
                                        Ms=float(max(peaks)), noise_gain=noise_gain(Ln, e, l))
                        break  # faster designs were already refused
    return best


def noise_gain(L, e, l):
    """True force fluctuation per unit of (fresh noise, slow noise rms).

    Reading a fast sensor only once per loop cycle folds all its noise under half the loop rate."""
    T2 = np.abs(L/(1+L))**2
    f = W/2/np.pi; top = min(e['rate'], 1/l['period'])/2; m = f <= top
    fresh = np.sqrt(np.trapezoid(T2[m], f[m])/top)
    if 'band' not in e: return float(fresh), 0.
    top = min(top, np.pi/2*e['band'])
    return float(fresh), float(np.sqrt(np.trapezoid(T2[f <= top], f[f <= top])/top))


# --- 3. time -----------------------------------------------------------------------------------
C = r'''
#include <math.h>
#include <stdint.h>
static uint64_t R; static double u(void){R^=R<<13;R^=R>>7;R^=R<<17;return (R>>11)/9007199254740992.0;}
static double nrm(void){return sqrt(-2*log(u()+1e-300))*cos(6.283185307179586*u());}
/* q: J k fric share kp kf(force rate) kv(rotor speed) ki hold push noise rate delay period wait pll rotor_pll T tpush seed limit slow band loss spread
   out: force every 50 us. Coulomb friction is a stiff bristle, so it can truly stick. */
int run(const double*q,double*out,int n){
 double J=q[0],k=q[1],fr=q[2],sh=q[3],kp=q[4],kf=q[5],kv=q[6],ki=q[7],hold=q[8],push=q[9],ns=q[10],Ts=1/q[11],Ds=q[12],Tc=q[13],Dw=q[14],pll=q[15];
 double tp=q[18],lim=q[20],nslow=q[21],as=1-exp(-6.283185307179586*q[22]*Ts),sl=0; const double dt=1e-6; int loss=(int)q[23]; const int spread=(int)q[24];
 static double at[64],val[64]; int qh=0,qt=0; double last=0;
 R=(uint64_t)q[19]*0x9e3779b97f4a7c15ULL|1; for(int i=0;i<9;i++)u();
 enum{H=1<<18}; static double hist[H];
 double x=hold/k,v=0,Fm=hold,z=0,I=0,xo=0,held=hold,cmd=hold,fs=hold,df_=0,vf=0,cmd_drive=hold; double sig=20*k; 
 long N=(long)(q[17]/dt); double ns_next=0,nc_next=0; for(int i=0;i<H;i++)hist[i]=hold;
 double w=6.283185307179586*pll/2.48,wr=6.283185307179586*q[16]/2.48,xf=0; xf=hold/k; double ac=6283.185307179586*dt; int m=0;
 for(long i=0;i<N;i++){double t=i*dt; xo=t<tp?0:(t<tp+1e-3?-push*(t-tp)/1e-3:-push);
  double F=k*(x-xo); if(F<0||(loss&&t>=tp))F=0; /* loss: the object is gone */ hist[i&(H-1)]=F;
  if(t>=ns_next){ns_next+=Ts; long j=i-(long)(Ds/dt); held=(j<0?hold:hist[j&(H-1)])+ns*nrm(); if(nslow>0){sl+=as*(nrm()*nslow*sqrt((2-as)/as)-sl); held+=sl;}}
  if(t>=nc_next){nc_next+=Tc; double y=held,e;
    {fs+=df_*Tc; double er=y-fs, d=exp(-w*Tc); /* exact critically damped tracker: a crude one is unstable at 1 kHz */ fs+=(1-d*d)*er; df_+=(1-d)*(1-d)*er/Tc; e=hold-fs;}
    I+=ki*e*Tc; if(I>lim)I=lim; if(I<-lim)I=-lim; cmd=hold+kp*e+I-kf*df_;
    double late=spread?(u()<.9?46e-6*(u()-.5):23e-6+357e-6*u()):0, a=t+Dw+20e-6+late; if(a<last)a=last; last=a; at[qt&63]=a; val[qt&63]=cmd; qt++;}
  /* Each command arrives after its own delay: 90% within +-23 us of the middle, 10% up to 380 us late (emulated.json, latency). */
  while(qh!=qt&&at[qh&63]<=t){cmd_drive=val[qh&63];qh++;}
  xf+=vf*dt;{double er=x-xf; xf+=2*wr*er*dt; vf+=wr*wr*er*dt;} double want=cmd_drive-kv*vf; if(want>lim)want=lim; if(want<-lim)want=-lim;
  Fm+=ac*(want-Fm);
  double cf=fr+sh*fabs(F); if(cf>0)z=(z+v*dt)/(1+sig*fabs(v)*dt/cf); /* implicit: the explicit form blew up at runaway speed */ double ff=cf>0?sig*z:0; if(ff>cf)ff=cf; if(ff<-cf)ff=-cf;
  v+=dt*(Fm-F-ff-.02*sqrt(k*J)*v)/J; x+=v*dt;
  if(!isfinite(x))return -1;
  if(i%50==0&&m<n){out[m]=F; out[n+m++]=v;}}
 return m;}
'''


def lib():
    d = BASE/'build/forcesensor'; d.mkdir(parents=True, exist_ok=True)
    src, so = d/'sim.c', d/'sim.so'
    if not so.exists() or not src.exists() or src.read_text() != C:
        src.write_text(C); subprocess.run(['cc', '-O2', '-shared', '-fPIC', '-o', so, src, '-lm'], check=True)
    h = ctypes.CDLL(str(so)); return h.run


def simulate(p, l, e, g, noise=0., slow=0., knom=None, T=.6, tpush=.4, seed=1, friction=True, push=None, pll=None, loss=False):
    """One contact: hold, then a 1 ms push (or the object vanishing) at tpush. noise, slow in force units, rms."""
    kp, kf, kv, ki = g
    q = [p['J'], p['k'], p['fric']*friction, p['share']*friction, kp, kf/(knom or p['k']), kv, ki, p['hold'], p['push'] if push is None else push,
         noise, e['rate'], e['delay'], l['period'], l['wait'], pll or l['pll'][0], 1000., T, tpush, seed, 12*p['hold'], slow, e.get('band', 0), loss, l.get('spread', l['wait'] > 2e-4)]
    n = int(T/50e-6); out = np.zeros(2*n)
    m = lib()((ctypes.c_double*25)(*map(float, q)), out.ctypes.data_as(ctypes.POINTER(ctypes.c_double)), n)
    if m < 0: return None
    speed, out = out[n:], out[:n]
    t = np.arange(n)*50e-6; h = p['hold']; b = out[t >= tpush]-h
    if loss: return dict(speed_50ms=float(speed[np.searchsorted(t, tpush+.05)]), trace=out)
    quiet = out[(t > tpush/2) & (t < tpush)]-h; band = .1*p['k']*abs(p['push'] if push is None else push)
    near = out[(t >= tpush-.2) & (t < tpush)]  # the last 0.2 s before the push
    late = np.nonzero(np.abs(b) > band)[0]
    r = dict(rms=float(np.sqrt(np.mean(quiet**2))/p['unit']), pp=float(np.ptp(near)/p['unit']), peak=float(np.abs(b).max()/p['unit']),
             back_ms=float(late[-1]*.05) if len(late) else 0., late_pp=float(np.ptp(out[-2000:])/p['unit']), trace=out)
    # Torque is clamped, so a bad loop swings instead of overflowing. Unstable = force still swinging by over 10% of the hold.
    r['unstable'] = bool(max(r['pp'], r['late_pp']) > .1*h/p['unit'])
    return r


# Which cell and electronics each loop is judged with.
M16, INA = 'ADS131M02, 16000/s', 'INA818 into drive converter'
CASES = [(pn, ln, cell, INA if 'analog' in ln else M16) for pn, cell in (('finger', 'pad, FSS005 button'), ('arm', 'arm joint, 50 N.m')) for ln in LOOPS] + [
    ('finger', 'inside the drive, analog', 'pad, 500 g cell', INA)] + [
    ('finger', ln, 'pad, 500 g cell', M16) for ln in ('helper, 4 kHz, split damping', 'helper, 2 kHz, split damping', 'bus, 1 kHz same cycle, split damping')] + [
    ('finger', 'helper, 4 kHz, split damping', 'pad, 500 g cell', en) for en in ('ADS131M02, 4000/s', 'ADS1220, 1000/s', 'NAU7802, 320/s', 'HX711, 80/s')]


def units(p, n=12, seed=20261221):
    """Unseen contacts for the final report: stiffness 0.5-2 times, inertia +-30%, friction 0.5-2 times."""
    r = np.random.default_rng(seed)
    return [dict(p, k=p['k']*2**r.uniform(-1, 1), J=p['J']*r.uniform(.7, 1.3), fric=p['fric']*2**r.uniform(-1, 1)) for _ in range(n)]


def rotor_rev_s(pn, v):
    return v*(10/.035 if pn == 'finger' else 9)/2/np.pi


def judge(pn, ln, cell, en, fmax=300.):
    """Pick the setting on three stiffnesses, then run it once on each of 12 unseen contacts."""
    p, l, e = PLANTS[pn], LOOPS[ln], chain(cell, en)
    row = dict(plant=pn, loop=ln, cell=cell, electronics=en)
    r = fastest(p, l, e, fmax=fmax)
    if r is None: return dict(row, result='no setting with the required margin')
    n = [e['white']*p['unit'], e['slow_rms']*p['unit']]
    T = .8 if r['rejects_to_hz_worst'] > 8 else 1.6
    go = lambda u, i, **k: simulate(u, l, e, r['gains'], *n, knom=p['k'], T=T, tpush=T-.4, seed=i+1, pll=r['pll'], **k)
    U = units(p); sims = [go(u, i) for i, u in enumerate(U)]; gone = go(p, 0, loss=True)
    ok = [x for x in sims if x is not None]
    med, worst = (lambda k: float(np.median([x[k] for x in ok] or [np.nan]))), (lambda k: float(max([x[k] for x in ok] or [np.nan])))
    return dict(row, unit=p['name'], **r, units=len(sims), unstable=sum(x is None or x['unstable'] for x in sims),
        noise_linear=float(np.hypot(n[0]*r['noise_gain'][0], n[1]*r['noise_gain'][1])/p['unit']),
        rms=med('rms'), rms_worst=worst('rms'), pp=med('pp'), pp_worst=worst('pp'), peak=med('peak'), rigid_peak=float(np.median([u['k']*u['push']/u['unit'] for u in U])),
        back_ms=med('back_ms'), back_ms_worst=worst('back_ms'),
        lost_contact_rev_s_50ms=None if gone is None else float(rotor_rev_s(pn, gone['speed_50ms'])))


def quiet_enough(cell, limit=.5):
    """The helper slowed down step by step: how fast may it be if the real force must stay within `limit` gf peak to peak?"""
    rows = [judge('finger', 'helper, 4 kHz, split damping', cell, M16, f) for f in (300, 40, 25, 12)]
    keep = ('design_hz', 'share', 'rejects_to_hz', 'rejects_to_hz_worst', 'pp', 'pp_worst', 'unstable')
    return dict(cell=cell, limit=limit, rows=[{k: r[k] for k in keep} for r in rows if 'result' not in r])


def main():
    runs = [judge(*c) for c in CASES]
    out = dict(command='bin/light python3 -B studies/forcesensor/model.py', label='our calculation and simulation',
               lsb_rms=float(LSB), plants=PLANTS, loops=LOOPS, electronics=ELECTRONICS, cells=CELLS, noise=noise_table(),
               errors=[errors(c, e, 100.) for c, e in (('pad, 500 g cell', M16), ('pad, 500 g cell', 'ADS1220, 1000/s'), ('pad, 500 g cell', INA), ('pad, FSS005 button', M16), ('pad, FSS005 button', INA))],
               runs=runs, quiet=[quiet_enough('pad, 500 g cell')])
    (HERE/'model.json').write_text(json.dumps(out, indent=1)+'\n')
    for r in out['noise']: print('%-19s %-28s per sample %9.4f  100 Hz pp %9.4f weakest %9.4f %s room %s' % (r['cell'], r['electronics'], r['per_sample'], 6.6*r['at_100hz'], 6.6*r['at_100hz_weakest_cell'], r['unit'], r['input_room_v']))
    for r in out['errors']: print(r)
    for p, d in PLANTS.items(): print(p, 'bare contact resonance %.1f Hz' % (np.sqrt(d['k']/d['J'])/2/np.pi))
    for r in runs:
        if 'result' in r: print(r['plant'], '|', r['loop'], '|', r['cell'], r['electronics'], '|', r['result'])
        else: print('%-6s %-42s %-18s %-18s f=%5.1f sh%.2f z%.1f i%.2f pll%4d rej=%5.1f/%5.1f rms=%.4f/%.4f pp=%.4f/%.4f peak=%.2f/%.2f back=%.1f/%.1f bad=%d lost=%.1f' % (r['plant'], r['loop'], r['cell'], r['electronics'][:18], r['design_hz'], r['share'], r['zeta'], r['integ'], r['pll'], r['rejects_to_hz'], r['rejects_to_hz_worst'], r['rms'], r['rms_worst'], r['pp'], r['pp_worst'], r['peak'], r['rigid_peak'], r['back_ms'], r['back_ms_worst'], r['unstable'], -1 if r['lost_contact_rev_s_50ms'] is None else r['lost_contact_rev_s_50ms']))
    for q in out['quiet']:
        for r in q['rows']: print(q['cell'], {k: round(v, 3) for k, v in r.items()})


if __name__ == '__main__':
    main()
