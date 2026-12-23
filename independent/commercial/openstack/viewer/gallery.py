"""The twelve runs of the gallery. Each is a run joint/ has already scored elsewhere, so its numbers can be checked. SPDX-License-Identifier: MIT

`table` runs repeat a row of joint/cases/results/level1-confirmation.json: machine, moment and size of the fault are the ones drawn there. `nominal` runs repeat joint.run one."""
import json
from pathlib import Path
from ...joint import leg
from ...joint.cases import play, work
from . import film, form
HERE = Path(__file__).resolve().parent; OUT = HERE / 'recordings'


def false_stop(name, title, look, view):
    """The one healthy run of 392 that was stopped for nothing. A healthy stop at the same moment would be the same film, so beside it stands the same machine and work, cool and with a normal battery."""
    rows = [x for x in json.loads(film.TABLE.read_text())['healthy'] if x['off'] == 'nothing']; assert sum(x['stopped'] for x in rows) == 1
    unit, job, state = 1022, 'person lifts', 'hot, battery low'; j = work.JOBS[job]; t = .752      # the moment of the board's first action, as the table has it
    go = lambda s: film.shoot(j, [play.machine('confirmation', unit, s)], t, near=work.NEAR.get(s), end=j.end); a, b = go(state), go('as built'); runs = [film.develop('main', 'Hot, battery low', a, t), film.develop('nothing broken', 'Cool, battery normal', b, t)]; z = film.judge(runs[0], a[0], None, t); runs[0]['end'] = 'stopped for nothing, and held'
    runs[1]['end'] = 'finished its work' if b[0].stopped_t is None else 'stopped for nothing'
    return film.recording(name, title, look, runs, [play.machine('confirmation', unit, state)], "the board's first action", dict(row=dict(case=None, machine=unit, stream='confirmation'), job=job, state=state, at_s=t, made_utc=film.stamp()), view, typical=f'Rare: of {len(rows)} healthy runs of the study, {sum(x["stopped"] for x in rows)} was stopped for nothing, this one.'), z


def three(name, **k):
    """joint/leg.py: three arms lower together on one branch, the second drive freezes. Its corrected board."""
    t = .75; m = leg.machines({}); f = [play.replace(leg.FROZEN, t=t, joint=1)]
    return film.trio(name, job=leg.THREE, m=m, t=t, faults=f, end=t + .45, joint=1, free=False, typical='Three nominal machines. The published table has no such run on drawn machines.', made=dict(row=None, case='drive program frozen', job='three arms lower together', state='nominal machines', at_s=t, joint=1), **k)


RUNS = {
    '01-clean-stop': (film.nominal, dict(case=None, title='A clean planned stop', look='Watch the order: the brake coil goes off first, the healthy drive keeps slowing the arm, and only when the brake grips does the drive let go.', view=(-20, 120))),
    '02-program-frozen': (film.nominal, dict(case='drive program frozen', title="The drive's program freezes", look='Watch the health wire. Its silence is the only sign, and it is enough. The arm falls until the brake grips.', view=(-20, 120))),
    '03-robot-computer-silent': (film.nominal, dict(case='robot computer silent', title='The robot computer goes silent', look='Nothing happens for a while: the drive goes on with its last order. Then its permission runs out and it lets go by itself.', view=(-20, 150))),
    '04-brake-does-not-grip': (film.from_table, dict(unit=8, case='brake does not grip', title='The brake does not grip', look='The healthy drive holds the arm. Then a planned stop tells it to let go, and nothing else holds. The dangerous step is our own board\'s.', view=(-20, 450))),
    '05-gear-slips': (film.from_table, dict(unit=12, case='gear slips', title='The gear slips', look='The brake grips the motor shaft, but the slipping gear sits between that shaft and the arm. The board notices and can do nothing.', view=(-20, 450))),
    '06-wrong-voltage': (film.from_table, dict(unit=14, case='strong wrong voltage', title='The drive pushes the wrong way', look='Watch the current jump and the drive stop itself within a fraction of a millisecond.', view=(-20, 120))),
    '07-bad-current-reading': (film.from_table, dict(unit=14, case='current sensors read too little', title='A bad current reading nobody noticed', look='Compare the real motor current with what the drive reports. The arm leaves the run beside it by a little, and every lamp stays as it was.', beside='nothing broken', view=(-20, 300))),
    '08-false-stop': (false_stop, dict(title='A stop for nothing', look='Nothing is broken. A person lifts the arm of a hot joint with a low battery, and the board takes that for a runaway. Beside it: the same lift on the same machine, cool and with a normal battery.', view=(-160, 150))),
    '09-supply-wire-cut': (film.from_table, dict(unit=14, case='drive supply wire cut', title="The drive's supply wire is cut", look="The falling arm turns the motor into a generator and feeds the drive. So the drive lives on, and its pulses hide the cut. Watch the drive's voltage part from the branch.", view=(-20, 200))),
    '10-wild-orders': (film.from_table, dict(unit=8, case='current limit lost and wild orders', title='Wild orders and no current limit', look='The arm is thrown upwards. The board compares arm speed with ordered speed, and stops it.', view=(-20, 120))),
    '11-stop-board-loses-power': (film.from_table, dict(unit=11, case='stop board loses power', asks=False, title='The stop board loses its power', look='Every wire of the board is built so that no power means stop. The guard fails and the joint still stops.', view=(-20, 120))),
    '12-three-arms': (three, dict(title='Three arms on one supply, one freezes', look='The second drive freezes. The board then cuts the shared supply, so the two healthy arms must be braked too.', view=(-20, 120))),
}


def make(name):
    f, k = RUNS[name]; r, z = f(name=name, **k); OUT.mkdir(exist_ok=True); p = OUT / f'{name}.json.gz'; p.write_bytes(form.dumps(r)); return p, r, z
