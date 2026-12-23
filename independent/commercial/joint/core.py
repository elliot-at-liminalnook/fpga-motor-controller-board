"""One clock for every part. The order inside a step is SPEC.md's, and no part is stepped anywhere else. SPDX-License-Identifier: MIT

    r = run(job, faults=[Fault('drive program frozen', .7, 'drive', 'hang')])

OUR SIMULATION around whatever the drive executes. Nothing here was measured on hardware."""
import math, types
from dataclasses import dataclass, replace
from . import outside
from .drives import HostDrive
from .host import Host
from .load import Link
from .outside import data
from .image import level1
from .parts import BoardIn, BranchLines, DriveIn, DriveOut
from .recorder import Recorder, Trace
H = 50e-6                                                          # exchange step, s. SPEC.md says why


ASK_AT = 2e-3                                                      # s after power-up of the first question to a drive. At time zero its program has not read its angle yet and answers 0: one turn off for some start angles


def host_drive(m): return HostDrive(m['joint'], seed=m['seed'])
def joint_drive(m): return level1.drive(m)                         # all our additions run as code, the same files as the chip image


def felt(d, h): return h / (d.cap_f * -math.expm1(-h / (d.lead_ohm * d.cap_f)))      # mean current of a capacitor behind its lead when the branch stands still for h: C dV (1 - exp(-h/RC)) / h


@dataclass
class Result:
    job: object; trace: dict; recorder: object; log: list; audit: dict; t_fault: float; board: object; stopped_t: float; label: str; steps: int; machines: list; peak_v: float; faults: list; codes: dict = None


class Rig:
    def __init__(self, job, machines=None, drive=joint_drive, faults=(), h=H, stop_at=None, nominal=None, neighbour_w=None, parts=None, stand=None):
        """machines: one dict a joint, as outside.data.heavy(). drive: machine -> parts.Drive. stop_at: a planned stop ordered from outside, the healthy stop that faults are compared with. stand: where the joints really are at the start, rad, when that is not where the job begins (a joint sensor that slipped while the power was off)."""
        self.job, self.h = job, h; self.m = machines or [data.heavy() for _ in job.q0]; self.n = n = len(self.m); o = {**outside.build(self.m, neighbour_w), **(parts or {})}; self.supply, self.board, self.brakes, self.angles, self.forces = (o[k] for k in ('supply', 'board', 'brakes', 'angles', 'forces'))
        self.host = Host(job, self.m, nominal or [data.heavy() for _ in self.m]); at = stand or job.q0; self.link = Link([x['load'] for x in self.m], at); self.drives = []
        try:
            for i, x in enumerate(self.m): d = drive(x); self.drives.append(d); d.place(at[i], -self.link.gravity(i))
        except BaseException: self.close(); raise
        self.out = [DriveOut(cap_v=self.supply.v) for _ in range(n)]; self.t = 0.; self.k = 0; self.faults = list(faults); self.stop_at = stop_at; self.rec, self.trace = Recorder(), Trace(); self.wire = []; self.lines, self.branch = None, BranchLines(); self.start = self.stored(); self.steps = 0; self.ask = set(); self.said = [None] * n
        ev = [(0., 0, lambda: [self.board.start(i) for i in range(n)]), (ASK_AT, 0, lambda: self.ask.update(range(n))), (job.release, 1, lambda: [self.board.release(i) for i in range(n)])]
        for t, i, nm in job.push: ev.append((t, 2, lambda i=i, nm=nm: self.link.push.__setitem__(i, nm)))
        for f in self.faults:
            part = dict(drive=self.drives, brake=self.brakes, angle=self.angles, force=self.forces).get(f.part); part = part[f.joint] if part else dict(supply=self.supply, board=self.board, host=self.host)[f.part]
            ev.append((f.t, 3, lambda p=part, f=f: p.inject(f.kind, True, f.value)))
            if math.isfinite(f.until): ev.append((f.until, 3, lambda p=part, f=f: p.inject(f.kind, False, f.value)))
        self.events = sorted(ev, key=lambda e: e[:2])

    def stored(self): return [d.energy() for d in self.drives]

    def step(self):
        t = self.t
        while self.events and self.events[0][0] <= t + 1e-12: self.events.pop(0)[2]()                              # 1 events: faults, start-up, pushes
        tn = (self.k + 1) * self.h
        if self.events and self.events[0][0] < tn - 1e-12: tn = self.events[0][0]
        else: self.k += 1
        h = tn - t; L = self.link
        for i in range(self.n):                                                                                   # 2 sensors
            s = dict(q=L.q[i], qd=L.qd[i], gear_nm=self.out[i].gear_nm); self.angles[i].sample(t, s); self.forces[i].sample(t, s)
        angles = [a.read(t) for a in self.angles]; due = [w for w in self.wire if w[0] <= t + 1e-12]; self.wire = [w for w in self.wire if w[0] > t + 1e-12]
        replies = [w[2] for w in due if w[1] == 'reply']; heard = [(w[0], w[2]) for w in due if w[1] == 'order']; self.host.hear(t, getattr(self.board, 'message', lambda: self.board.first)(), replies)              # 3 bus and robot computer
        for _, c in heard: self.ask.add(c['joint'])                                                              # a drive answers each order once, when it has one ready
        for i in sorted(self.ask):
            r = self.drives[i].report()
            if r is not None: r.joint = i; self.ask.discard(i); self.said[i] = r; self.wire.append((t + self.drives[i].reply_s, 'reply', r))
        for i, at, c in self.host.orders(t, self.said, angles): self.drives[i].command(at, c); self.wire.append((at, 'order', c))
        x = BoardIn(t, [o.edge_t for o in self.out], angles, [f.read(t) for f in self.forces], heard, replies, self.supply.v, getattr(self.supply, 'batt_a', math.nan), self.stop_at is not None and t >= self.stop_at - 1e-12)
        self.lines, self.branch = self.board.step(h, x); self.rec.hear(heard, replies); self.rec.step(x, self.lines, self.branch, self.board.first)                       # 4 boards and recorder
        v = self.supply.solve(t, h, [(o.cap_v, felt(d, h), d.lead_on) for o, d in zip(self.out, self.drives)], self.branch)                                                 # 5 branch voltage
        for i, (d, l) in enumerate(zip(self.drives, self.lines)):                                                 # 6 brake, 7 drive, motor and gear
            self.out[i] = d.advance(tn, DriveIn(L.q[i], L.qd[i] + .5 * h * L.qdd[i], v, self.brakes[i].torque(t, h, l.coil), l.reset, l.stop_open))
        self.supply.settle(h, [o.branch_a for o in self.out]); L.step(h, [o.gear_nm for o in self.out]); self.t = tn; self.steps += 1                                    # 8 link
        self.trace.step(tn, self.row)

    def row(self):
        r = dict(t=self.t, **self.supply.truth())
        for i, d in enumerate(self.drives): x = d.truth(); r.update({f'j{i}.q': self.link.q[i], f'j{i}.qd': self.link.qd[i], f'j{i}.plan': self.job.plan(i, self.t)[0], f'j{i}.gear': self.out[i].gear_nm, f'j{i}.brake': self.brakes[i].now, **{f'j{i}.{k}': v for k, v in x.items()}})
        return r

    def audit(self):
        """Joules that no account explains, part by part. SPEC.md, "Energy"."""
        out = dict(supply=0., drive=[], hand_over=0., moved=0.); s = self.supply.energy()
        out['supply'] = s['battery'] - s['battery_loss'] - s['clamp'] - s['neighbour'] - s['drives']; work = 0.
        for a, d in zip(self.start, self.drives):
            e = d.energy()
            if not e: out['drive'].append(None); continue
            keep = sum(e[k] - a[k] for k in ('capacitor', 'winding', 'rotor', 'spring')); out['drive'].append(e['supply'] - e['lead'] - e['copper'] - e['bridge'] - e['friction'] + e['cogging'] - e['gear_work'] - (e['gear_loss'] - a['gear_loss']) - keep); work += e['gear_work']; out['moved'] += sum(abs(e[k]) for k in ('lead', 'copper', 'bridge', 'friction', 'gear_loss')) + abs(e['gear_work']); out['gear_loss'] = e['gear_loss'] - a['gear_loss']
        out['hand_over'] = work - self.link.work; out['link'] = self.link.work + self.link.pushed - self.link.lost - (self.link.stored() - self.link.e0); return out

    def run(self, end=None):
        end = end or self.job.end
        while self.t < end - 1e-12: self.step()
        t0 = min([f.t for f in self.faults] + ([self.stop_at] if self.stop_at is not None else []), default=math.nan)
        return Result(self.job, self.trace.table(), self.rec, self.board.log, self.audit(), t0, self.board, self.board.first, self.drives[0].label, self.steps, self.m, getattr(self.supply, 'top', math.nan), self.faults, self.drives[0].codes)

    def close(self):
        for d in self.drives: d.close()
    def __enter__(self): return self
    def __exit__(self, *a): self.close()


def run(job, end=None, **k):
    with Rig(job, **k) as r: return r.run(end)
