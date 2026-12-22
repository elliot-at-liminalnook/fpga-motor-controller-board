"""Runs the steps through a link, keeps the recordings, and never moves anything without a yes. SPDX-License-Identifier: MIT

A link offers made_by, play(frames, limits, zero) and reading(what). `Pipe` leads to the virtual joint in another process; hardware.py leads to the maker's own Python library.
Imports no model and no hidden machine: tests/test_benchday.py checks the source and the replies."""
import json, math, subprocess as sp, sys
from pathlib import Path
import numpy as np
from . import fits, steps
TOP = Path(__file__).resolve().parents[4]
COLS = 't mode fault pos vel iq id vq vd volt power ta angle tf force coil'.split(); ALLOWED = {'rows', 'why', 'refused', 'made_by', 'cols', 'angle', 'answers', 'wires', 'motor_wires_quiet_ms', 'stopped'}


class Leak(Exception): 'The bench said something no bench can say.'
class NotDone(Exception): 'A step that moves was asked for without a yes.'


class Pipe:
    def __init__(self, sealed): self.p = sp.Popen([sys.executable, '-B', '-m', 'independent.commercial.studies.benchday.rig', str(sealed)], stdin=sp.PIPE, stdout=sp.PIPE, text=True, cwd=TOP); self.made_by = self.ask(dict(op='hello'))['made_by']
    def ask(self, q):
        self.p.stdin.write(json.dumps(q) + '\n'); self.p.stdin.flush(); a = self.p.stdout.readline()
        if not a: raise RuntimeError('the bench stopped')
        a = json.loads(a)
        if q['op'] != 'truth_to' and set(a) - ALLOWED: raise Leak(set(a) - ALLOWED)
        return a
    def play(self, frames, limits, zero): return self.ask(dict(op='play', frames=np.asarray(frames, float).tolist(), limits=limits, zero=list(zero)))
    def reading(self, what): return self.ask(dict(op='reading', what=what))
    def close(self): self.p.stdin.close(); self.p.wait(20)


class Log(dict):
    def __getattr__(self, k):
        try: return self[k]
        except KeyError: raise AttributeError(k) from None


def log(rows, why=None): a = np.array(rows, float).reshape(-1, len(COLS)); L = Log(zip(COLS, a.T)); L['why'] = why; return L


class Session:
    # Every part begins and ends with stop orders: with our 20 ms permission rule in the drive a pause between two steps is error 67, and an error stays until a stop order arrives.
    def __init__(self, link, yes=None):
        """yes: asked before every step that moves, step -> True. Without it nothing that moves is ever sent."""
        self.link, self.yes = link, yes; self.zero = (0., 0.); self.logs = {}; self.why = {}; self.notes = []

    def play(self, frames, limits): r = self.link.play(np.vstack([steps.still(8), frames, steps.still(30)]), limits, self.zero); return log(r.get('rows', []), r.get('why') or r.get('refused'))

    def do(self, id):
        s = steps.BY[id]; missing = [n for n in s.needs if self.why.get(n, 'not done') is not None]
        if missing: self.why[id] = 'not done: ' + ', '.join(missing) + ' did not pass'; return None
        if s.moves and not (self.yes and self.yes(s) is True): raise NotDone(f'{s.title}: this moves the joint. Nothing was sent')
        if id == 'look':
            r = self.link.play(s.frames(), dict(turn=math.inf, joint=math.inf), (0., 0.)); L = log(r.get('rows', []), r.get('why') or r.get('refused'))
            if len(L.t): self.zero = (float(np.median(L.pos)), float(np.nanmedian(L.angle)))
        elif id == 'close': L = self.chain(s)
        else: L = self.play(s.frames(), s.limits)
        self.logs[id] = L; self.why[id] = L.why or self.gate(id, L); return L

    def gate(self, id, L):
        """What must hold before the next step may move further. A wrong ratio makes every later angle, speed and torque wrong."""
        if id != 'first': return None
        r = fits.ratio([L], self.zero); return 'the joint does not follow the motor' if r is None else f'gear ratio reads {r[0]:.1f}, the label says {steps.NAME["ratio"]:g}' if abs(r[0] / steps.NAME['ratio'] - 1) > .05 else None

    def chain(self, s):
        """Parts between 'here' marks. After each part the arm is brought back slowly from where it stands."""
        part, N, out = [], steps.NAME['ratio'], []
        for f in s.frames():
            if isinstance(f, str):
                L = self.play(np.vstack(part), s.limits); out.append(L); part = []
                if L.why or not len(L.t): break
                x = (L.pos[-1] - self.zero[0]) / N; a, v = steps.path([x, 0], 1.); part = [steps.push(steps.gravity(x), 60, 3., 0), steps.follow(np.full(260, x), np.zeros(260), 1, 3., steps.gravity(x)), steps.follow(a, v, 1, 3., steps.gravity(a)), steps.rest(100)]
            elif isinstance(f, int): continue
            else: part.append(f)
        if part and not (out and out[-1].why): out.append(self.play(np.vstack(part), s.limits))
        L = Log({c: np.concatenate([o[c] for o in out]) for c in COLS}); L['why'] = next((o.why for o in out if o.why), None); L['parts'] = out; return L
