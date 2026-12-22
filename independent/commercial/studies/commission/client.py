"""The identifier's whole view of a joint. SPDX-License-Identifier: MIT

A joint lives in ANOTHER PROCESS (rig.py). What comes back is the 1 kHz telemetry
log in COLS and an abort code: nothing else gets through `_accept`."""
import base64, json, os, subprocess as sp, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
COLS = 't mode fault pos vel tau iq id vq vd enc enc2 cell tfet vbus ind i1 i2 i3 sweep'.split()
ALLOWED = {'log', 'rows', 'abort', 'refused'}          # reply keys, all of them
NAMEPLATE = {'ratio', 'kt', 'cell_n_per_code', 'arm_m', 'weight_nm', 'vbus', 'i_max'}
ABORT = {0: '', 1: 'drive fault', 2: 'outside the angle window', 3: 'position error limit', 4: 'speed limit', 5: 'encoder sweep timeout'}
TIERS = {'M': set(), 'E': {'enc2'}, 'EF': {'enc2', 'cell'}}


class Leak(Exception):
    pass


class Log(dict):
    abort = 0
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)


class Joint:
    """Send commands, get telemetry. `tier` says which optional sensors exist."""
    def __init__(self, stream, index, scenario='healthy', tier='EF', pass_fds=(), env=None):
        self.p = sp.Popen([sys.executable, '-B', str(HERE / 'rig.py'), stream, str(index), scenario], stdin=sp.PIPE, stdout=sp.PIPE, text=True, env=env, pass_fds=pass_fds)
        self.tier, self.seconds, self.sessions = tier, 0., 0
        self.plate = self._ask({'op': 'nameplate'}, NAMEPLATE)

    def _ask(self, q, allowed):
        self.p.stdin.write(json.dumps(q) + '\n'); self.p.stdin.flush()
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError('rig stopped')
        return self._accept(json.loads(line), allowed)

    @staticmethod
    def _accept(r, allowed):
        extra = set(r) - allowed
        if extra:
            raise Leak(f'rig reply carries {len(extra)} field(s) the interface does not allow')
        return r

    def run(self, prog, *, start=0., window=(-1e9, 1e9), err=1e9, speed=1e9, conf=None, weight=False, clamp=False, sweep_s=0.):
        """prog: n x 8 array at 1 kHz (mode, pos, vel, kp, kd, tau, max torque, x), rotor radians and N.m at the rotor."""
        a = np.ascontiguousarray(prog, dtype=float).reshape(-1, 8)
        head = np.array([len(a), start, window[0], window[1], err, speed, 0, 0, 0, 0, 0, 0], float)
        r = self._ask({'op': 'run', 'prog': base64.b64encode(head.tobytes() + a.tobytes()).decode(), 'seconds': len(a) * 1e-3 + sweep_s,
                       'conf': conf or {}, 'weight': bool(weight), 'clamp': bool(clamp)}, ALLOWED)
        if r.get('refused'):
            raise RuntimeError('drive refused its settings')
        d = np.frombuffer(base64.b64decode(r['log'])).reshape(-1, len(COLS))
        out = Log({k: d[:, i].copy() for i, k in enumerate(COLS)}); out.abort = int(r['abort'])
        self.seconds += len(d) * 1e-3; self.sessions += 1
        return strip(out, self.tier)

    def close(self):
        if self.p.poll() is None:
            self.p.stdin.close(); self.p.wait(timeout=20)
        self.p.stdout.close()
    def __enter__(self): return self
    def __exit__(self, *a): self.close()


def strip(log, tier):
    """Remove sensors this tier does not have."""
    out = Log({k: v for k, v in log.items() if k not in {'enc2', 'cell'} - TIERS[tier]}); out.abort = log.abort
    return out
