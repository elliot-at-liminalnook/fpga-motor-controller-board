"""How much joint travel must a passive support allow after a loss of power?

The calculation assumes an independent dissipative path. It can expose
impossible requests in the model, but cannot qualify a physical brake.
"""
import argparse
import csv
from dataclasses import dataclass, replace
import io
import json
import math

import numpy as np

from . import support, hold_position as hp
from .baseline import rounded, save, tab
from .held import HERE, WORK, ROOT, EVIDENCE, need, canonical, digest, data_hash

J_OUT = .18
GRAVITY = 17.28
TRIALS = ('gravity', 'slow', 'light_load')
PAPER = 'mayr-8981'
PROFILES = EVIDENCE / 'hold-position.json'


@dataclass(frozen=True)
class Arrest:
    name: str
    brake: float          # Minimum equivalent resisting torque when sliding
    wait: float           # Delay before linear torque rise, s
    rise: float           # Rise time to that minimum, s
    slack: float          # Maximum change of relative displacement, rad
    ratio: int = 1
    size: int = 0

    def __post_init__(self):
        need(all(math.isfinite(v) and v >= 0 for v in (self.brake, self.wait, self.rise, self.slack))
             and self.ratio >= 1 and (self.size == 0 or self.size in support.BRAKES),
             'Invalid motion catch')

    @property
    def reflected(self):
        return 0. if not self.size else support.BRAKES[self.size]['J_micro'] * 1.e-6 * self.ratio**2

    def moment(self, speed, acceleration):
        """Mean upper displacement during the torque rise."""
        effective = self.wait + .5 * self.rise
        return speed * effective + .5 * acceleration * (effective**2 + self.rise**2/12.)

    def reach(self, J, load, energy):
        """Upper excursion if load work is bounded by load times absolute displacement.

        Initial recoverable energy includes any *bounded* extra positive work.
        Assume brake torque opposes motion of its own rotor. Rotor rotation
        referred to the joint may lag by at most slack over ANY subinterval.
        """
        need(0. < J < math.inf and 0. <= load < self.brake and
             np.isfinite(energy).all() and np.min(energy) >= 0., 'Unbounded motion')
        free = self.moment(np.sqrt(2. * energy / J), load/J)
        return (energy + self.brake * (free + self.slack)) / (self.brake - load)

    def latest(self, J, load, room, energy):
        """Latest onset of the same ramp, with the given clearance and initial energy."""
        need(0. < J and 0. <= load < self.brake and energy >= 0. and room >= 0., 'Timing inputs')
        a, v = load/J, math.sqrt(2.*energy/J)
        room_left = room * (1. - load/self.brake) - energy/self.brake - self.slack
        if room_left < self.moment(v, a):
            # Extrapolate to an earlier onset. The result may still be feasible.
            if room_left < replace(self, wait=0.).moment(v, a):
                return None
        if v == 0. and a == 0.:
            return math.inf
        y = room_left - a * self.rise**2 / 24.
        mean = 2.*y / (v + math.sqrt(v*v + 2.*a*y)) if y > 0 else 0.
        return max(0., mean - .5 * self.rise)

    def inverse(self, J, load, room):
        """Greatest initial energy clearing this sufficient test, or None."""
        need(math.isfinite(room) and room >= 0. and 0. <= load < self.brake and J > 0., 'Room inputs')
        constant = ((self.brake - load) * room -
                    self.brake * (self.slack + self.moment(0., load/J)))
        if constant < 0.:
            return None
        if not constant:
            return 0.
        linear = self.brake * self.moment(1., 0.) * math.sqrt(2./J)
        x = (2. * constant) / (linear + math.sqrt(linear**2 + 4. * constant))
        return x**2


def path(schedule='late', size=90, ratio=10, slack=.33):
    """Nominal and delayed examples use the same assumed hot resisting torque."""
    need(schedule in ('mean', 'late') and size in (80, 90, 100), 'Brake trial')
    f = support.BRAKES[size]
    scale, extra = (1.2, .003) if schedule == 'late' else (1., 0.)
    ramp = (f['dc90_ms'] - f['dc10_ms']) * .001 * scale / .8
    wait = f['dc10_ms'] * .001 * scale + extra - .1 * ramp
    return Arrest(f'{size}x{ratio}_{schedule}', .7 * .9 * f['nominal_Nm'] * ratio,
                  wait, ramp, math.radians(slack), ratio, size)


def designs():
    yield path('mean')
    yield path()
    yield path(size=80, ratio=12)
    yield path(size=100)
    # A requirement probe, deliberately not assigned a part or selection credit.
    yield Arrest('hypothetical', 55., .002, .004, math.radians(.15))


def band(p, J, load, energy, angle):
    """Check conditional first speed band and gross event energy, assuming rigid speed tracking."""
    if not p.size:
        return 'no device'
    kinetic = energy + angle * load
    rpm = math.sqrt(2.*kinetic/J) * p.ratio * 60. / math.tau
    f = support.BRAKES[p.size]
    if rpm >= f['first_rpm']:
        return 'speed unresolved'
    return 'work unresolved' if kinetic > f['work_J'] else 'proxy within first band'


def clearance(p, load=GRAVITY, J=J_OUT):
    for deg in (1., 5., 10., 15., 30., 60., 90., 120.):
        room = math.radians(deg)
        e = p.inverse(J, load, room)
        for mode, rotor, extra in (('separated', 0., 0.), ('intact', .045, 0.),
                                   ('intact_with_reserve', .045, .1)):
            feasible = e is not None and e >= extra
            i = J + rotor + p.reflected
            speed = math.sqrt(2. * (e-extra) / i) if feasible else ''
            if feasible:
                tested = .5 * i * speed**2 + extra
                need(abs(p.reach(J, load, tested) - room) < 1.e-10, 'Inverse limit')
            yield rounded(dict(catch=p.name, mode=mode, available_deg=deg, load_Nm=load,
                resisting_Nm=p.brake, delay_ms=p.wait * 1.e3, rise_ms=p.rise * 1.e3,
                allowance_deg=math.degrees(p.slack), energy_limit_J=e if e is not None else '',
                reserve_J=extra, inertia_kgm2=i, speed_rad_s=speed,
                check=band(p, J, load, e, room) if feasible else 'outside even at rest'))


def snapshot(key, sha, k, folder=WORK / 'held_motion'):
    """Reconstruct both motors' mechanical energies at the 50 us recorded boundaries."""
    raw = (folder / (key + '.csv')).read_bytes()
    need(data_hash(raw) == sha, 'Trace hash ' + key)
    reader = csv.DictReader(io.StringIO(raw.decode()))
    fields = ['frame', 'live'] + [x + '_' + s for x in 'ab'
        for s in ('output', 'w', 'motor', 'velocity', 'stored')]
    a = np.array([[float(r[name]) for name in fields] for r in reader])
    need(a.shape == (k.periods, len(fields)) and np.isfinite(a).all() and
         np.array_equal(a[:, 0], np.arange(1, k.periods + 1)) and (a[:, 1] == 3).all(),
         'Inactive or missing samples ' + key)
    need(k.mass == 1 and k.bump == 0 and k.gap_deg == 0 and k.stride == 1 and
         k.fault == 'ok' and k.task == 'move', 'Unsupported mechanical configuration')
    # Transfer is complete 12 ms after launch of the simulation.
    data = {name: v for name, v in zip(fields, a[239:].T, strict=True)}
    for x in 'ab':
        q, w, r, v, mechanical = (data[x + '_' + name] for name in
                                 ('output', 'w', 'motor', 'velocity', 'stored'))
        spring = .5 * k.K * (q - r)**2
        rotor = .5 * k.rotor * v**2
        stored = .5 * J_OUT * w**2 + spring + rotor
        need(abs(mechanical-stored).max() < 1.e-9, 'Energy mismatch ' + key)
        yield x, data['frame'], q * (1. if x == 'a' else -1.), w, spring, rotor


def travel(k, axis, frames, height, speed, spring, rotor):
    need(abs(k.rating - GRAVITY) < 1.e-8, 'Trace rating')
    load = k.gravity * GRAVITY
    for p in designs():
        kinetic = .5 * (J_OUT + p.reflected) * speed**2
        for event, available in (('shaft', kinetic + spring),
                                 ('power', kinetic + spring + rotor),
                                 ('residual', kinetic + spring + rotor + .1)):
            # Absolute excursion. Gravity bounded as acting either way.
            angles = p.reach(J_OUT, load, available)
            worst = int(np.argmax(angles))
            below = angles - height
            above = angles + height - k.excursion
            i = int(np.argmax(below))
            safe = band(p, J_OUT, load, available[worst], angles[worst])
            latest = p.latest(J_OUT, load, math.radians(15.), float(available[worst]))
            timing = (latest - p.wait)*1.e3 if latest is not None else ''
            need((timing != '' and timing >= 0.) == (max(angles) <= math.radians(15.)),
                 'Timing inequality')
            yield rounded(dict(catch=p.name, event=event, trial=k.key, axis=axis.upper(), gear=k.actual,
                segment_ms=k.T*1000., gravity_Nm=load, frames=len(frames), peak_rad_s=float(abs(speed).max()),
                max_energy_J=float(available[worst]), kinetic_J=float(kinetic[worst]),
                coupling_J=float(spring[worst]), motor_J=float(rotor[worst]) if event != 'shaft' else 0.,
                at_ms=float(frames[worst] * .05), excursion_deg=math.degrees(angles[worst]),
                below_start_deg=math.degrees(below[i]), below_at_ms=float(frames[i] * .05),
                above_end_deg=math.degrees(above.max()), low_end_deg=math.degrees(angles[-1]),
                delay_room_15deg_ms=timing,
                missed_1_deg=int(np.count_nonzero(angles > math.radians(1.))),
                missed_5_deg=int(np.count_nonzero(angles > math.radians(5.))),
                missed_15_deg=int(np.count_nonzero(angles > math.radians(15.))), check=safe))


def observations():
    hashes = {k: v for r in json.loads(PROFILES.read_text())['groups'] for k, v in r['traces'].items()}
    for k in hp.jobs():
        if k.label not in TRIALS or k.band != hp.REGULAR:
            continue
        for args in snapshot(k.key, hashes[k.key], k):
            yield from travel(k, *args)


def compare():
    for p in designs():
        for load in (GRAVITY/4., GRAVITY):
            for w in (0., .5, 1., 2., 4., 12.):
                # Same rigid body with no slack. Integrate the linearly applied
                # torque to arrest, separately from the energy argument.
                J = J_OUT + p.reflected
                E = .5 * J * w**2
                exact = support.arrest(J, load, w, p.brake, p.wait, p.rise)
                upper = replace(p, slack=0.).reach(J, load, E)
                need(0. <= exact.angle <= upper+1.e-10, 'Work inequality')
                delayed = support.arrest(J, load, w, p.brake, p.wait+p.rise, 0.)
                no_credit = replace(p, slack=0., wait=p.wait+p.rise, rise=0.).reach(J, load, E)
                need(abs(delayed.angle-no_credit) < 1.e-10 and upper <= no_credit+1.e-10,
                     'Instant brake work')
                yield rounded(dict(catch=p.name, load_Nm=load, speed_rad_s=w, inertia_kgm2=J,
                    rigid_deg=math.degrees(exact.angle), work_upper_deg=math.degrees(upper),
                    all_late_deg=math.degrees(delayed.angle), no_ramp_credit_J=delayed.brake_J,
                    check=band(p, J, load, E, no_credit)))


def verify(record=False):
    need(digest(ROOT / 'docs/datasheets/revc' / (PAPER + '.pdf')) == support.SOURCES[PAPER],
         'Brake data changed')
    items = dict(inverse=[x for p in designs() for x in clearance(p)],
                 rigid=list(compare()), cuts=list(observations()))
    need([len(r) for r in items.values()] == [120, 60, 180], 'Incomplete stop comparison')
    paths = ('coast_room.py', 'support.py', 'hold_position.py', 'gearbox.py', 'joint.py',
             'reference/brakes.csv', 'plant/articulation.hpp', 'plant/link.hpp',
             'tools/movement.hpp', 'evidence/hold-position.json', '../revb/profiles.json')
    meta = dict(inputs={s: digest(HERE/s) for s in paths}, source=support.SOURCES[PAPER],
                instrument='Analytical replay of recorded 50 us states, no brake in the moving loop',
                samples=sum(r['frames'] for r in items['cuts']
                            if r['catch'] == '90x10_late' and r['event'] == 'shaft'),
                studies={})
    for name, rows in items.items():
        txt = tab(rows)
        save(EVIDENCE / ('coast-room-' + name + '.csv'), txt, record)
        meta['studies'][name] = dict(sha256=data_hash(txt.encode()), rows=len(rows))
    save(EVIDENCE / 'coast-room.json', canonical(meta), record)
    print(meta['samples'], 'axis samples, 5 catch models and 3 energy cases. Physical support unresolved.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record', action='store_true')
    verify(cli.parse_args().record)
