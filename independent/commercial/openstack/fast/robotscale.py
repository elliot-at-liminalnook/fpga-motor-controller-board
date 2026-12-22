#!/usr/bin/env python3
"""The two tests that need a whole robot, and the same faults on less than a robot. SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.robotscale        about 45 s; writes robotscale.json

One nominal simulated unit, and six development units for the lost drive. "Fell": the trunk sank 0.1 m or leaned over 20 degrees."""
import json, math, sys, time
import numpy as np
from .. import fast
from ..interface import load

ALL, STAND, HOLD, HEAVY = "fast/scripts/carry_on.py", "demo/robots/stand24", "fast/robots/stand24", "fast/robots/strongstand24"
STOP = "demo/scripts/move.py"; T0 = .6


def fell(tr, t0=T0):
    t, z, a = tr["t"], tr["truth/body/base_z_m"], tr["truth/body/tilt_rad"]; i = np.searchsorted(t, t0); k = np.flatnonzero((z[i:] < z[i] - .1) | (a[i:] > math.radians(20))); return round(float(t[i + k[0]] - t0), 3) if len(k) else None


def drop(robot=HOLD, script=ALL, target="left_knee", kind="drive_lost", levels=None, guard=None, **k):
    """guard: rad a joint may be off before the program itself stops every drive. None: 0.1, the scripts' own."""
    s = fast.scenario("fast/scenarios/drop.toml"); s = dict(s, args=s["args"] | ({} if guard is None else dict(guard_rad=guard))); r, tr = fast.execute(s, robot, levels=levels, extra=dict(script=str(fast.STACK / script), fault=[dict(t=T0, target=target, type=kind)]), **k)
    at = lambda n, t: float(tr[n][np.searchsorted(tr["t"], t)]); q, g = "truth/left_knee/q_rad", "truth/left_knee/gear_nm"
    return dict(robot=robot, script=script, lost=target, level="mixed" if levels else "joint", ended=r["status"], why=r["why"], verdict=r["verdict"], fell_after_s=fell(tr), program_stopped_all_after_s=None if r["status"] == "finished" else round(r["ended_s"] - T0, 3), trunk_sunk_by_then_m=None if r["status"] == "finished" else float(tr["truth/body/base_z_m"][np.searchsorted(tr["t"], T0)] - tr["truth/body/base_z_m"][np.searchsorted(tr["t"], r["ended_s"])]), knee_before_nm=at(g, .59), knee_after_nm=at(g, .8), sink_rad_s=(at(q, .85) - at(q, .75)) / .1), r, tr


def lone_knee(script=STOP):
    """The same fault, program and motor on one knee that hangs from a stand, while it lifts the foot."""
    r, tr = fast.execute("demo/scenarios/step.toml", extra=dict(script=str(fast.STACK / script), fault=[dict(t=.3, target="left_knee", type="drive_lost")])); q = tr["truth/left_knee/q_rad"]; v = tr["truth/left_knee/qd_rad_s"]
    return dict(ended=r["status"], furthest_rad=float(np.abs(q).max()), rest_speed_rad_s=float(np.abs(v[-100:]).max()), top_speed_rad_s=float(np.abs(v).max()))


def joints_at(robot, max_voltage=None):
    js = load.robot(fast.STACK / robot)
    for j in js:
        j["conf"].pop("servo.max_voltage", None)
        if max_voltage: j["conf"]["servo.max_voltage"] = max_voltage
    return js


def above(tr, limit):
    """studies/guard adds a check to the drive's program that shorts the windings at battery + 8 V. How many healthy drives would it trip here, and for how long are they above it?"""
    V = np.array([x for n, x in tr.items() if n.startswith("truth/") and n.endswith("/bus_v")]) > limit; return dict(limit_v=limit, drives_above=int(V.any(1).sum()), longest_ms=float(1e3 * V.sum(1).max() * (tr["t"][1] - tr["t"][0])))


def brake(who=None, max_voltage=None, supply=None, shared=True, robot=HEAVY, **k):
    """who: joints that move, all six if not given. max_voltage: None is the maker's 56 V."""
    s = fast.scenario("fast/scenarios/brake.toml"); a = dict(s["args"]); a["moves"] = {n: m for n, m in a["moves"].items() if who is None or n in who}; s = dict(s, args=a, supply=s["supply"] | (supply or {}))
    if not shared: v = s.pop("supply")["volts"]
    js = joints_at(robot, max_voltage)
    if not shared: js = [dict(j, motor=j["motor"] | dict(vbus=v), bus_supply=j["bus_supply"] | dict(v=v)) for j in js]
    r, tr = fast.execute(s, robot, joints=js, **k); I = sum(x for n, x in tr.items() if n.startswith("truth/") and n.endswith("/bus_a")); V = np.max([x for n, x in tr.items() if n.startswith("truth/") and n.endswith("/bus_v")], 0); trips = sum(bool(x.max() > 0) for n, x in tr.items() if n.startswith("truth/") and n.endswith("/fault"))
    return dict(moving="all six" if who is None else list(who), max_voltage=max_voltage or 56., shared=shared, ended=r["status"], verdict=r["verdict"], highest_rail_v=float(tr["truth/rail/v"].max()) if shared else None, lowest_rail_v=float(tr["truth/rail/v"].min()) if shared else None, highest_drive_v=float(V.max()), most_returned_a=float(-I.min()), most_drawn_a=float(I.max()), drives_tripped=trips, guard_check=above(tr, s["supply"]["volts"] + 8) if shared else None), r, tr


def bench():
    """One heavy knee alone on the same kind of supply, 1 mF and its own 0.47 mF: the test a builder would do first."""
    s = fast.scenario("fast/scenarios/brake.toml"); s = dict(s, args=dict(moves=dict(left_knee=[[.1, .6, 1.2], [.8, .3, 0.]])), check=[]); s.pop("world"); r, tr = fast.execute(s, "fast/robots/strong1"); return dict(moving=["left_knee"], ended=r["status"], highest_rail_v=float(tr["truth/rail/v"].max()), most_returned_a=float(-tr["truth/left_knee/bus_a"].min()))


def by_hand():
    """What a pencil says about the numbers above."""
    kd = .5 / (2 * math.pi) * 81                                            # N.m.s/rad at the joint: setting per motor turn, gear 9 to 1 squared
    return dict(knee_static_nm=(16.2 / 2 * 9.81) * .35 * math.sin(.1), damping_nm_s_rad=kd, sink_rad_s=lambda gear: (abs(gear) - .4057 - .0965 * abs(gear)) / kd, free_fall_s=.1 + math.sqrt(2 * .1 / 9.81))


def main():
    sw = {"left_knee": "switch"}; D = {}
    for k, a in dict(stop_all_wrist=dict(robot=STAND, script=STOP, target="left_wrist_roll"), stop_all_knee=dict(robot=STAND, script=STOP), stop_all_knee_holding_drives=dict(script=STOP), carry_on_wrist=dict(robot=STAND, target="left_wrist_roll"), carry_on_knee=dict(robot=STAND), carry_on_knee_no_guard=dict(robot=STAND, guard=10.), carry_on_knee_holding_drives={}, carry_on_bus_holding_drives=dict(target="bus:0", kind="bus_lost"), carry_on_knee_maker_code=dict(robot=STAND, levels=sw), carry_on_knee_holding_drives_maker_code=dict(levels=sw)).items(): D[k] = drop(**a)[0]; print(k, D[k]["ended"], "fell after", D[k]["fell_after_s"], "s, knee sinks", round(D[k]["sink_rad_s"], 3), flush=True)
    one = ("left_elbow",); B = {}
    for k, a in dict(old_environment_all_six=dict(shared=False), one_elbow=dict(who=one), all_six=dict(), all_six_battery_takes_it=dict(supply=dict(returns=True)), all_six_drives_set_to_40v=dict(max_voltage=40.), all_six_resistor=dict(supply=dict(clamp_v=40., clamp_ohm=1.)), all_six_stronger_resistor=dict(supply=dict(clamp_v=36., clamp_ohm=.5)), all_six_4_mf=dict(supply=dict(c_f=.004)), all_six_20_mf=dict(supply=dict(c_f=.02)), all_six_c1_factory_setting=dict(max_voltage=54.)).items(): B[k] = brake(**a)[0]; print(k, B[k]["ended"], {n: B[k][n] for n in ("highest_rail_v", "highest_drive_v", "most_returned_a", "most_drawn_a", "drives_tripped", "guard_check")}, flush=True)
    U = {k: [drop(unit=f"development:{u}", **a)[0]["fell_after_s"] for u in range(6)] for k, a in dict(stop_all_wrist=dict(robot=STAND, script=STOP, target="left_wrist_roll"), carry_on_wrist=dict(robot=STAND, target="left_wrist_roll"), carry_on_knee=dict(robot=STAND), carry_on_knee_no_guard=dict(robot=STAND, guard=10.), carry_on_knee_holding_drives={}).items()}; print("six robots whose joints differ:", U)
    h = by_hand(); c = D["carry_on_knee"]; b = B["all_six_battery_takes_it"]
    hand = dict(knee_static_nm=dict(simulated=-c["knee_before_nm"], by_hand=h["knee_static_nm"]), sink_rad_s=dict(simulated=c["sink_rad_s"], by_hand=h["sink_rad_s"](c["knee_after_nm"])), stop_all_not_before_s=dict(simulated=D["stop_all_wrist"]["fell_after_s"], by_hand=h["free_fall_s"]), battery_peak_v=dict(simulated=b["highest_rail_v"], by_hand=33.6 + .05 * b["most_returned_a"]))
    d = dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.robotscale", label="our simulation, one nominal unit unless said; the two maker_code rows execute the maker's control source in the left knee", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), one_knee_alone=lone_knee(), drive_lost=D, six_development_units_fell_after_s=U, shared_supply=B, one_knee_on_a_bench_supply=bench(), by_hand=hand)
    (fast.HERE / "robotscale.json").write_text(json.dumps(d, indent=1) + "\n"); print(json.dumps(dict(one=d["one_knee_alone"], bench=d["one_knee_on_a_bench_supply"], hand=hand), indent=1))


if __name__ == "__main__": sys.exit(main())
