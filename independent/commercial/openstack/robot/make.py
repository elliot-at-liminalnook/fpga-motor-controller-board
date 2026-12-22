"""Write the example robots. SPDX-License-Identifier: MIT.  python3 -m independent.commercial.openstack.robot.make

Every mass and size here is an ESTIMATE except arm3, which copies studies/capstone/sim.py (itself estimates).
Limbs are rods: a uniform bar for the structure and a ball for the next joint's motor and gearbox.
x forward, y left, z up. A leg or arm hangs along -z at zero angle.
"""
from pathlib import Path
import numpy as np
from .urdf import join
HERE = Path(__file__).resolve().parent; OUT = HERE / 'robots'
fmt = lambda v: ' '.join(f'{x + 0:.9g}' for x in np.atleast_1d(v))


def rod(m, end, r=.03):
    """Uniform round bar from the link origin to `end`."""
    e = np.array(end, float); L = np.linalg.norm(e); a = e / L; return m, e / 2, m * (3 * r * r + L * L) / 12 * (np.eye(3) - np.outer(a, a)) + m * r * r / 2 * np.outer(a, a)
def ball(m, at, r=.04): return m, np.array(at, float), .4 * m * r * r * np.eye(3)
def slab(m, size, at=(0, 0, 0)): s = np.array(size, float) ** 2; return m, np.array(at, float), m / 12 * np.diag([s[1] + s[2], s[0] + s[2], s[0] + s[1]])


class Doc:
    def __init__(self, name): self.name, self.rows = name, []
    def link(self, name, *parts, spheres=(), boxes=()):
        b = parts[0]
        for p in parts[1:]: b = join(b, p)
        m, c, I = b; r = [f'  <link name="{name}">', f'    <inertial><origin xyz="{fmt(c)}"/><mass value="{fmt(m)}"/><inertia ixx="{fmt(I[0][0])}" ixy="{fmt(I[0][1])}" ixz="{fmt(I[0][2])}" iyy="{fmt(I[1][1])}" iyz="{fmt(I[1][2])}" izz="{fmt(I[2][2])}"/></inertial>']
        r += [f'    <collision><origin xyz="{fmt(p)}"/><geometry><sphere radius="{fmt(q)}"/></geometry></collision>' for p, q in spheres] + [f'    <collision><origin xyz="{fmt(p)}"/><geometry><box size="{fmt(q)}"/></geometry></collision>' for p, q in boxes]
        self.rows += r + ['  </link>']
    def joint(self, name, parent, child, at, axis, lo=-2., hi=2., damp=0., effort=100., speed=20.):
        self.rows += [f'  <joint name="{name}" type="revolute">', f'    <origin xyz="{fmt(at)}"/><parent link="{parent}"/><child link="{child}"/><axis xyz="{axis}"/>', f'    <limit lower="{fmt(lo)}" upper="{fmt(hi)}" effort="{fmt(effort)}" velocity="{fmt(speed)}"/><dynamics damping="{fmt(damp)}"/>', '  </joint>']
    def text(self): return '\n'.join(['<?xml version="1.0"?>', f'<!-- Made by openstack/robot/make.py. Masses and sizes are estimates. -->', f'<robot name="{self.name}">'] + self.rows + ['</robot>', ''])


X, Y, UP, Z = '1 0 0', '0 1 0', '0 -1 0', '0 0 1'                            # UP: positive angle lifts a link that points along x


def mj5208_arm():
    d = Doc('mj5208_arm'); d.link('stand', slab(5, (.2, .2, .1))); d.link('arm', rod(.15, (.25, 0, 0), .01), ball(.2, (.25, 0, 0), .02), spheres=[((.25, 0, 0), .02)]); d.joint('knee', 'stand', 'arm', (0, 0, .5), UP); return d

def arm3():
    """The capstone arm: same lengths, masses, centres and in-plane inertias."""
    d = Doc('arm3'); d.link('stand', slab(10, (.2, .2, .1))); up = 'stand'; at = (0, 0, .6); l, m, c, i = [.35, .30, .10], [2.1, 1.2, .3], [.225, .20, .05], [.025, .012, .0008]
    for k, n in enumerate(('shoulder', 'elbow', 'wrist')):
        d.link(n + '_link', (m[k], np.array([c[k], 0, 0]), np.diag([.2 * i[k], i[k], i[k]])), spheres=[((l[k], 0, 0), .02)] if k == 2 else ()); d.joint(n, up, n + '_link', at, UP, -2.8, 2.8); up, at = n + '_link', (l[k], 0, 0)
    return d

def leg(d, s, top, at, ml=1.):
    """Six joints: hip yaw, roll, pitch, knee, ankle pitch, ankle roll. Foot has four contact spheres."""
    n = lambda x: f'{s}_{x}'
    d.link(n('hip_a'), ball(.6 * ml, (0, 0, -.03))); d.joint(n('hip_yaw'), top, n('hip_a'), at, Z, -1, 1)
    d.link(n('hip_b'), ball(.8 * ml, (0, 0, 0))); d.joint(n('hip_roll'), n('hip_a'), n('hip_b'), (0, 0, -.05), X, -.8, .8)
    d.link(n('thigh'), rod(1.4 * ml, (0, 0, -.35)), ball(.9 * ml, (0, 0, -.33))); d.joint(n('hip_pitch'), n('hip_b'), n('thigh'), (0, 0, 0), Y)
    d.link(n('shin'), rod(.9 * ml, (0, 0, -.35)), ball(.4 * ml, (0, 0, -.31))); d.joint(n('knee'), n('thigh'), n('shin'), (0, 0, -.35), Y, -.05, 2.4)
    d.link(n('ankle'), ball(.3 * ml, (0, 0, 0))); d.joint(n('ankle_pitch'), n('shin'), n('ankle'), (0, 0, -.35), Y, -1.2, 1.2)
    d.link(n('foot'), slab(.5 * ml, (.2, .09, .03), (.03, 0, -.04)), spheres=[((x, y, -.04), .02) for x in (-.06, .12) for y in (-.035, .035)]); d.joint(n('ankle_roll'), n('ankle'), n('foot'), (0, 0, 0), X, -.6, .6)

def arm(d, s, side, top, at):
    n = lambda x: f'{s}_{x}'
    d.link(n('sh_a'), ball(.5, (0, .02 * side, 0))); d.joint(n('sh_pitch'), top, n('sh_a'), at, Y, -3, 3)
    d.link(n('sh_b'), ball(.5, (0, 0, 0))); d.joint(n('sh_roll'), n('sh_a'), n('sh_b'), (0, .05 * side, 0), X, -2.5, 2.5)
    d.link(n('upper'), rod(.6, (0, 0, -.27)), ball(.5, (0, 0, -.25))); d.joint(n('sh_yaw'), n('sh_b'), n('upper'), (0, 0, 0), Z)
    d.link(n('fore'), rod(.4, (0, 0, -.22)), ball(.25, (0, 0, -.2))); d.joint(n('elbow'), n('upper'), n('fore'), (0, 0, -.27), Y, -2.4, .05)
    d.link(n('wrist'), ball(.15, (0, 0, 0), .03)); d.joint(n('wrist_pitch'), n('fore'), n('wrist'), (0, 0, -.22), Y, -1.4, 1.4)
    d.link(n('hand'), slab(.3, (.03, .08, .12), (0, 0, -.07)), spheres=[((0, 0, -.12), .03)]); d.joint(n('wrist_roll'), n('wrist'), n('hand'), (0, 0, 0), X, -1.4, 1.4)

def finger(d, s, k, hand, at):
    n = lambda x: f'{s}_f{k}_{x}'
    d.link(n('a'), rod(.02, (0, 0, -.045), .008), ball(.01, (0, 0, -.04), .008)); d.joint(n('base'), hand, n('a'), at, Y, -1.6, .3, .002, 1, 30)
    d.link(n('b'), rod(.015, (0, 0, -.035), .008), spheres=[((0, 0, -.035), .008)]); d.joint(n('tip'), n('a'), n('b'), (0, 0, -.045), Y, -1.6, .1, .002, 1, 30)

def quad12():
    d = Doc('quad12'); d.link('trunk', slab(6, (.4, .2, .1)), boxes=[((0, 0, 0), (.4, .2, .1))])
    for f, x in (('front', .2), ('rear', -.2)):
        for s, y in (('left', 1), ('right', -1)):
            n = f'{f}_{s}_'; d.link(n + 'hip', ball(.5, (0, 0, 0))); d.joint(n + 'roll', 'trunk', n + 'hip', (x, .08 * y, 0), X, -.8, .8)
            d.link(n + 'thigh', rod(.3, (0, 0, -.2), .015), ball(.4, (0, 0, -.02))); d.joint(n + 'pitch', n + 'hip', n + 'thigh', (0, .05 * y, 0), Y)
            d.link(n + 'shin', rod(.15, (0, 0, -.2), .01), spheres=[((0, 0, -.2), .02)]); d.joint(n + 'knee', n + 'thigh', n + 'shin', (0, 0, -.2), Y, -2.6, .05)
    return d

def body(name, extra):
    d = Doc(name); d.link('trunk' if not extra else 'pelvis', slab(4, (.15, .25, .12)) if extra else slab(12, (.18, .28, .45), (0, 0, .25)), spheres=() if extra else [((0, 0, .5), .1)]); top = 'trunk'
    if extra:
        d.link('waist', ball(.8, (0, 0, .03))); d.joint('waist_yaw', 'pelvis', 'waist', (0, 0, .08), Z, -1, 1); d.link('trunk', slab(8, (.18, .28, .35), (0, 0, .2)), spheres=[((0, 0, .4), .1)]); d.joint('waist_pitch', 'waist', 'trunk', (0, 0, .03), Y, -.6, .6)
        d.link('neck', ball(.3, (0, 0, .03))); d.joint('neck_yaw', 'trunk', 'neck', (0, 0, .4), Z, -1.2, 1.2); d.link('head', ball(1., (0, 0, .1), .08), spheres=[((0, 0, .1), .08)]); d.joint('neck_pitch', 'neck', 'head', (0, 0, .06), Y, -.7, .7)
    for s, y in (('left', 1), ('right', -1)): leg(d, s, 'pelvis' if extra else 'trunk', (0, .09 * y, 0 if not extra else -.06))
    for s, y in (('left', 1), ('right', -1)):
        arm(d, s, y, 'trunk', (0, .16 * y, .3 if extra else .42))
        if extra:
            for k in range(5): finger(d, s, k, f'{s}_hand', (.01 if k else -.02, (-.03 + .02 * (k - 1)) if k else 0, -.12))
    return d

ROBOTS = dict(mj5208_arm=mj5208_arm, arm3=arm3, quad12=quad12, robot24=lambda: body('robot24', False), robot48=lambda: body('robot48', True))
CROUCH = dict(hip_pitch=-.35, knee=.7, ankle_pitch=-.35, elbow=-.5, pitch=.5, roll=0.)   # a stable stance; `pitch` and quad knees are set in stance()

def path(name): return OUT / f'{name}.urdf'
def stance(names):
    """Slightly bent legs for a robot from this file, one angle per joint."""
    quad = any(n.startswith('front_') for n in names); a = dict(pitch=.6, knee=-1.2) if quad else CROUCH; return np.array([next((v for k, v in a.items() if n.endswith('_' + k) and not (k == 'pitch' and not quad)), 0.) for n in names])

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for n, f in ROBOTS.items(): path(n).write_text(f().text()); print(path(n))
