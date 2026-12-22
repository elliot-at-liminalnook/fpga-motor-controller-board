# SPDX-License-Identifier: MIT
"""Current-to-output-torque models, numpy only. Every fit sees training rows only."""
import numpy as np
from data import DAHL, KEYS, LUGRE, STOP
IX = {k: n for n, k in enumerate(KEYS)}
CUR = ("i10", "i25", "i50", "i100")
ML = [IX[k] for k in ("i10", "i50", "i100", "v", "a", "di", "dahl0", "dahl2", "dahl4", "stop0", "stop2", "stop4")]


def design(kind, X, c, k):
    """Physics models, linear once the current filter `c` and memory shape `k` are chosen."""
    i, v, a = X[:, IX[CUR[c]]], X[:, IX["v"]], X[:, IX["a"]]; o = np.ones_like(i); m = np.abs(i)
    if kind == "straight line": return np.c_[i, o]
    if kind == "Coulomb+viscous": return np.c_[i, o, -np.tanh(v / 0.02), -v, -a]
    if kind == "Dahl+load":
        z = X[:, IX[f"dahl{k}"]]; return np.c_[i, o, -z, -z * m, -v, -a]
    if kind == "Dahl+load+Stribeck":
        z = X[:, IX[f"dahl{k // 3}"]]; s = np.exp(-(v / (0.05, 0.15, 0.4)[k % 3]) ** 2)
        return np.c_[i, o, -z, -z * m, -z * s, -z * m * s, -v, -a]
    if kind == "LuGre+load":
        z, dz = X[:, IX[f"lug{k}"]], X[:, IX[f"dlug{k}"]]; return np.c_[i, o, -z, -z * m, -dz, -v, -a]
    if kind == "Maxwell slip+load":
        Z = X[:, IX["stop0"]:IX["stop0"] + len(STOP)]; return np.c_[i, o, -Z, -Z * m[:, None], -v, -a]
    raise ValueError(kind)


GRID = {"straight line": 1, "Coulomb+viscous": 1, "Dahl+load": len(DAHL), "Dahl+load+Stribeck": 3 * len(DAHL), "LuGre+load": len(LUGRE), "Maxwell slip+load": 1}
PHYSICS = list(GRID)


def lsq(A, y, ridge=1e-4):
    s = np.sqrt(np.mean(A**2, 0)) + 1e-12; B = A / s
    return np.linalg.solve(B.T @ B / len(B) + ridge * np.eye(B.shape[1]), B.T @ y / len(B)) / s


class Physics:
    def __init__(self, kind): self.kind = kind
    def fit(self, X, y, g=None):
        best = None
        for c in range(len(CUR)):
            for k in range(GRID[self.kind]):
                A = design(self.kind, X, c, k); w = lsq(A, y); e = np.mean((A @ w - y) ** 2)
                if best is None or e < best[0]: best = (e, c, k, w)
        _, self.c, self.k, self.w = best; return self
    def basis(self, X): return design(self.kind, X, self.c, self.k)
    def predict(self, X): return self.basis(X) @ self.w


class Trees:
    """Gradient-boosted regression trees on 32-bin histograms, squared error."""
    def __init__(self, rounds=150, depth=4, rate=0.08, leaf=60, cols=ML, seed=0): self.p = rounds, depth, rate, leaf; self.cols = cols; self.seed = seed
    def bins(self, X): return np.column_stack([np.searchsorted(e, X[:, c]) for e, c in zip(self.edges, self.cols)])
    def fit(self, X, y, g=None):
        rounds, depth, rate, leaf = self.p; rng = np.random.default_rng(self.seed)
        self.edges = [np.unique(np.quantile(X[:, c], np.linspace(0, 1, 33)[1:-1])) for c in self.cols]
        B = self.bins(X); F = B.shape[1]; nb = 32; self.base = y.mean(); r = y - self.base; self.trees = []
        for _ in range(rounds):
            row = rng.random(len(y)) < 0.5; b, ry = B[row], r[row]; node = np.zeros(len(ry), int); tree = []
            for d in range(depth):
                m = 1 << d; S = np.empty((F, m, nb)); N = np.empty((F, m, nb))
                for f in range(F):
                    key = node * nb + b[:, f]; S[f] = np.bincount(key, ry, m * nb).reshape(m, nb); N[f] = np.bincount(key, minlength=m * nb).reshape(m, nb)
                Sl, Nl = S.cumsum(2), N.cumsum(2); St, Nt = Sl[:, :, -1:], Nl[:, :, -1:]; Sr, Nr = St - Sl, Nt - Nl
                gain = np.where((Nl >= leaf) & (Nr >= leaf), Sl**2 / (Nl + 1) + Sr**2 / (Nr + 1) - St**2 / (Nt + 1), -1)
                flat = gain.transpose(1, 0, 2).reshape(m, -1); j = flat.argmax(1); f, cut = j // nb, j % nb
                cut = np.where(flat[np.arange(m), j] > 0, cut, nb)                   # nb = everything goes left
                tree.append((f, cut)); node = 2 * node + (b[np.arange(len(node)), f[node]] > cut[node])
            m = 1 << depth; val = rate * np.bincount(node, ry, m) / (np.bincount(node, minlength=m) + 5)
            self.trees.append((tree, val)); r -= self.one(B, tree, val)
        return self
    @staticmethod
    def one(B, tree, val):
        node = np.zeros(len(B), int); a = np.arange(len(B))
        for f, cut in tree: node = 2 * node + (B[a, f[node]] > cut[node])
        return val[node]
    def predict(self, X):
        B = self.bins(X); return self.base + sum(self.one(B, t, v) for t, v in self.trees)


class Net:
    """Two hidden layers of tanh units, Adam, weight decay."""
    def __init__(self, h=24, steps=4000, decay=1e-3, cols=ML, seed=0): self.h, self.steps, self.decay, self.cols, self.seed = h, steps, decay, cols, seed
    def fit(self, X, y, g=None):
        rng = np.random.default_rng(self.seed); X = X[:, self.cols]; self.m, self.s = X.mean(0), X.std(0) + 1e-9; self.ym, self.ys = y.mean(), y.std()
        Z, t = np.clip((X - self.m) / self.s, -5, 5), (y - self.ym) / self.ys; n = [Z.shape[1], self.h, self.h, 1]
        W = [rng.normal(0, 1 / np.sqrt(a), (a + 1, b)) for a, b in zip(n[:-1], n[1:])]; M = [0 * w for w in W]; V = [0 * w for w in W]
        for k in range(1, self.steps + 1):
            j = rng.integers(0, len(t), 256); A = [Z[j]]
            for l, w in enumerate(W): u = A[-1] @ w[:-1] + w[-1]; A.append(np.tanh(u) if l < 2 else u)
            d = 2 * (A[3] - t[j][:, None]) / 256
            lr = 3e-3 * 0.5 * (1 + np.cos(np.pi * k / self.steps))
            for l in (2, 1, 0):
                gr = np.vstack([A[l].T @ d, d.sum(0)]); gr[:-1] += self.decay * W[l][:-1]
                d = (d @ W[l][:-1].T) * (1 - A[l] ** 2) if l else None
                M[l] = .9 * M[l] + .1 * gr; V[l] = .999 * V[l] + .001 * gr**2
                W[l] = W[l] - lr * (M[l] / (1 - .9**k)) / (np.sqrt(V[l] / (1 - .999**k)) + 1e-8)
        self.W = W; return self
    def predict(self, X):
        A = np.clip((X[:, self.cols] - self.m) / self.s, -5, 5)
        for l, w in enumerate(self.W): A = A @ w[:-1] + w[-1]; A = np.tanh(A) if l < 2 else A
        return A[:, 0] * self.ys + self.ym


class GP:
    """Gaussian process, squared-exponential kernel, 400 inducing rows (subset of regressors)."""
    def __init__(self, length=3.0, noise=0.3, m=400, cols=ML, seed=0): self.l, self.n, self.m_, self.cols, self.seed = length, noise, m, cols, seed
    def k(self, A, B): return np.exp(-0.5 * np.maximum((A**2).sum(1)[:, None] + (B**2).sum(1) - 2 * A @ B.T, 0) / self.l**2)
    def z(self, X): return np.clip((X[:, self.cols] - self.m) / self.s, -5, 5)
    def fit(self, X, y, g=None):
        rng = np.random.default_rng(self.seed); self.m, self.s = X[:, self.cols].mean(0), X[:, self.cols].std(0) + 1e-9
        self.ym, self.ys = y.mean(), y.std(); Z = self.z(X); self.U = Z[rng.choice(len(Z), min(self.m_, len(Z)), False)]
        Km = self.k(self.U, self.U); H = np.zeros_like(Km); b = np.zeros(len(Km)); t = (y - self.ym) / self.ys
        for j in range(0, len(Z), 5000): K = self.k(Z[j:j + 5000], self.U); H += K.T @ K; b += K.T @ t[j:j + 5000]
        self.w = np.linalg.solve(H + self.n**2 * Km + 1e-6 * len(Z) * np.eye(len(Km)) * 1e-2, b); return self
    def predict(self, X):
        Z = self.z(X); return self.ym + self.ys * np.concatenate([self.k(Z[j:j + 5000], self.U) @ self.w for j in range(0, len(Z), 5000)])


class Residual:
    """Physics first; a learner corrects what is left."""
    def __init__(self, base, learner): self.b, self.r = base, learner
    def fit(self, X, y, g=None): self.b.fit(X, y); self.r.fit(X, y - self.b.predict(X)); return self
    def predict(self, X): return self.b.predict(X) + self.r.predict(X)


def make(name, seed=0):
    if name in GRID: return Physics(name)
    P = lambda: Physics("Maxwell slip+load")
    return {"trees": lambda: Trees(seed=seed), "neural net": lambda: Net(seed=seed), "Gaussian process": lambda: GP(seed=seed),
            "physics+trees": lambda: Residual(P(), Trees(rounds=80, depth=3, seed=seed)), "physics+net": lambda: Residual(P(), Net(seed=seed)),
            "physics+GP": lambda: Residual(P(), GP(seed=seed))}[name]()


ALL = PHYSICS + ["trees", "neural net", "Gaussian process", "physics+trees", "physics+net", "physics+GP"]
