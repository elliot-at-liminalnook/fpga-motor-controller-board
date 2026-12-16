"""Force constant of a $0.52 disc magnet and a small hand-wound coil (calculation).

Magnet: axially magnetised N52 disc, 6.35 mm x 3.175 mm (K&J D42-N52 listing).
Model: uniform magnetisation = surface current K = Br/mu0 on the cylinder side,
discretised into current loops. Radial field of each loop from the exact
elliptic-integral expression; force on the coil = sum over turns of i*2*pi*a*B_r.
Br = 1.45 T is an assumed N52 value (not read from a datasheet this session:
unverified); the force constant scales linearly with it.
Wire: AWG36, 0.14 mm insulated pitch and 1.36 ohm/m are assumed table values
(unverified). Run: team/run python3 -B -m revc.force.affordable.team.wild.coil
"""
from __future__ import annotations
import numpy as np
from scipy.special import ellipk, ellipe

MU0 = 4e-7 * np.pi


def loop_br(R, I, r, z):
    """Radial flux density (T) of a circular loop radius R, current I, at (r, z)."""
    r = np.maximum(r, 1e-12)
    m = 4 * R * r / ((R + r) ** 2 + z ** 2)
    pre = MU0 * I / (2 * np.pi) * z / (r * np.sqrt((R + r) ** 2 + z ** 2))
    return pre * (-ellipk(m) + (R * R + r * r + z * z) / ((R - r) ** 2 + z * z) * ellipe(m))


def magnet_br(r, z, Rm=3.175e-3, t=3.175e-3, Br=1.45, n=200):
    """B_r at (r, z); z measured from the magnet's mid-plane."""
    zs = (np.arange(n) + .5) / n * t - t / 2
    I = Br / MU0 * t / n
    return sum(loop_br(Rm, I, r, z - zi) for zi in zs)


def coil(offset, a_in=3.6e-3, build=1.0e-3, length=3.0e-3, pitch=0.14e-3, fill=0.8,
         ohm_per_m=1.36, Br=1.45):
    """Force constant (N/A) and resistance of a coil whose centre sits `offset`
    from the magnet's top face (positive = beyond the face)."""
    nr = max(1, int(build / pitch)); nz = max(1, int(length / pitch))
    rs = a_in + (np.arange(nr) + .5) * build / nr
    zs = 3.175e-3 / 2 + offset + (np.arange(nz) + .5) * length / nz - length / 2
    turns = nr * nz * fill
    bl = 0.
    for a in rs:
        bl += fill * np.sum(2 * np.pi * a * magnet_br(a, zs, Br=Br))
    wire = turns * 2 * np.pi * np.mean(rs)
    return abs(bl), turns, wire * ohm_per_m


def run():
    rows = []
    for off in (-2e-3, -1e-3, 0., 1e-3, 2e-3):
        bl, n, R = coil(off)
        i = .05 / bl
        rows.append(dict(offset_mm=1e3 * off, BL_N_per_A=round(bl, 4), turns=round(n), R_ohm=round(R, 2),
                         amps_for_50mN=round(i, 3), watts_for_50mN=round(i * i * R, 3),
                         watts_for_2gf=round((2 * .00980665 / bl) ** 2 * R, 5)))
        print(rows[-1])
    from ..common import save_csv, OUT
    save_csv(OUT / "wild" / "coil.csv", rows)
    return rows


if __name__ == "__main__":
    run()
