"""Freeze v2 candidate set (simulation only; nothing here has been built).

Each candidate is make(case, condition="bench") -> (profile, engine), the same
interface as team/final/candidates.py (v1, imported READ-ONLY, never edited).
Every candidate except the v1 anchor runs on the v1 frozen snapshot engine
team/final/bench.py ('sim', relax predictor build 98b282da...).

What v2 adds to v1 P_priced (origins in NOMINATION.md):
  FACE   cast Dragon Skin 30 drum face with a cushion over a domed backing,
         team/face 'DRUM_DS30_CUSHION' (exact face_* fields, with face's own
         per-unit face stiffness/gap spread, device_face), vendored v_faces.py.
  SPREAD calib truth.SPREAD per-unit spread applied to the PLANT (motor,
         transmission, current sense and the cell's gain/zero/non-linearity),
         spread/arms.py draw() with its salted per-device generator, vendored
         v_arms.py / v_truth.py. Deterministic per device.
  CALIB  the deployable recipe: one station gain point (arms.station_gain),
         settled power-up breakaway Coulomb ID (arms.breakaway/coulomb_from;
         spread arm e, 3 N dither for the N20, the drive's own dither for the
         FIT0483), the calib2 station SELF-TEST 'sel' (recipes.pick over
         e, e_tr0, e_tr50), then a free-air tare on the plant as used.

Information rule. Law constants come only from: catalogue/nominal values
(drive catalogue, nominal spring and flexure rate), the station procedures
(station reference cell, the unit's own commanded current, own encoder, own
bridge) and the free-air tare. Nothing reads the device's hidden plant into
the law. test_final2.py checks the set of law constants that differ from the
nominal design and that each equals a procedure output.

Tare: the bench has no pose change and no temperature drift between the tare
and use, so a tare taken on the plant as used (after the plant condition is
applied) IS the per-approach tare in the pose of use. That is the procedure
assumed (attack2 18:57/19:05 showed a stale tare or a pose change fails); the
simulation cannot show the cost of doing it, only the result when it is done.

Commissioning vs condition: calibration runs on the NEW unit; the plant
condition (wear135) is applied AFTER commissioning and the constants are NOT
re-identified (as v1). The tare is re-taken (per approach).
"""
from __future__ import annotations
import hashlib
import numpy as np
from ...spring import cable
from ..final import candidates as K1, bench as B, drives as D
from . import v_arms as A, v_recipes as R, v_faces as F

FACE = "DRUM_DS30_CUSHION"
FIT_DITHER_N = 10.0      # motors 17:50 / tier100 micro_lean_enc
FIT_COUNTS = 4096        # retrofitted 12-bit motor-shaft encoder
CONDITIONS = ("bench", "wear135")


# ---------------------------------------------------------------- nominal designs
def priced_mech(q):
    """P_priced mechanics (v1 candidates.P_priced): 2 kN/m linear spring, 60 N/m flexure."""
    q = cable(q, K1.SPRING_K, 0.)
    return q.modify(world=dict(guide_k=K1.PIVOT_K, output_dry=0.), law=dict(guide=K1.PIVOT_K))


def n20_drive(case):
    """N20 10:1 + 10:1 capstan + MT6701, 3 N dither, Phidgets-like cell (v1)."""
    return K1._leader_drive(case)


def fit_drive(case):
    """FIT0483 100:1 + 12-bit motor-shaft encoder + 10 N dither + cell (tier100 micro_lean_enc)."""
    q = D.make(case, "micro", motor_counts=FIT_COUNTS, after=K1.dith(case, "micro", FIT_DITHER_N))
    return q.modify(rig=K1.CELL)


def device_face(case):
    """face's device_face(FACE, case) with the population seed in the generator key.

    Auditor fix 2026-12-16 19:40: faces.device_face keys its generator on
    (material, index) only, and material = PADS[index % 8], so device i got the
    SAME face stiffness and gap draw in every population (development, choice,
    transfer, the v1 and v2 finals). The v2 final would then repeat face draws
    that the face investigator scored on transfer 0-63. Same formulas and
    constants (faces.SPREAD_SD, faces.GAP_SD); only the key adds case.seed, so
    each population gets fresh, deterministic face draws."""
    f = F.FACES[FACE]
    h = hashlib.sha256(f"final2-face:{case.seed}:{case.index}".encode()).digest()
    rng = np.random.default_rng([int.from_bytes(h[:8], "little"), 4711])
    s = float(np.exp(rng.normal(0., F.SPREAD_SD)))
    out = f | {k: f[k] * s for k in ("face_spring", "face_curve", "face_dash")}
    if f.get("face_knee"):
        out["face_knee"] = max(3e-5, f["face_knee"] + rng.normal(0., F.GAP_SD))
    return out


def nominal(case, drive=n20_drive, face=True):
    """Design as catalogued, before unit spread, calibration and tare."""
    q = priced_mech(drive(case))
    if face:
        q = q.modify(world=device_face(case))
    return q


# ---------------------------------------------------------------- calibration
DEPLOYED_LAW_KEYS = ("load_scale", "coulomb", "traction", "tare")

# The station's own stop, replacing EVERY test-object contact field of the world
# (bench/world.def: pad, power, dissipation, the g/t relaxation modes, the
# rounded-object contact law). Auditor fix 2026-12-16 19:40: the station gain
# point (stop_steps) inherited the device's test object completely, and calib2's
# self-test (recipes.STATION_WORLD) replaced only pad and load_mass, so it still
# pressed with the test object's deflection exponent and viscoelastic
# relaxation (wu_a/wu_b/delayed). The station stop is linear (power 1, as
# unseen.surface 'hard'), pad 0.2 mm at 1 N (calib2's station value), with no
# relaxation. No reference, design decision (auditor). Breakaway and the
# free-air tare are in free air and do not touch the object.
STATION_OBJECT = dict(pad=R.STATION_WORLD["pad"], power=1., dissipation=0.,
                      g1=0., g2=0., g3=0., t1=.005, t2=.1, t3=1.5,
                      contact_law=0., indenter=0., film=0., elasticity=0.)


def commission(case, q0, station_object=STATION_OBJECT):
    """Unit spread on the plant, then the deployable station recipe.

    Returns (q, law, info): q = the unit's plant (spread applied), law = the
    constants written to the unit (without tare), info = procedure outputs only.
    Mirrors calib2 recipes.build(case, which=('sel',)) for the arms e, e_tr0,
    e_tr50, with the same generators (seeds case.index and 20000+case.index),
    except that the station procedures press the station's own stop
    (station_object) instead of the device's test object. station_object=None
    reproduces calib2 exactly (test T5 only)."""
    world, rig = A.draw(case, q0)
    q = q0.modify(world=world, rig=rig)
    st = q.modify(world=station_object) if station_object else q   # the unit on the station
    rng = np.random.default_rng(case.index)
    ls, ref_N, st_s, tries = A.station_gain(st, rng)
    bk = A.breakaway(q)
    cou, fallback, raw = A.coulomb_from(bk, q)
    tr0 = q0.law["traction"]
    base = dict(load_scale=ls, coulomb=cou)
    arms = dict(e=base, e_tr0=base | dict(traction=0.), e_tr50=base | dict(traction=.5 * tr0))
    profiles = {k: A.finish(q, v) for k, v in arms.items()}
    if station_object:     # self-test on the station stop (selftest then sets pad, load_mass)
        profiles = {k: p.modify(world=station_object) for k, p in profiles.items()}
    pick, tests, secs = R.pick(profiles, np.random.default_rng(20_000 + case.index))
    info = dict(sel_pick=pick, station_gain_s=st_s, selftest_s=secs, bk_fallback=int(fallback),
                load_scale=ls, coulomb=cou)
    return q, arms[pick], info


def calibrated(case, condition, drive=n20_drive, face=True, want_info=False,
               station_object=STATION_OBJECT):
    q0 = nominal(case, drive, face)
    q, law, info = commission(case, q0, station_object)
    q = q.modify(world=K1.condition_world(q, condition, "candidate"))
    p = A.finish(q, law)          # free-air tare on the plant as used, sim snapshot, relax=1
    return (p, B.engine, info) if want_info else (p, B.engine)


# ---------------------------------------------------------------- candidates
def V2_priced(case, condition="bench"):
    """v1 P_priced + DS30 drum/cushion face + unit spread + deployable calibration."""
    return calibrated(case, condition, n20_drive, True)


def V2_priced_refface(case, condition="bench"):
    """V2_priced with the REFERENCE face (isolates the face's cost)."""
    return calibrated(case, condition, n20_drive, False)


def V2_fit0483(case, condition="bench"):
    """tier100 micro_lean_enc ($114.54) + the same face, spread and calibration."""
    return calibrated(case, condition, fit_drive, True)


def V1_P_priced(case, condition="bench"):
    """v1 P_priced, unchanged (continuity anchor; no spread, no station calibration)."""
    return K1.P_priced(case, condition)


reference = K1.reference

CANDIDATES = dict(V2_priced=V2_priced, V2_fit0483=V2_fit0483,
                  V1_P_priced=V1_P_priced, V2_priced_refface=V2_priced_refface)


def _profile_only(fn):
    def make(case):
        return fn(case)[0]
    make.__name__ = fn.__name__ + "_profile"
    return make


for _n, _f in list(CANDIDATES.items()):
    globals()[_n + "_profile"] = _profile_only(_f)
