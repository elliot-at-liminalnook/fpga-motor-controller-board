"""Produce results.json, a part at a time (each under two minutes on one thread). From independent/commercial:
  for i in 1 2 3 4 5 6 7 8; do bin/light python3 -m studies.thermal.run models; done     # stops early when all exist
  for part in base margin edge gear cause cool1 cool2 cool3 cool4 settings compare; do bin/light python3 -m studies.thermal.run $part; done
0.5 mm cells; mesh.py shows that finer ones change little. Delete build/thermal/red_*.npz after changing a board case.
SPDX-License-Identifier: Apache-2.0"""
import json, sys, time
import numpy as np
from . import conduct, parts, drive

ANG = np.arange(36) * np.pi / 18                 # every 10 electrical degrees
CELL = .5
H_STILL, H_FAN = 21.65, 96.3                     # fitted: thermistor rise per idle watt 8.1 and 2.1 K/W (mpat.html:3131,3133)
H_FAN50, H_FAN90 = 79.9, 115.6                   # the same 2.1 K/W if 50 or 90% of idle heat came from the switches, not 70
# Pessimistic plant. The multiplier is the smallest (to 0.01) that puts our turning thermistor at or above the maker's 2025 table in
# all 12 rows compared; 1.35 was used first and fell short in five of them. 1.2 K/W: our junction warms less in 200 ms.
HARSH = dict(scale=1.42, extra_jc=1.2)
# Gap pad: 187 K mm2/W for 1 mm of a 6 W/mK pad at 20% squeeze (docs/rev-c/CONTACT-HEAT.md at b4a9646, from the maker's fixture).
PAD1 = 24.7 / 187                                # 1 mm pad over the 15.8 mm2 top metal plus half a thickness of spreading
TAPE = .30                                       # maker's own pad-to-spreader value, moteus_hw.cc:648
BACK = 1e6 / (187 * 3) / 2                       # 3 mm pad over capacitors, halved for the uneven surface
COVER = dict(h_front=.01, h_back=H_STILL)          # a plate or housing over the front stops that face cooling itself (coolers.py)
CASES = {
 "still air": dict(h_front=H_STILL),
 "12 V fan": dict(h_front=H_FAN),
 "spreader plate, still air": dict(**COVER, top=dict(g=TAPE, plate_G=.05, plate_C=10.)),
 "spreader and 40x40x30 finned sink, still air": dict(**COVER, top=dict(g=TAPE, plate_G=.103, plate_C=20.)),
 "finned sink with fan": dict(h_front=.01, h_back=H_FAN, top=dict(g=TAPE, plate_G=.26, plate_C=20.)),
 "four screws to housing": dict(h_front=H_STILL, corners=1.),
 "tape from switch tops to housing": dict(**COVER, top=dict(g=TAPE, plate_G=4., plate_C=30., to="housing")),
 "1 mm pad from switch tops to housing": dict(**COVER, top=dict(g=PAD1, plate_G=4., plate_C=30., to="housing")),
 "gap pad under board to housing": dict(h_front=H_STILL, back=dict(h=BACK, keep=10.)),
 "gap pad under board and tape on top, to housing": dict(**COVER, back=dict(h=BACK, keep=10.), top=dict(g=TAPE, plate_G=4., plate_C=30., to="housing")),
 "fan and gap pad under board": dict(h_front=H_FAN, back=dict(h=BACK, keep=10.)),
 "revb": dict(h_front=7., back=dict(h=1500., keep=0.)),
 "fan, 50% of idle heat in switches": dict(h_front=H_FAN50),
 "fan, 90% of idle heat in switches": dict(h_front=H_FAN90),
 "gan fan": dict(h_front=H_FAN, foot=dict(w=3., l=5., r_board=1.51, r_top=.24, c=.01, body=15e-6)),
}
r = lambda v, n=1: round(float(v), n)


def cached(name, fresh=False):
    d = drive.ROOT / "build/thermal"; d.mkdir(parents=True, exist_ok=True); f = d / f"red_{name.replace(' ', '_')}_{CELL}.npz"
    if f.exists() and not fresh:
        z = np.load(f); return conduct.Small(z["A"], z["B"], z["L"])
    m = parts.build(cell=CELL, geo=GEO, **CASES[name]).reduce(); np.savez(f, A=m.A, B=m.B, L=m.L); return m


def holdrow(c, V, amps, hz=15000):
    S = [c.steady(V, hz, amps, t) for t in ANG]; a = [c.allowed(V, hz, amps, t)[:2] for t in ANG]
    q = c.steady(V, hz, amps, 0., True)
    return dict(V=V, amps=amps, watts=r(S[0]["W"], 2), hot_C=r(max(s["T"].max() for s in S)), hot_angle=int(np.argmax([s["T"].max() for s in S]) * 10),
                thermistor_C=[r(min(s["therm"] for s in S)), r(max(s["therm"] for s in S))],
                estimate_C=r(max(x[1] for x in a)), turning_hot_C=r(q["T"].max()), turning_thermistor_C=r(q["therm"]),
                allowed_A=r(min(x[0] for x in a)))


def pulses(c, V, warm=30., peak=60., hz=15000, every=1, **kw):
    ANG = globals()["ANG"][::every]
    if min(c.allowed(V, hz, warm, t, **kw)[0] for t in ANG) < warm: return dict(V=V, state="30 A hold itself is cut")
    P = np.array([c.pulse(V, hz, warm, peak, 2., t, **kw) for t in ANG]); q = c.pulse(V, hz, warm, peak, 2., 0., True, **kw)
    cut = P[:, :, 1] < P[:, :, 0] - 1e-6; first = np.where(cut.any(1), cut.argmax(1), 10 ** 6)
    def at(n): return dict(least_A=r(P[:, n - 1, 1].min()), angles_with_full_current=r((P[:, n - 1, 1] >= peak - .05).mean(), 2),
                           hot_C=r(P[:, :n, 2].max()), estimate_C=r(P[:, :n, 3].max()), turning_A=r(q[n - 1, 1]), turning_hot_C=r(q[:n, 2].max()))
    return dict(V=V, first_cut_ms=int(first.min()) if first.min() < 10 ** 6 else None, ms200=at(200), s2=at(2000))


if __name__ == "__main__":
    t0 = time.time(); GEO = parts.load("x1"); PART = sys.argv[1]; FILE = conduct.HERE / "results.json"
    class Cases(dict):
        def __missing__(self, n): self[n] = drive.Case(n, model=cached(n)); return self[n]
    C = Cases()
    def save(d):
        old = json.loads(FILE.read_text()) if FILE.exists() else {}; old.update(d); FILE.write_text(json.dumps(old, indent=1)); print(PART, r(time.time() - t0), "s")
    out = dict(cell_mm=CELL, ambient_C=40, stall_angles=len(ANG), pwm_Hz=15000)
    if PART == "models":
        left = [n for n in CASES if not (drive.ROOT / "build/thermal" / f"red_{n.replace(' ', '_')}_{CELL}.npz").exists()]
        for n in left:
            if time.time() - t0 < 60: cached(n); print("built", n, r(time.time() - t0), "s", flush=True)
        m = cached("12 V fan"); np.savez(conduct.HERE / "fan_model.npz", A=m.A, B=m.B, L=m.L); sys.exit()
    fan, still = C["12 V fan"], C["still air"]; harsh = HARSH; both = (("nominal", {}), ("harsh", harsh))
    if PART == "base":
        # 1. Geometry against the maker's measured network: rise of each junction over the thermistor for a watt in it.
        y = still.dc; ours = np.diag(y[:6, :6]) - y[6, :6]; out["board_vs_maker_network"] = dict(
            ours_K_per_W=[r(v, 2) for v in ours], idle_thermistor_K_per_W={k: r(C[k].dc[6] @ np.r_[np.full(6, .7 / 6), 0, 0, 0, .3, 0], 2) for k in list(CASES)[:5]},
            pulse_200ms_K_per_W=[r(v, 2) for v in np.diag(still.m.rise(.2))[:6]])
        # 2. Thermistor rise when turning against the maker's 2025 table.
        out["thermistor_turning"] = [dict(cooling=c.name, V=V, amps=a, maker_K=r(R * drive.table_W(V, a)), ours_K=r(c.steady(V, 15000, a, 0, True)["therm"] - 40),
            harsh_K=r(c.like(**harsh).steady(V, 15000, a, 0, True)["therm"] - 40)) for c, R, amps in ((still, 8.1, (10, 25)), (fan, 2.1, (30, 60))) for V in (24, 36, 48) for a in amps]
        # 4. Holds and pulses with the fan.
        out["fan_hold"] = [dict(plant=k, **holdrow(c, V, 30)) for k, c in (("nominal", fan), ("harsh", fan.like(**harsh))) for V in (24, 33.6, 37.8, 42, 48)]
        out["fan_pulse"] = [dict(plant=k, **pulses(c, V)) for k, c in (("nominal", fan), ("harsh", fan.like(**harsh))) for V in (24, 33.6, 37.8, 42, 48)]
        out["pulse_40A_at_12to1"] = pulses(fan.like(**harsh), 37.8, warm=20., peak=40.)
    if PART == "margin":
        # 4b. How near the edge is the 200 ms pulse? Air, switching rate, heat, and the assumed place of the idle heat.
        out["fan_pulse_air"] = [dict(plant=k, air_C=a, **pulses(fan.like(amb=a, house=a, **kw), 37.8, every=2)) for a in (25., 45., 50.) for k, kw in both]
        out["fan_pulse_20kHz"] = [dict(plant=k, **pulses(fan.like(**kw), 37.8, hz=20000, every=2)) for k, kw in both]
        out["idle_heat_share"] = [dict(switch_share=s, plant=k, **pulses(C[n].like(**kw), 37.8, every=2)) for s, n in ((.5, "fan, 50% of idle heat in switches"), (.7, "12 V fan"), (.9, "fan, 90% of idle heat in switches")) for k, kw in both]
    if PART == "edge":
        # 4c. Search for the air temperature and the heat multiplier at which the 200 ms pulse starts to be cut.
        def full(c, V): return min(c.allowed(V, 15000, 30, t)[0] for t in ANG) >= 30 and min(c.pulse(V, 15000, 30, 60, .2, t)[-1, 1] for t in ANG) >= 59.95
        def edge(f, lo, hi, n):
            for _ in range(n): mid = .5 * (lo + hi); lo, hi = (mid, hi) if f(mid) else (lo, mid)
            return lo
        out["warmest_air_for_full_200ms_C"] = [dict(cooling=n, plant=k, V=V, air_C=r(edge(lambda a: full(C[n].like(amb=a, house=a, **kw), V), 0., 90., 8)))
            for n, V in (("12 V fan", 24), ("12 V fan", 33.6), ("12 V fan", 37.8), ("12 V fan", 42), ("finned sink with fan", 37.8)) for k, kw in both]
        out["heat_multiplier_that_cuts_200ms"] = [dict(V=V, extra_K_per_W=e, times=r(edge(lambda s: full(fan.like(scale=s, extra_jc=e), V), 1., 2., 7), 2)) for V in (33.6, 37.8) for e in (0., 1.2)]
    if PART == "gear":
        # 4d. The same joint torque through a higher gear ratio needs 240/ratio A held and 480/ratio A pulsed.
        out["gear_ratio_37V8"] = [dict(ratio=g, plant=k, warm_A=r(240 / g, 2), peak_A=r(480 / g, 2), least_200ms_A=r(q["ms200"]["least_A"], 2), least_2s_A=r(q["s2"]["least_A"], 2),
            hot_200ms_C=q["ms200"]["hot_C"], hot_2s_C=q["s2"]["hot_C"], full_200ms=q["ms200"]["angles_with_full_current"] == 1., full_2s=q["s2"]["angles_with_full_current"] == 1.)
            for g in (8., 8.5, 9., 9.5, 10., 11., 12.) for k, kw in both for q in (pulses(fan.like(**kw), 37.8, warm=240 / g, peak=480 / g),)]
    if PART == "cause":
        # 3. Why the project's model cuts: two inputs differ, the thermistor's place and the heat. Vendor estimator unchanged.
        from scipy.optimize import brentq
        rows = []
        for V in (24, 33.6, 37.8, 42):
            table = [40 + 2.1 * drive.table_W(V, a) for a in (30, 60)]; ours = [fan.steady(V, 15000, a, 0., True)["therm"] for a in (30, 60)]
            k = brentq(lambda s: fan.like(scale=s).steady(V, 15000, 60, 0., True)["therm"] - table[1], .8, 2.5, xtol=1e-4)
            avg = lambda T: r(min(drive.average_board(V, 15000, 30, 60, .2, t, therm=T)[-1, 1] for t in ANG), 2)
            real = lambda **kw: r(min(fan.like(**kw).pulse(V, 15000, 30, 60, .2, t)[-1, 1] for t in ANG), 2)
            rows.append(dict(V=V, table_heat_over_formula=r(k, 3), average_sensor_table_heat_A=avg(table), average_sensor_formula_heat_A=avg(ours),
                             real_sensor_table_heat_A=real(scale=k), real_sensor_table_heat_plus_1p2_A=real(scale=k, extra_jc=1.2), real_sensor_formula_heat_A=real()))
        out["cause_of_the_cut"] = rows
    if PART.startswith("cool"):
        # 5. Cooling choices at 37.8 V. Housing kinds are swept because the motor heats the housing too.
        rows = []
        for n in list(CASES)[:11][{"cool1": slice(0, 6), "cool2": slice(6, 8), "cool3": slice(8, 10), "cool4": slice(10, 11)}[PART]]:
            for house in ((40., 60., 80.) if "hous" in n or "under" in n else (40.,)):
                for k, kw in both:
                    c = C[n].like(house=house, **kw); q = pulses(c, 37.8, every=2)
                    rows.append(dict(cooling=n, housing_C=house, plant=k, hold_limit_A=r(c.hold(37.8, 15000, ANG[::3])), turning_limit_A=r(c.hold(37.8, 15000, [0.], True)),
                                     hold30=holdrow(c, 37.8, 30), pulse=q))
        out["cooling_" + PART[-1]] = rows
    if PART == "compare":
        # 6. Warm-up of a 30 A stall from cold in still air, vendor estimator in the loop.
        w = []
        for V in (24, 37.8):
            t = ANG[int(np.argmax([still.steady(V, 15000, 30, t)["T"].max() for t in ANG]))]; tr = still.pulse(V, 15000, 1., 30., 600., t)
            cut = tr[:, 1] < tr[:, 0] - 1e-6; w.append(dict(V=V, first_cut_s=r(cut.argmax() / 1000) if cut.any() else None, after_600s_A=r(tr[-1, 1]), hot_C=r(tr[:, 2].max())))
        out["still_30A_from_cold"] = w
        # 8. Moving the zero vector so the hot switch conducts less (not in stock firmware).
        def shifted(c, V, a, t): return min(c.steady(V, 15000, a, t, shift=s)["T"].max() for s in np.arange(-.35, .101, .05))
        out["zero_vector_shift"] = [dict(amps=a, stock_hot_C=r(max(fan.steady(37.8, 15000, a, t)["T"].max() for t in ANG[::2])), shifted_hot_C=r(max(shifted(fan, 37.8, a, t) for t in ANG[::2]))) for a in (30., 40.)]
        # 9. Same cooling as Revision B's study: 45 C air, 7 W/m2K, 1500 W/m2K pad, two motors on one 1 K/W heatsink, 50.4 V, 20 kHz.
        rows = []
        for k, kw in both:
            b = C["revb"].like(amb=45., house=75., **kw)
            for _ in range(20):
                s = [b.steady(50.4, 20000, 30, t) for t in ANG]; W = s[0]["W"]
                b = b.like(house=45. + 2 * W * 1.)               # all heat through the shared sink: slightly pessimistic
            def fits(a):                                          # the drive trims below 30 A here, so find what it would hold
                h = b
                for _ in range(8): h = h.like(house=45. + 2 * h.steady(50.4, 20000, a, 0.)["W"])
                return min(h.allowed(50.4, 20000, a, t)[0] for t in ANG[::2]) >= a
            lo, hi = 10., 40.
            for _ in range(9): mid = .5 * (lo + hi); lo, hi = (mid, hi) if fits(mid) else (lo, mid)
            rows.append(dict(plant=k, x1_watts=r(W, 2), housing_C=r(b.house), x1_junction_if_30A_forced_C=r(max(q["T"].max() for q in s)),
                             drive_estimate_C=r(max(b.allowed(50.4, 20000, 30, t)[1] for t in ANG)), x1_own_limit_A=r(lo)))
        out["revb_cooling"] = dict(x1=rows, revb_switch_area_C=[138.0, 141.5], revb_watts_per_motor=r(55.101 / 2, 2))
        # 10. Revision C/E paper stage (EPC2361) on the same copper and fan. Heat from revc/evidence/contact-heat-losses.csv, 33.6 V rows.
        # Both stages are forced to 60 A here; the last two columns say what the x1's own protection leaves.
        g = C["gan fan"]; gan = {30: ([1.437, .72, .2, .65, .2, .65], 2.97), 60: ([5.32, 2.6, .65, 1.88, .65, 1.88], 11.88)}
        def heats(a, k):
            w0, s0 = np.array(gan[a][0]) * k, gan[a][1] * k * np.array([.6667, .1667, .1667]); hot = []
            for p in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
                for flip in (0, 1):
                    w, s = np.zeros(6), np.zeros(3)
                    for c0, c1 in enumerate(p): w[2 * c1:2 * c1 + 2] = w0[2 * c0:2 * c0 + 2][::-1 if flip else 1]
                    s[list(p)] = s0; hot.append(np.r_[w, s, 1.92, 0.])
            return hot
        z = {t: g.m.rise(t) for t in (.2, 2.)}; rows = []
        for k, kw in both:
            m = kw.get("scale", 1.); H, P = heats(30, m), heats(60, m); c = fan.like(**kw); own = pulses(c, 33.6)
            hot = lambda t: r(max((40 + g.dc @ a + z[t] @ (b - a))[:6].max() for a, b in zip(H, P)))
            F = [c.pulse(33.6, 15000, 30, 60, 2., t, fault=1e4, board_fault=1e4) for t in ANG]; assert min(f[-1, 1] for f in F) > 59.9
            rows.append(dict(plant=k, heat_times=m, custom_30A_C=r(max((40 + g.dc @ u)[:6].max() for u in H)), custom_60A_200ms_C=hot(.2), custom_60A_2s_C=hot(2.),
                             x1_30A_C=holdrow(c, 33.6, 30)["hot_C"], x1_forced_60A_200ms_C=r(max(f[199, 2] for f in F)), x1_forced_60A_2s_C=r(max(f[-1, 2] for f in F)),
                             x1_own_200ms_A=own["ms200"]["least_A"], x1_own_2s_A=own["s2"]["least_A"]))
        out["custom_stage_on_x1_copper_33V6"] = rows
    if PART == "settings":
        # 7. Raising the drive's junction fault setting above its default of 140 C.
        sets = [("12 V fan", 40.), ("finned sink with fan", 40.), ("tape from switch tops to housing", 60.), ("tape from switch tops to housing", 80.)]
        out["junction_fault_setting"] = [dict(cooling=n, housing_C=h, setting_C=f, plant=k, hold_limit_A=r(C[n].like(house=h, **kw).hold(37.8, 15000, ANG[::3], fault=f)),
            **pulses(C[n].like(house=h, **kw), 37.8, every=2, fault=f)) for n, h in sets for f in (140., 160., 180.) for k, kw in both]
    save(out)
