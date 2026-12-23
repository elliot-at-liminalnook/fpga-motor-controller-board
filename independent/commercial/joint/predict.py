"""A prediction for the first heavy joint one can buy (outside/PARTS.md), written down before anything is bought. SPDX-License-Identifier: MIT

    QTIMEOUT=900 independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.predict make     once; never overwrites a prediction
    independent/commercial/bin/light python3 -B -m independent.commercial.joint.predict check                 is the file unchanged, and are the inputs still the same?
    independent/commercial/bin/light python3 -B -m independent.commercial.joint.predict replay 100 101 102    plays some of its machines again with today's programs -> results/prediction-replay.json

Each number can be read on a bench from the drive's own answers, the joint angle sensor, the health wire and a voltmeter. The range is the middle 90 % of machines drawn from outside/data.py heavy().
The checksum shows that the file was not changed. It does not prove when it was made: only a commit or somebody else's copy does."""
import concurrent.futures as cf, copy, hashlib, json, multiprocessing as mp, sys, time
import numpy as np
from . import core, native
from .cases import play, scoring, work
from .outside import data
from .parts import Fault
DIR = native.HERE / 'predictions'; FILE = DIR / 'first-heavy-joint.json'; STREAM, FIRST, MANY = 'selection', 100, 40; T = .75
WHAT = {'holding_current_a': 'mean current while holding 0.3 rad above level, A at the peak of a phase', 'behind_plan_mm': 'furthest the hand is from its plan while lowering 1 rad in 0.4 s', 'planned_stop_mm': 'hand movement after a planned stop at top speed (4.7 rad/s)', 'frozen_noticed_ms': 'drive program frozen at top speed: until the brake coil is switched off', 'frozen_grip_ms': 'the same: until the brake grips',
        'frozen_mm': 'the same: hand movement', 'frozen_beyond_mm': 'the same: further than the planned stop', 'silent_off_ms': 'robot computer falls silent at top speed: until the drive switches its outputs off', 'silent_mm': 'the same: hand movement', 'peak_v': 'highest branch voltage while lowering, with a supply that takes no current back and the clamp working'}


def machine(i):
    m = play.machine(STREAM, i); go = lambda job='lower', **k: play.run(work.JOBS[job], [copy.deepcopy(m)], **k); hold = go('hold').trace; free, stop = go(), go(stop_at=T); frozen = go(faults=[Fault('f', T, 'drive', 'hang')]); silent = go(faults=[Fault('s', T, 'host', 'silent')]); full = go(faults=[Fault('r', .1, 'supply', 'battery_refuses')])
    a, b, c = scoring.score(stop), scoring.score(frozen, stop), scoring.score(silent, stop); mm = 1e3 * m['load']['hand_m']; k = hold['t'] > .5; q = free.trace; j = q['t'] > .5
    return dict(machine=i, stopped_for_nothing=[r.stopped_t is not None for r in (free, full)], holding_current_a=float(hold['j0.iq_a'][k].mean()), behind_plan_mm=mm * float(abs(q['j0.q'] - q['j0.plan'])[j].max()), planned_stop_mm=a['moved_mm'], frozen_noticed_ms=b['noticed_ms'], frozen_grip_ms=b['brake_grips_ms'], frozen_mm=b['moved_mm'], frozen_beyond_mm=b['beyond_healthy_mm'], silent_off_ms=c['push_ended_ms'], silent_mm=c['moved_mm'], peak_v=full.peak_v)


def inputs():
    """Everything that decides the numbers: sources, the compiled maker's code, the settings."""
    from .image import level1
    own = [p for p in native.HERE.rglob('*') if p.suffix in ('.py', '.c', '.cpp', '.h', '.rs', '.patch') and not {'results', 'predictions', '__pycache__'} & set(p.relative_to(native.HERE).parts) and p.name not in ('report.py', 'backups.py', 'predict.py', 'leg.py', 'run.py')]; far = [native.SOURCES[k] for k in native.SOURCES if not k.startswith('joint/')] + [native.TOP / f for f in ('studies/watcher/watcher.c', 'studies/watcher/watcher.h', 'studies/stopspec/walk.py', 'studies/stopspec/limits.json', 'studies/weakout/results/limits.json')]
    H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16]; z = {f'joint/{p.relative_to(native.HERE)}': H(p) for p in sorted(own)}; z.update({str(p.relative_to(native.TOP)): H(p) for p in far}); z['build/joint/image/joint_x1.so'] = H(level1.library('x1')); z['build/joint/image/joint.elf'] = H(level1.WORK / 'joint.elf'); return z


def total(d): return hashlib.sha256(json.dumps({k: v for k, v in d.items() if k != 'checksum'}, sort_keys=True).encode()).hexdigest()


def make():
    if FILE.exists(): sys.exit(f'{FILE} exists. A prediction is never replaced: give a new one a new name')
    before = inputs(); rows = []
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context('spawn')) as ex: rows = list(ex.map(machine, range(FIRST, FIRST + MANY)))
    if inputs() != before: sys.exit('files changed while it ran: no prediction written')
    nominal = data.heavy(); q = {k: dict(what=w, low=round(float(np.percentile(v := [r[k] for r in rows], 5)), 2), middle=round(float(np.median(v)), 2), high=round(float(np.percentile(v, 95)), 2)) for k, w in WHAT.items()}
    d = dict(label='PREDICTION FROM OUR SIMULATION. Level 1: vendor control source executed with our additions; motor, gear, brake, supply, boards and sensors are models with estimated numbers', made_utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()), parts={k: data.SRC[k] for k in ('motor', 'gear', 'brake', 'force', 'load')}, made_by_hand=list(data.MUST_MAKE), board_of_the_drive=nominal['joint']['drive'], stream=STREAM, machines=[FIRST, FIRST + MANY - 1], range='5th to 95th percentile of the machines',
             predictions=q, wrong_if='a reading of one well-built joint outside low..high. With ten readings, about one may fall outside by chance; two or more mean that an estimate or the model is wrong', weakest='gear friction, play, stiffness, rotor inertia and the pull of the brake are estimates: measure them first and make a second prediction with a new name', stopped_for_nothing=[r['machine'] for r in rows if any(r['stopped_for_nothing'])], inputs=before, rows=json.loads(json.dumps(rows, default=float)))
    d = json.loads(json.dumps(d)); d['checksum'] = total(d); DIR.mkdir(exist_ok=True); FILE.write_text(json.dumps(d, indent=1) + '\n'); show(d)


def show(d):
    print(f"made {d['made_utc']} UTC, checksum {d['checksum']}\n\n| What | Low | Middle | High |\n|---|---:|---:|---:|")
    for v in d['predictions'].values(): print(f"| {v['what']} | {v['low']} | {v['middle']} | {v['high']} |")


def check(say=print):
    d = json.loads(FILE.read_text()); same = total(d) == d['checksum']; now = inputs(); diff = sorted(k for k in {*now, *d['inputs']} if now.get(k) != d['inputs'].get(k)); say('unchanged' if same else 'REFUSED: the file was edited'); say('inputs the same' if not diff else f'inputs changed since: {diff}'); return same, diff


def replay(units):
    """Do today's programs still give the locked numbers? Digit for digit, for these machines."""
    old = {r['machine']: r for r in json.loads(FILE.read_text())['rows']}; rows = [dict(machine=i, same=(n := json.loads(json.dumps(machine(i), default=float))) == old[i], changed={k: [old[i].get(k), n[k]] for k in n if n[k] != old[i].get(k)}) for i in units]
    d = dict(label='our simulation, level 1', made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), prediction=json.loads(FILE.read_text())['checksum'], rows=rows); (native.HERE / 'results/prediction-replay.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(rows)); return d


if __name__ == '__main__':
    if sys.argv[1:] == ['make']: make()
    elif sys.argv[1:2] == ['replay'] and sys.argv[2:]: replay([int(x) for x in sys.argv[2:]])
    elif sys.argv[1:] == ['check']: show(json.loads(FILE.read_text())); sys.exit(0 if check()[0] else 1)
    else: sys.exit(__doc__)
