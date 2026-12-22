#!/usr/bin/env python3
"""Discrete-time hand analysis of the two current loops (reimplementation, not vendor code)."""
import cmath, math
MOTORS = {  # R ohm, L henry, bus V, pole pairs
 'ref': (0.047, 22e-6, 24.0, 14),     # named in the task
 'H':   (0.039, 16e-6, 48.0, None),   # revb/profiles.json at e77d0b55 (synthetic fixture)
 'P':   (0.35, 900e-6, 24.0, None)}
def moteus(R, L, bw): w = 2*math.pi*bw; return w*L, w*R, R        # kp, ki, resistance feedforward
def vesc(R, L, tc):   return L/tc, R/tc, 0.0
def G(z, R, L, T, D, we=0.0):
    """sampled plant from commanded voltage to current; D=0.5 or 1 period before the new voltage starts.
    we: electrical rad/s, seen in the rotating frame (voltage is not advanced for the delay)."""
    a = math.exp(-R*T/L); rot = cmath.exp(-1j*we*T); h = math.exp(-R*T/2/L)
    if D == 1: b0, b1 = 0.0, (1-a)/R
    else:      b0, b1 = (1-h)/R, (h-a)/R
    # stationary frame: i+ = a i + b0 u + b1 u-   ; rotating frame multiplies by e^-jwT, old u by another
    return (b0*rot + b1*rot*rot/z)/(z - a*rot)
def C(z, kp, ki, T): return kp + ki*T*z/(z-1)
def zz(f, T): return cmath.exp(2j*math.pi*f*T)
def Lp(f, R, L, T, D, kp, ki, we=0): z = zz(f, T); return C(z, kp, ki, T)*G(z, R, L, T, D, we)
def H(f, R, L, T, D, kp, ki, ff): z = zz(f, T); c = C(z, kp, ki, T); g = G(z, R, L, T, D); return (c+ff)*g/(1+c*g)
def grid(T, n=6000): return [10**(0 + (math.log10(0.4999/T))*k/n) for k in range(n+1)]
def root(fn, fs):
    """first downward crossing of fn through 0"""
    for a, b in zip(fs, fs[1:]):
        if fn(a) > 0 >= fn(b):
            for _ in range(60):
                m = (a*b)**.5
                if fn(m) > 0: a = m
                else: b = m
            return a
    return None
def metrics(R, L, T, D, kp, ki, ff):
    fs = grid(T)
    fc = root(lambda f: abs(Lp(f, R, L, T, D, kp, ki))-1, fs)
    pm = 180 + math.degrees(cmath.phase(Lp(fc, R, L, T, D, kp, ki))) if fc else None
    bw = root(lambda f: abs(H(f, R, L, T, D, kp, ki, ff))-2**-.5, fs)
    bw0 = root(lambda f: abs(H(f, R, L, T, D, kp, ki, 0))-2**-.5, fs)
    pk = max(abs(H(f, R, L, T, D, kp, ki, ff)) for f in fs)
    return dict(kp=kp, ki=ki, crossover_hz=fc, phase_margin_deg=pm, bw_cmd_hz=bw, bw_no_ff_hz=bw0, peak=pk)
def pm_at_speed(R, L, T, D, kp, ki, fe):
    """smallest angle distance from -1 over every |L|=1 crossing, both signs of frequency, at electrical speed fe"""
    we = 2*math.pi*fe; out = []
    for s in (1, -1):
        fs = [s*f for f in grid(T)]; v = [Lp(f, R, L, T, D, kp, ki, we) for f in fs]
        out += [180 - abs(math.degrees(cmath.phase(b))) for a, b in zip(v, v[1:]) if (abs(a) > 1) != (abs(b) > 1)]
    return min(out)
def spectral_radius(R, L, T, D, kp, ki, fe=0.0):
    """largest closed-loop eigenvalue; below 1 is stable.  States: current, previous voltage, integrator."""
    import numpy as np
    rot = cmath.exp(-2j*math.pi*fe*T); a = math.exp(-R*T/L); h = math.exp(-R*T/2/L)
    b0, b1 = (0, (1-a)/R) if D == 1 else ((1-h)/R, (h-a)/R)
    q = kp + ki*T                                     # u = -(kp+ki T) i + s ;  s+ = s - ki T i
    A = np.array([[a*rot - b0*rot*q, b1*rot*rot, b0*rot], [-q, 0, 1], [-ki*T, 0, 1]], complex)
    return float(max(abs(np.linalg.eigvals(A))))
