"""Runs the steps through a link, keeps the recordings, and never moves anything without a yes. SPDX-License-Identifier: MIT

A link offers made_by, play(frames, limits, zero) and reading(what). `Pipe` leads to the virtual joint in another process; hardware.py leads to the maker's own Python library.
After every step, also after one that broke down, the recordings are written to the folder of the day (save). judge.py and report.py read that folder and nothing else, so a real day and a rehearsal take the same way to a verdict.
Imports no model and no hidden machine: tests/test_benchday.py checks the source and the replies."""
import json, math, subprocess as sp, sys
from pathlib import Path
import numpy as np
from . import fits, steps
TOP = Path(__file__).resolve().parents[4]; MARKS = json.loads((Path(__file__).resolve().parent / 'marks.json').read_text())
COLS = 't mode fault pos vel iq id vq vd volt power ta angle tf force coil'.split(); ALLOWED = {'rows', 'why', 'refused', 'made_by', 'cols', 'angle', 'answers', 'wires', 'motor_wires_quiet_ms', 'stopped', 'arm'}
DEAF = 'the drive went on without orders'


class Leak(Exception): 'The bench said something no bench can say.'
class NotDone(Exception): 'A step that moves was asked for without a yes.'


def mark(v, lo, hi): return 'CANNOT TELL' if not all(map(math.isfinite, v)) else 'PASS' if lo <= v[0] - v[1] and v[0] + v[1] <= hi else 'OUTSIDE' if v[0] + v[1] < lo or v[0] - v[1] > hi else 'CANNOT TELL'
def part(k, v): return mark(v, MARKS['pass'][k]['low'], MARKS['pass'][k]['high'])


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
    def weigh(self): return self.ask(dict(op='weigh'))['arm']
    def close(self): self.p.stdin.close(); self.p.wait(20)


class Log(dict):
    def __getattr__(self, k):
        try: return self[k]
        except KeyError: raise AttributeError(k) from None


def log(rows, why=None): a = np.array(rows, float).reshape(-1, len(COLS)); L = Log(zip(COLS, a.T)); L['why'] = why; return L


class Session:
    # Every part begins and ends with stop orders: with our 20 ms permission rule in the drive a pause between two steps is error 67, and an error stays until a stop order arrives.
    def __init__(self, link, arm, yes=None, folder=None):
        """arm: (N.m, error N.m), the arm's weight x the distance to its balance point, from a scale and a ruler. yes: asked before every step that moves, step -> True. Without it nothing that moves is ever sent. folder: where the day is kept."""
        nm, half = map(float, arm)
        if not (math.isfinite(nm) and nm > 0 and 0 < half <= .05 * nm): raise ValueError('weigh the arm first: N.m and its error, at most 5 %')
        if abs(nm / steps.NAME['arm_nm'] - 1) > .15: raise ValueError(f"the steps are written for an arm of {steps.NAME['arm_nm']} N.m, within 15 %")
        self.link, self.yes, self.arm, self.folder = link, yes, (nm, half), folder; self.zero = (0., 0.); self.logs = {}; self.why = {}

    def play(self, frames, limits): r = self.link.play(np.vstack([steps.still(8), frames, steps.still(30)]), limits, self.zero); return log(r.get('rows', []), r.get('why') or r.get('refused'))

    def do(self, id):
        s = steps.BY[id]; missing = [n for n in s.needs if self.why.get(n, 'not done') is not None]
        if missing: self.why[id] = 'not done: ' + ', '.join(missing) + ' did not pass'; self.save(); return None
        if s.moves and not (self.yes and self.yes(s) is True): raise NotDone(f'{s.title}: this moves the joint. Nothing was sent')
        self.why[id] = 'broke down'                                  # stands until the step has been judged
        try:
            if id == 'look':
                r = self.link.play(s.frames(), dict(turn=math.inf, joint=math.inf), (0., 0.)); L = log(r.get('rows', []), r.get('why') or r.get('refused'))
                if len(L.t): self.zero = (float(np.median(L.pos)), float(np.nanmedian(L.angle)))
            elif id in ('tap', 'close'): L = self.chain(s)
            else: L = self.play(s.frames(), s.limits)
            self.logs[id] = L; self.why[id] = self.gate(id, L)
        except Exception as e: self.why[id] = f'broke down: {type(e).__name__}'; raise
        finally: self.save()
        return L

    def save(self):
        """The whole day so far -> folder/steps.npz. Written beside and then renamed, so a crash leaves the last good file."""
        if self.folder is None: return
        d = Path(self.folder); d.mkdir(parents=True, exist_ok=True); z = dict(zero=np.array(self.zero), arm=np.array(self.arm), why=json.dumps(self.why), made_by=self.link.made_by)
        for k, L in self.logs.items():
            for i, x in enumerate(L.get('parts', [L])): z[f'{k}.{i}'] = np.array([x[c] for c in COLS])
        np.savez_compressed(d / 'new.npz', **z); (d / 'new.npz').replace(d / 'steps.npz')

    def gate(self, id, L):
        """What must hold before the next step may go further -> None, or why not."""
        N, kt, G = steps.NAME['ratio'], steps.NAME['kt'], steps.GUESS
        if id == 'silence':                                          # here the drive's own error is the right answer
            if L.why not in (None, 'fault'): return L.why
            t = np.flatnonzero(np.diff(L.t) > .6e-3 * steps.QUIET_MS)
            return 'no pause in the recording' if not len(t) else 'the drive made no torque before the pause' if L.mode[t[-1]] != 10 else DEAF if L.mode[t[-1] + 1] not in (0, 1) else None
        if id == 'grip' and L.why in (None, 'turn', 'speed', 'joint'):      # a good brake may slip just above its label: that is a result and no reason to end the day
            r = fits.grip(L, kt, self.zero); return L.why or 'the brake test gave no reading' if r is None else (L.why or 'the brake slipped too early') if r['slipped'] and part('brake_nm', r['brake_nm']) == 'OUTSIDE' else None
        if L.why: return L.why
        if id == 'look':
            f, q = L.force[-40:], L.angle[-40:]                      # the first few milliseconds may come before the first sample
            if len(L.t) < 40: return 'fewer than 40 answers to 60 questions'
            if not (np.isfinite(q).all() and np.isfinite(f).all()): return 'the joint sensor or the flange does not read'
            if not np.ptp(f) > 0: return 'the flange reading is frozen'
            if abs(np.median(f)) > 2: return 'the flange does not read zero on a hanging arm'
            if not 20 < L.volt.min() <= L.volt.max() < 46: return 'the supply is out of range'
        if id == 'first':                                            # a wrong ratio makes every later angle, speed and torque wrong
            r = fits.ratio([L], self.zero); return 'the joint does not follow the motor' if r is None else f'gear ratio reads {r[0]:.1f}, the label says {N:g}' if abs(r[0] / N - 1) > .05 else None
        if id == 'tap':
            c = fits.closing(L['parts'], kt, G['rotor_j'], G['f0'], G['f1'], N, self.arm[0])
            stood = max(fits.watched([p]) for p in L['parts'])        # in wide play the arm swings loose and spoils the reading, but the shaft may still have stood still in time against the push of the motor
            if c is None: return None if 0 < stood <= MARKS['pass']['brake_ms']['high'] + 5 else 'the brake did not grip in time'
            return f'the brake took {c[0]:.0f} ms' if part('brake_ms', c) == 'OUTSIDE' else None
        return None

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
