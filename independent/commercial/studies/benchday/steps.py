"""The bench day, step by step: what must be true before, what is sent, when it stops by itself. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.steps            prints the plan and sends nothing

Every step but the last begins and ends with the arm HANGING STRAIGHT DOWN. On the way 'slow', 'fast' and 'close' RAISE it, up to 70 degrees: if the drive lets go there and the brake fails, it swings back at up to 3.4 m/s at the hand. So the brake's torque and delay and the drive's answer to silence are tested first. Angles x are at the joint, counted from hanging. The kit knows only what is on the labels, NAME, and the arm you weighed."""
import math
from dataclasses import dataclass, field
import numpy as np
NAN = math.nan
NAME = dict(ratio=15., kt=.083, pole_pairs=20, brake_nm=4., volts=(23., 25.), arm_nm=17.28, max_a=60.)      # labels and data sheets: joint/outside/PARTS.md
GUESS = dict(rotor_j=5.7e-4, f0=.6, f1=.12)      # joint/outside/data.py estimates, used only until the strokes have been fitted
QUIET_MS = 25; SAY_NOTHING = -1      # a frame with this mode is not sent: the robot computer is silent for that millisecond
NOBODY = 'Nobody is within reach of the arm or under it, you included. The switch-off is in your hand and outside the reach of the arm'
CLAMP = 'The clamp resistor of the stop board is connected and was tested on its own. A bench supply takes no energy back: one 70 degree stroke down returns up to 11 J, and 1.9 J already lift two drive capacitors from 24 V to 46 V'
OFF = 'To change anything: supply off, wait until the meter reads close to 0 V, arm hanging'


@dataclass
class Step:
    id: str; title: str; moves: bool; before: list; needs: tuple; frames: object; limits: dict = field(default_factory=dict); shows: str = ''


def still(ms, coil=0, mode=0): return np.tile([NAN, 0., 0., 0., 0., 0., mode, coil], (int(ms), 1))
def quiet(ms): f = still(ms); f[:, 6] = SAY_NOTHING; return f
def push(nm, ms, tmax, coil=0): f = still(ms, coil, 10); f[:, 2] = nm; f[:, 5] = tmax; return f


def follow(x, v, coil=1, tmax=2., ff=0.):
    f = np.zeros((len(x), 8)); N = NAME['ratio']; f[:, 0] = np.asarray(x) * N; f[:, 1] = np.asarray(v) * N; f[:, 2] = ff; f[:, 3] = f[:, 4] = 1.; f[:, 5] = tmax; f[:, 6] = 10; f[:, 7] = coil; return f


def path(points, speed, acc=25.):
    """Joint path through the points with a flat speed in between, 1 ms steps."""
    X, V = [], []
    for a, b in zip(points, points[1:]):
        d = abs(b - a); s = math.copysign(1, b - a); v = min(speed, math.sqrt(d * acc)); ta = v / acc; T = d / v + ta; t = np.arange(0, T, 1e-3)
        X.append(a + s * np.where(t < ta, .5 * acc * t * t, np.where(t > T - ta, d - .5 * acc * (T - t)**2, v * (t - ta / 2)))); V.append(s * np.minimum(np.minimum(acc * t, v), acc * (T - t)))
    return np.concatenate(X), np.concatenate(V)


def quick(points, dur):
    """Smooth quick moves (least jerk)."""
    X, V = [], []
    for a, b in zip(points, points[1:]): u = np.arange(0, dur, 1e-3) / dur; X.append(a + (b - a) * u**3 * (10 - 15 * u + 6 * u * u)); V.append((b - a) * 30 * u * u * (1 - u)**2 / dur)
    return np.concatenate(X), np.concatenate(V)


def rest(ms, coil=1): return follow(np.zeros(int(ms)), np.zeros(int(ms)), coil)
def gravity(x): return NAME['arm_nm'] * np.sin(x) / NAME['ratio']


def winding():
    f = [push(0, 40, 3.)]
    for a in (5, -5, 9, -9, 13, -13, 18, -18, 24, -24, 30, -30): f.append(push(a * NAME['kt'], 40, 3.))
    return np.vstack(f + [push(0, 20, 3.)])


def silence():
    """A small push against the closed brake, then no order at all for 25 ms, then the same push again. The first answer after the pause tells whether the drive had let go by itself. Nothing turns."""
    return np.vstack([push(0, 20, 3.), push(.5, 40, 3.), quiet(QUIET_MS), push(.5, 20, 3.)])


def first():
    x, v = path([0, .12, -.12, 0], .4); return np.vstack([rest(300), follow(x, v, tmax=1.2, ff=gravity(x)), rest(80)])


def slow():
    a, b = path([0, 1.2, -.35, 0], 1.4), path([0, 1.2, -.35, 0], 2.6); x, v = np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1]]); return np.vstack([rest(250), follow(x, v, tmax=3., ff=gravity(x)), rest(100)])


def fast():
    x, v = quick([0, .9, -.3, .9, -.3, .9, 0], .36); return np.vstack([rest(300), follow(x, v, tmax=4.2, ff=gravity(x)), rest(150)])


def grip():
    """Pushes the motor against the closed brake, slowly harder, both ways. The brake sits on the motor shaft, so the gear carries nothing."""
    top, most = 4.3, 4.5; r = np.linspace(0, top, 280); a = push(0, 280, most); a[:, 2] = r; z = push(top, 25, most); b, y = a.copy(), z.copy(); b[:, 2] *= -1; y[:, 2] *= -1; return np.vstack([push(0, 400, most), a, z, push(0, 40, most), b, y, push(0, 30, most)])      # 0.4 s for the brake to close. 4.3 because warm magnets make 5 % less than asked


def close(n=2, w=3., back=-.4, on=.9):
    """The motor turns steadily through the bottom, the coil is switched off, and the motor goes on pushing gently until it stands."""
    out = [rest(300)]
    for k in range(n):
        x, v = path([0, back], 2.); y, u = path([back, on], w, 40.); m = int(np.argmax(y > -.05)); out += [follow(x, v, tmax=3., ff=gravity(x)), follow(y[:m], u[:m], tmax=3., ff=gravity(y[:m]))]
        c = still(140, 0, 10); c[:, 1] = w * NAME['ratio']; c[:, 4] = 1.; c[:, 5] = 1.2; c[60:, 1] = 0.; out += [c]                         # pushes on by speed only, at most 1.2 N.m
        out += [still(1, 0, 10), 'here', 300]                                                                                                # see frames(): goes on from where the arm stands
    return out


def tap(): return close(2, 1.5, -.12, .3)                                                                                                    # the same within 17 degrees of hanging, where the arm holds less than 0.8 J


LIST = [
    Step('look', 'Read only: does everything answer?', False, ['Two people. Goggles. A padded stop below and above the arm, bolted, not held', OFF, 'Arm hanging, brake coil plugged into its own switch, bench supply set to 24 V with a fuse. The values below do not depend on the voltage; full voltage comes in the last step only', CLAMP, 'Arm weighed on a scale, and its balance point measured: weight x distance, with its error, is handed to the kit. It decides later which instrument is wrong, flange or drive', 'Drive set up by the maker\'s own tool on the bare motor, settings of joint/outside/data.py loaded and read back'], (), lambda: still(60), dict(turn=.05), 'answers, supply, both angle sensors, flange at zero'),
    Step('winding', 'Currents against the closed brake', True, ['Brake closed: turn the motor shaft by hand with the supply OFF. It must not turn', NOBODY], ('look',), winding, dict(turn=.6, speed=25.), 'resistance'),
    Step('silence', 'Robot computer silent for 25 ms, brake closed', True, [NOBODY, 'Brake closed'], ('winding',), silence, dict(turn=.6, speed=25.), 'does the drive let go by itself?'),
    Step('first', 'First move, 7 degrees each way', True, [NOBODY, 'Arm hanging and still'], ('silence',), first, dict(turn=4., speed=25., joint=.35, behind=1.2, force=30.), 'direction, gear ratio, brake opens'),
    Step('grip', 'How hard does the brake hold?', True, [NOBODY, 'Arm hanging and still', 'Write down the temperature of the brake: the pass holds for that temperature only'], ('first',), grip, dict(turn=.8, speed=60., joint=.2), 'brake torque, up to about 4 N.m'),
    Step('tap', 'Brake closed while turning slowly, within 17 degrees of hanging, twice', True, [NOBODY, 'The brake held in the step before'], ('grip',), tap, dict(turn=6., speed=45., joint=.45, force=60., apart=.15), 'brake delay, before the arm is raised'),
    Step('slow', 'Slow strokes: the arm is RAISED up to 70 degrees', True, [NOBODY, 'Nothing in the way over 80 degrees up and 30 degrees the other way'], ('silence', 'tap'), slow, dict(turn=20., speed=55., joint=1.35, behind=2., force=45., apart=.15), 'friction, play, stiffness, arm weight, magnets'),
    Step('fast', 'Quick strokes, up to 52 degrees', True, [NOBODY, 'Slow strokes passed'], ('slow',), fast, dict(turn=20., speed=110., joint=1.45, behind=2.5, force=60., apart=.15), 'rotor inertia, supply under load'),
    Step('close', 'Brake closed while turning at 3 rad/s, twice', True, [NOBODY], ('fast',), close, dict(turn=20., speed=80., joint=1.5, force=95., apart=.15), 'brake delay'),
    Step('locked', 'The readings of the locked prediction', True, [NOBODY, 'The stop board is built and tested on its own', 'The arm is lifted by the drive, never by hand. Padded stops within 10 degrees below the lowest point of the work', 'Every step before this one passed'], ('close',), None, {}, 'compare with the prediction that was locked before buying')]
BY = {s.id: s for s in LIST}


if __name__ == '__main__':
    print('NOTHING IS SENT BY THIS PROGRAM.\n')
    for n, s in enumerate(LIST): print(f"{n}. {s.title}   [{'MOVES' if s.moves else 'does not move'}; shows: {s.shows}]"); [print('     before: ' + b) for b in s.before]; f = s.frames() if s.frames and s.id not in ('tap', 'close') else None; print(f"     sends {len(f)} orders in {len(f) / 1000:.2f} s, at most {np.nanmax(np.abs(f[:, 5])):.1f} N.m at the motor" if f is not None else '     a chain of short parts'); print(f'     stops by itself if: {s.limits}\n')
