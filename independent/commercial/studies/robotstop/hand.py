"""Hand calculations of ROBOTSTOP.md: what a robot with one stopped joint can do, without a simulator. SPDX-License-Identifier: MIT. ESTIMATES from the drawing.

    python3 -B -m independent.commercial.studies.robotstop.hand        prints them"""
import math
import numpy as np
from . import CAP, GRIP, HAND, LOW, STAND, G, S, task, urdf
FLOOR = 2e4                                                                         # N/m under each corner of a sole (openstack/robot, a guess)
GEAR = S.FRAME['k']                                                                 # N.m/rad, one gear (studies/gearing)


def body(high=STAND):
    """mass, height of the weight centre above the floor, inertia about the floor for tipping forward and sideways."""
    d = S.Drawing(urdf(HAND)); q = np.zeros((1, 24)); q[:, 12:] = S.REST
    for f in (0, 1): q[:, 6 * f:6 * f + 6] = S.leg(f, np.array([[0, .09 if f == 0 else -.09, -.05 - high]]))
    pos, R, L = [], [], d.L
    for l, i in zip(L, d.iq):
        if l.up < 0: A, o = np.eye(3), np.zeros(3)
        else: a = np.asarray(l.axis); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); A = R[l.up] @ np.asarray(l.R) @ (np.eye(3) + math.sin(q[0, i]) * K + (1 - math.cos(q[0, i])) * K @ K); o = pos[l.up] + R[l.up] @ np.asarray(l.p)
        R.append(A); pos.append(o)
    c = np.array([o + A @ np.asarray(l.c) for l, A, o in zip(L, R, pos)]); m = np.array([l.m for l in L]); z = c[:, 2] + .05 + high + S.SOLE; mid = (m[:, None] * c).sum(0) / m.sum()
    I = sum(A @ np.asarray(l.I) @ A.T for l, A in zip(L, R)); return dict(m=float(m.sum()), h=float((m * z).sum() / m.sum()), forward=float((m * ((c[:, 0] - mid[0])**2 + z**2)).sum() + I[1, 1]), sideways=float((m * ((c[:, 1] - mid[1])**2 + z**2)).sum() + I[0, 0]))
def floor_stiffness(feet, way, k=FLOOR):
    """N.m per rad of lean that the floor gives back: k x distance squared, over the four corners of each sole. way: 'forward' or 'sideways'."""
    a = S.HALF[0] if way == 'forward' else S.HALF[1]; return feet * 4 * k * (a * a + (.09**2 if way == 'sideways' and feet == 2 else 0.))
def statue(feet, way, k=FLOOR, high=STAND, gear=GEAR):
    """All joints locked. Lean stiffness (floor and the leg's gears one after the other) minus what gravity takes away; and how fast a lean grows, 1/s, if gravity wins."""
    b = body(high); n = 3 if way == 'forward' else 2; f = floor_stiffness(feet, way, k); s = 1 / (1 / f + n / (feet * gear)) if feet == 1 or way == 'forward' else f; pull = b['m'] * G * b['h']; left = s - pull
    return dict(floor=f, together=s, gravity=pull, stands=left > 0, grows=math.sqrt(-left / b[way]) if left < 0 else 0.)
def alone(offset, edge, high=STAND):
    """s until the point the robot must push on leaves the sole, if nothing can be corrected: offset exp(w t) = edge, w = sqrt(g / h)."""
    return math.log(edge / offset) / math.sqrt(G / body(high)['h'])
def gap(t0=.0035, t1=.028): t = t1 - t0; return dict(s=t, sinks=.5 * G * t * t, speed=G * t)      # nobody holds: free fall is the worst case
def bump(way, high=STAND, up=.25):
    """N.s that tips a robot which keeps its feet still, bumped `up` above the trunk's lower end: speed of the weight centre x sqrt(h / g) = distance to the edge of the soles. An upper limit: it takes the floor's push to be at the edge at once."""
    b = body(high); edge = S.HALF[0] if way == 'forward' else .09 + S.HALF[1]; return b['m'] * math.sqrt(G / b['h']) * edge * b['h'] / (high + .05 + S.SOLE + up)
def branch(watts, drives=6, volts=37.8, stops=8.): return drives * .5 * CAP * (volts**2 - stops**2) / watts                                             # s that a cut branch keeps its healthy drives alive


def main():
    b = body(); print({k: round(v, 3) for k, v in b.items()}, 'pendulum', round(math.sqrt(G / b['h']), 3), '1/s'); print('crouched', {k: round(v, 3) for k, v in body(LOW).items()})
    for feet in (2, 1):
        for way in ('forward', 'sideways'): print(feet, 'feet', way, {k: round(float(v), 2) for k, v in statue(feet, way).items()})
    for o in (.005, .01, .02): print(f'off by {o * 1e3:.0f} mm on one foot: sideways edge after {alone(o, S.HALF[1]):.2f} s, front edge {alone(o, S.HALF[0]):.2f} s')
    print('longest gap', {k: round(v, 4) for k, v in gap(t1=GRIP[1] + .0002).items()}, 'unseen limp', {k: round(v, 4) for k, v in gap(0., .012 + GRIP[1]).items()}); print('bump that tips it, N.s, at most', {w: round(bump(w), 1) for w in ('forward', 'sideways')}); print('cut branch lives', round(branch(60.), 3), 's at 60 W')
if __name__ == '__main__': main()
