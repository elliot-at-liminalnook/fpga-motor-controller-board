"""PROTOCOL.md families 6-9 on the reduced-order model (model.py).

Every controller decision uses Sim.sense() readings, its own command history
(arm trajectory, its own targets) and declared constants (Finger fields).
Scoring uses true plant state after the run.
"""
from __future__ import annotations
import numpy as np
from .v_model2 import Sim2 as Sim, Ctl2 as Ctl, Finger2 as Finger, CT, DT, SUB, G, minjerk

LIFT = .020          # m
T_LIFT = 1.0         # s min-jerk lift duration (same for every finger)
T0 = .45             # s lift start (grip acquisition before it)
MM = 1e-3
ONSET = .002         # N: physical contact onset convention for family 8 (0.2 gf)


class Rec:
    def __init__(s): s.d = {}

    def add(s, **kw):
        for k, v in kw.items(): s.d.setdefault(k, []).append(np.array(v, copy=True))

    def arr(s): return {k: np.array(v) for k, v in s.d.items()}


def _grip_targets(f, ctl, t, Th, state):
    """Squeeze request per finger from policy. Requests rise only in carry."""
    if f.policy == "fixed":
        goal = np.full_like(ctl.Ft, f.grip)
    else:
        pre = 2.5
        goal = np.full_like(ctl.Ft, pre)
        if t >= T0 and Th is not None:
            need = 1.3 * np.abs(Th) / f.mu_floor
            goal = np.maximum(goal, np.minimum(need, f.cap))
    goal = np.maximum(goal, state.get("floor", 0.))
    rate = 25. if t < T0 else f.ramp
    up = np.minimum(goal, ctl.Ft + rate * CT)
    return np.where(goal > ctl.Ft, up, np.maximum(goal, ctl.Ft - 25. * CT)) if t < T0 else np.maximum(ctl.Ft, up)


def carry(f: Finger, o, extra=None, t_end=None, event=None, table=None):
    """Grip, lift 20 mm and carry. extra(sim, ctl, t, x, Fh, Th, Fi, st) can
    override behaviour after the lift. event(sim,t) mutates the plant
    (hidden from the controller). Returns sim, record."""
    sim = Sim(f, o); ctl = Ctl(sim); rec = Rec(); st = {}
    t_end = t_end or T0 + 1.75
    n = int(round(t_end / DT))
    for k in range(n):
        t = k * DT
        if k % SUB == 0:
            x, Fh, Th, Fi = sim.sense()
            arm_t = t - T0
            za, vza = minjerk(arm_t, T_LIFT, LIFT) if arm_t > 0 else (0., 0.)
            sim.za[:] = za; sim.vza[:] = vza
            handled = extra(sim, ctl, t, x, Fh, Th, Fi, st) if extra else False
            if not handled:
                ctl.Ft = _grip_targets(f, ctl, t, Th, st)
            if ctl.d0 is None and t >= T0 - .05:
                ctl.d0 = x[:, 0] - x[:, 1]
            ctl.update(x, Fh, Fi)
            rec.add(t=t, z=sim.z, za=sim.za, vz=sim.vz, vza=sim.vza, N=sim.N,
                    pl=sim.plastic.max(1), Nt=sim.Ntab, xf=sim.xf, Ft=ctl.Ft,
                    alarm=st.get("alarm", np.zeros(sim.B, bool)))
        if event: event(sim, t)
        if table: table(sim, t)
        sim.physics()
    return sim, rec.arr()


def score6(f, o):
    sim, r = carry(f, o)
    t = r["t"]; z = r["z"]
    ok_h = np.zeros(sim.B, bool); w = int(round(.2 / CT))
    above = z >= .018
    for i in range(len(t) - w):
        if t[i] < T0 or t[i] > T0 + 1.5: continue
        ok_h |= above[i:i + w + 1].all(0)
    slide = r["pl"].max(0)
    peak = r["N"].max(0).max(1)
    succ = ok_h & (slide <= 1 * MM) & (peak <= 6.)
    feasible = o["m"] * G <= 6. * o["mu"].sum(1)
    return dict(success=succ, height_ok=ok_h, slide_mm=slide / MM, peak_N=peak,
                feasible=feasible, final_mm=z[-1] / MM)


def _slip_detector(f):
    def extra(sim, ctl, t, x, Fh, Th, Fi, st):
        ctl.Ft = _grip_targets(f, ctl, t, Th, st)
        if "alarm" not in st:
            st["alarm"] = np.zeros(sim.B, bool); st["W"] = np.zeros(sim.B); st["cnt"] = np.zeros(sim.B)
        if f.slip == "shear" and Th is not None:
            W = Th.sum(1)
            armed = t > T0 + T_LIFT + .1
            if armed:
                low = W < .85 * st["W"]
                st["cnt"] = np.where(low, st["cnt"] + 1, 0)
                new = (st["cnt"] >= 3) & ~st["alarm"]
                st["alarm"] |= new
            st["W"] = np.where(st["alarm"], st["W"], st["W"] + (W - st["W"]) * CT / .3 if armed else W)
        elif f.slip == "reading" and Fh is not None:
            armed = t > T0 + T_LIFT + .1
            if "F0" not in st or not armed: st["F0"] = Fh.copy()
            dev = np.abs(Fh - st["F0"]).max(1) > .03 + 6 * f.force_rms
            st["cnt"] = np.where(dev & armed, st["cnt"] + 1, 0)
            st["alarm"] |= st["cnt"] >= 3
        elif f.slip == "step" and Fh is not None:
            # manip2: step detector on the own contact reading (priced signal).
            # Mean of the last 5 samples against the mean of a 10-sample block
            # slip_win ms earlier; alarm after 2 consecutive exceedances.
            armed = t > T0 + T_LIFT + .1
            hist = st.setdefault("shist", [])
            hist.append(Fh.copy()); del hist[:-(f.slip_win + 6)]
            thr = f.slip_thr or (.03 + 6 * f.force_rms)
            if len(hist) >= f.slip_win + 6:
                d = np.mean(hist[-5:], 0) - np.mean(hist[:10], 0)
                dev = np.abs(d).max(1) > thr
            else:
                dev = np.zeros(sim.B, bool)
            st["cnt"] = np.where(dev & armed, st["cnt"] + 1, 0)
            new = (st["cnt"] >= 2) & ~st["alarm"]
            st.setdefault("t_alarm", np.full(sim.B, np.inf))
            st["t_alarm"] = np.where(new, t, st["t_alarm"])
            st["alarm"] |= new
            if getattr(f, "reflex_ff", False):
                # one-shot integrator preload = nominal transmission friction at the
                # reflex squeeze (catalogue constants only: dry + per_load*F)
                P = sim.P
                ff = P["dry"] + P["per_load"] * f.reflex_to
                ctl.integ = np.where(new[:, None], np.clip(ctl.integ + ff, -8., 8.), ctl.integ)
        if getattr(f, "reflex", "force") == "pos" and Fh is not None:
            # own-history compliance estimate during grip acquisition (motor travel
            # per newton of own reading between 2.5 N and 4.5 N; priced signals only)
            if t < T0:
                m25 = (Fh >= 2.5) & ~st.setdefault("got25", np.zeros_like(Fh, bool))
                st.setdefault("x25", np.zeros_like(Fh)); st["x25"] = np.where(m25, x, st["x25"]); st["got25"] |= m25
                m45 = (Fh >= 4.5) & ~st.setdefault("got45", np.zeros_like(Fh, bool))
                st.setdefault("x45", np.zeros_like(Fh)); st["x45"] = np.where(m45, x, st["x45"]); st["got45"] |= m45
                st["comp"] = np.where(st["got45"], (st["x45"] - st["x25"]) / 2.0, 1. / 1000.)
            new_a = st["alarm"] & ~st.setdefault("pos_done", np.zeros(sim.B, bool)) & ~st.setdefault("pos_on", np.zeros(sim.B, bool))
            if new_a.any():
                tgt = x + np.clip((f.reflex_to - Fh) * st.get("comp", 1e-3) * f.reflex_gain, 0., .004)
                ctl.xhold = np.where(new_a[:, None], tgt, ctl.xhold)
                ctl.mode = np.where(new_a[:, None], 2, ctl.mode)
                st["pos_on"] |= new_a; st.setdefault("pos_t", np.zeros(sim.B)); st["pos_t"] = np.where(new_a, t, st["pos_t"])
            back = st["pos_on"] & ((Fh.min(1) >= f.reflex_to - .3) | (t - st.get("pos_t", 0.) > .08))
            if back.any():
                ctl.mode = np.where(back[:, None], 0, ctl.mode)
                ctl.integ = np.where(back[:, None], 0., ctl.integ)
                st["pos_on"] &= ~back; st["pos_done"] |= back
        if getattr(f, "reflex_ki", 0.) and st["alarm"].any():
            # after an alarm, switch every alarmed case to the stiffer integral gain
            ctl.ki = np.where(st["alarm"][:, None], f.reflex_ki, f.ki)
        if st["alarm"].any():
            reflex = np.minimum(getattr(f, "reflex_to", 7.3), np.maximum(ctl.Ft * 1.6, ctl.Ft + 2.))
            a = st["alarm"][:, None]
            ctl.Ft = np.where(a, np.minimum(reflex, ctl.Ft + 400. * CT), ctl.Ft)
            st["floor"] = np.where(a, ctl.Ft, st.get("floor", 0.))
        return True
    return extra


T_EV = T0 + T_LIFT + .3


def score7(f, o, drop=.55):
    def event(sim, t):
        if abs(t - T_EV) < DT / 2:
            sim.mu_s *= drop; sim.mu_k *= drop
    t_end = T_EV + .6
    out = {}
    for name, ev in (("slip", event), ("control", None)):
        sim, r = carry(f, o, extra=_slip_detector(f), t_end=t_end, event=ev)
        t = r["t"]; pl = r["pl"]; z = r["z"]
        i_ev = np.searchsorted(t, T_EV)
        base = pl[i_ev]
        moved = pl - base > .02 * MM
        onset = np.where(moved.any(0), t[np.argmax(moved, 0)], np.inf)
        slip_rate = np.abs(r["vz"] - r["vza"])
        rec_ok = np.ones(sim.B, bool)
        for b in range(sim.B):
            if np.isfinite(onset[b]):
                after = t >= onset[b] + .25
                rec_ok[b] = after.any() and slip_rate[after, b].max() < 1 * MM
        slide = pl[-1]
        event_slide = pl[-1] - base
        peak = r["N"].max(0).max(1)
        tail = t >= t[-1] - .2
        clear = z[tail].min(0) >= .018
        alarm = r["alarm"][-1]
        needs_detect = event_slide > .1 * MM
        detected_ok = ~needs_detect | alarm
        succ = rec_ok & (slide <= 2 * MM) & (peak <= 7.5) & clear & detected_ok
        out[name] = dict(success=succ, alarm=alarm, onset=onset, slide_mm=slide / MM,
                         event_slide_mm=event_slide / MM, peak_N=peak, clear=clear,
                         recovered=rec_ok)
    feasible = o["m"] * G <= 7.5 * drop * o["mu"].sum(1)
    s, c = out["slip"], out["control"]
    succ = s["success"] & ~c["alarm"] & c["success"]
    return dict(success=succ, slip_pass=s["success"], false_alarm=c["alarm"],
                control_pass=c["success"], feasible=feasible, slide_mm=s["slide_mm"],
                event_slide_mm=s["event_slide_mm"], peak_N=s["peak_N"], detected=s["alarm"],
                clear=s["clear"], recovered=s["recovered"])


def obstruction(f: Finger, o, open_path=False, t_end=.40, v=.020):
    sim = Sim(f, o, obstacle=True)
    sim.gapo = np.repeat((np.full(sim.B, 1.0) if open_path else o["obst"])[:, None], 2, 1)
    sim.kobs = np.repeat(o["kobs"][:, None], 2, 1)
    ctl = Ctl(sim); ctl.mode[:] = 1
    det = np.zeros((sim.B, 2), bool); t_det = np.full((sim.B, 2), np.inf)
    cnt = np.zeros((sim.B, 2)); E = np.zeros((sim.B, 2)); start = .02
    rec = Rec(); Fc_prev = np.zeros((sim.B, 2))
    thr_f = .005 + 5 * f.force_rms      # after tare during the first 20 ms
    F0 = np.zeros((sim.B, 2)); n0 = 0
    P = sim.P
    thr_e = f.effort_thr or .5 * P["dry"] + .08
    n = int(round(t_end / DT))
    for k in range(n):
        t = k * DT
        if k % SUB == 0:
            x, Fh, Th, Fi = sim.sense()
            moving = t >= start
            armed_e = t >= start + .06
            if Fh is not None and t < start:
                F0 += Fh; n0 += 1
            if Fh is not None:
                hit = (Fh - F0 / max(n0, 1)) > thr_f
            else:
                hit = armed_e & (((Fc_prev - E) > thr_e) | (ctl.v < .5 * v))
            cnt = np.where(hit & moving & ~det, cnt + 1, 0)
            new = (cnt >= 2) & ~det
            t_det = np.where(new, t, t_det); det |= new
            E = np.where(armed_e, E + (Fc_prev - E) * CT / .05, Fc_prev)
            ctl.vref = np.where(det, -.040, v if moving else 0.)
            Fc_prev = ctl.update(x, Fh, Fi)
            rec.add(t=t, N=sim.N, xf=sim.xf)
        sim.physics()
    r = rec.arr(); t = r["t"]; N = r["N"]
    contact = N > ONSET
    t_c = np.where(contact.any(0), t[np.argmax(contact, 0)], np.inf)
    peak = N.max(0)
    clear = np.zeros((sim.B, 2), bool)
    for b in range(sim.B):
        for j in range(2):
            if np.isfinite(t_c[b, j]):
                after = t >= t_c[b, j] + .15
                clear[b, j] = after.any() and (N[after, b, j] == 0).all()
    if open_path:
        i = np.searchsorted(t, start + .25)
        reach = r["xf"][i] >= .004
        return dict(success=(reach & ~det)[:, 0], reach=reach[:, 0], spurious=det[:, 0],
                    travel_mm=r["xf"][i][:, 0] / MM)
    lat = t_det - t_c
    succ = np.isfinite(t_c) & (lat <= .015) & (peak < 1.) & clear
    return dict(success=succ[:, 0], latency_ms=lat[:, 0] * 1e3, peak_N=peak[:, 0],
                clear=clear[:, 0], replicate=succ[:, 1])


def score8(f, o):
    a = obstruction(f, o); b = obstruction(f, o, open_path=True)
    return dict(success=a["success"] & b["success"], obstruct_pass=a["success"],
                open_pass=b["success"], latency_ms=a["latency_ms"], peak_N=a["peak_N"],
                clear=a["clear"], spurious=b["spurious"], travel_mm=b["travel_mm"],
                replicate=a["replicate"])


T_DOWN = T0 + T_LIFT + .3
VIB = (0., 0.)       # (amplitude m, frequency Hz) of hidden arm vibration in family 9


def _release(f, delayed):
    def table(sim, t):
        if delayed and abs(t - (T0 + .6)) < DT / 2:
            sim.h = -sim.o["drop"]

    def extra(sim, ctl, t, x, Fh, Th, Fi, st):
        B = sim.B
        if "phase" not in st:
            st.update(phase=np.zeros(B, int), za=np.zeros(B), W=np.zeros(B), cnt=np.zeros(B),
                      F0=None, t_rel=np.full(B, np.inf), alarm=np.zeros(B, bool), open_t=np.zeros(B))
        if t < T_DOWN:
            ctl.Ft = _grip_targets(f, ctl, t, Th, st)
            if Th is not None and t > T_DOWN - .1:
                st["W"] += Th.sum(1) * CT / .1
            st["za"][:] = sim.za
            sig = Fi if f.release == "current" else Fh
            if sig is not None and t >= T_DOWN - .05:   # baseline after the hold settles
                st["F0"] = sig.copy() if st["F0"] is None else st["F0"] + (sig - st["F0"]) * .2
            # switch to position hold 100 ms before descent (latched once), so the
            # tilt-coupled reading responds to the change in carried load
            if f.release in ("reading", "current", "rate") and t >= T_DOWN - .1 and not st.get("held"):
                ctl.mode[:] = 2; ctl.xhold = x.copy(); st["held"] = True
            return True
        ph = st["phase"]
        # descend while phase 0
        desc = ph == 0
        # descent speed ramps to 20 mm/s over 100 ms; detectors are blanked
        # until 150 ms (own command history: the arm acceleration transient)
        vd = .020 * min(1., (t - T_DOWN) / .1)
        st["za"] = np.where(desc, np.maximum(st["za"] - vd * CT, -.012), st["za"])
        sim.za[:] = st["za"]; sim.vza[:] = np.where(desc & (st["za"] > -.012), -vd, 0.)
        if VIB[0]:
            # hidden arm vibration during the put-down (plant disturbance, not commanded)
            w = 2 * np.pi * VIB[1]
            sim.za += VIB[0] * np.sin(w * (t - T_DOWN)); sim.vza += VIB[0] * w * np.cos(w * (t - T_DOWN))
        armed = t >= T_DOWN + .15
        if f.release == "shear" and Th is not None:
            placed = Th.sum(1) < .3 * st["W"]
        elif f.release == "reading" and Fh is not None:
            placed = np.abs(Fh - st["F0"]).max(1) > .03 + 6 * f.force_rms
        elif f.release == "rate" and Fh is not None:
            # step detector: change over the last 30 ms, insensitive to slow
            # surface relaxation or drift (tilt-coupled load transfer takes ~10 ms)
            hist = st.setdefault("hist", [])
            hist.append(Fh.copy()); del hist[:-31]
            placed = np.abs(hist[-1] - hist[0]).max(1) > .03 + 6 * f.force_rms
        elif f.release == "current":
            # sensorless: motor-current force estimate under position hold;
            # threshold covers current noise (filtered over 1 ms) and
            # transmission breakaway friction declared from calibration
            placed = np.abs(Fi - st["F0"]).max(1) > f.place_thr
        else:
            placed = st["za"] <= 0.
        st["cnt"] = np.where(placed & desc & armed, st["cnt"] + 1, 0)
        go = desc & ((st["cnt"] >= 3) | (st["za"] <= -.012 + 1e-9))
        st["t_rel"] = np.where(go, t, st["t_rel"]); ph[go] = 1
        # release: ramp squeeze down then open
        rel = ph == 1
        if rel.any():
            ctl.mode = np.where(rel[:, None], 0, ctl.mode)
            ctl.Ft = np.where(rel[:, None], np.maximum(ctl.Ft - 60. * CT, 0.), ctl.Ft)
            done = rel & (ctl.Ft.max(1) <= .02)
            ph[done] = 2
        op = ph == 2
        ctl.mode = np.where(op[:, None], 1, ctl.mode)
        ctl.vref = np.where(op[:, None], -.030, ctl.vref)
        st["open_t"] += op * CT
        # open until the own force reading shows separation (+50 ms), else a
        # fixed 150 ms (4.5 mm); never beyond 250 ms (7.5 mm of travel)
        if Fh is not None:
            st.setdefault("free_t", np.zeros(B))
            st["free_t"] = np.where(op & (Fh.max(1) < .03 + 3 * f.force_rms), st["free_t"] + CT, 0.)
            stop = op & ((st["free_t"] > .05) | (st["open_t"] > .25))
        else:
            stop = op & (st["open_t"] > .15)
        ctl.vref = np.where(stop[:, None], 0., ctl.vref)
        return True
    return extra, table


def release(f, o, delayed=False):
    extra, table = _release(f, delayed)
    sim, r = carry(f, o, extra=extra, t_end=T_DOWN + 2.1, table=table)
    t, z, Nt, N, pl = r["t"], r["z"], r["Nt"], r["N"], r["pl"]
    m = o["m"]; B = sim.B
    i0 = np.searchsorted(t, T_DOWN)
    # placement: table carries >=90% of the weight continuously for 20 ms
    raw = (Nt >= .9 * m * G) & (t[:, None] >= T_DOWN)
    k20 = int(round(.02 / CT))
    placed = np.array([np.convolve(raw[:, b], np.ones(k20), "full")[k20 - 1:] >= k20
                       for b in range(B)]).T
    t_pl = np.where(placed.any(0), t[np.argmax(placed, 0)], np.inf)
    touch = (Nt > 0) & (t[:, None] >= T_DOWN)
    i_touch = np.argmax(touch, 0)
    v_imp = np.array([r["vz"][i_touch[b], b] if touch[:, b].any() else -1. for b in range(B)])
    v_imp_prev = np.array([r["vz"][max(i_touch[b] - 1, 0), b] for b in range(B)])
    sep = (N == 0).all(2)
    w = int(round(.05 / CT))
    rel_ok = np.zeros(B, bool); relift = np.zeros(B, bool); early = np.zeros(B, bool)
    for b in range(B):
        if not np.isfinite(t_pl[b]):
            early[b] = True; continue
        ip = np.searchsorted(t, t_pl[b]); ie = np.searchsorted(t, t_pl[b] + .5)
        s = sep[ip:ie + 1, b]
        run = 0
        for v in s:
            run = run + 1 if v else 0
            if run >= w: rel_ok[b] = True; break
        relift[b] = z[ip:, b].max() - z[ip, b] > .5 * MM
        # early drop: lost support before the table carried it
        desc_slide = pl[ip, b] - pl[i0, b]
        early[b] = (min(v_imp[b], v_imp_prev[b]) < -.035) or desc_slide > 2 * MM
    # precondition "from a carried load": >= 18 mm when the descent starts
    carried = z[i0] >= .018
    succ = rel_ok & ~relift & ~early & carried
    # side effect: extra force pressing the object into the table (pads dragging it down
    # before placement is detected), max over the trial after first touch
    press = np.where(touch.any(0), (Nt * touch).max(0) - m * G, 0.)
    return dict(success=succ, carried=carried, press_N=press, released=rel_ok, relift=relift, early_drop=early,
                impact_mm_s=-np.minimum(v_imp, v_imp_prev) / MM, t_place=t_pl)


def score9(f, o):
    a = release(f, o); b = release(f, o, delayed=True)
    return dict(success=a["success"] & b["success"], nominal_pass=a["success"],
                delayed_pass=b["success"], early_nominal=a["early_drop"],
                early_delayed=b["early_drop"], released=a["released"] & b["released"],
                relift=a["relift"] | b["relift"], impact_delayed=b["impact_mm_s"],
                press_N=np.maximum(a["press_N"], b["press_N"]))


SCORERS = {6: score6, 7: score7, 8: score8, 9: score9}


# ---------------- manip2: family 7b, a slip that REQUIRES recovery ----------------
R_LO, R_HI = 1.05, 1.25     # hidden: post-event static need = r x current squeeze


def event_ratio(o):
    """Hidden per-case ratio r ~ U(1.05, 1.25): after the event the static
    friction capacity at the CURRENT true squeeze is m g / r, so the object
    must slide unless the squeeze rises by at least the factor r (static) or
    r / kin (to stop a sliding object)."""
    rg = np.random.default_rng([7702, int(o["seed"][0])])
    return rg.uniform(R_LO, R_HI, len(o["m"]))


N_REF, RC_LO, RC_HI = 5.0, 1.15, 1.30   # family 7c: design-independent severity


def score7b(f, o, t_end_after=.6, absolute=False):
    """absolute=False (7b): severity relative to each design's own squeeze at the event.
    absolute=True (7c): post-event static capacity = m g / r at a FIXED 5 N per side,
    r ~ U(1.15, 1.30), the same for every design (paired); any design squeezing
    <= 5.75 N must slip."""
    r_ev = event_ratio(o)
    if absolute:
        r_ev = RC_LO + (r_ev - R_LO) / (R_HI - R_LO) * (RC_HI - RC_LO)
    info = {}

    def event(sim, t):
        if abs(t - T_EV) < DT / 2:
            cap = (sim.mu_s * (N_REF if absolute else sim.N)).sum(1)   # static capacity
            drop = np.minimum(o["m"] * G / (r_ev * np.maximum(cap, 1e-9)), 1.)
            sim.mu_s *= drop[:, None]; sim.mu_k *= drop[:, None]
            info["drop"] = drop; info["N_ev"] = sim.N.mean(1).copy()
            info["need_k"] = o["m"] * G / np.maximum((sim.mu_k * 1.).sum(1), 1e-9)   # squeeze per side to stop sliding
    t_end = T_EV + t_end_after
    out = {}
    for name, ev in (("slip", event), ("control", None)):
        sim, r = carry(f, o, extra=_slip_detector(f), t_end=t_end, event=ev)
        t = r["t"]; pl = r["pl"]; z = r["z"]
        i_ev = np.searchsorted(t, T_EV)
        base = pl[i_ev]
        moved = pl - base > .02 * MM
        onset = np.where(moved.any(0), t[np.argmax(moved, 0)], np.inf)
        al = r["alarm"]
        t_al = np.where(al.any(0), t[np.argmax(al, 0)], np.inf)
        # manip2 convention: recovery = GROSS (plastic) slip rate below 1 mm/s from
        # onset + 250 ms on (manip's |vz - vza| also counts elastic shear ringing)
        prate = np.abs(np.gradient(pl, t, axis=0))
        slip_rate = np.abs(r["vz"] - r["vza"])
        rec_ok = np.ones(sim.B, bool); rec_manip = np.ones(sim.B, bool)
        for b in range(sim.B):
            if np.isfinite(onset[b]):
                after = t >= onset[b] + .25
                rec_ok[b] = after.any() and prate[after, b].max() < 1 * MM
                rec_manip[b] = after.any() and slip_rate[after, b].max() < 1 * MM
        slide = pl[-1] - base
        peak = r["N"].max(0).max(1)
        tail = t >= t[-1] - .2
        clear = z[tail].min(0) >= .018
        alarm = al[-1]
        succ = rec_ok & (slide <= 2 * MM) & (peak <= 7.5) & clear & alarm
        out[name] = dict(success=succ, alarm=alarm, onset=onset, t_alarm=t_al,
                         slide_mm=slide / MM, peak_N=peak, clear=clear, recovered=rec_ok,
                         rec_manip=rec_manip, N_end=r["N"][-1].mean(1))
    s, c = out["slip"], out["control"]
    ctrl_ok = ~c["alarm"] & (c["slide_mm"] <= 2.) & c["clear"]
    succ = s["success"] & ctrl_ok
    need_k = info["need_k"]
    feasible = need_k <= 7.3          # manip's reflex ceiling (protocol cap 7.5 N)
    ok = np.isfinite(s["t_alarm"]) & np.isfinite(s["onset"])
    lat = np.full(len(ok), np.inf)
    lat[ok] = (s["t_alarm"][ok] - s["onset"][ok]) * 1e3
    return dict(success=succ, slip_pass=s["success"], false_alarm=c["alarm"], control_ok=ctrl_ok,
                detected=s["alarm"], latency_ms=lat, onset_s=s["onset"], slide_mm=s["slide_mm"],
                recovered=s["recovered"], clear=s["clear"], peak_N=s["peak_N"],
                N_event=info["N_ev"], need_k_N=need_k, ratio=r_ev, feasible=feasible,
                N_end=s["N_end"], recovered_manip_conv=s["rec_manip"],
                success_manip_conv=s["success"] & s["rec_manip"] & ctrl_ok)


SCORERS["7b"] = score7b
SCORERS["7c"] = lambda f, o: score7b(f, o, absolute=True)
