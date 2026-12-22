"""Hand calculations: current noise -> fingertip force, zero drift, rounding, heat, range, ripple. SPDX-License-Identifier: MIT"""
import math
import numpy as np

ARM, KW = .035, 2500.; LSB = 3.3 / 4096


def newton_per_amp(kt, N): return kt * N / ARM


def contact(kt=.02, N=10, Jm=5e-7, Jl=5e-5, dgain=1., kp=0., ki=0., lag=0., K=1614.):
    """|force / current| over frequency, N/A, for a tip on a 2,500 N/m object. Damping as in studies/tasks: 0.6 of critical times dgain."""
    k = KW * ARM**2; k = 1 / (1 / k + 1 / K) if N > 1 else k; J = Jl + Jm * N * N; D = 2 * .6 * math.sqrt(KW * ARM**2 * J) * dgain * math.sqrt(1 + kp)
    f = np.logspace(-1, 4, 8000); s = 2j * np.pi * f
    return f, kt * N * np.abs(k / ARM / (J * s**2 + D * s + k * (1 + (kp + ki / s) * np.exp(-s * lag))))


def force_noise(white_a, fs, **kw):
    """RMS force from an independent error of `white_a` amperes RMS on each of three phase readings, fs readings a second."""
    f, h = contact(**kw); dens = white_a * math.sqrt(2 / 3) * math.sqrt(2 / fs); return dens * math.sqrt(np.trapezoid(h**2, f))


def slow_noise(rms, fc=100., **kw):
    """RMS force from true current that wanders by `rms` with a one-pole limit at fc."""
    f, h = contact(**kw); s = rms**2 * 2 / (math.pi * fc) / (1 + (f / fc)**2); return math.sqrt(np.trapezoid(s * h**2, f))


def code(shunt, gain): return LSB / (shunt * gain)                       # A per code, 12 bits over 3.3 V
def span(shunt, gain): return (1.65 - .25) / (shunt * gain)              # A each way. DRV8323 output is linear to 0.25 V from each rail: SLVSDJ3D p.17
def drift(shunt, uv=10.): return uv * 1e-6 / shunt                       # A/K. DRV8323 typical 10 uV/C: SLVSDJ3D p.17. No maximum given
def trip(shunt, volts=.25): return volts / shunt                         # A, lowest sense trip level: SLVSDJ3D p.18
def heat(shunt, peak): return 1.5 * peak**2 * shunt * .5                 # W in three low-side shunts, each carrying its phase half the time
def ripple(v, l, fs, duty=.1): return v * duty * (1 - duty) / (l * fs) / math.sqrt(12)   # A RMS in one winding, rough
def usable(gain, pwm=30000): return 1 - 4 * {5: .75e-6, 10: 1e-6, 20: 1.5e-6, 40: 2.5e-6}[gain] * pwm    # share of the supply moteus can use: vendor/moteus/fw/drv8323.h:58, bldc_servo_control.h:171-173
def short_volts(shunt, volts=24., henry=1e-6, delay=4e-6): return shunt * volts / henry * delay           # V across one resistor before the 4 us trip delay ends, short with `henry` of wire. 4 us: SLVSDJ3D p.12-18 table, drv8323.h:306
