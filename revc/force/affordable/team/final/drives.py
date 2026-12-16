# FROZEN VENDORED COPY for the final evaluation (team/final), copied 2026-12-16
# 18:15 EST from team/motors/drives.py, sha256
# d9433b9f031583e053af459c3f5e859b1253061a44cde6dffbb6ff1917a147cc, unchanged
# below this header except OUT. Owner of the original: motors investigator
# (docs/rev-c/force/affordable/team/MOTORS.md). Do not edit.
"""Cheap actuator catalogue run through the frozen finger bench.

Each Drive uses the frozen motors.Drive dataclass. Parameters marked ASSUMED
are engineering guesses with no datasheet; everything else cites a page read on
2026-12-16 (see docs/rev-c/force/affordable/team/MOTORS.md, 'Catalogue sources').

configure() copies prototype.configuration() (frozen) but accepts a Drive
object and an explicit backlash, so drives not in motors.drives() can run.
The bench keeps the reference's cable, compliant face and force sensor after
the transmission. A smart servo is modelled as its motor and gearbox driven by
OUR current loop; its own firmware, current sensor (input-side, per ROBOTIS)
and position loop are NOT modelled. That is optimistic for servos.

Usage: python3 -B -m revc.force.affordable.team.motors.drives [n] [pop]
"""
from __future__ import annotations
import sys, time
from math import pi
import numpy as np
from ... import motors as m, prototype as p
from ...lab import Profile
from .. import common as c

RPM = 2 * pi / 60
OUT = c.OUT / "final"  # vendored copy: never writes motors output


def dc(name, v, n, rpm, i0, R, stall_Nm, stall_A, radius, counts_per_output, mass_g, J, L,
       limit=None, peak=None, eta=None):
    """Brushed gearmotor from no-load and stall points (like motors.dc).

    kt from the no-load point: v = i0 R + kt n w0. Efficiency from the stall
    torque: eta = stall / (kt n (stall_A - i0)), capped at 0.65 unless given.
    """
    w0 = rpm * RPM
    kt = (v - i0 * R) / (w0 * n)
    e = eta if eta is not None else min(.65, stall_Nm / (kt * n * (stall_A - i0)))
    limit = limit if limit is not None else stall_A / 4      # quarter-stall working screen
    peak = peak if peak is not None else stall_A / 2
    return m.Drive(name, v, R, L, kt, J, n, e, radius, w0, i0, limit, peak,
                   2 * pi / counts_per_output, mass_g)


def catalogue():
    """Drive objects, backlash at the contact (m), price USD and source key."""
    d = m.drives()
    out = {}
    # Frozen baselines.
    out["gm28"] = (d["gm28"], 8e-6, 38.99, "prices.csv gm28")
    out["micro"] = (d["micro"], 1.3e-4, 11.90, "prices.csv micro")
    out["hpcb"] = (d["hpcb"], 1.3e-4, 32.45, "prices.csv hpcb")
    # GM2804 with a 5:1 capstan (cable) reduction. Same motor; drum radius
    # 3.8 mm becomes 19 mm output radius equivalent: mpr unchanged x 1/5.
    g = d["gm28"]
    out["gm28_cap5"] = (m.Drive("gm28_cap5", g.bus, g.R, g.L, g.kt, g.J, 5., .95, g.radius,
                                g.free / 5., g.loss, g.sustained, g.transient,
                                g.resolution / 5., g.mass_g + 15., g.pairs), 8e-6, 38.99 + 6.,
                        "gm28 + ASSUMED $6 capstan parts")
    # Cheap 2204 260KV gimbal motor (rcdrone.top listing $8.60, 24 g) with an
    # AS5600 12-bit board. kt from 260 rpm/V: ke = 60/(2 pi 260) = 0.0367 V s/rad
    # line-line peak; per-phase peak kt taken as that value (ASSUMED convention).
    # R 10 ohm line-line (ASSUMED, typical gimbal), J 1.5e-6 (ASSUMED, ~half GM2804).
    out["gm22"] = (m.Drive("gm22", 10., 5.0, .0012, .0367 * .9, 1.5e-6, 1., .96, .0030,
                           2400. * RPM, .03, .45, .7, 2 * pi / 4096., 26., 7), 8e-6,
                   8.60 + 3.0, "rcdrone.top 2204 260KV + ASSUMED $3 AS5600 board")
    # Pololu 5203: 1000:1 (986.41) HPCB 6 V: 33 rpm, 150 mA no load, 11 kg cm,
    # 1.5 A stall. 2.5 kg cm instantaneous gearbox ceiling. 12 CPR motor encoder.
    # Output radius 25 mm so 4.5 N needs 0.11 N m (< 0.245 N m ceiling).
    out["pololu1000"] = (dc("pololu1000", 6., 986.41, 33., .15, 4., 11 * m.KGCM, 1.5, .025,
                            12 * 986.41, 10.5, 5e-9, .00025), 4.4e-4, 43.95,
                         "pololu.com/product/5203; backlash 1 deg ASSUMED")
    # Feetech STS3215 12 V (C018/C047 class): 1/345, 45 rpm and 200 mA no load,
    # 30 kg cm and 2.7 A stall, backlash <= 0.5 deg (Waveshare ST3215 table),
    # 4096 counts per output turn. 35 mm horn radius = finger lever directly.
    # Rotor J 1e-8 ASSUMED (030-size cored motor). $22 Seeed.
    out["sts3215"] = (dc("sts3215", 12., 345., 45., .20, 12. / 2.7, 30 * m.KGCM, 2.7, .035,
                         4096., 55., 1e-8, .0006), .035 * .5 * pi / 180, 22.00,
                      "seeedstudio STS3215 $22; docs.waveshare.com/ST3215_Servo")
    # ROBOTIS XL330-M288-T at 5 V: 288.4:1, 103 rpm, 0.52 N m, 1.47 A stall.
    # No-load current not published: 0.08 A ASSUMED. Backlash not published:
    # 1 deg ASSUMED (plastic gears). 4096/rev at output. $27.49 robotis.us
    # (sold out when checked). Efficiency capped at 0.65 (stall data imply more).
    out["xl330"] = (dc("xl330", 5., 288.4, 103., .08, 5. / 1.47, .52, 1.47, .035, 4096., 18.,
                       6e-9, .0003), .035 * pi / 180, 27.49,
                    "emanual.robotis.com xl330-m288; robotis.us $27.49 sold out")
    # Pololu 6 V HPCB micro metal gearmotor family (pololu.com/category/60,
    # read 2026-12-16): 10:1 3300 rpm, 30:1 1100 rpm, 50:1 650 rpm; 150 mA free,
    # 1.5 A stall (theoretical); stall 0.17, 0.45, 0.74 kg cm. kt from the 10:1
    # no-load point, R = 6 V / 1.5 A = 4 ohm. Gear efficiency implied by stall:
    # 10:1 0.79, 30:1 0.70, 50:1 0.69, 1000:1 0.51 (calculation). Capstan
    # (Dyneema on printed drum) efficiency 0.95 ASSUMED. Encoder: MT6701 14-bit
    # on the motor back shaft (LCSC ~$1.2, 16384 counts per motor turn).
    # Drum radius chosen so 4.5 N at the contact needs about 0.3 A (design
    # rule from the band/load criterion, see MOTORS.md).
    kt = (6. - .15 * 4.) / (3300. * RPM * 10.)
    for name, gear, eta_g, cap, usd in (("n20_10x10", 10., .79, 10., 26.45),
                                         ("n20_30x3", 30., .70, 3., 26.45),
                                         ("n20_10", 10., .79, 1., 26.45)):
        n = gear * cap
        eta = eta_g * (.95 if cap > 1 else 1.)
        r = max(.0015, kt * n * eta / 15.)
        out[name] = (m.Drive(name, 6., 4., .00025, kt, 5e-9, n, eta, r, 3300. * RPM / cap,
                             .15, .375, .75, 2 * pi / (16384. * n), 10.5 + (8. if cap > 1 else 0.)),
                     1.3e-4 if cap == 1 else 1.3e-4 / cap, usd + 1.5 + (4. if cap > 1 else 0.),
                     "Pololu 6V HPCB table; Pololu #3061 10:1 HPCB $26.45 (1 pc; 22.39 at 25) cited; 30:1 price assumed equal; + $1.5 MT6701 + ASSUMED $4 capstan")
    return out


def configure(case, d, backlash, dc_override=None):
    """Copy of frozen prototype.configuration() taking a Drive object."""
    dc_ = d.pairs == 0 if dc_override is None else dc_override
    k = d.kt / d.mpr
    k_static = .52 if dc_ else .28
    dry = d.loss * k * k_static
    rub = .79 if dc_ else .90
    visc = max(0., (d.loss * k - dry * rub) / (d.free * d.radius))
    limit = 1.80 * d.transient if dc_ else 1.2 * d.transient
    heat = .36 * (d.dissipation(d.transient) - d.dissipation(d.sustained))
    rig = dict(brushed=float(dc_), carrier=4 if dc_ else 6, read_delay=1 if dc_ else 2,
               resolution=d.resolution, encoder_hz=20000. if dc_ else 10000.,
               threshold=limit, hold_limit=d.sustained, heat_j=heat,
               gate_loss=.001 if not dc_ else 0.,
               steps=1024 if dc_ else 1400, adc_A=2. * limit / 3600., adc_range=limit * 1.15,
               rms_A=.0007 if dc_ else .0014, force_period=5, force_rms=.00104,
               harmonic=.025 * k * d.loss if dc_ else .00072 / d.mpr,
               detent=6. if dc_ else (264. if d.pairs == 11 else 84.),
               cog_phase=.42, sensor_mass=.002)
    w = dict(r=d.R, l=d.L, kt=d.kt, inertia=d.J, radius=d.radius,
             ratio=d.ratio, bus=d.bus, feed=.16 if dc_ else .21,
             viscous=visc, dry=dry, per_load=1. / d.efficiency - 1.,
             sliding=rub, stribeck=.001 if dc_ else .00032,
             gap=backlash, commutation=0.,
             poles=d.pairs, guide_k=50., guide_b=.09,
             sigma_deg=0. if dc_ else .03, shape_deg=0. if dc_ else .25,
             angle_bias=0. if dc_ else .16, third_deg=0. if dc_ else .05)
    law = dict(dc=float(dc_), bus=d.bus, phase_R=d.R + w["feed"], phase_L=d.L, kt=d.kt,
               pairs=d.pairs, mpr=d.mpr, offset=0., max_I=d.transient,
               mass=d.inertia + .010, newton_A=k, drag=visc, coulomb=dry, spring=600.,
               spring_curve=8e5, traction=w["per_load"], takeup=w["gap"],
               kd=2 * .82 * np.sqrt(d.inertia * 6000.), tip=.002,
               max_speed=min(.09, d.free * d.radius * .85))
    return Profile(case, rig=rig, law=law, world=w)


def calibrate(q):
    """Set the controller's friction, drag, backlash and inertia constants to the
    plant's values: what an ideal individual calibration station would deliver."""
    w = q.world
    mpr = w["radius"] / w["ratio"]
    mass = w["inertia"] / mpr**2 + .010
    return q.modify(law=dict(coulomb=w["dry"], traction=w["per_load"], drag=w["viscous"],
                             takeup=w["gap"], mass=mass, phase_R=w["r"] + w["feed"],
                             kd=2 * .82 * np.sqrt(mass * 6000.)))


def make(case, name, dither=False, world=None, law=None, rig=None, motor_counts=None, after=None,
         calibrated=True):
    """motor_counts: replace the encoder by one with this many counts per MOTOR
    revolution (e.g. 4096 for a 12-bit magnetic encoder on the motor shaft).
    after: law fields applied after the mode 4 settings (e.g. reference_k)."""
    d, gap, _, _ = catalogue()[name]
    q = configure(case, d, gap)
    if motor_counts:
        q = q.modify(rig=dict(resolution=2 * np.pi / (motor_counts * d.ratio)))
    if world:
        q = q.modify(world=world)
        if calibrated:
            q = calibrate(q)
    if rig:
        q = q.modify(rig=rig)
    if law:
        q = q.modify(law=law)
    q = p.respond(q)
    if after:
        q = q.modify(law=after)
    if dither:
        f = max(1.2, 1.1 * (q.world["dry"] + q.world["per_load"] * 4.5))
        q = q.modify(law=dict(dither=min(f / q.law["newton_A"], .95 * q.law["max_I"]),
                              dither_hz=239., dither_rad=.30))
    return q


def summary():
    """Contact-referred screen (calculation) for every catalogue drive."""
    rows = []
    for name, (d, gap, usd, src) in catalogue().items():
        k = d.kt / d.mpr
        dc_ = d.pairs == 0
        dry = d.loss * k * (.52 if dc_ else .28)
        rows.append(dict(drive=name, usd=usd, source=src, ratio=d.ratio, mpr_mm=1e3 * d.mpr,
                         reflected_kg=round(d.inertia, 4), newton_per_A=round(k, 2),
                         dry_N=round(dry, 4), per_load=round(1 / d.efficiency - 1, 3),
                         friction_at_4p5N=round(dry + (1 / d.efficiency - 1) * 4.5, 3),
                         backlash_um=round(gap * 1e6, 1),
                         count_um=round(1e6 * d.mpr * d.ratio * d.resolution, 2),
                         peak_N=round(d.shaft(d.transient) / d.radius, 2),
                         free_mm_s=round(1e3 * d.free * d.radius, 1), mass_g=d.mass_g,
                         band_over_load_4p5=round((dry + (1 / d.efficiency - 1) * 4.5) / 4.5, 3),
                         # Copper heat holding 4.5 N and 6 N at the contact with the
                         # friction band unloading the motor (static, best case) and
                         # forward (worst case). Calculation; no thermal resistance known.
                         copper_W_4p5_best=round(d.dissipation(max(0., 4.5 - dry - (1 / d.efficiency - 1) * 4.5) / k), 3),
                         copper_W_4p5_fwd=round(d.dissipation((4.5 + dry + (1 / d.efficiency - 1) * 4.5) / k), 3),
                         copper_W_6_fwd=round(d.dissipation((6. + dry + (1 / d.efficiency - 1) * 6.) / k), 3)))
    return rows


def run(n=8, pop="development", names=None):
    cases = c.devices(pop, n)
    ref, _ = c.scorecard(c.reference, cases)
    rows = []
    for name in names or catalogue():
        for dither in (False, True):
            t = time.time()
            alt, _ = c.scorecard(lambda k: make(k, name, dither), cases)
            fam, mean = c.retention(ref, alt)
            row = dict(drive=name, dither=int(dither), retention=round(mean, 4),
                       **{f"f{k}": sum(alt[k]) for k in c.FAMILIES},
                       **{f"ref{k}": sum(ref[k]) for k in c.FAMILIES},
                       seconds=round(time.time() - t, 1))
            rows.append(row)
            print(row, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    c.save_csv(OUT / f"drives_{pop}{n}.csv", rows)
    c.save_csv(OUT / "drive_screen.csv", summary())
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "screen":
        for r in summary():
            print(r)
    else:
        run(int(a[0]) if a else 8, a[1] if len(a) > 1 else "development")
