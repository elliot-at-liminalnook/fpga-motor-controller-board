#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Characterise the real VESC firmware on our simulated motor.

    independent/commercial/bin/light python3 independent/commercial/adapters/vesc/characterise.py [case ...]

Each case runs in a fresh process (the firmware holds one motor in file-scope state).
Writes results.json next to this file when all cases are run. Every number here is
"vendor code executed" for the controller on "our simulation" for the motor."""
import json, math, subprocess, sys, time
import numpy as np
from vesc import *

E = 2 * math.pi


def model_step(bw, ts, latch, r, l, a0, a1, vbus, tend=0.03):
    """Hand calculation: the same PI law written out for an R-L load. Sample every ts,
    voltage changes `latch` later. Returns t and i on a 1 us grid."""
    wc = E * bw; kp, ki = l * wc, r * wc; vmax = vbus / math.sqrt(3) * 0.95
    dt = 1e-6; n = round(tend / dt); i = a0; v = r * a0; integ = r * a0; out = np.empty(n); pend = []
    ks = 0
    for k in range(n):
        t = k * dt
        if t >= ks * ts - 1e-12:
            e = a1 - i; integ += e * ki * ts; integ = min(max(integ, -vmax), vmax)
            pend.append((t + latch, min(max(integ + e * kp, -vmax), vmax))); ks += 1
        while pend and pend[0][0] <= t + 1e-12:
            v = pend.pop(0)[1]
        i += dt * (v - r * i) / l; out[k] = i
    return np.arange(n) * dt, out


def t63(t, q):
    k = int(np.argmax(q > 0.632)); return float(t[k - 1] + (0.632 - q[k - 1]) / (q[k] - q[k - 1]) * (t[k] - t[k - 1]))


def step_case(bw=0.0, sample_mode=0, f_zv=0.0, dead=1):
    r = Rig(locked=1, noise_lsb=0, options=dict(sample_mode=sample_mode, f_zv=f_zv))
    if not dead: r.set(dead_s=0)
    r.L.rig_set(0.05, 0.0); r.init(current_bw_hz=bw)
    bwx = bw or 1000 / E
    r.hold(CURRENT, .06, iq_a=2.0); r.log(9000, 1); r.hold(CURRENT, .03, iq_a=10.0); g = r.logged()
    t = g["t"] - g["t"][0]; q = (g["iq"] - g["iq"][0]) / 8
    h = 0.5 / r.b.pwm_hz; ts = h if sample_mode == 1 else 2 * h
    tm, im = model_step(bwx, ts, h, r.p.r, r.p.l, 2.0, 10.0, r.p.vbus)
    qm = (im - 2) / 8
    return dict(bw_hz=bwx, sample_mode=sample_mode, f_zv=r.get("f_zv"), control_hz=1 / ts, t63_us=t63(t, q) * 1e6,
                model_t63_us=t63(tm, qm) * 1e6, overshoot=float(q.max() - 1), model_overshoot=float(qm.max() - 1),
                kp=r.get("kp"), ki=r.get("ki"))


def freq_case(bw=0.0, sample_mode=0, f_zv=0.0):
    """-3 dB point of true iq for a 2 A sine command around 6 A, commands refreshed every zero vector."""
    r = Rig(locked=1, noise_lsb=0, options=dict(sample_mode=sample_mode, f_zv=f_zv)); r.L.rig_set(0.05, 0.0)
    r.init(current_bw_hz=bw); h = 0.5 / r.b.pwm_hz; bwx = bw or 1000 / E; out = []
    for f in bwx * np.array([.25, .5, .75, 1, 1.25, 1.5, 2, 3]):
        n = round(1 / f / h); f = 1 / (n * h); c = max(4, round(0.004 * f))
        for k in range(max(n * 3, 60)):
            r.cmd(CURRENT, iq_a=6 + 2 * math.sin(E * k / n)); r.run(h)
        z = 0
        for k in range(n * c):
            r.cmd(CURRENT, iq_a=6 + 2 * math.sin(E * k / n)); z += r.state()["iq"] * np.exp(-1j * E * k / n); r.run(h)
        out.append((f, abs(2 * z / (n * c)) / 2))
    f, m = map(np.array, zip(*out)); k = int(np.argmax(m < 0.7071)); f3 = None
    if m[k] < .7071 and k: f3 = float(np.interp(0.7071, [m[k], m[k - 1]], [f[k], f[k - 1]]))
    return dict(bw_hz=bwx, sample_mode=sample_mode, f3db_hz=f3, peak_gain=float(m.max()), points=[(float(a), float(b)) for a, b in out])


def board_case(board="vesc"):
    r = Rig(board); return dict(lsb_ma=1e3 * r.lsb_a, dead_ns=1e9 * r.b.deadtime_s, pwm_hz=r.b.pwm_hz, vbus_scale=r.b.vbus_scale, gain=r.b.csa_gain, shunt=r.b.shunt_ohm)


def rates_case():
    """Which loop rates can the user select? Values after the vendor's own limit clamp."""
    out = []
    for mode in (0, 1, 2):
        for f in (15000, 30000, 60000, 90000):
            out.append(run("clamp_one", sample_mode=mode, f_zv=f))
    return out


def clamp_one(sample_mode, f_zv):
    r = Rig(locked=1, options=dict(sample_mode=sample_mode, f_zv=f_zv))
    try:
        r.init(); ok = 0
    except RuntimeError as e:
        ok = str(e)
    f = r.get("f_zv"); return dict(sample_mode=sample_mode, asked=f_zv, got=f, pwm_hz=f / 2, control_hz=f if sample_mode == 1 else f / 2, init=ok)


def low_case(board="vesc", cc_min=-1.0, dead_ns=None, noise=0.7, amps=(0, .005, .05, .1, .5, 2.0), angles=6, bw=0.0, dither=1, load=0):
    """Mean true iq for small commands, rotor held at several electrical angles."""
    r = Rig(board, locked=1, noise_lsb=noise, options=dict(cc_min_current=cc_min, sample_mode=0))
    if dead_ns is not None: r.set(dead_s=dead_ns * 1e-9)
    r.init(current_bw_hz=bw, i_max_a=20); res = []
    for a in amps:
        e = []; rp = []; on = []
        for k in range(angles):
            r.L.rig_set(E * (k + .37) / angles / r.p.pp, 0.0)
            r.cmd(STOP); r.run(.01); r.hold(CURRENT, .08, iq_a=a); r.avg(); r.log(4000, 1)
            r.hold(CURRENT, .12, iq_a=a); m = r.avg(); g = r.logged()
            e.append(m["iq"] - a); rp.append(float(np.std(g["iq"]))); on.append(float(np.mean(g["enable"])))
        res.append(dict(cmd_a=a, mean_err_ma=1e3 * float(np.mean(e)), worst_err_ma=1e3 * float(np.max(np.abs(e))),
                        rms_ripple_ma=1e3 * float(np.mean(rp)), bridge_on=float(np.mean(on))))
    return dict(board=board, lsb_ma=r.lsb_a * 1e3, cc_min=r.get("cc_min_current"), dead_ns=r.p.dead_s * 1e9, noise_lsb=noise, bw_hz=bw or 1000 / E, rows=res)


def increments_case(board="vesc", inc=0.005, n=9, base=1.0, noise=0.7, cc_min=0.0, bw=0.0):
    """Staircase of small current increments; does the true mean current follow each one?"""
    r = Rig(board, locked=1, noise_lsb=noise, options=dict(cc_min_current=cc_min)); r.L.rig_set(0.071, 0.0)
    r.init(current_bw_hz=bw); r.hold(CURRENT, .1, iq_a=base); y = []
    for k in range(n):
        r.hold(CURRENT, .04, iq_a=base + k * inc); r.avg(); r.hold(CURRENT, .4, iq_a=base + k * inc); y.append(r.avg()["iq"])
    y = np.array(y); x = np.arange(n) * inc; d = np.diff(y)
    return dict(board=board, inc_ma=inc * 1e3, base_a=base, lsb_ma=r.lsb_a * 1e3, noise_lsb=noise, slope=float(np.polyfit(x, y, 1)[0]),
                offset_ma=float(1e3 * (y - x - base).mean()), step_mean_ma=float(1e3 * d.mean()), step_min_ma=float(1e3 * d.min()),
                step_max_ma=float(1e3 * d.max()), monotonic=bool((d > 0).all()))


def stiffness_case(kp=20.0, kd=.06, pid=10000, j=5e-5, bw=0.0, load=.1):
    """Position hold on a free rotor of inertia j: stiffness under load, and residual motion."""
    r = Rig(enc_cpr=1 << 21, j=j, options=dict(pid_rate_hz=pid, cc_min_current=0)); r.init(kp_nm_rad=kp, kd_nm_s_rad=kd, i_max_a=60, current_bw_hz=bw)
    r.hold(POSITION, .6, pos_rad=.3); r.avg(); r.hold(POSITION, .2, pos_rad=.3); a = r.avg(); r.set(load=load)
    r.hold(POSITION, .6, pos_rad=.3); r.avg(); r.log(9000, 1); r.hold(POSITION, .2, pos_rad=.3); b = r.avg(); pp = float(np.ptp(r.logged()["th"][:6000]))
    return dict(kp=kp, kd=kd, pid_hz=pid, j=j, bw_hz=bw or 1000 / E, stiffness=load / (a["th"] - b["th"]), wobble_mrad=1e3 * pp, stable=pp < 2e-3)


def stiffness_grid():
    return [run("stiffness_case", kp=k, kd=d, pid=p, j=j, bw=bw) for j in (5e-5, 3e-4) for bw in (0, 1000) for p in (1000, 10000)
            for k, d in ((1, .02), (5, .03), (20, .06), (50, .1), (50, .25), (100, .3))]


def overcurrent_case(cmd=12.0, limit=8.0):
    """abs current limit below the command: fault, coast, automatic restart after 500 ms."""
    r = Rig(locked=1, options=dict(abs_current_max=limit)); r.L.rig_set(0.05, 0.0); r.init(current_bw_hz=0)
    r.log(200000, 1); r.hold(CURRENT, 1.2, iq_a=cmd); g = r.logged()
    amp = np.hypot(g["id"], g["iq"]); t = g["t"] - g["t"][0]; k = int(np.argmax(amp > limit)); off = int(np.argmax((g["enable"] == 0) & (t > t[k]) & (amp > .1)))
    en = g["enable"]; rise = np.flatnonzero((en[1:] == 1) & (en[:-1] == 0)); fall = np.flatnonzero((en[1:] == 0) & (en[:-1] == 1))
    return dict(limit_a=limit, peak_a=float(amp.max()), cross_to_off_us=float(1e6 * (t[off] - t[k])), fault=r.get("last_fault"),
                faults=r.get("fault_count"), off_for_ms=float(1e3 * (t[rise[1]] - t[fall[0]])) if len(rise) > 1 else None,
                restarts=int(len(rise)) - 1, stop_ms=r.get("fault_stop_ms"))


def overvoltage_case(v=57.5):
    r = Rig(vbus=48.0); r.set(k_hold=.5, d_hold=.005); r.init(); r.hold(CURRENT, .3, iq_a=2.0)
    r.log(4000, 1); r.set(vbus=v); r.hold(CURRENT, .02, iq_a=2.0); g = r.logged(); t = g["t"] - g["t"][0]
    off = np.flatnonzero(g["enable"] == 0); lim = r.get("max_vin")
    # hand calculation from mc_interface.c: excess volts summed once per control interrupt, trip above 5 % of the limit
    n = math.ceil(0.05 * lim / (v - lim)) if v > lim else None
    return dict(v=v, limit=lim, trip_us=float(1e6 * t[off[0]]) if len(off) else None, samples_expected=n, fault=r.get("last_fault"))


def encoder_case(speed=20.0, iq=5.0):
    """Encoder frames start failing their CRC while an outside machine turns the rotor."""
    r = Rig(locked=2, spin_rad_s=speed); r.init(); r.hold(CURRENT, .3, iq_a=iq); r.avg(); r.hold(CURRENT, .05, iq_a=iq); a = r.avg()
    r.set(enc_ok=0); r.log(100000, 1); r.hold(CURRENT, 1.5, iq_a=iq); g = r.logged(); t = g["t"] - g["t"][0]
    off = int(np.argmax(g["enable"] == 0)); en = g["enable"]
    return dict(torque_before=a["T"], trip_ms=float(1e3 * t[off]), expected_ms=-1e3 * math.log(.95),
                torque_min=float(g["T"][:off].min()), torque_max=float(g["T"][:off].max()), angle_lost_elec_deg=math.degrees(speed * r.p.pp * t[off]),
                fault=r.get("last_fault"), faults=r.get("fault_count"), on_after=float(en[off:].mean()))


def timeout_case(watchdog=0.1, iq=3.0, brake=0.0):
    r = Rig(options=dict(timeout_brake_a=brake)); r.set(b=.002); r.init(watchdog_s=watchdog); r.hold(CURRENT, .3, iq_a=iq)
    r.cmd(CURRENT, iq_a=iq); r.log(300000, 1); r.run(watchdog + .3); g = r.logged(); t = g["t"] - g["t"][0]
    off = int(np.argmax(np.abs(g["iq"]) < .3 * iq)); w0 = g["w"][0]
    n = r.tele().note.decode(); r.cmd(CURRENT, iq_a=iq); r.run(.05)
    return dict(watchdog_ms=1e3 * watchdog, torque_gone_ms=float(1e3 * t[off]), bridge_off=float(g["enable"][-1]), note=n,
                speed_before=float(w0), speed_after=float(g["w"][-1]), fault=r.get("fault"), recovers=abs(r.avg()["iq"]) > 0 and r.state()["iq"] > .5 * iq)


def drv_case():
    r = Rig(locked=1); r.init(); r.hold(CURRENT, .1, iq_a=5.0); r.log(3000, 1); r.set(drv_fault=1); r.hold(CURRENT, .02, iq_a=5.0)
    g = r.logged(); off = int(np.argmax(g["enable"] == 0)); return dict(trip_us=float(1e6 * (g["t"][off] - g["t"][0])), fault=r.get("last_fault"))


def start_case(iq=.005, bw=0.0, noise=.7):
    """With the 50 mA cut-off removed: how long before a small command makes current?"""
    r = Rig(locked=1, noise_lsb=noise, options=dict(cc_min_current=0)); r.L.rig_set(.13, 0); r.init(current_bw_hz=bw)
    r.log(100000, 1); r.hold(CURRENT, 3., iq_a=iq); g = r.logged(); m = np.convolve(g["iq"], np.ones(300) / 300, "same")
    # hand: the integrator must climb over the dead-time voltage of two conducting legs
    v = r.p.dead_s * r.p.vbus * r.b.pwm_hz * 2 / math.sqrt(3)
    k = int(np.argmax(m > .5 * iq)); return dict(iq=iq, bw_hz=bw or 1000 / E, dead_v=v, seconds=float(g["t"][k] - g["t"][0]) if m.max() > .5 * iq else None,
                                                 hand_s=v / (r.get("ki") * iq), final_a=float(g["iq"][-30000:].mean()))


def temp_case(t=95.0):
    r = Rig(locked=1, temp_fet=t); r.init(); r.hold(CURRENT, 1.0, iq_a=15.0); r.avg(); r.hold(CURRENT, .1, iq_a=15.0)
    s, e = 85 - .15 * (85 - 25), 100 - .15 * (100 - 25)     # vendor rule, mc_interface.c "temp_fet_accel_start"
    return dict(temp_fet=r.get("temp_fet"), hand_limit=20 * min(1, max(0, (e - t) / (e - s))), limit_now=r.get("lo_current_max"), iq=r.avg()["iq"], fault=r.get("fault"))


def modes_case():
    out = {}
    for n, m in dict(STOP=STOP, CURRENT=CURRENT, TORQUE=TORQUE, POSITION=POSITION, IMPEDANCE=IMPEDANCE, VELOCITY=VELOCITY).items():
        out[n] = run("mode_one", m=m)
    out["CURRENT with id"] = run("mode_one", m=CURRENT, id_a=1.0); return out


def mode_one(m, id_a=0.0):
    r = Rig(); r.init(kp_nm_rad=1, kd_nm_s_rad=.01); return r.cmd(m, id_a=id_a)


def catch_case(speed=150.0, iq=2.0, bw=0.0):
    """Switch on into a motor already turning; our motor supplies true divider readings here."""
    r = Rig(locked=2, spin_rad_s=speed, vbus=48.0); r.init(current_bw_hz=bw); r.run(.05); r.log(9000, 1)
    r.hold(CURRENT, .1, iq_a=iq); g = r.logged(); a = np.hypot(g["id"], g["iq"])
    return dict(speed=speed, emf_v=speed * r.p.pp * r.p.flux, peak_a=float(a.max()), no_preload_peak_a=speed * r.p.pp * r.p.flux / r.p.r, fault=r.get("last_fault"))


def frames_case():
    """All four combinations of encoder direction and exchanged motor leads."""
    out = []
    for sw in (0, 1):
        for sg in (1, -1):
            out.append(run("frame_one", sw=sw, sg=sg))
    return out


def frame_one(sw, sg):
    r = Rig(phase_swap=sw, enc_sign=sg, enc_zero_rad=1.3); r.init(kp_nm_rad=2.0, kd_nm_s_rad=.02)
    r.set(k_hold=.5, d_hold=.005); r.hold(CURRENT, .4, iq_a=1.0); r.avg(); r.hold(CURRENT, .1, iq_a=1.0); a = r.avg(); r.set(k_hold=0, d_hold=0)
    r.hold(POSITION, .6, pos_rad=.4); r.avg(); r.hold(POSITION, .1, pos_rad=.4); p = r.avg()["th"] + sg * 1.3
    r.hold(VELOCITY, 1.0, vel_rad_s=250.0); return dict(swap=sw, sign=sg, iq=a["iq"], torque=a["T"], pos=p, vel=r.state()["w"])


def detect_case(name, a=0.0, b=0.0, r_=.05, l_=20e-6, flux=.005, dead=1, sign=1, swap=0, tc=.003):
    """The vendor's own commissioning, starting from a wrong configuration."""
    r = Rig(enc_zero_rad=.9, off_code=(2030.3, 2061.7, 2049.2), r=r_, l=l_, flux=flux, tc=tc, enc_sign=sign, phase_swap=swap)
    if not dead: r.set(dead_s=0)
    assert r.boot_on_rig(r_ohm=.4 * r_, l_h=.4 * l_, flux_wb=.6 * flux, kt_nm_a=.05, i_max_a=60) == 0
    v, t = r.job(name, a, b)
    z = (-(-r.p.pp * sign * .9) * (-1 if swap else 1)) * 180 / math.pi % 360
    return dict(name=name, result=v, seconds=t, true=dict(r=r_, l=l_, flux=flux, pp=r.p.pp, vesc_offset_deg=z, inverted=int(sign * (-1 if swap else 1) < 0)),
                offsets=[r.get(f"off{i}") for i in range(3)], true_offsets=list(r.p.off_code), fault=r.get("last_fault"), null_stores=r.get("null_stores"))


CASES = {
    "step_default": ("step_case", {}), "step_500": ("step_case", dict(bw=500)), "step_1000": ("step_case", dict(bw=1000)),
    "step_1000_v0v7": ("step_case", dict(bw=1000, sample_mode=1)), "step_2000": ("step_case", dict(bw=2000)),
    "step_2000_v0v7": ("step_case", dict(bw=2000, sample_mode=1)), "step_2000_60k": ("step_case", dict(bw=2000, f_zv=60000)),
    "step_3000_60k": ("step_case", dict(bw=3000, f_zv=60000)),
    "freq_default": ("freq_case", {}), "freq_1000": ("freq_case", dict(bw=1000)), "freq_2000_60k": ("freq_case", dict(bw=2000, f_zv=60000)),
    "board": ("board_case", {}), "board_edu": ("board_case", dict(board="vesc_edu")), "rates": ("rates_case", {}),
    "low_default": ("low_case", {}), "low_ccmin0": ("low_case", dict(cc_min=0)), "low_ccmin0_no_dead": ("low_case", dict(cc_min=0, dead_ns=0)),
    "low_ccmin0_quiet": ("low_case", dict(cc_min=0, noise=0)), "low_ccmin0_1k": ("low_case", dict(cc_min=0, bw=1000)),
    "low_edu": ("low_case", dict(board="vesc_edu", cc_min=0)),
    "inc_5ma": ("increments_case", {}), "inc_5ma_quiet": ("increments_case", dict(noise=0)), "inc_50ma": ("increments_case", dict(inc=.05)),
    "inc_5ma_zero": ("increments_case", dict(base=0.0)), "inc_50ma_zero": ("increments_case", dict(base=0.0, inc=.05)),
    "inc_5ma_edu": ("increments_case", dict(board="vesc_edu")), "inc_50ma_quiet": ("increments_case", dict(inc=.05, noise=0)),
    "stiffness": ("stiffness_grid", {}),
    "overcurrent": ("overcurrent_case", {}), "overvoltage_57p5": ("overvoltage_case", {}), "overvoltage_60": ("overvoltage_case", dict(v=60)),
    "encoder_loss": ("encoder_case", {}), "timeout_100ms": ("timeout_case", {}), "timeout_default": ("timeout_case", dict(watchdog=1.0)),
    "timeout_brake": ("timeout_case", dict(brake=2.0)), "drv_pin": ("drv_case", {}), "fet_95c": ("temp_case", {}), "fet_82c": ("temp_case", dict(t=82)),
    "start_5ma": ("start_case", {}), "start_5ma_1k": ("start_case", dict(bw=1000)), "start_20ma": ("start_case", dict(iq=.02)),
    "catch_spinning": ("catch_case", {}), "modes": ("modes_case", {}), "frames": ("frames_case", {}),
    "detect_res_ind": ("detect_case", dict(name="res_ind")), "detect_flux": ("detect_case", dict(name="flux", a=5, b=.05)),
    "detect_encoder": ("detect_case", dict(name="encoder", a=5)), "detect_encoder_reversed": ("detect_case", dict(name="encoder", a=5, sign=-1)),
    "detect_encoder_swapped": ("detect_case", dict(name="encoder", a=5, swap=1)),
    "detect_all": ("detect_case", dict(name="detect_all", a=20)),
}


def run(fn, **kw):
    """Run one experiment in its own process and return its result."""
    p = subprocess.run([sys.executable, str(HERE / "characterise.py"), "--one", fn, json.dumps(kw)], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{fn} {kw}: exit {p.returncode}\n{p.stderr[-2000:]}")
    return json.loads(p.stdout.splitlines()[-1])


def case(name):
    fn, kw = CASES[name]; return run(fn, **kw)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--one"]:
        print(json.dumps(globals()[sys.argv[2]](**json.loads(sys.argv[3])))); sys.exit(0)
    res = {}
    for n in sys.argv[1:] or CASES:
        t = time.time()
        try: res[n] = case(n)
        except Exception as e: res[n] = dict(error=str(e)[-600:])
        print(f"{n} ({time.time() - t:.1f} s): {json.dumps(res[n])}", flush=True)
    if not sys.argv[1:]:
        (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
