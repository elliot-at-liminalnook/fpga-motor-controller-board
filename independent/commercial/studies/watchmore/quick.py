"""Many hours of healthy work in the small model quick.c. OUR MODEL. SPDX-License-Identifier: MIT

Same machines (data.heavy), same states, same force sensor errors as the big model. A day is drawn at random: moves, rests, pushes by people, knocks."""
import ctypes as ct, math, zlib
import numpy as np
from ...bench import bm
from ...joint.cases import work
from ...joint.outside import data
from . import rules as R
J = 'gravity j rotor fric0 fric1 k lash d kt_err kp kd top ff_g ff_j noise zero scale bend drift reads since'.split(); P = lambda a: a.ctypes.data_as(ct.c_void_p)


def joint(m, drift=0., friction=1., reads=0., since=0.):
    """data.heavy() machine -> qk_joint. The force sensor's errors come from the same draw as outside/sensors.py force()."""
    j, l, g, mo = m['joint'], m['load'], m['joint']['gear'], m['joint']['motor']; N = g['ratio']; r = np.random.default_rng([m['sensors']['force_seed'], 79]); zero = .2 * r.uniform(-1, 1); bend = .3 * r.uniform(-1, 1); scale = 1 + .005 * r.uniform(-1, 1)
    believed = mo['kt_nm_a'] * (1 + j['config'].get('kt_err', 0.)); c = j['conf']; jr = mo['rotor_j'] * N * N
    return np.array([l['gravity_nm'], l['j'], jr, g['fric_fixed_nm'] * friction, g['fric_load'] * friction, g['k_nm_rad'], g['backlash_rad'], 2 * .05 * math.sqrt(g['k_nm_rad'] / (1 / .1 + 1 / jr)), 1 - mo['kt_nm_a'] / believed,
                     c['servo.pid_position.kp'] / math.tau * N * N, c['servo.pid_position.kd'] / math.tau * N * N, 60. * believed * N, data.G, data.J_LINK + data.J_ROTOR * N * N, .02, zero, scale, bend, drift, reads, since])


def run(p, rules, q0, moves, push, end, seed=1, rec=False):
    L = R.lib('quick.c'); c = R.cfg(**rules); mv, pu = np.array(moves, float).reshape(-1, 3), np.array(push, float).reshape(-1, 2); early, near, off, lived = np.zeros(len(R.RULES)), np.zeros(len(R.RULES)), np.zeros(1), np.zeros(1); rows = np.zeros((int(end * 1e3), len(R.IN))) if rec else None
    ok = L.qk_run(P(c), P(p), ct.c_double(q0), P(mv), len(mv), P(pu), len(pu), ct.c_double(end), ct.c_uint64(seed), P(early), P(near), P(rows) if rec else None, P(off), P(lived))
    if not ok: raise RuntimeError('the small model gave numbers that are not finite')
    return dict(early=early, near=near, off_mm=1e3 * .4 * off[0], seconds=lived[0], stopped_today=ok == 2, rows=rows)


def job(name): j = work.JOBS[name]; return j.q0[0], j.moves[0], [(t, nm) for t, _, nm in j.push], j.end


def day(g, seconds, people=True):
    """-> q0, moves, pushes. Moves 0.1 to 1 rad with the peak speed of the big model's list or less (1.875 rad / seconds, at most 6.3 rad/s), rests of 0.05 to 2 s. OUR CHOICE. A push begins in one of four pieces."""
    q0 = q = g.uniform(-.5, .5); t = .4; mv, pu = [], []
    while t < seconds - 3:
        to = g.uniform(-.5, .5) if g.random() < .97 else g.uniform(-1.4, .8); d = max(abs(to - q) * 1.875 / math.exp(g.uniform(math.log(.2), math.log(6.25))), .12); mv.append((t, d, to)); q = to
        if people and g.random() < .25:
            at, kind = t + g.uniform(-.1, d + .1), g.random()
            pu += [(a, nm) for a, _, nm in (work.bump(at, g.uniform(.15, 1.), g.uniform(-20, 20)) if kind < .7 else work.hit(at, g.uniform(-15, 15), rise=g.uniform(.002, .02), stay=g.uniform(.02, .15)))]
        t += d + (g.uniform(.05, .3) if g.random() < .7 else g.uniform(.3, 2.))
    pu = [x for x in sorted(pu) if x[0] > 0]; out = []; last = -1.
    for a, nm in pu: out.append((max(a, last), nm)); last = max(a, last)
    return q0, mv, [*out, (seconds - 2.5, 0.)], seconds


def machine(stream, unit, state): return work.state(data.heavy((stream, unit)), state)


def hours(stream, first, machines, rules, seconds=60., days=4, drift=0., friction=1.):
    """-> rows (machine, hours, stopped by each rule: bool, nearest approach, mm off, pieces of work that today's board ended, one [friction x nominal, warned by the force rule] a piece). One machine lives through `days` pieces of `seconds`, each in another state."""
    out = []; s = list(work.STATES)
    for u in range(first, first + machines):
        g = np.random.default_rng([bm.SEEDS[stream], u, zlib.crc32(b'watchmore days')]); fired = np.zeros(len(R.RULES), bool); near = np.zeros(len(R.RULES)); off = 0.; lived = today = 0.; each = []
        for d in range(days):
            m = machine(stream, u, s[(u + d) % len(s)]); z = run(joint(m, drift, friction), rules, *day(g, seconds), seed=int(g.integers(1, 2**62))); fired |= z['early'] >= 0; near = np.maximum(near, z['near']); off = max(off, z['off_mm']); lived += z['seconds'] / 3600; today += z['stopped_today']; each.append([m['joint']['gear']['fric_fixed_nm'] * friction / data.FRIC[0], bool(z['early'][R.WARNS[0]] >= 0)])
        out.append((u, lived, fired, near, off, today, each))
    return out
