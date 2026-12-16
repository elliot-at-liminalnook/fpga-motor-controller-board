"""Cheap fingertip faces on the frozen P_priced design (simulation only).

What this does
  The frozen P_priced (team/final/candidates.py) keeps the REFERENCE's
  compliant face: a 55 mg plate on a pre-tensioned web (face_web, face_span),
  about 20 N/m to a 0.24 mm knee, then a ~20-28 kN/m backing with a 0.35 mm
  ramp and face_visc 0.3 s/m. Nobody has priced or justified that face. This
  module replaces ONLY the world face_* fields (and, for the rigid tip, nothing
  else) with faces derived from cited material data, then scores the six bench
  families against the frozen reference.

Face model in the bench (revc/force/bench/face.hpp, read 2026-12-16)
  A face plate of mass face_mass rides on face_spring (N/m) + face_dash (N s/m)
  + face_curve (tangent stiffness grows by face_curve N/m per m of compression,
  F = k0 x + face_curve x|x|/2 for a same-sign step) relative to the distal link.
  The object touches the plate; the force sensor reads the force the face
  transmits to the link (axis.hpp: base = face.transfer when face_mass > 0,
  else the contact force). There is NO relaxation memory in the face law: a
  Kelvin-Voigt dashpot is the only dissipation available. Material creep of a
  real silicone (a broad relaxation spectrum) is therefore represented only by
  a pessimistic Kelvin-Voigt bound (SIL_DOME_CREEP), see FACE.md.

Information rule: nothing in the controller changes. The face is plant only;
the free-air tare is re-measured on the device as it is (the declared procedure).
"""
from __future__ import annotations
import math
import numpy as np
from ..final import candidates as K
from ..final import bench as B
from ...spring import cable

# --------------------------------------------------------------------------
# Material data (labels: published / source / assumption)
# --------------------------------------------------------------------------
# Smooth-On Dragon Skin 30 (product page smooth-on.com/products/dragon-skin-30,
# read 2026-12-16): Shore 30A, 100 % modulus 86 psi, elongation 364 %.
PSI = 6894.757
DS30_M100 = 86 * PSI              # Pa, nominal stress at 100 % strain (published)
NU_SIL = 0.49                     # nearly incompressible (assumption, standard for silicone)
RHO_SIL = 1080.                   # kg/m^3 (assumption; typical cured silicone)
# TPU 95A printed modulus spread from manufacturers' TDS (read via search 2026-12-16):
# Bambu 9.2 MPa (ISO 527 XY), Polymaker 33.6 MPa (ISO 37), BASF 46.7-48.4 MPa,
# Ultimaker V2.01 56-67 MPa (ASTM D3039). Nominal 30 MPa, low bound 9.2 MPa.
TPU_E_NOM, TPU_E_LOW = 30e6, 9.2e6
NU_TPU = 0.45                     # assumption
RHO_TPU = 1220.                   # kg/m^3 (assumption, typical TPU)
# Loss factor: no verified published tan(delta) for Dragon Skin or TPU 95A was
# found in the time available (searches logged in FACE.md). ETA is an ASSUMED
# bracket for room-temperature silicone at 1-100 Hz; it sets only the
# Kelvin-Voigt dashpot. The result is shown insensitive to it (sweep).
ETA_NOM = 0.10
OMEGA_DASH = 2 * math.pi * 20.    # rad/s: contact transient band used to convert eta to a dashpot


def neo_hookean_E(m100):
    """Small-strain Young's modulus from the nominal stress at 100 % strain,
    neo-Hookean uniaxial: s = G (l - 1/l^2) at l = 2 -> s = 1.75 G, E = 3 G."""
    return 3. * m100 / 1.75


def gent_E(shore_a):
    """Gent (1958) Shore A -> E (MPa), the ASTM D2240 relation. Cited from the
    literature as commonly quoted; NOT re-read today (cross-check only)."""
    S = shore_a
    return .0981 * (56 + 7.62336 * S) / (.137505 * (254 - 2.54 * S)) * 1e6


E_DS30 = neo_hookean_E(DS30_M100)   # calculation: ~1.02 MPa


def flat_pad_k(E, t, d):
    """Bonded thin disc compressed over its whole face: apparent modulus
    E (1 + 2 S^2), shape factor S = d / (4 t) (Gent-Lindley bonded-block
    approximation for incompressible layers). k = E_c A / t."""
    S = d / (4 * t)
    return E * (1 + 2 * S * S) * math.pi * d * d / 4 / t


def hertz_F(x, E, nu, R):
    """Sphere (radius R, modulus E) on a rigid flat: F = 4/3 E* sqrt(R) x^1.5."""
    Es = E / (1 - nu * nu)
    return 4. / 3. * Es * math.sqrt(R) * np.power(np.maximum(x, 0.), 1.5)


def fit_quadratic(E, nu, R, Fmax=5.0, n=200):
    """Least-squares fit of F = k0 x + c x^2 / 2 to the Hertz curve between
    0.01 N and Fmax, weighted by 1/F (relative error). Returns k0, c, worst
    relative error over the range."""
    Es = E / (1 - nu * nu)
    F = np.geomspace(.01, Fmax, n)
    x = (F / (4. / 3. * Es * math.sqrt(R))) ** (2. / 3.)
    A = np.c_[x, x * x / 2] / F[:, None]
    k0, c = np.linalg.lstsq(A, np.ones_like(F), rcond=None)[0]
    worst = float(np.max(np.abs((k0 * x + c * x * x / 2) / F - 1)))
    return float(k0), float(c), worst


def dash(k, eta=ETA_NOM, omega=OMEGA_DASH):
    """Kelvin-Voigt dashpot with the same loss per cycle at omega: c = eta k / omega."""
    return eta * k / omega


# --------------------------------------------------------------------------
# Face geometries (design proposals, not owner commitments)
# --------------------------------------------------------------------------
PAD_D, PAD_T = .010, .002          # flat pad: 10 mm disc, 2 mm thick, cast on the printed tip
DOME_R, DOME_H = .008, .003        # dome: 8 mm radius cap, 3 mm high


def cap_mass(R, h, rho):
    """Spherical cap volume pi h^2 (3R - h) / 3; one third taken as the moving
    face mass (the rest moves with the tip). Assumption."""
    return rho * math.pi * h * h * (3 * R - h) / 3 / 3


ZERO = dict(face_mass=0., face_spring=0., face_dash=0., face_knee=0., face_stiff=0.,
            face_curve=0., face_web=0., face_span=0., face_ramp=0., face_grade=0.,
            face_visc=0.)


# The snapshot's face integrator (fixed-point velocity iteration, tendon.hpp
# require(j<48)) fails to converge when dash/mass is large: probe.py found
# c/m = 5.3e4 /s converges and 1.3e5 /s fails on every family (dev 0). Dashpots
# above DASH_CAP * mass are capped and the cap is recorded in CAPPED. For the
# stiff faces this cap removes almost all damping (SIL_FLAT eta_eff ~0.002);
# the stiff layer is in series with a ~1 kN/m object, so its damping changes
# the contact transient little (calculation in FACE.md).
DASH_CAP = 5e4
CAPPED = {}


def _capped(name, d, mass):
    if d > DASH_CAP * mass:
        CAPPED[name] = (d, DASH_CAP * mass)
        return DASH_CAP * mass
    return d


def linear_face(k, mass, eta=ETA_NOM, name=""):
    return ZERO | dict(face_mass=mass, face_spring=k, face_dash=_capped(name, dash(k, eta), mass))


def hertz_face(E, nu, R, mass, eta=ETA_NOM, tau=None, name=""):
    k0, c, _ = fit_quadratic(E, nu, R)
    k_mid = k0 + c * 3e-4          # tangent at 0.3 mm (about 1 N on the silicone dome)
    d = dash(k_mid, eta) if tau is None else tau * k_mid
    return ZERO | dict(face_mass=mass, face_spring=k0, face_curve=c, face_dash=_capped(name, d, mass))


M_DOME_SIL = cap_mass(DOME_R, DOME_H, RHO_SIL)
M_DOME_TPU = cap_mass(DOME_R, DOME_H, RHO_TPU)
M_PAD = RHO_SIL * math.pi * PAD_D ** 2 / 4 * PAD_T / 3

FACES = {
    "REF": None,                                         # frozen P_priced face (reference face)
    # Bare printed PLA/PETG tip, no layer. The cheap-drive snapshot requires
    # face_mass > 0 (plant.hpp "unsupported motor mechanics"), so "rigid" is a
    # 30 mg plate on 3e5 N/m, undamped: 15 um at 4.5 N (calculation).
    "RIGID": linear_face(3e5, 3e-5, 0., "RIGID"),
    "SIL_FLAT": linear_face(flat_pad_k(E_DS30, PAD_T, PAD_D), M_PAD, name="SIL_FLAT"),
    "SIL_DOME": hertz_face(E_DS30, NU_SIL, DOME_R, M_DOME_SIL, name="SIL_DOME"),
    "SIL_DOME_CREEP": hertz_face(E_DS30, NU_SIL, DOME_R, M_DOME_SIL, tau=.15, name="SIL_DOME_CREEP"),
    "TPU_DOME": hertz_face(TPU_E_NOM, NU_TPU, DOME_R, M_DOME_TPU, name="TPU_DOME"),
    "TPU_DOME_LOW": hertz_face(TPU_E_LOW, NU_TPU, DOME_R, M_DOME_TPU, name="TPU_DOME_LOW"),
}
# Threshold sweep: linear face, 30 mg, eta 0.1 (what low-force stiffness matters?)
for _k in (30., 100., 300., 1000., 3000., 10000., 1e5):
    FACES["LIN_%g" % _k] = linear_face(_k, 3e-5, name="LIN_%g" % _k)
# Mass sweep on a soft (300 N/m) face
for _m in (3e-4, 1e-3):
    FACES["LIN_300_M%g" % (_m * 1e3)] = linear_face(300., _m, name="LIN_300_M%g" % (_m * 1e3))
# Loss-factor sensitivity on the silicone dome
FACES["SIL_DOME_ETA0"] = hertz_face(E_DS30, NU_SIL, DOME_R, M_DOME_SIL, eta=0., name="SIL_DOME_ETA0")
FACES["SIL_DOME_ETA3"] = hertz_face(E_DS30, NU_SIL, DOME_R, M_DOME_SIL, eta=.3, name="SIL_DOME_ETA3")

SPREAD_SD = .15   # assumption: per-unit stiffness spread of a cast/printed face (lognormal sd)


def device_face(name, case):
    """World face fields for one device: nominal face with a per-unit stiffness
    spread drawn from the device's own index and material (plant only)."""
    f = FACES[name]
    if f is None or not f.get("face_spring"):
        return f
    key = sum(map(ord, str(case.material))) * 1009 + int(case.index)
    s = float(np.exp(np.random.default_rng([key, 4711]).normal(0., SPREAD_SD)))
    return f | {k: f[k] * s for k in ("face_spring", "face_curve", "face_dash")}


def P_face(name, case, condition="bench"):
    """Copy of team/final/candidates.P_priced with only the face fields changed."""
    q = cable(K._leader_drive(case), K.SPRING_K, 0.)
    q = q.modify(world=dict(guide_k=K.PIVOT_K, output_dry=0.), law=dict(guide=K.PIVOT_K))
    w = device_face(name, case)
    if w is not None:
        q = q.modify(world=w)
    return K._finish(q, condition, "sim", K.RELAX)


def table():
    """Rows describing each face (for the report and tests)."""
    out = []
    for n, f in FACES.items():
        if f is None:
            out.append(dict(face=n, note="reference face as in frozen P_priced"))
            continue
        out.append(dict(face=n, mass_mg=f["face_mass"] * 1e6, k0_N_m=f["face_spring"],
                        curve_N_m2=f["face_curve"], dash_Ns_m=f["face_dash"]))
    return out


if __name__ == "__main__":
    print("E_DS30 neo-Hookean %.3f MPa, Gent 30A %.3f MPa" % (E_DS30 / 1e6, gent_E(30) / 1e6))
    print("flat pad k %.4g N/m" % flat_pad_k(E_DS30, PAD_T, PAD_D))
    for E, nu, lab in ((E_DS30, NU_SIL, "sil"), (TPU_E_NOM, NU_TPU, "tpu"), (TPU_E_LOW, NU_TPU, "tpu_low")):
        print(lab, "fit k0 c worst", fit_quadratic(E, nu, DOME_R))
    for r in table():
        print(r)
    print("capped", CAPPED)
