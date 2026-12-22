"""Heat produced in an x1, steady holds, and pulses with the maker's estimator in the loop.
SPDX-License-Identifier: Apache-2.0"""
import ctypes, functools, pathlib, subprocess
import numpy as np
from . import parts

ROOT = pathlib.Path(__file__).resolve().parents[2]
D = ctypes.POINTER(ctypes.c_double)
ptr = lambda a: a.ctypes.data_as(D)


@functools.lru_cache
def lib():
    out = ROOT / "build/thermal"; out.mkdir(parents=True, exist_ok=True); so = out / "firmware.so"
    src = pathlib.Path(__file__).with_name("firmware.cpp")
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["g++", "-std=c++20", "-O2", "-shared", "-fPIC", f"-I{ROOT}/vendor/moteus", f"-I{ROOT}/vendor/mjlib",
                        str(src), "-o", str(so)], check=True)
    l = ctypes.CDLL(str(so))
    l.estimate.argtypes = [D, ctypes.c_double, ctypes.c_double, D]
    l.pulse.argtypes = [ctypes.c_int, D, D, D, D, D, D, ctypes.c_double, ctypes.c_double, ctypes.c_int] + [ctypes.c_double] * 5 + [D]
    l.average_board.argtypes = [D] + [ctypes.c_double] * 4 + [ctypes.c_int, ctypes.c_double, D]
    return l


# x1 fitted losses, vendor/moteus/fw/moteus_hw.cc:627-661. DIODE is the fitted value; firmware uses 0.7e-6 to read high.
DIODE = .33e-6; SHUNT = .0005


def losses(V, hz, amps, theta, Tj, path=.042, rotating=False, diode=DIODE, rds=1.06e-3, alpha=.0064, extra=.000605,
           shift=0.):
    """Watts in six switches and three shunts. Python copy of the maker's formula, tested against the compiled one."""
    Tj = np.asarray(Tj, float); r = rds * (1 + alpha * (np.clip(Tj, -55, 200) - 25)) + extra
    src, snk = np.array([.30, .85]), np.array([.20, 1.20])
    rate = hz * (1 + 4e-6 * hz)
    hard = lambda i, i2, k: rate * (.5 * V * i * 60e-9 * (1 / src[k] + 1 / snk[k]) * .4194 + 1.63e-8 * V * i + 1.834e-8 * i2)
    leg = .5 * hz * 4.51e-7 * V; w = np.zeros(6); s = np.zeros(3)
    if rotating:
        for c in range(3):
            for k in range(2):
                w[2 * c + k] = .25 * amps ** 2 * r[2 * c + k] + hard(amps / np.pi, .25 * amps ** 2, k) + 2 * hz * diode * amps / np.pi + leg
            s[c] = .25 * amps ** 2 * SHUNT
        return w, s
    i = amps * np.cos(theta - np.arange(3) * 2 * np.pi / 3); v = i * path / V; d = .5 + v - .5 * (v.max() + v.min()) + shift
    for c in range(3):
        w[2 * c] = i[c] ** 2 * r[2 * c] * d[c] + leg; w[2 * c + 1] = i[c] ** 2 * r[2 * c + 1] * (1 - d[c]) + leg
        k = 0 if i[c] >= 0 else 1
        w[2 * c + k] += hard(abs(i[c]), i[c] ** 2, k); w[2 * c + 1 - k] += 2 * hz * diode * abs(i[c])
        s[c] = i[c] ** 2 * SHUNT * (1 - d[c])
    return w, s


def aux_W(V):
    """Control electronics: the maker's 2025 idle measurement at 15 kHz (docs/mpat.html:3108) less switching charge."""
    return float(np.interp(V, [12, 24, 36, 48, 54], [.615, .983, 1.266, 1.501, 1.652]) - 3 * 15000 * 4.51e-7 * V)


class Case:
    """One board with one cooling choice, reduced once and reused."""
    def __init__(self, name, extra_jc=0., scale=1., amb=40., house=40., model=None, **kw):
        self.name, self.amb, self.house, self.extra, self.scale = name, amb, house, extra_jc, scale
        self.m = model or parts.build(**kw).reduce(); self.dc = self.m.dc()

    def like(self, **kw):
        """Same copper and cooling with other assumptions."""
        d = dict(extra_jc=self.extra, scale=self.scale, amb=self.amb, house=self.house); d.update(kw)
        return Case(self.name, model=self.m, **d)

    def steady(self, V, hz, amps, theta=0., rotating=False, heat=None, **kw):
        Tj = np.full(6, self.amb + 20.)
        for _ in range(200):
            w, s = (heat(Tj) if heat else losses(V, hz, amps, theta, Tj, rotating=rotating, **kw))
            w, s = w * self.scale, s * self.scale
            u = np.r_[w, s, aux_W(V), self.house - self.amb]
            y = self.amb + self.dc @ u; new = y[:6] + self.extra * w
            if new.max() > 400: return dict(T=new, therm=y[6], W=w.sum() + s.sum() + u[9], u=u, w=w)
            if abs(new - Tj).max() < 1e-6: break
            Tj = new
        return dict(T=Tj, therm=float(y[6]), W=float(w.sum() + s.sum() + u[9]), u=u, w=w)

    def op(self, V, hz, theta, rotating, fault=140., path=.042):
        return np.array([V, hz, theta, path, float(rotating), fault, 25.])

    def allowed(self, V, hz, amps, theta, rotating=False, fault=140., board_fault=105.):
        """Current the maker's derating permits at this steady state, and its junction estimate."""
        s = self.steady(V, hz, amps, theta, rotating); out = np.zeros(12)
        lib().estimate(ptr(self.op(V, hz, theta, rotating, fault)), amps, s["therm"], ptr(out)); est = out[6:].max()
        f = max(0., (est - fault + 25) / 25, (s["therm"] - board_fault + 15) / 15)
        return (0. if f >= 1 else 120. - 140. * f), est, s

    def hold(self, V, hz, thetas, rotating=False, **kw):
        """Largest steady current that survives derating at every listed angle."""
        lo, hi = 0., 120.
        for _ in range(11):
            mid = .5 * (lo + hi)
            if all(self.allowed(V, hz, mid, t, rotating, **kw)[0] >= mid for t in thetas): lo = mid
            else: hi = mid
        return lo

    def pulse(self, V, hz, warm, peak, seconds, theta, rotating=False, fault=140., board_fault=105.):
        F, H = self.m.step(1e-3); n = len(F); s = self.steady(V, hz, warm, theta, rotating)
        x = np.linalg.solve(self.m.A, self.m.B @ s["u"]); hv = np.zeros(11); hv[10] = self.house - self.amb
        # The housing is a constant input, folded in as a steady offset so the C loop sees only electrical heat.
        xh = np.linalg.solve(self.m.A, self.m.B @ hv); x = np.ascontiguousarray(x - xh)
        L = self.m.L[:7].copy(); base = self.amb + self.m.L[:7] @ xh
        if self.extra:                          # a memoryless extra junction rise, folded into a one-step state
            F2 = np.zeros((n + 6, n + 6)); F2[:n, :n] = F; H2 = np.zeros((n + 6, 11)); H2[:n] = H
            a = np.exp(-1e-3 / .03); F2[n:, n:] = a * np.eye(6); H2[n:, :6] = (1 - a) * self.extra * np.eye(6)
            L = np.c_[L, np.vstack([np.eye(6), np.zeros((1, 6))])]; x = np.r_[x, self.extra * s["w"]]; F, H, n = F2, H2, n + 6
        steps = round(seconds * 1000); tr = np.zeros((steps, 5))
        lib().pulse(n, ptr(np.ascontiguousarray(F)), ptr(np.ascontiguousarray(H[:, :10])), ptr(np.ascontiguousarray(L)),
                    ptr(np.ascontiguousarray(x)), ptr(np.ascontiguousarray(base)), ptr(self.op(V, hz, theta, rotating, fault)),
                    warm, s["therm"], steps, peak, aux_W(V), board_fault, DIODE, self.scale, ptr(tr))
        return tr


TABLE = dict(V=[12, 24, 36, 48, 54], k0=[.615, .983, 1.266, 1.501, 1.652], k1=[.075, .090, .105, .133, .133],
             k2=[.007, .008, .010, .010, .011])                 # vendor/moteus/docs/mpat.html:3105-3123, 15 kHz rows


def table_W(V, amps):
    """The maker's 2025 heat table: thermistor rise with the motor turning, divided by the idle thermal resistance."""
    return sum(float(np.interp(V, TABLE["V"], TABLE[k])) * amps ** n for n, k in enumerate(("k0", "k1", "k2")))


def average_board(V, hz, warm, peak, seconds, theta, amb=40., R=2.1, C=14.8, therm=None):
    """The project's sensor assumption. therm = steady readings at (warm, peak); left out, the maker's 2025 heat table sets them."""
    t0, t1 = therm or (amb + R * table_W(V, warm), amb + R * table_W(V, peak))
    n = round(seconds * 1000); tr = np.zeros((n, 5)); op = np.array([V, hz, theta, .042, 0., 140., 25.])
    lib().average_board(ptr(op), warm, t0, t1, R * C, n, peak, ptr(tr))
    return tr
