"""Finite-volume heat conduction in a populated circuit board, written for this study.

Every copper layer is a sheet of square cells. Copper gaps are resolved on the 0.05 mm bitmap, so a gap
narrower than a cell still blocks heat. Plated holes join only the layers their own net reaches.
Units: W, K, mm in geometry, W/(m K) for conductivity. SPDX-License-Identifier: Apache-2.0
"""
import json, pathlib
import numpy as np
import scipy.sparse as sp
from scipy.linalg import expm
from scipy.sparse.linalg import splu

HERE = pathlib.Path(__file__).resolve().parent
# Material values are engineering estimates (no laminate sheet is named in the maker's files).
MAT = dict(k_cu=390., k_in=.8, k_z=.3, c_cu=3.45e6, c_fr=2.0e6, plating=.025)


class Net:
    """Thermal network: nodes with heat capacity, links, and ties to a fixed temperature."""
    def __init__(self):
        self.i, self.j, self.g, self.c, self.n = [], [], [], [], 0

    def nodes(self, cap):
        cap = np.atleast_1d(np.asarray(cap, float)); k = np.arange(self.n, self.n + len(cap))
        self.c.append(cap); self.n += len(cap); return k

    def link(self, a, b, g):
        a, b, g = np.broadcast_arrays(np.atleast_1d(a), np.atleast_1d(b), np.asarray(g, float))
        self.i.append(a.ravel()); self.j.append(b.ravel()); self.g.append(g.ravel())

    def matrix(self):
        i, j, g = map(np.concatenate, (self.i, self.j, self.g))
        m = sp.coo_matrix((np.r_[g, g, -g, -g], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (self.n, self.n))
        return m.tocsc(), np.concatenate(self.c)


def load(name="x1"):
    z = np.load(HERE / f"board_{name}.npz")
    sh = tuple(z["shape"])
    return dict(maps=np.unpackbits(z["maps"], axis=-1)[..., :sh[1]].astype(bool),
                outline=np.unpackbits(z["outline"], axis=-1)[:, :sh[1]].astype(bool),
                holes=z["holes"], meta=json.loads(str(z["meta"])))


def faces(cu, t_cu, t_fr, n, mat):
    """Conductance between neighbouring cells along the last axis from the fine bitmap (W/K).

    Each fine row carries heat straight from centre to centre; rows add in parallel. This never lets heat
    cross a gap for free, so it errs low and rises toward the true value as cells shrink."""
    r = 1. / (mat["k_cu"] * t_cu * 1e-3 * cu + mat["k_in"] * t_fr * 1e-3)
    H, W = cu.shape
    s = np.cumsum(np.c_[np.zeros(H), r], axis=1)
    at = lambda x: s[:, np.floor(x).astype(int)] + (x % 1) * r[:, np.minimum(np.floor(x).astype(int), W - 1)]
    mid = (np.arange(W // n) + .5) * n
    return (1. / (at(mid[1:]) - at(mid[:-1]))).reshape(H // n, n, -1).sum(axis=1)


class Board(Net):
    def __init__(self, geo, stack_cu, stack_fr, cell=.5, mat=None):
        super().__init__()
        mat = {**MAT, **(mat or {})}; self.mat = mat
        fine = geo["meta"]["fine_mm"]; n = round(cell / fine); self.cell = cell
        H, W = (geo["outline"].shape[0] // n) * n, (geo["outline"].shape[1] // n) * n
        maps, out = geo["maps"][:, :H, :W], geo["outline"][:H, :W]
        block = lambda a: a.reshape(H // n, n, W // n, n).mean(axis=(1, 3))
        inside = block(out) > .5
        self.shape = (len(maps),) + inside.shape
        self.id = np.full(self.shape, -1); A = (cell * 1e-3) ** 2; self.area = A
        cover = np.array([block(m) for m in maps]); self.cover = cover
        for l in range(len(maps)):
            t_fr = (stack_fr[l - 1] if l else 0) / 2 + (stack_fr[l] if l < len(stack_fr) else 0) / 2
            cap = A * 1e-3 * (stack_cu[l] * mat["c_cu"] * cover[l] + t_fr * mat["c_fr"])
            self.id[l][inside] = self.nodes(cap[inside])
            for ax in (0, 1):
                m = maps[l] if ax else maps[l].T
                g = faces(m, stack_cu[l], t_fr, n, mat); idx = self.id[l] if ax else self.id[l].T
                ok = (idx[:, 1:] >= 0) & (idx[:, :-1] >= 0)
                self.link(idx[:, :-1][ok], idx[:, 1:][ok], g[ok])
            if l:
                self.link(self.id[l - 1][inside], self.id[l][inside], mat["k_z"] * A / (stack_fr[l - 1] * 1e-3))
        for x, y, drill, bits in geo["holes"]:
            on = [l for l in range(len(maps)) if int(bits) >> l & 1]
            r, c = int(y / cell), int(x / cell)
            if not (0 <= r < inside.shape[0] and 0 <= c < inside.shape[1] and inside[r, c]):
                continue
            wall = np.pi * (drill - mat["plating"]) * mat["plating"] * 1e-6   # drill is the hole before plating
            for a, b in zip(on, on[1:]):
                dz = (sum(stack_fr[a:b]) + sum(stack_cu[a + 1:b]) + .5 * (stack_cu[a] + stack_cu[b])) * 1e-3
                self.link(self.id[a, r, c], self.id[b, r, c], mat["k_cu"] * wall / dz)

    def patch(self, layer, box):
        """Cells and overlap areas (m2) under a rectangle x, y, w, h in mm."""
        x, y, w, h = box; e = self.cell
        cut = lambda a, d, k: np.clip(np.minimum((np.arange(k) + 1) * e, a + d) - np.maximum(np.arange(k) * e, a), 0, None)
        a = np.outer(cut(y, h, self.shape[1]), cut(x, w, self.shape[2])) * 1e-6
        k = (a > 0) & (self.id[layer] >= 0)
        return self.id[layer][k], a[k]


class System:
    """C dT/dt = -(G) T + B u with T measured from ambient. Reduction keeps it stable and exact at the shifts."""
    def __init__(self, G, C, B, outputs):
        self.G, self.C, self.B, self.L = G.tocsc(), C, np.asarray(B), outputs

    def solve(self, shift=0.):
        return splu(self.G + sp.diags(self.C * shift, format="csc"), permc_spec="MMD_AT_PLUS_A",
                    options=dict(SymmetricMode=True))

    def steady(self):
        return self.solve().solve(self.B)

    def reduce(self, shifts=(0., .02, .5, 10., 200.)):
        used = np.abs(self.B).sum(axis=0) > 0
        V = np.concatenate([self.solve(s).solve(self.B[:, used]) for s in shifts], axis=1)
        w = np.sqrt(self.C)[:, None]
        q, s, _ = np.linalg.svd(V * w / np.linalg.norm(V * w, axis=0), full_matrices=False)
        V = q[:, s > 1e-10 * s[0]] / w                            # C-orthonormal
        return Small(V.T @ (self.G @ V), V.T @ self.B, self.L @ V)


class Small:
    """dx/dt = -A x + B u, y = L x"""
    def __init__(self, A, B, L):
        self.A, self.B, self.L = .5 * (A + A.T), B, L

    def dc(self):
        return self.L @ np.linalg.solve(self.A, self.B)

    def step(self, dt):
        n, m = self.B.shape; M = np.zeros((n + m, n + m)); M[:n, :n] = -self.A; M[:n, n:] = self.B
        e = expm(M * dt); return e[:n, :n], e[:n, n:]

    def rise(self, t):
        """Response of every output to a unit step of each input after time t."""
        return self.L @ self.step(t)[1]
