"""What a higher gear ratio costs when a leg lands, hits a stop, tracks a move or is pushed. Our simulation.

Two bodies per joint: rotor (seen at the output) and output, joined by a gear spring with play, damping and the
published AK80-9 friction. All cases run side by side in numpy. The controller sees the rotor angle and speed only,
plus a rotor inertia it was told. It runs either inside the drive (every 60 us) or on a computer over a bus (every
500 us), and its answer is always one step late.

  drop    body on a bent leg falls and lands on a rubber foot. The leg carries the project's 17.28 N.m standing load
          at a 0.15 m lever, so the body weighs 11.75 kg. Foot and shank: 0.4 kg at the ground (estimate).
  strike  the project's 0.18 kg.m2 link swings into a stop 0.3 m from the joint.
  track   the project's 80.09 mrad, 68 ms, 100 rad/s2 stroke (docs/rev-c/MOTION.md) under 17.28 N.m of gravity.
  push    3.456 N.m applied for 40 ms while holding still (docs/rev-c/MOTION.md).
"""
import csv, json, sys
from itertools import product
from math import pi, sqrt
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catalog import FRAME, MOTORS, UNITS

G, HOLD, PEAK, JL = 9.81, 17.28, 34.56, .18
ARM, FOOT = .15, .4
BODY = HOLD/(G*ARM)
PAD = {'soft foot': 2e4, 'rubber foot': 6e4, 'hard foot': 3e5}      # N/m, estimates
FRIC = (.4057, .0965)


def joints():
    """Label, rotor inertia at the output, gear stiffness and play. Same project rotor and real rotors."""
    out = []
    for n in (8., 10., 10.75, 12.):
        out.append((f'project rotor {n:g}:1', 3.125e-4*n*n, 1614., .00576))
    for mot in ('M8325s', 'MAD8318', 'RI115-PH', 'RI85-PH'):
        for n in {'M8325s': (8.5, 10.75, 12.), 'MAD8318': (10., 12., 14.), 'RI115-PH': (5.5, 7.5), 'RI85-PH': (15.5, 18.)}[mot]:
            out.append((f'{mot} {n:g}:1', (MOTORS[mot]['j']+1e-5)*n*n, 1614., .00576))
    r3, r4 = [next(u for u in UNITS if u['name'] == k) for k in ('RobStride 03', 'RobStride 04')]
    out += [('RobStride 04, printed inertia', r4['j'], 1614., .00576), ('RobStride 04, 3.4 x printed', r4['j_hi'], 1614., .00576),
            ('RobStride 03, printed inertia', r3['j'], 1614., .00576), ('RobStride 03, measured inertia', r3['j_hi'], 1614., .00576)]
    return out


def gear(phi, th, dphi, dth, k, play, d):
    x = phi-th
    e = np.sign(x)*np.maximum(np.abs(x)-play/2, 0)
    t = k*e + np.where(e != 0, d*(dphi-dth), 0)
    return np.where(t*e > 0, t, 0)                 # teeth push, never pull


def rub(v, load):
    return np.tanh(v/.02)*(FRIC[0]+FRIC[1]*np.abs(load))


def drop(h, pad, jr, k, play, friction=1., T=.25, dt=1e-5, control=True, pad_damp=.25, push=HOLD):
    """Arrays in, peaks out. Leg length change x = body - foot; joint angle = x / ARM, positive lengthens the leg.
    push: motor torque asked for at touchdown. HOLD is a leg already pushing with its standing torque, 0 a relaxed leg whose
    controller still damps. control=False is a motor that does nothing."""
    h, pad, jr, k, play = np.broadcast_arrays(*[np.asarray(a, float) for a in (h, pad, jr, k, play)])
    v0 = -np.sqrt(2*G*h)
    zb, zf, vb, vf = np.zeros_like(h), np.zeros_like(h), v0.copy(), v0.copy()
    phi, om = np.zeros_like(h)+play/2, np.zeros_like(h)      # teeth already touching on the loaded side
    dg = 2*.1*np.sqrt(k*jr)
    dpad = 2*pad_damp*np.sqrt(pad*FOOT)
    K, D = 80., 8.                                     # joint spring and damping of a soft landing law, N.m/rad, N.m.s/rad
    cmd = nxt = np.zeros_like(h)
    fpk, gpk, spike, gfirst, every = 0*h, 0*h, 0*h, 0*h, round(5e-4/dt)
    imp = 0*h
    for s in range(round(T/dt)):
        th, dth = (zb-zf)/ARM, (vb-vf)/ARM
        if s % every == 0:
            cmd, nxt = nxt, np.clip(push - K*phi - D*om, -PEAK, PEAK) if control else 0*h
        tg = gear(phi, th, om, dth, k, play, dg)
        fc = np.where(zf < 0, np.maximum(0, -pad*zf - dpad*vf), 0)
        om += dt*(cmd - tg - friction*rub(om, tg))/jr
        vb += dt*(tg/ARM/BODY - G)
        vf += dt*((fc - tg/ARM)/FOOT - G)
        phi += dt*om; zb += dt*vb; zf += dt*vf
        fpk, gpk = np.maximum(fpk, fc), np.maximum(gpk, np.abs(tg))
        if s*dt < .025:                      # covers the first bounce of the heaviest rotor on the softest foot
            spike, gfirst, imp = np.maximum(spike, fc), np.maximum(gfirst, np.abs(tg)), imp+dt*fc
    return dict(foot_N=fpk, first_peak_N=spike, gear_Nm=gpk, gear_first_Nm=gfirst, impulse_25ms_Ns=imp, travel_rad=-(zb-zf)/ARM)


def spike_bounds(h, pad, jr, push=HOLD/ARM):
    """Hand calculation, no damping: F = P + sqrt(P^2 + v^2 pad m), P the weight of m plus the
    force the motor already pushes with.
    Lowest: m is the foot alone. Highest: rigid gear, where the rotor acts between foot and body like b = J/ARM^2
    and adds b*M/(b+M)."""
    v, b = sqrt(2*G*h), jr/ARM**2
    return tuple(push+m*G+sqrt((push+m*G)**2+v*v*pad*m) for m in (FOOT, FOOT+b*BODY/(b+BODY)))


def strike(w0, pad, jr, k, play, lever=.3, dt=1e-5, T=.06, damp=.0):
    w0, pad, jr, k, play = np.broadcast_arrays(*[np.asarray(a, float) for a in (w0, pad, jr, k, play)])
    kc = pad*lever**2
    th, dth, phi, om = 0*w0, w0.copy(), 0*w0, w0.copy()
    dg = 2*.1*np.sqrt(k*jr)
    fpk, gpk = 0*w0, 0*w0
    for s in range(round(T/dt)):
        tg = gear(phi, th, om, dth, k, play, dg)
        tc = np.where(th > 0, np.maximum(0, kc*th + damp*dth), 0)
        om -= dt*(tg + rub(om, tg))/jr
        dth += dt*(tg - tc)/JL
        th += dt*dth; phi += dt*om
        fpk, gpk = np.maximum(fpk, tc/lever), np.maximum(gpk, np.abs(tg))
    return dict(force_N=fpk, gear_Nm=gpk)


def stroke(t, a=.08009, T=.068):
    s = np.clip(t/T, 0, 1)
    return (a*(10*s**3-15*s**4+6*s**5), a/T*(30*s**2-60*s**3+30*s**4), a/T**2*(60*s-180*s**2+120*s**3))


def plant(jr, k, dg):
    P = np.polynomial.polynomial
    c = [k, dg]
    a, b = P.polyadd([0, 0, jr], c), P.polyadd([0, 0, JL], c)
    return b, P.polysub(P.polymul(a, b), P.polymul(c, c))


def loop_ok(fn, jr, k, dg, step):
    """Linear check without play or friction: closed loop stable (Pade delay of 1.5 steps) and worst sensitivity below 2."""
    P = np.polynomial.polynomial
    T, (Kp, Kd) = 1.5*step, gains(fn, jr)
    n, d = plant(jr, k, dg)
    pade = [120, -60*T, 12*T**2, -T**3], [120, 60*T, 12*T**2, T**3]
    if P.polyroots(P.polyadd(P.polymul(d, pade[1]), P.polymul(P.polymul(n, [Kp, Kd]), pade[0]))).real.max() > -1e-3:
        return False
    s = 1j*np.logspace(0, 5, 3000)
    return np.max(1/np.abs(1+P.polyval(s, n)/P.polyval(s, d)*(Kp+Kd*s)*np.exp(-s*T))) < 2


def best_fn(jr, k, step):
    """Highest stiffness, as Hz, for which every lower one also passes."""
    dg, top = 2*.05*sqrt(k*jr*JL/(jr+JL)), 0.
    for fn in np.arange(1., 60.1, .5):
        if not loop_ok(fn, jr, k, dg, step):
            break
        top = fn
    return top


def gains(fn, jr):
    return (jr+JL)*(2*pi*fn)**2, 1.8*(jr+JL)*2*pi*fn


def servo(fn, jr, k, play, load=HOLD, told=1., rubbed=1., push=0., move=True, step=5e-4, dt=2e-5, T=.3):
    """One joint per array element. told: rotor inertia the controller believes / true. rubbed: true friction scale."""
    fn, jr, k, play, told, rubbed = np.broadcast_arrays(*[np.asarray(a, float) for a in (fn, jr, k, play, told, rubbed)])
    dg = 2*.05*np.sqrt(k*jr*JL/(jr+JL))
    Kp, Kd = gains(fn, jr)
    th, dth = np.zeros_like(fn), np.zeros_like(fn)
    phi, om = th+load/k+play/2*(load > 0), np.zeros_like(fn)
    off = load/k+play/2*(load > 0)                     # the controller zeroes itself at rest under load
    cmd = nxt = np.full_like(fn, load)
    e2, epk, nn, clip, every = 0*fn, 0*fn, 0, 0*fn, round(step/dt)
    f0, fl = FRIC
    cap = 1.1*((HOLD+JL*100)*(1+fl)+f0+jr*100)          # front.py sizes every joint for this lift; 10 % spare
    for s in range(round(T/dt)):
        t = s*dt
        if s % every == 0:
            r, dr, ddr = stroke(t-.02) if move else (0., 0., 0.)
            if move and t > .02+.068+.025:
                a, b, c = stroke(t-.113); r, dr, ddr = .08009-a, -b, -c
            want = load + (JL+jr*told)*ddr + Kp*(r-(phi-off)) + Kd*(dr-om)
            if move and dr:
                want = want + np.sign(dr)*(f0+fl*abs(load))     # friction help from the published fit
            cmd, nxt = nxt, np.clip(want, -cap, cap)
            clip += np.abs(want) > cap
        ext = push if .05 <= t < .09 else 0.
        tg = gear(phi, th, om, dth, k, play, dg)
        om += dt*(cmd - tg - rubbed*rub(om, tg))/jr
        dth += dt*(tg - load - ext)/JL
        th += dt*dth; phi += dt*om
        r = stroke(t-.02)[0] if move and t <= .113 else (.08009-stroke(t-.113)[0] if move else 0.)
        if t > .02:
            e = th-r
            e2 += e*e; nn += 1
            epk = np.maximum(epk, np.abs(e))
    return dict(rms_mrad=1e3*np.sqrt(e2/nn), peak_mrad=1e3*epk, clipped_ms=clip*step*1e3)


def main():
    J = joints()
    names = [j[0] for j in J]
    jr, k, play = (np.array([j[i] for j in J]) for i in (1, 2, 3))
    rows = []
    for (pn, pad), h, push in product(PAD.items(), (.02, .05, .10), (HOLD, 0., None)):
        for stiff in (1614., 21762.):
            r = drop(h, pad, jr, stiff, play, push=push or 0., control=push is not None)
            for i, nm in enumerate(names):
                lo, hi = spike_bounds(h, pad, jr[i], push=(push or 0.)/ARM)
                rows.append(dict(test='drop', leg='pushing' if push else 'relaxed' if push == 0 else 'motor off', joint=nm, inertia=round(jr[i], 5), pad=pn, drop_m=h, gear_stiffness=stiff, foot_spike_N=round(r['first_peak_N'][i], 1),
                                 gear_peak_Nm=round(r['gear_first_Nm'][i], 1), hand_low_N=round(lo, 1), hand_high_N=round(hi, 1), travel_rad=round(r['travel_rad'][i], 3)))
    for w in (4., 12.):
        for stiff in (1614., 21762.):
            r = strike(w, 6e4, jr, stiff, play)
            for i, nm in enumerate(names):
                rows.append(dict(test='strike', leg='', joint=nm, inertia=round(jr[i], 5), pad='rubber foot', drop_m=w, gear_stiffness=stiff, foot_spike_N=round(r['force_N'][i], 1), gear_peak_Nm=round(r['gear_Nm'][i], 1),
                                 hand_low_N=round(w*.3*sqrt(6e4*JL/.09), 1), hand_high_N=round(w*.3*sqrt(6e4*(JL+jr[i])/.09), 1), travel_rad=''))
    with open(HERE/'landing.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, rows[0], lineterminator='\n'); wr.writeheader(); wr.writerows(rows)
    track = []
    for where, step in (('in the drive', 6e-5), ('over a bus', 5e-4)):
        for stiff in (1614., 8594., 21762.):
            top = np.array([best_fn(a, stiff, step) for a in jr])
            use = np.clip(top, 1., 12.)                        # 12 Hz is the project's own setting
            a = servo(use, jr, stiff, play, step=step)
            b = servo(use, jr, stiff, play, told=.6, rubbed=1.5, step=step)     # wrong inertia and friction
            u = servo(use, jr, stiff, 0*play, load=0., step=step)
            p = servo(use, jr, stiff, play, push=3.456, move=False, step=step)
            for i, nm in enumerate(names):
                track.append(dict(joint=nm, inertia=round(jr[i], 5), loop=where, gear_stiffness=stiff, highest_stable_Hz=float(top[i]), used_Hz=float(use[i]),
                                  unloaded_rms=round(u['rms_mrad'][i], 3), loaded_rms=round(a['rms_mrad'][i], 3), loaded_peak=round(a['peak_mrad'][i], 3),
                                  wrong_model_rms=round(b['rms_mrad'][i], 3), clipped_ms=round(float(a['clipped_ms'][i]), 2), push_peak=round(p['peak_mrad'][i], 3)))
    with open(HERE/'tracking.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, track[0], lineterminator='\n'); wr.writeheader(); wr.writerows(track)
    print(len(rows), len(track))


if __name__ == '__main__':
    main()
