"""Boards, parts, cooling and heat inputs for the thermal study. Sources are named beside each number.
SPDX-License-Identifier: Apache-2.0"""
import functools
import numpy as np
from scipy.optimize import brentq
from .conduct import Board, System, load

# moteus_x1.kicad_pcb lines 45-110: six copper layers of 0.07 mm and these laminate thicknesses.
CU = [.07] * 6
FR = [.239, .206, .218, .206, .239]
# Two more boards, used only as blind checks of the method: copper and laminate thickness from their own files. Their
# switches' junction-to-case values were not looked up; 1 and 2 K/W are assumptions, small beside the board's share.
OTHER = {"r5": dict(cu=[.035] * 4, fr=[.1, 1.24, .1], r_jc=1., aux=["U1", "U2", "U3", "U5", "U6"], shunts=["R11", "R14", "R17"]),
         "c1": dict(cu=[.035] * 4, fr=[.1, 1.24, .1], r_jc=2., aux=["U1", "U2", "U3", "U4", "U5"], shunts=["R6", "R9", "R12"])}
FETS = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]      # maker's order 0-5: phase A high, A low, B high, B low, C high, C low
SHUNTS = ["R14", "R15", "R16"]
AUX = ["U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8"]
# FDMT80080DC data sheet rev 3: p3 junction to case 0.8 (bottom drain) and 1.6 K/W (top source);
# p6 figure 13 transient curve; p7 case drawing: 8 x 8 mm body, top metal 3.86 x 4.09 mm.
R_BOTTOM, R_TOP = .8, 1.6
TOP_METAL = 3.86 * 4.09e-6; BODY = 64e-6
# Two-stage ladder fitted in fit_ladder() to points read by eye from figure 13 (about 10% reading error).
FIG13 = [(1e-4, .025), (1e-3, .10), (1e-2, .40), (3e-2, .70), (1e-1, .95)]


@functools.lru_cache
def fit_ladder():
    """C1, R1, C2, R2 (sum 0.8 K/W) between junction and drain pad reproducing the published curve."""
    from scipy.optimize import least_squares
    from .conduct import Small
    def curve(p):
        c1, r1, c2 = np.exp(p); r1 = min(r1, .79); r2 = R_BOTTOM - r1
        K = np.array([[1 / r1, -1 / r1], [-1 / r1, 1 / r1 + 1 / r2]]); w = np.array([c1, c2]) ** -.5
        s = Small(K * np.outer(w, w), np.array([[w[0]], [0.]]), np.array([[w[0], 0.]]))
        return np.array([s.rise(t)[0, 0] / R_BOTTOM for t, _ in FIG13])
    r = least_squares(lambda p: np.log(curve(p)) - np.log([v for _, v in FIG13]), np.log([.003, .2, .04]))
    c1, r1, c2 = np.exp(r.x); return c1, r1, c2, R_BOTTOM - r1, curve(r.x)


OUT = FETS + ["thermistor"] + ["pad_" + q for q in FETS] + ["housing_W"]
IN = ["J" + q for q in FETS] + SHUNTS + ["aux", "housing"]


def build(cell=.5, h_front=15., h_back=None, component_J=4.5, mat=None, top=None, back=None, corners=None, geo=None,
          foot=None, other=None):
    """Assemble one board and cooling choice.

    top     dict(g=W/K from each package top to a plate, plate_G=W/K plate to its surroundings, plate_C=J/K,
            to='air'|'housing')
    back    dict(h=W/m2K through a gap pad on the solder side, keep=mm radius left open round the encoder)
    corners W/K per mounting screw to the housing
    foot    replacement device: dict(w, l, r_board, r_top, c, body) smaller footprint for a like-for-like test
    """
    o = OTHER[other] if other else dict(cu=CU, fr=FR, r_jc=None, aux=AUX, shunts=SHUNTS)
    geo = geo or load(other or "x1"); P = geo["meta"]["parts"]; last = len(o["cu"]) - 1
    b = Board(geo, o["cu"], o["fr"], cell, mat); h_back = h_front if h_back is None else h_back
    amb = b.nodes(1.)[0]; hous = b.nodes(1.)[0]        # fixed temperatures, eliminated below
    inside = b.id[0] >= 0; A = b.area
    cells = b.id[b.id >= 0]
    B = {}
    J, T, pads = [], [], []
    covered = np.zeros(inside.shape)
    c1, r1, c2, r2, _ = fit_ladder()
    extra = np.full(len(cells), component_J / len(cells))    # connectors, capacitors, magnetics spread evenly
    for q in FETS:
        pad = max(P[q]["pads"], key=lambda p: p[4] * p[5])           # the drain land
        if foot:
            w, l = foot["w"], foot["l"]; r1_, r2_, rt = foot["r_board"] * .4, foot["r_board"] * .6, foot["r_top"]
            c1_, c2_, body = foot["c"] * .3, foot["c"] * .7, foot["body"]
        else:
            w, l, r1_, r2_, rt, c1_, c2_, body = pad[4], pad[5], r1, r2, R_TOP, c1, c2, BODY
            if other: r1_, r2_, rt, body = .1 * o["r_jc"], .9 * o["r_jc"], 20., P[q]["box"][2] * P[q]["box"][3] * 1e-6
        k, a = b.patch(0, (pad[2] - w / 2, pad[3] - l / 2, w, l))
        j, m, t = b.nodes([c1_, c2_, .05 * body / BODY])     # 0.05 J/K: top clip and moulding, estimate
        b.link(j, m, 1 / r1_); b.link(m, k, a / a.sum() / r2_); b.link(j, t, 1 / rt)
        b.link(t, amb, h_front * body)
        x, y, ww, hh = P[q]["box"]; cy, cx = np.mgrid[:inside.shape[0], :inside.shape[1]]
        covered[(np.abs((cx + .5) * cell - x - ww / 2) < 4) & (np.abs((cy + .5) * cell - y - hh / 2) < 4)] = 1
        J.append(j); T.append(t); pads.append((k, a / a.sum()))
    b.link(b.id[0][inside], amb, h_front * A * (1 - covered[inside]))
    if back:
        cy, cx = np.mgrid[:inside.shape[0], :inside.shape[1]]
        mid = [P["U7"]["pads"][0][2], P["U7"]["pads"][0][3]]
        clear = np.hypot((cx + .5) * cell - 28.05, (cy + .5) * cell - 28.05) > back["keep"]
        b.link(b.id[-1][inside & clear], hous, back["h"] * A); b.link(b.id[-1][inside & ~clear], amb, h_back * A)
    else:
        b.link(b.id[-1][inside], amb, h_back * A)
    if corners:
        for m in ("M1", "M2", "M3", "M4"):
            x, y, w, l = P[m]["box"]
            for layer in (0, 5):
                k, a = b.patch(layer, (x, y, w, l)); b.link(k, hous, corners / 2 * a / a.sum())
    if top:
        s = b.nodes(top["plate_C"])[0]
        for t in T: b.link(t, s, top["g"])
        b.link(s, hous if top.get("to") == "housing" else amb, top["plate_G"])
    G, C = b.matrix(); C[cells] += extra
    n = b.n; F = np.zeros((n, len(IN)))
    for i, j in enumerate(J): F[j, i] = 1.
    for i, r in enumerate(o["shunts"]):
        for p in P[r]["pads"]:
            k, a = b.patch(0, (p[2] - p[4] / 2, p[3] - p[5] / 2, p[4], p[5])); np.add.at(F[:, 6 + i], k, .5 * a / a.sum())
    for r in o["aux"]:
        k, a = b.patch(last if P[r]["back"] else 0, P[r]["box"]); np.add.at(F[:, 9], k, a / a.sum() / len(o["aux"]))
    keep = np.r_[np.arange(amb), np.arange(hous + 1, n)]
    gh = -np.asarray(G[keep][:, [hous]].todense()).ravel()       # heat in per kelvin of housing above ambient
    F = F[keep]; F[:, 10] = gh
    pos = np.full(n, -1); pos[keep] = np.arange(len(keep))
    L = np.zeros((len(OUT), len(keep)))
    for i, j in enumerate(J): L[i, pos[j]] = 1.
    t = P[geo["meta"]["thermistor"]]; k, a = b.patch(last if t["back"] else 0, t["box"]); np.add.at(L[6], pos[k], a / a.sum())
    for i, (k, a) in enumerate(pads): np.add.at(L[7 + i], pos[k], a)
    L[13] = gh                                                    # plus the housing's own temperature term
    s = System(G[keep][:, keep], C[keep], F, L); s.housing_G = gh.sum(); s.board = b; s.pos = pos
    return s


def r_lab(sys):
    """Thermistor rise per watt with no motor current, the way the maker measured it: 2025-06-26 post, step 1.

    ASSUMPTION: 70% of the idle heat comes from the six switches and 30% from the control electronics. The post says
    only that voltage and switching rate were stepped. idle_share() gives 0.40 to 0.97 over the maker's 30 idle points,
    mean 0.71. run.py margin shows what 50% and 90% do to the pulses."""
    u = np.zeros(len(IN)); u[:6] = .7 / 6; u[9] = .3
    return float((sys.L @ sys.solve().solve(sys.B @ u))[6])


def fit_h(target, **kw):
    return brentq(lambda lh: r_lab(build(h_front=np.exp(lh), **kw)) - target, np.log(3), np.log(400), xtol=2e-3)


def idle_share():
    """Switching heat (fitted 0.451 uJ/V per leg) as a share of the maker's idle watts, mpat.html:3108-3113, V across, Hz down."""
    V = np.array([12, 24, 36, 48, 54.]); hz = np.array([15, 20, 24, 30, 40, 60.]) * 1e3
    k0 = np.array([[.615, .983, 1.266, 1.501, 1.652], [.744, 1.025, 1.468, 1.825, 2.051], [.822, 1.325, 1.618, 2.025, 2.321],
                   [1.119, 1.403, 1.824, 2.326, 2.622], [1.135, 1.662, 2.251, 2.811, 3.253], [1.465, 2.222, 3.094, 4.130, 4.501]])
    return 3 * hz[:, None] * 4.51e-7 * V / k0
