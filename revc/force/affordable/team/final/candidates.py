"""Frozen final candidate set (simulation only; nothing here has been built).

Each candidate is a function  make(case, condition="bench") -> (profile, engine).
`engine(profile, job, change)` is the bench the profile runs on: the frozen
lab.engine for the reference and C_bench_cheap, this directory's snapshots
(team/final/bench.py) for every other candidate.

Information rule (PROTOCOL.md, team README): a deployed controller may use only
priced sensors, its own command history and constants from a declared
calibration procedure. Every law constant below is either a catalogue/nominal
design value (motors' drive catalogue, the nominal spring rate, the nominal
flexure rate) or the result of the declared FREE-AIR TARE procedure, which is
itself simulated on the device (the controller is asked for zero force while
open and the raw priced reading is averaged). No law or rig value is copied
from the device's hidden plant (case.world, gap, material, seed). The motor
plant of the cheap drives is the catalogue nominal plant, so the law equals it
by construction: that is optimistic (no unit-to-unit motor spread), and it
was the investigators' convention; the 'wear135' condition is the check
against a drifted motor.

Plant CONDITIONS are applied to the DEVICE plant before the tare is measured
(the tare is part of the deployed procedure, so it is done on the plant as it
is). `condition_world(q, condition, role)` returns the world changes; role is
"reference" or "candidate". See CONDITIONS below for what is shared.
"""
from __future__ import annotations
import numpy as np
from ... import lab
from .... import finger
from ...spring import cable
from .. import common as c
from . import bench as B
from . import drives as D   # frozen vendored copy of team/motors/drives.py

GF = 0.00980665

# ---- priced sensor -------------------------------------------------------------
# Phidgets 3132-class load cell (780 g). Copied from team/adversary/attack.py
# SENSOR["phidgets3132"] = dict(memory=.00195 * GF / GF * 1., beta=1.005):
# hysteresis max 390 mg total width -> +-0.195 gf = 0.00195 N half width
# (Phidgets load-cell table, per adversary), station gain residual +0.5 % ASSUMED.
# Noise, latency, creep stay at the bench's bridge values (force_rms .00104 N
# per sample at the bench rate): this is the "Phidgets-like cell" every
# investigator used (adversary 17:10, control 17:44, learn 17:49, adversary 18:02).
CELL = dict(memory=.00195, beta=1.005)

# ---- controller additions --------------------------------------------------------
# learn 17:49/17:55 (team/learn/sim law.def, build 203eabbf): relaxation
# predictor ON with its default settings relax_min .5, relax_jump .02,
# relax_t0 .05, relax_T .15, relax_max .002 (set a priori by learn; tune-48
# sensitivity in learn 17:57).
RELAX = dict(relax=1.)
# control 17:44 / 17:57 (team/control/sim law.def, build 590fea37): gated creep.
# creep_min .5, creep_jump .02 left at their law.def defaults, as control states.
CREEP_GATED = dict(creep_ki=1600., creep_max=.001, creep_vfc=1.5, creep_vmin=.0002)

# ---- drives (motors 17:50 import paths; dith copied from team/motors/candidates.py)
LEADER_DRIVE, LEADER_DITHER_N = "n20_10x10", 3.0   # 3 N as adversary/learn/control ran it
# (motors 17:48/17:50 recommended 4 N for wear margin; control 17:53 showed 4 N
# costs One gram under presliding; adversary 18:02 and learn 17:55 numbers are
# at 3 N. Frozen at 3 N; see NOMINATION.md.)


def dith(case, name, force_N, hz=239.):
    """Dither given as contact force (N), converted with the drive's N/A
    (verbatim copy of team/motors/candidates.py dith)."""
    q = D.make(case, name)
    return dict(dither=min(force_N / q.law["newton_A"], .95 * q.law["max_I"]),
                dither_hz=hz, dither_rad=.3)


# ---- priced mechanics (P_priced) ----------------------------------------------------
# mech 17:35: plain LINEAR catalogue series spring, nominal 2 kN/m, applied as
# spring.cable(q, 2000., 0.) (plant keeps the device's relative build spread,
# controller is told the nominal rate; mech: rate need not be calibrated).
SPRING_K = 2000.
# mech 17:30 / sweep.py 'hingeflex' and 'arch2' M2_flexure60: crossed-strip
# spring-steel flexure output pivot, no hinge friction, grounded return
# stiffness at the pad: world guide_k=k, output_dry=0; controller constant
# law guide=k. mech: <= 60-100 N/m; 60 N/m frozen (the value mech scored).
PIVOT_K = 60.


def free_air_tare(q, ms=60):
    """Declared procedure (verbatim copy of team/adversary/attack.py free_air_tare):
    hold zero request in free air, average the raw priced reading. Runs on the
    frozen bench (the added law terms are inactive at zero request)."""
    n = int(ms * finger.FS / 1000)
    u = np.array(q.device.inputs(1)[:n])
    names = list(finger.INPUT)
    u[:, names.index("target")] = 0.
    u[:, names.index("withdraw")] = 1.
    y = lab.run(q, u)
    tail = y.sensed[-n // 2:]
    return float(np.mean(tail))


# ---- plant conditions ----------------------------------------------------------------
def _w(q):
    return q.device.world | q.world


def condition_world(q, condition, role):
    """World changes for a plant condition. role: 'reference' | 'candidate'.

    bench     Frozen generator default. Cheap drives inherit the reference
              gear's presliding fields (pre, hard_share) on the devices where
              the generator drew them (motors 16:56, MOTORS.md section 4).
    rigid     pre=0, hard_share=0 on the CANDIDATE drive only: no gear
              presliding anywhere in the cheap gear. The reference keeps its
              own generator gear model, because those values were drawn for the
              reference gearbox; for the cheap gears they are an inherited
              assumption with no measurement. Investigators' leader numbers
              (adversary, learn, control 'n20cap_rigid') are under this condition.
    hinge4mN  output_dry=0.004 N at the pad on BOTH sides (adversary
              symmetric.py; mech 17:14/17:16). For P_priced this overrides the
              frictionless flexure: pessimistic, kept for symmetry.
    wear135   Candidate drive dry and per_load friction x1.35, law constants
              NOT re-identified (adversary creep.py 'wear1.35'; learn 17:49).
              Reference unchanged (its wear is not modelled; asymmetric by design).
    """
    if condition == "bench":
        return {}
    if condition == "rigid":
        return dict(pre=0., hard_share=0.) if role == "candidate" else {}
    if condition == "hinge4mN":
        return dict(output_dry=.004)
    if condition == "wear135":
        if role != "candidate":
            return {}
        w = _w(q)
        return {k: w[k] * 1.35 for k in ("dry", "per_load") if k in w}
    raise ValueError("unknown condition " + condition)


CONDITIONS = ("bench", "rigid", "hinge4mN", "wear135")


def reference(case, condition="bench"):
    """$805.02 reference hinge, frozen bench, frozen law (mode 1 legacy rig)."""
    q = lab.reference(case)
    return q.modify(world=condition_world(q, condition, "reference")), lab.engine


# ---- candidates ---------------------------------------------------------------------
def _finish(q, condition, snap, law, tare=True):
    q = q.modify(world=condition_world(q, condition, "candidate"))
    if tare:
        q = q.modify(law=dict(tare=free_air_tare(q)))
    return B.wrap(q, snap).modify(law=law), B.engine


def _leader_drive(case):
    return D.make(case, LEADER_DRIVE, after=dith(case, LEADER_DRIVE, LEADER_DITHER_N)).modify(rig=CELL)


def P_leader_relax(case, condition="bench"):
    """N20 10:1 + 10:1 capstan + MT6701 motor-shaft encoder, 3 N dither (motors
    17:50), Phidgets-like cell, free-air tare (adversary), REFERENCE cable and
    face mechanics (as the bench gives them), learn relax=1."""
    return _finish(_leader_drive(case), condition, "sim", RELAX)


def P_priced(case, condition="bench"):
    """P_leader_relax with the mechanics econ priced: linear 2 kN/m series
    spring (mech 17:35) and a 60 N/m spring-steel flexure output pivot (mech 17:30)."""
    q = cable(_leader_drive(case), SPRING_K, 0.)
    q = q.modify(world=dict(guide_k=PIVOT_K, output_dry=0.), law=dict(guide=PIVOT_K))
    return _finish(q, condition, "sim", RELAX)


def C_creep(case, condition="bench"):
    """P_leader_relax with control's GATED creep instead of relax (sim_creep snapshot)."""
    return _finish(_leader_drive(case), condition, "sim_creep", CREEP_GATED)


def C_fit0483(case, condition="bench"):
    """FIT0483 100:1 micro gearmotor + retrofitted 12-bit motor-shaft encoder
    (4096 counts per motor turn) + 10 N dither (motors 17:50), cell, tare, relax=1."""
    q = D.make(case, "micro", motor_counts=4096, after=dith(case, "micro", 10.)).modify(rig=CELL)
    return _finish(q, condition, "sim", RELAX)


def C_gm28(case, condition="bench"):
    """GM2804 gimbal motor direct + AS5048A, 0.3 N dither (motors candidates.py
    'gm28 dither 0.3 N'; computed with dith, 0.3/newton_A), cell, tare, relax=1."""
    q = D.make(case, "gm28", after=dith(case, "gm28", .3)).modify(rig=CELL)
    return _finish(q, condition, "sim", RELAX)


def C_bench_cheap(case, condition="bench"):
    """common.cheap(case,'gm28'): previous agent's mode 4 on the GM2804 with the
    reference's perfect bridge, cable and face (session start, for continuity;
    NOT a priced design). Frozen bench, no tare."""
    q = c.cheap(case, "gm28")
    return q.modify(world=condition_world(q, condition, "candidate")), lab.engine


CANDIDATES = dict(P_priced=P_priced, P_leader_relax=P_leader_relax, C_creep=C_creep,
                  C_fit0483=C_fit0483, C_gm28=C_gm28, C_bench_cheap=C_bench_cheap)


# Profile-only views for team/adversary/honesty.py (it needs case -> Profile).
def _profile_only(fn):
    def make(case):
        return fn(case)[0]
    make.__name__ = fn.__name__ + "_profile"
    return make


for _n, _f in list(CANDIDATES.items()):
    globals()[_n + "_profile"] = _profile_only(_f)
