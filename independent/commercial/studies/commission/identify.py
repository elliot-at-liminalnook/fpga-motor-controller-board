"""Automatic set-up of an unfamiliar joint from drive telemetry alone.
SPDX-License-Identifier: MIT

Imports nothing that knows the plant: only client.py (the pipe to the joint) and the
maker's own encoder fit, vendor/moteus/lib/python/moteus/calibrate_encoder.py, executed unmodified.
Angles are rotor radians in the encoder's direction; q = rotor angle / nameplate ratio."""
import contextlib, importlib.util, io, math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

TOP = Path(__file__).resolve().parents[2]
TAU = 2 * math.pi
TRAVEL = .85                 # rad at the output the user says must be free, each way
RATED = 3.2                  # N.m at the output the user wants to rely on
KP, KD = 1.2, .016             # rotor N.m/rad, N.m.s/rad
FAST = 30.                   # rad/s2, fast strokes. 45 needlessly refused a sound heavy arm
LOSS, SHARE = .25, .06       # allowances when nothing at the output measures torque: loss at 20 A, and load friction the bare arm cannot show (it read up to 0.055 low on nine first-round joints)
CREEP = 5e-4                 # output rad per pulse on a stop


def vendor_fit():
    s = importlib.util.spec_from_file_location('vendor_calibrate_encoder', TOP / 'vendor/moteus/lib/python/moteus/calibrate_encoder.py')
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


# ------------------------------------------------------------------ moves
def rows(n, mode, pos=0., vel=0., kp=0., kd=0., tau=0., maxt=.52, x=0.):
    a = np.zeros((n, 8)); a[:, 0] = mode
    for i, v in enumerate((pos, vel, kp, kd, tau, maxt, x)): a[:, i + 1] = v
    return a


def stroke(A, v, acc, cycles=1):
    """0 -> +A -> -A -> 0 with constant-speed cruise. Returns position, speed, acceleration at 1 kHz (output rad)."""
    def leg(a, b):
        d = abs(b - a); s = 1 if b > a else -1; vm = min(v, math.sqrt(d * acc)); ta = vm / acc; T = d / vm + ta; t = np.arange(0, T, 1e-3)
        w = np.minimum(np.minimum(acc * t, vm), acc * (T - t)); al = np.where(t < ta, acc, np.where(t > T - ta, -acc, 0)); p = np.where(t < ta, .5 * acc * t**2, np.where(t > T - ta, d - .5 * acc * (T - t)**2, vm * (t - ta / 2)))
        return a + s * p, s * w, s * al
    L = []
    for _ in range(cycles): L += [leg(0, A), leg(A, -A), leg(-A, 0)]
    return tuple(np.concatenate(z) for z in zip(*L))


def track(p, v, N, tau=0., kp=KP, kd=KD, maxt=.52, x=0.):
    a = rows(len(p), 4, p * N, v * N, kp, kd, tau, maxt, x)
    h = rows(150, 4, p[0] * N, 0, kp, kd, tau[0] if np.ndim(tau) else tau, maxt, x)          # enable, settle
    return np.vstack([h, a, rows(100, 4, p[-1] * N, 0, kp, kd, tau[-1] if np.ndim(tau) else tau, maxt, x)])


# ------------------------------------------------------------------ features for torque models
class Data:
    """Rotor-side torque samples in cruise, from any number of logs."""
    def __init__(self, cols):
        self.__dict__.update(cols)
    @staticmethod
    def of(log, N, kt, weight, ref=None, skip=170, step=4):
        n = len(log.t); q = log.pos / N; w = np.convolve(log.vel, np.ones(9) / 9, 'same'); al = np.gradient(np.convolve(w, np.ones(25) / 25, 'same'), 1e-3)
        iq = np.convolve(log.iq, np.ones(5) / 5, 'same'); k = np.arange(skip, n - 60, step); k = k[np.abs(w[k]) > .02 * N]
        d = dict(q=q[k], phi=log.enc[k] * TAU, w=w[k], al=al[k], tau=kt * iq[k], wt=np.full(len(k), float(weight)), vq=log.vq[k], vd=log.vd[k], iq=iq[k], t=log.t[k])
        d['twist'] = None if 'enc2' not in log else unwrap2(log.enc2)[k]
        return Data(d)
    @staticmethod
    def cat(ds):
        return Data({k: (None if getattr(ds[0], k) is None else np.concatenate([getattr(d, k) for d in ds])) for k in ds[0].__dict__})
    def __len__(self): return len(self.tau)


def unwrap2(e):
    return np.unwrap(e * TAU)


COG = sorted(set(range(12, 97, 12)) | set(range(14, 99, 14)))       # orders a 12-slot 14-pole motor can make; slower waves belong to the gear and are fitted per output turn


def harm(x, orders):
    a = np.outer(x, orders); return np.hstack([np.cos(a), np.sin(a)])


class Linear:
    """Swept-test least squares. Friction = fixed + share of |load|, plus viscous. Two passes, because the load is itself fitted."""
    name = 'least squares'
    extra = 0
    def __init__(self, N): self.N, self.rip = N, []
    def base(self, d, load=None):
        s = np.tanh(d.w / (.02 * self.N)); L = np.zeros(len(d.q)) if load is None else np.abs(load)
        return np.column_stack([np.ones(len(d.q)), np.sin(d.q), np.cos(d.q), d.wt * np.sin(d.q), d.wt * np.cos(d.q), d.al, d.al * d.wt, d.w, s, s * L])
    def X(self, d, load):
        r = [self.base(d, load), harm(d.phi, COG)] + [harm(d.q, [m]) for m in self.rip]; return np.hstack(r)
    def load(self, d):
        """Output torque the joint holds (gravity and weight), N.m, nameplate ratio."""
        return self.N * (np.column_stack([np.ones(len(d.q)), np.sin(d.q), np.cos(d.q), d.wt * np.sin(d.q), d.wt * np.cos(d.q)]) @ self.g)
    def solve(self, X, y, lam=3e-4):
        s = X.std(0) + 1e-9; s[0] = 1; A = X / s; c = np.linalg.solve(A.T @ A + lam * len(y) * np.eye(A.shape[1]), A.T @ y); return c / s
    def layers(self, d):
        """Cogging and tooth ripple come from slow samples only: when the rotor turns fast its own inertia swallows them and the current never shows them."""
        slow = np.abs(d.w) < .32 * self.N; z = Data({k: (None if v is None else v[slow]) for k, v in d.__dict__.items()}); self.g = np.zeros(5); self.rip = []
        for it in range(3):
            c = self.solve(self.X(z, self.load(z)), z.tau); self.g = c[:5].copy()
            if it == 1:                                    # best two tooth orders per output turn
                res = z.tau - self.X(z, self.load(z)) @ c
                for _ in range(2):
                    score = []
                    for m in range(15, 61):
                        H = harm(z.q, [m]); q = np.linalg.lstsq(H, res, rcond=None)[0]; score.append((np.sum((H @ q)**2), m, q))
                    _, m, q = max(score, key=lambda t: t[0]); self.rip.append(m); res = res - harm(z.q, [m]) @ q
        nb = self.base(z).shape[1]; self.tail = c[nb:]; return slow
    def wave(self, d):
        nc = 2 * len(COG); r = harm(d.phi, COG) @ self.tail[:nc]
        for i, m in enumerate(self.rip): r = r + harm(d.q, [m]) @ self.tail[nc + 2 * i:nc + 2 * i + 2]
        return r
    def fit(self, d):
        slow = self.layers(d); y = d.tau - np.where(slow, self.wave(d), 0)
        for _ in range(4): b = self.solve(self.base(d, self.load(d)), y); self.g = b[:5].copy()
        self.c = np.concatenate([b, self.tail]); self.rms = float(np.std((d.tau - self.predict(d))[slow])); return self
    def predict(self, d): return self.X(d, self.load(d)) @ self.c
    def cogging(self, phi):
        n = 2 * len(COG); return harm(phi, COG) @ self.c[10:10 + n]
    def friction(self, load, w):
        """Rotor-side friction at an output load, N.m, positive magnitude."""
        return self.c[8] + self.c[9] * np.abs(load)
    @property
    def facts(self):
        return dict(f0=self.c[8] * self.N, f1=self.c[9] * self.N, visc=self.c[7], weight_out=self.N * math.hypot(self.c[3], self.c[4]), grav_out=self.N * math.hypot(self.c[1], self.c[2]), inertia=self.c[5], cog=float(np.ptp(self.cogging(np.linspace(0, TAU, 2000))) / 2))


class NonLinear(Linear):
    """Adds a load exponent, a low-speed (Stribeck) term and unequal directions; searched with scipy, linear part solved inside."""
    name = 'nonlinear'
    def base(self, d, load=None):
        p, ws, _ = self.p; s = np.tanh(d.w / (.02 * self.N)); L = np.zeros(len(d.q)) if load is None else np.abs(load) + 1e-6
        return np.column_stack([np.ones(len(d.q)), np.sin(d.q), np.cos(d.q), d.wt * np.sin(d.q), d.wt * np.cos(d.q), d.al, d.al * d.wt, d.w, s, s * L**p, s * np.exp(-np.abs(d.w) / ws)])
    def fit(self, d):
        self.p = np.array([1., 8., 0.]); lin = Linear(self.N).fit(d); self.rip, self.g, self.tail = lin.rip, lin.g, lin.tail; slow = np.abs(d.w) < .32 * self.N; yy = d.tau - np.where(slow, self.wave(d), 0); k = np.arange(0, len(d.q), 5); y = yy[k]
        dd = Data({a: (None if v is None else v[k]) for a, v in d.__dict__.items()})
        def res(z):
            self.p = np.array([z[0], math.exp(z[1]), 0]); X = self.base(dd, self.load(dd)); return (y - X @ self.solve(X, y)) * 1e3
        z = least_squares(res, [1., 2.], bounds=([.3, .5], [1.6, 4.]), max_nfev=12).x
        self.p = np.array([z[0], math.exp(z[1]), 0])
        for _ in range(3): b = self.solve(self.base(d, self.load(d)), yy); self.g = b[:5].copy()
        self.c = np.concatenate([b, self.tail]); self.rms = float(np.std((d.tau - self.predict(d))[slow])); return self
    def cogging(self, phi):
        n = 2 * len(COG); return harm(phi, COG) @ self.c[11:11 + n]
    def friction(self, load, w): return self.c[8] + self.c[9] * (np.abs(load) + 1e-6)**self.p[0] + self.c[10] * np.exp(-np.abs(w) / self.p[1])


class Recursive(Linear):
    """Recursive least squares: one pass, sample by sample, then keeps adapting to whatever it sees next."""
    name = 'recursive'
    def fit(self, d, forget=.9998):
        lin = Linear(self.N); lin.g = np.zeros(5); n = 10 + 2 * len(COG)
        self.scale = np.concatenate([[1, .5, .5, .5, .5, 20, 20, 10, 1, 1.], np.full(2 * len(COG), .7)]); self.P = np.eye(n) * 1e2; self.c = np.zeros(n); self.forget = forget; self.g = np.zeros(5)
        self.online(d); return self
    def online(self, d):
        """One-step-ahead predictions; each sample is used only after it was predicted."""
        out = np.empty(len(d.q)); H = harm(d.phi, COG) * (np.abs(d.w) < .32 * self.N)[:, None]
        B = self.base(d, np.zeros(len(d.q))); s = B[:, 8]; G = np.column_stack([np.ones(len(d.q)), np.sin(d.q), np.cos(d.q), d.wt * np.sin(d.q), d.wt * np.cos(d.q)])
        A = np.hstack([B, H]) / self.scale
        for i in range(len(d.q)):
            x = A[i]; x[9] = s[i] * abs(self.N * (G[i] @ self.g)) / self.scale[9]; out[i] = x @ self.c
            Px = self.P @ x; k = Px / (self.forget + x @ Px); self.c = self.c + k * (d.tau[i] - out[i]); self.P = (self.P - np.outer(k, Px)) / self.forget
            if i % 50 == 0: self.g = (self.c / self.scale)[:5]; self.P = .5 * (self.P + self.P.T); np.fill_diagonal(self.P, np.minimum(np.diag(self.P), 1e3))
        self.c_phys = self.c / self.scale; return out
    def predict(self, d):
        B = self.base(d, self.load(d)); return np.hstack([B, harm(d.phi, COG)]) @ self.c_phys
    def cogging(self, phi): return harm(phi, COG) @ self.c_phys[10:]
    def friction(self, load, w): return self.c_phys[8] + self.c_phys[9] * np.abs(load)


class Learned(Linear):
    """Small neural network (numpy, 32 tanh units) trained on the same samples, no physics given beyond angles, speed and which weight is on."""
    name = 'learned'
    def inputs(self, d):
        s = np.tanh(d.w / (.02 * self.N)); return np.column_stack([np.sin(d.q), np.cos(d.q) * 3 - 2.6, d.wt, d.wt * np.sin(d.q), s, d.w / (2 * self.N), d.al / 100, harm(d.phi, [7, 14, 28, 42, 84])])
    def fit(self, d, hidden=32, steps=4000, seed=0):
        g = np.random.default_rng(seed); X = self.inputs(d); self.m, self.sd = X.mean(0), X.std(0) + 1e-6; X = (X - self.m) / self.sd; self.ym, self.ys = d.tau.mean(), d.tau.std(); y = (d.tau - self.ym) / self.ys
        W = [g.normal(0, .5, (X.shape[1], hidden)) / math.sqrt(X.shape[1]), g.normal(0, .5, hidden), g.normal(0, .1, hidden), np.zeros(1), np.zeros(X.shape[1])]; M = [np.zeros_like(w) for w in W]; V = [np.zeros_like(w) for w in W]
        for t in range(1, steps + 1):
            k = g.integers(0, len(y), 256); x = X[k]; h = np.tanh(x @ W[0] + W[1]); e = h @ W[2] + W[3] + x @ W[4] - y[k]; dh = np.outer(e, W[2]) * (1 - h**2)
            G = [x.T @ dh / 256 + 1e-4 * W[0], dh.mean(0), h.T @ e / 256 + 1e-4 * W[2], np.array([e.mean()]), x.T @ e / 256]; lr = 1e-2 * (1 - t / steps) + 1e-4
            for i in range(5): M[i] = .9 * M[i] + .1 * G[i]; V[i] = .999 * V[i] + .001 * G[i]**2; W[i] = W[i] - lr * (M[i] / (1 - .9**t)) / (np.sqrt(V[i] / (1 - .999**t)) + 1e-8)
        self.W = W; self.rms = float(np.std(d.tau - self.predict(d))); return self
    def predict(self, d):
        x = (self.inputs(d) - self.m) / self.sd; W = self.W; return (np.tanh(x @ W[0] + W[1]) @ W[2] + W[3] + x @ W[4]) * self.ys + self.ym


# ------------------------------------------------------------------ the procedure
class Verdict(dict):
    @property
    def ok(self): return not self['refuse']


class Setup:
    """Order: winding, encoder sweep, gentle travel check, fast strokes, slow strokes, weight, push on the end stop, clamp, load cell.
    Each step uses only what earlier steps proved, and stops the procedure when its own check fails."""
    def __init__(self, joint):
        self.j, self.N, self.plate = joint, joint.plate['ratio'], joint.plate
        self.conf, self.facts, self.refuse, self.flags, self.logs, self.vendor_s = {}, {}, [], [], [], 0.
        self.kt = joint.plate['kt']

    sag, needs = 0., 'motor'                                                   # which extra equipment the running check used
    def stop(self, why, needs=None): self.refuse.append((needs or self.needs, why)); return self
    def go(self, prog, **k):
        out = TRAVEL * self.N; a = dict(window=(-out - .6, out + .6), err=.45, speed=90., conf=self.conf, start=getattr(self, 'at', 0.)); a.update(k); L = self.j.run(prog, **a); self.at = float(L.pos[-1]); self.code = int(L.fault.max()); return L

    def winding(self):
        """Maker's method (moteus_tool.py:2086-2160, 2198-2276) with fewer voltage steps. REIMPLEMENTATION; firmware modes executed."""
        V = .51 * 1.1**np.arange(-13, 1); n = 150; L = self.go(np.vstack([rows(400, 7, tau=.05)] + [rows(n, 7, tau=v) for v in V]), window=(-1e9, 1e9), err=1e9, speed=1e9)
        I = np.array([np.hypot(L.id, L.iq)[400 + n * i + 90:400 + n * (i + 1)].mean() for i in range(len(V))])
        if I[-1] < .5: return self.stop('no current flows: motor not connected')
        k = np.nonzero(I < .6 * I[-1])[0][-1]; R = (V[-1] - V[k]) / (I[-1] - I[k]); best = 0
        noise = np.hypot(L.id, L.iq)[-50:].std()
        for per in (2, 3, 4, 6):
            Z = self.go(np.vstack([rows(250, 7, tau=.05), rows(250, 14, pos=per, tau=.41, x=.51)]), window=(-1e9, 1e9), err=1e9, speed=1e9)
            s = Z.ind[(Z['mode'] == 14)]; best = max(best, (s[-1] - s[60]) / ((len(s) - 61) * 1e-3))
        if best <= 0: return self.stop('inductance test gave no signal')
        self.R, self.L = float(R), float(.41 / best); self.noise = float(noise); self.facts.update(r=self.R, l=self.L, current_noise=self.noise)
        self.vendor_s += .22 * 42 + 1.1 * 8; self.conf.update({'motor.resistance_ohm': self.R, 'motor.inductance_d_H': self.L, 'motor.inductance_q_H': self.L,
            'servo.pid_dq_hz': 1000, 'motor_position.sources.0.pll_filter_hz': 1000}); return self      # moteus_tool --cal-bw-hz 1000, its ceiling on this board

    def encoder(self):
        volts = math.sqrt(15. / 1.5 * self.R)                 # moteus_tool.py:1724-1732 with --cal-motor-power 15 (default 7.5 can stall against an arm)
        pre = np.vstack([rows(300, 7, tau=np.linspace(.02, volts, 300)), rows(500, 7, tau=volts), rows(1, 100, vel=1., tau=volts, x=26.)])
        L = self.go(pre, window=(-1e9, 1e9), err=1e9, speed=1e9, conf={**self.conf, 'motor.phase_invert': 0}, sweep_s=26.); self.vendor_s += 3 + (len(L.t) - 800) * 1e-3
        if L.abort: return self.stop(f'encoder sweep: {ABORTS.get(L.abort, L.abort)}, so the rotor could not make a full turn')
        ph = (L.sweep // 65536).astype(int); lines = [b'CAL start 1']
        for i in range(0, len(L.t), 10):
            if ph[i] in (1, 2): lines.append(f'{ph[i]} {int(L.sweep[i]) % 65536} {int(L.enc[i] * 65536) % 65536} i1={int(1e3 * L.i1[i])} i2={int(1e3 * L.i2[i])} i3={int(1e3 * L.i3[i])}'.encode())
        ce = vendor_fit()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                text = b'\n'.join(lines + [b'CAL done']); self.facts['maker_default_accepts'] = not ce.calibrate(ce.parse_file(io.BytesIO(text))).errors
                r = ce.calibrate(ce.parse_file(io.BytesIO(text)), max_remainder_error=.3)      # --cal-max-remainder 0.3: gravity and friction stretch the count
        except Exception as e:                                                        # the maker's code raises on hopeless data
            return self.stop(f'maker\'s encoder fit failed: {type(e).__name__}')
        if r.errors: return self.stop('maker\'s encoder fit: ' + r.errors[0].split(',')[0])
        self.pp = r.poles // 2; self.offset = np.array(r.offset); self.facts.update(pole_pairs=self.pp, phase_invert=bool(r.phase_invert))
        self.conf.update({'motor.poles': r.poles, 'motor.phase_invert': int(r.phase_invert), 'motor_position.sources.0.sign': 1}); self.kv(self.kt); self.offsets()
        self.maker = {**self.conf, 'servo.pid_dq_hz': 200, 'motor_position.sources.0.pll_filter_hz': 200}; return self      # what the maker's own steps leave behind on a joint that cannot spin freely: default bandwidth, nameplate torque constant

    def kv(self, kt): self.conf['motor.Kv'] = 60 / (math.sqrt(3) * TAU * kt / 1.5)
    def offsets(self):
        shift = TAU * round(float(self.offset.mean()) / TAU)          # one common shift: the firmware refuses tables that jump by more than 3.5 rad
        for i, x in enumerate(self.offset): self.conf[f'motor.offset.{i}'] = float(x - shift)

    def strokes(self, v, acc, cycles=1, weight=False, keep=True, A=TRAVEL - .05):
        self.needs = 'weight' if weight else 'motor'
        p, w, _ = stroke(A, v, acc, cycles); n0 = self.settle_home(); prog = track(p, w, self.N); prog[:, 1] += 0
        L = self.go(prog, weight=weight)
        if L.abort:
            where = L.pos[-31] / self.N if len(L.t) > 40 else 0
            self.stop(f'stroke stopped early ({ABORTS.get(L.abort)}{f' {self.code}' if self.code else ''}) at {where:+.2f} rad: something is in the way, sticking or miswired'); return None
        if keep: self.logs.append((L, weight, v))
        return L

    def settle_home(self):
        """Return to the start angle if the last move ended elsewhere."""
        if abs(getattr(self, 'at', 0.)) > .25 and self.conf.get('motor.poles'):
            a = self.at; n = int(400 + abs(a) / (self.N * .4) * 1e3); s = np.linspace(0, 1, n); s = s * s * (3 - 2 * s)
            self.go(np.vstack([rows(150, 4, pos=a, kp=KP, kd=KD), rows(n, 4, pos=a * (1 - s), kp=KP, kd=KD), rows(200, 4, kp=KP, kd=KD)]), err=1.5)
        return 0

    def emf(self, logs):
        """Torque constant and angle error from the voltage the turning motor makes (100 Hz diagnostic channel).
        Winding resistance is held at its measured value; the dead-time step is fitted. Needs at least two speeds."""
        X, Y, Z, D = [], [], [], []
        for L in logs:
            n = len(L.t); m = lambda x: x[160:n // 10 * 10].reshape(-1, 10).mean(1); w, iq, idd = m(L.vel), m(L.iq), m(L.id); vq, vd = L.vq[169:n // 10 * 10:10], L.vd[169:n // 10 * 10:10]; k = np.abs(w) > 1.
            X.append(np.column_stack([w, np.tanh(iq / .5)])[k]); Y.append((vq - self.R * iq)[k]); Z.append(np.column_stack([w, w * iq, np.tanh(idd / .5)])[k]); D.append((vd - self.R * idd)[k])
        c = np.linalg.lstsq(np.vstack(X), np.concatenate(Y), rcond=None)[0]; e = np.linalg.lstsq(np.vstack(Z), np.concatenate(D), rcond=None)[0]
        return 1.5 * math.hypot(c[0], e[0]), math.atan2(e[0], c[0])

    def commutation(self):
        L = self.strokes(.5, 6., keep=False)                                          # gentle: is the declared travel free?
        if L is None: return self
        A = self.strokes(4., FAST, 2, keep=False)
        if A is None: return self
        kt, eps = self.emf([L, A]); self.facts.update(angle_error_after_maker_fit=eps); self.offset = self.offset - eps; self.offsets()
        B = self.strokes(4., FAST, 2)
        if B is None: return self
        C = self.strokes(1., 12.)
        if C is None: return self
        self.kt, e2 = self.emf([B, C]); self.kv(self.kt); self.facts.update(kt=self.kt, angle_error_left=e2)
        if abs(e2) > .12: self.stop(f'commutation angle still {e2:+.2f} rad wrong after correction')
        if not .7 < self.kt / self.plate['kt'] < 1.4: self.stop('torque constant far from the nameplate')
        return self

    def friction(self):
        for v, wt in ((.25, False), (2., False), (.5, True), (1.5, True)):
            if self.strokes(v, 12., weight=wt) is None: return self
        if self.strokes(.12, 12., A=3.3 / self.N) is None: return self                 # one rotor turn each way, slow enough for the cogging map
        self.kt, self.facts['angle_error_left'] = self.emf([z[0] for z in self.logs]); self.kv(self.kt); self.facts['kt'] = self.kt
        self.needs = 'motor'; parts = [Data.of(L, self.N, self.kt, wt) for L, wt, _ in self.logs]; self.bare = Linear(self.N).fit(Data.cat([d for d in parts if not d.wt.any()]))
        self.data = Data.cat(parts); self.facts['bare'] = {**self.bare.facts, 'rms': self.bare.rms * self.N}; self.lin = Linear(self.N).fit(self.data); self.facts.update(self.lin.facts); return self

    def through(self, amps):
        """Least torque that surely went through the coupling at this current, N.m at the output."""
        return (self.N * self.kt * amps * (1 - LOSS * min(amps / 20, 1.2)**2) - self.bare.c[8] * self.N) / (1 + self.bare.c[9] * self.N + SHARE)
    def push_torque(self):
        """Rotor torque to ask for so that `through` reaches the rated load, or all the drive has."""
        a = np.arange(0, 19.8, .05); ok = np.array([self.through(x) for x in a]) >= 1.02 * RATED; return float(self.kt * (a[ok][0] if ok.any() else 19.8))
    def prove(self, kit, nm):
        """Approve no more load than the coupling was seen to carry."""
        self.facts.setdefault('proven', {})[kit] = float(min(max(nm, 0.), RATED))

    def stop_push(self):
        """Three slow pushes on the joint's own end stop. A coupling that slips lets the motor creep or run on. Needs no added sensor, but the stop must take the push."""
        self.settle_home(); self.needs = 'stop'; N, d = self.N, self.facts.get('direction', 1); hold = lambda q: d * float(self.bare.load(Data(dict(q=np.array([d * q]), wt=np.zeros(1))))[0])
        need = max(hold(q) for q in np.arange(.8, 1.3, .05)); base = (need + N * self.bare.c[8] + (N * self.bare.c[9] + SHARE) * need + .3) / N; top = max(self.push_torque(), base)
        a = np.arange(0, 1.35 / .4, 1e-3) * .4 * N; one = np.concatenate([np.linspace(base, top, 400), np.full(80, top), np.linspace(top, base, 320), np.full(900, base)])      # short, with a rest: the drive cuts its current after about half a second near 20 A
        P = np.vstack([rows(150, 4, kp=KP, kd=KD), rows(len(a), 4, pos=d * a, vel=d * .4 * N, kp=KP, kd=KD, maxt=min(base + .05, .5)), rows(300, 2, tau=d * base)] + [rows(len(one), 2, tau=d * one, maxt=.6)] * 3 + [rows(3000, 4, pos=d * np.linspace(a[-1], 0, 3000), kp=KP, kd=KD, maxt=.45)])
        L = self.go(P, err=1e9, window=(-1.6 * N, 1.6 * N)); n0 = 150 + len(a) + 300; self.pushed = P
        if L.abort: return self.stop('push on the end stop: motor ran on (' + ABORTS.get(L.abort, '?') + '), so the coupling slips or the stop gave way')
        at = lambda i, a, b: slice(n0 + 1700 * i + a, n0 + 1700 * i + b); high = [float(d * L.pos[at(i, 430, 480)].mean() / N) for i in range(3)]; low = [float(d * L.pos[at(i, 1500, 1690)].mean() / N) for i in range(3)]
        creep = max(high[2] - high[1], low[2] - low[1], high[1] - high[0], low[1] - low[0]); amps = [float(np.percentile(np.abs(L.iq[at(i, 380, 480)]), 90)) for i in range(3)]; best = 1 + int(amps[2] > amps[1]); amps = amps[best]; self.facts.update(stop_creep=creep, stop_amps=amps); self.push_window = n0 + 1700, n0 + 5100        # creep is judged from one push to the next, so the first push proves nothing
        if creep > CREEP: return self.stop(f'motor crept {1e3 * creep:.1f} mrad per push on the end stop: coupling slips')
        self.prove('stop', self.through(amps))
        if 'cell' in L: k = at(best, 380, 500); self.cell_push = float(self.plate['cell_n_per_code'] * self.plate['arm_m'] * (np.percentile(L.cell[k], 90) - np.median(L.cell[:300])) + hold(low[2]))      # the cell sees the same push directly
        return self

    def clamp(self):
        """Output held in a fixture: slow torque triangle to the rated load. Gives stiffness, play and slip."""
        self.settle_home(); self.needs = 'clamp'; top = self.push_torque(); tri = top * np.interp(np.arange(6000), [0, 1000, 3000, 5000, 6000], [0, 1, -1, 1, 0])
        L = self.go(np.vstack([rows(200, 4, kp=KP, kd=KD), rows(6000, 2, tau=tri, maxt=.6), rows(50, 0)]), clamp=True, err=1e9)
        if L.abort: return self.stop('clamped test stopped: ' + ABORTS.get(L.abort, '?'))
        k = slice(1200, 6150); x = L.pos[k] / self.N; T = self.N * self.kt * L.iq[k]; hold = self.lin.friction(np.abs(T), .1) * self.N
        up = np.r_[np.zeros(2000, bool), np.ones(2000, bool), np.zeros(950, bool)]; dn = np.r_[np.ones(2000, bool), np.zeros(2950, bool)]
        g = np.where(dn, T + hold, T - hold)                                                  # torque reaching the output while creeping
        push = lambda s, kk: (np.abs(g[kk]) > .35 * RATED) & (np.abs(g[kk]) < .8 * RATED) & (np.sign(g[kk]) == s)
        def line(kk, s): m = push(s, kk); return np.polyfit(g[kk][m], x[kk][m], 1) if m.sum() > 30 else (np.nan, np.nan)
        a, b = line(dn, -1), line(up, 1); comp = .5 * (a[0] + b[0]); play = b[1] - a[1]; self.facts.update(k_clamp=1 / comp if comp > 0 else np.nan, lash_clamp=play)
        drift = float(L.pos[3150:3250].mean() - 0); ends = (L.pos[1150:1250].mean() - L.pos[5150:5250].mean()) / self.N; self.facts['clamp_walk'] = float(ends)
        if abs(ends) > .004: self.stop(f'motor crept {1e3 * ends:+.1f} mrad per cycle with the output clamped: coupling slips')
        else: self.prove('clamp', self.through(float(min(np.percentile(L.iq[1000:1400], 99), -np.percentile(L.iq[3000:3400], 1)))))
        return self

    def output_encoder(self):
        """Direction, ratio, twist against load. Needs enc2."""
        xs, ys, ls, sp = [], [], [], []; self.needs = 'encoder'
        for L, wt, v in self.logs:
            if 'enc2' not in L: return self
            k = np.arange(170, len(L.t) - 60, 4); y = unwrap2(L.enc2)[k]; x = L.pos[k] / self.N; D = Data.of(L, self.N, self.kt, wt, skip=170, step=4)
            xs.append(x); ys.append(y); ls.append(self.lin.N * (np.column_stack([np.ones(len(x)), np.sin(x), np.cos(x), wt * np.sin(x), wt * np.cos(x)]) @ self.lin.g)); sp.append(np.full(len(x), len(sp)))
        # each session restarts the encoder unwrap from the same absolute word, so one offset serves all
        x, y, l, s = map(np.concatenate, (xs, ys, ls, sp)); y = np.unwrap(np.where(np.abs(y - y[0]) > math.pi, y - TAU * np.round((y - y[0]) / TAU), y))
        d = 1 if np.polyfit(x, y, 1)[0] > 0 else -1; self.facts['direction'] = d; y = d * y
        A = np.column_stack([np.ones(len(x)), x, -l, -np.tanh(l / .3), np.cos(y) - 1, np.sin(y) - y]); c, *_ = np.linalg.lstsq(A[:, :4], y, rcond=None); res = y - A[:, :4] @ c
        self.facts.update(ratio=self.N / c[1], k_enc=1 / c[2] if c[2] > 0 else np.nan, lash_enc=2 * c[3], twist_rms=float(res.std())); self.twist = c
        if abs(c[1] - 1) > .02: self.flags.append('ratio'); self.stop(f'output turns {c[1]:.3f} times as far as the nameplate ratio says')
        m = [res[s == i].mean() for i in range(int(s.max()) + 1)]
        if np.ptp(m) > .012: self.stop(f'motor and output moved {1e3 * np.ptp(m):.0f} mrad apart between tests: coupling slips')
        return self

    def cell(self):
        """Push the end stop's load cell with rising then falling motor torque."""
        if 'cell' not in self.logs[0][0]: return self
        self.settle_home(); self.needs = 'cell'; d = self.facts.get('direction', 1); N = self.N; fr = self.lin.friction
        hold = lambda q: d * float(self.lin.load(Data(dict(q=np.array([d * q]), wt=np.zeros(1))))[0])     # N.m the arm needs, in the output's own direction
        need = max(hold(q) for q in np.arange(.8, 1.3, .05)); f = N * self.lin.c[8]; f1 = N * self.lin.c[9]; amp = 1.25 * (f + f1 * (need + 1))
        lev = np.linspace(need + .7, max(need + 1.3, min(need + 2.6, 19.5 * self.kt * N - amp)), 4)
        a = np.interp(np.arange(0, 1.35 / .4, 1e-3), [0, 1.35 / .4], [0, 1.35 * N]); go = rows(len(a), 4, pos=d * a, vel=d * .4 * N, kp=KP, kd=KD, maxt=min((need + f + f1 * need + .5) / N, .5))
        t = np.arange(1000) * 1e-3; push = np.vstack([rows(1000, 2, tau=d * (v + amp * np.sin(TAU * 20 * t)) / N) for v in lev]); back = np.linspace(a[-1], 0, 3000)     # 20 Hz dither: averages friction out while the joint stands still
        L = self.go(np.vstack([rows(150, 4, kp=KP, kd=KD), go, push, rows(3000, 4, pos=d * back, kp=KP, kd=KD, maxt=.45)]), err=1e9, window=(-1.6 * N, 1.6 * N)); self.at = float(L.pos[-1])
        if L.abort: return self.stop('load-cell test stopped: ' + ABORTS.get(L.abort, '?'))
        n0 = 150 + len(go); F = self.plate['cell_n_per_code'] * self.plate['arm_m'] * (L.cell - np.median(L.cell[:300])); T, m, pk = [], [], []; ks = [slice(n0 + 1000 * i + 400, n0 + 1000 * i + 1000) for i in range(4)]
        for k in ks: T.append(F[k].mean()); m.append(N * self.kt * d * L.iq[k].mean() - hold(d * L.pos[k].mean() / N)); pk.append(np.abs(L.iq[k]).max())
        T, m = np.array(T), np.array(m)
        if T.max() < .1: return self.stop('load cell sees almost no force while the motor pushes')
        # two unknowns: the cell's own scale, and torque per ampere sagging at high current. The known weight ties the scale at low current.
        def model(sag): return np.array([N * self.kt * d * (L.iq[k] * (1 - sag * np.minimum(np.abs(L.iq[k]) / 20, 1.2)**2)).mean() - hold(d * L.pos[k].mean() / N) for k in ks])
        best = None
        for sag in np.arange(0, .61, .01):
            v = model(sag); g = (v @ T + .05) / (v @ v + .05); e = np.sum((T - g * v)**2) + .02 * (g - 1)**2 / .05**2 * .05
            if best is None or e < best[0]: best = (e, g, sag, v)
        _, gain, self.sag, v = best; self.facts.update(cell_gain=float(gain), sag_at_20a=float(self.sag), stop_at=float(d * L.pos[ks[1]].mean() / N), cell_curve=dict(motor=m.round(3).tolist(), fitted=(gain * v).round(3).tolist(), cell=T.round(3).tolist(), peak_a=np.round(pk, 1).tolist()))
        w = self.facts['weight_ratio']
        if abs(gain - 1) > .15: self.stop(f'load cell reads {gain:.2f} of what the motor current implies, while the known weight reads {w:.2f}: cell, or a loss the drive cannot see')
        elif self.sag > .40: self.stop(f'explaining the load cell needs {100 * self.sag:.0f}% torque loss at 20 A: a weak cell looks the same')
        elif hasattr(self, 'cell_push'): self.prove('cell', .97 * self.cell_push)      # 3% for the cell's own scale and noise
        return self

    def sanity(self):
        f = self.facts; keep = np.abs(self.lin.predict(self.data)) < 7. * self.kt; low = Data({k: (None if v is None else v[keep]) for k, v in self.data.__dict__.items()})      # low current only, where torque per ampere has not sagged; chosen by PREDICTED current, because choosing by measured current biases the fit
        w = Linear(self.N).fit(low).facts['weight_out'] / self.plate['weight_nm']; f['weight_ratio'] = w
        # the method itself reads 0.963 on average on development units 0-3
        if abs(w / .963 - 1) > .055: self.stop(f'known weight reads {w:.2f} of its value: wrong ratio, torque constant or a slipping drive', 'weight')
        self.needs = 'motor'; f['rms_out'] = self.lin.rms * self.N
        if self.bare.rms * self.N > .2: self.stop(f'torque model leaves {self.bare.rms * self.N:.2f} N.m unexplained')
        elif self.lin.rms * self.N > .2: self.stop(f'torque model with the weight leaves {self.lin.rms * self.N:.2f} N.m unexplained', 'weight')
        # local sticking: residual along the output, signed by direction
        D = Data.cat([Data.of(L, self.N, self.kt, wt) for L, wt, _ in self.logs if not wt]); r = (D.tau - self.bare.predict(D)) * np.sign(D.w) * self.N; b = np.round(D.q / .05).astype(int); prof = {i: float(np.mean(r[b == i])) for i in np.unique(b) if (b == i).sum() > 40 and abs(i) < 15}
        i = max(prof, key=lambda k: prof[k]); f['worst_spot'] = (i * .05, prof[i])
        if prof[i] > .14: self.stop(f'sticks at {i * .05:+.2f} rad: {prof[i]:.2f} N.m more friction than elsewhere')
        if f['f0'] < .02 or f['f1'] < -.03 or f['f1'] > .25: self.stop('friction outside anything plausible')
        return self

    def all(self, weight=True):
        for step in (self.winding, self.encoder, self.commutation, self.friction, self.output_encoder, self.stop_push, self.clamp, self.sanity, self.cell):
            step(); self.last = step.__name__
            if self.refuse and not hasattr(self, 'lin'): break        # later checks still run, to learn which equipment catches what
        return self

    def thermal(self):
        """Heat the winding for 25 s with current that makes no torque and watch its resistance. Copper gains 0.393% per kelvin."""
        self.needs = 'motor'; amps = 14.; L = self.go(np.vstack([rows(100, 1, x=1.), rows(25000, 1, x=amps)]), err=1e9)
        if L.abort: self.flags.append('thermal test stopped'); return self
        m = lambda x: x[200:200 + (len(x) - 200) // 200 * 200].reshape(-1, 200).mean(1); t, i, v = m(L.t) - .1, m(L.id), m(L.vd)
        v = v - (v[:3] - self.R * i[:3]).mean(); R = v / i; E = np.cumsum(1.5 * self.R * i**2) * .2          # the drive's fixed dead-time voltage taken off; joules so far (the drive itself backs the current off as it warms)
        k = (t > .6) & (t < 12); q = np.polyfit(E[k], R[k], 2); R0 = q[2]; slope = q[1] / R0 / .00393        # kelvin per joule at the start, before heat reaches the case
        self.facts.update(c_wind=float(1 / slope), winding_rise_k=float((R[-5:].mean() / R0 - 1) / .00393)); return self

    def recheck(self):
        """Three seconds at every power-up: one slow stroke, compared with what the stored model predicts."""
        self.needs = 'recheck'; self.at = 0.; p, w, _ = stroke(.45, .9, 12.); L = self.go(track(p, w, self.N), err=.6, speed=40., conf=self.package())
        if L.abort: self.stop(f'recheck stopped: {ABORTS.get(L.abort)}'); return dict(abort=L.abort, moved=float(np.ptp(L.pos[20:]) / self.N))
        D = Data.of(L, self.N, self.kt, False); D.tau = D.tau + self.lin.cogging(D.phi) * 0; r = (D.tau - self.lin.predict(D)) * self.N; s = np.sign(D.w); up, dn = r[s > 0], r[s < 0]
        df, dl = float(up.mean() - dn.mean()) / 2, r @ np.sin(D.q) / (np.sin(D.q) @ np.sin(D.q)); out = dict(abort=0, d_friction=df, d_load=float(dl), rms=float(r.std()))
        base = max(self.facts['f0'], .2)
        if abs(df) > max(.1, .2 * base): self.stop(f'friction changed by {df:+.2f} N.m since set-up')
        if abs(dl) > .25: self.stop(f'arm load changed by {dl:+.2f} N.m since set-up')
        if r.std() > .35: self.stop('motion no longer matches the stored model')
        return out

    def package(self):
        """Settings for the drive (its own cogging table) plus numbers for the host."""
        x = np.arange(1024) / 1024 * TAU; amps = self.lin.cogging(x) / self.kt; s = float(np.abs(amps).max() / 127); return {**self.conf, 'motor.cogging_dq_scale': s, **{f'motor.cogging_dq_comp.{i}': int(v / s) for i, v in enumerate(amps)}}


ABORTS = {1: 'drive fault', 2: 'outside the angle window', 3: 'position error limit', 4: 'speed limit', 5: 'timeout'}
