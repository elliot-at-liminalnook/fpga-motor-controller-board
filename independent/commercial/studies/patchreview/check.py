#!/usr/bin/env python3
"""The hazards on the emulator, before and after our fixes. SPDX-License-Identifier: Apache-2.0

  PATCHREVIEW_WORK=/some/folder python3 -B studies/patchreview/check.py     # after emulate.py, build.py and ../currentcheck/build.py; under two minutes

The maker's machine code with our patches runs in an emulator of the processor with a simulated motor. No hardware.
"""
import concurrent.futures, hashlib, json, os, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; WORK = pathlib.Path(os.environ.get('PATCHREVIEW_WORK') or BASE / 'build/patchreview')
ELF = {'as shipped': BASE / 'build/faultwire/all.elf', 'with fixes': WORK / 'motor.elf', 'first': WORK / 'first.elf', 'health only': WORK / 'health.elf', 'oversample': WORK / 'oversample.elf',
       'motor and check': BASE / 'build/currentcheck-r2/motor+check.elf', 'stock': BASE / 'build/image/none.elf', 'seventeen groups': WORK / 'seventeen.elf'}


def run(elf, case, *args, wires=True):
    env = dict(os.environ, WIRES='1' if wires else '0')
    r = subprocess.run([BASE / 'bin/light', WORK / 'target/release/review', ELF[elf], 'n1', '30000', case, *map(str, args)], env=env, capture_output=True, text=True)
    lines = [json.loads(l) for l in r.stdout.splitlines()]
    return lines if r.returncode == 0 else [{'error': r.stderr.strip().replace('\\n', ' ')[-330:]}]


def main():
    rep = {'command': 'python3 -B studies/patchreview/check.py', 'board': 'n1', 'pwm_hz': 30000, 'label': 'vendor code with our patches, executed on an emulator; motor and load are our simulation',
           'programs': {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in ELF.items()}}
    servo = ['servo.max_current_A=5', 'servo.max_velocity=2', 'servopos.position_max=0.25']; wire = ['ext_wire.health_pin=14', 'ext_wire.stop_pin=13']; lease = ['ext_reflex.require_lease=1']
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        cases = {(e, ' '.join(map(str, c))): pool.submit(run, e, *c) for e in ('as shipped', 'with fixes') for c in (['groups'], ['stop'], ['stopset'], ['lease'], ['trip'], ['timed'], ['save', 20], ['save', 150])}
        cases.update({('first', c): pool.submit(run, 'first', c) for c in ('groups', 'stop', 'stopset')})
        cases.update({('motor and check', c): pool.submit(run, 'motor and check', c) for c in ('groups', 'stop', 'lease', 'trip')})
        cases['seventeen groups', 'groups'] = pool.submit(run, 'seventeen groups', 'groups', wires=False)
        settings = [(o, n, pool.submit(run, o, 'upgrade', ELF[n], *k, wires=False)) for o, n, k in (
            ('stock', 'first', servo), ('first', 'stock', servo), ('stock', 'oversample', servo), ('oversample', 'stock', servo),
            ('health only', 'first', wire[:1]), ('first', 'with fixes', servo + wire), ('as shipped', 'with fixes', servo + wire + lease))]
        for (e, c), f in cases.items(): rep.setdefault(e, {})[c] = f.result()
        rep['settings'] = [dict(old=o, new=n, **f.result()[0]) for o, n, f in settings]
    (HERE / 'results/emulator.json').write_text(json.dumps(rep, indent=1) + '\n')


def speed():
    """`check.py speed`: the slowest control step, and six stops, of every file an owner could load."""
    f = HERE / 'results/regression.json'; rep = json.loads(f.read_text()); elf = {'first': ELF['first'], 'motor': ELF['with fixes'], 'first+check': BASE / 'build/currentcheck-r2/first+check.elf', 'motor+check': ELF['motor and check']}
    def one(k):
        n, b, what = k; r = subprocess.run([BASE / 'bin/light', WORK / 'target/release/review', elf[n], b, '0', *what], env=dict(os.environ, WIRES='1'), capture_output=True, text=True, check=True); return [json.loads(l) for l in r.stdout.splitlines()]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        keys = [(n, b, w) for n in elf for b in ('c1', 'n1') for w in (('timing',), ('stops', '6'))]
        for (n, b, w), rows in zip(keys, pool.map(one, keys)):
            if w[0] == 'stops': rep['stops'][f'{n}.{b}'] = rows[-1]; continue
            top = max(rows, key=lambda r: r['isr_cycles']['max']); rep['timing_cycles'][f'{n}.{b}'] = dict(period=top['period_cycles'], worst=top['isr_cycles']['max'], where=top['mode_name'], faults=sorted({r['fault'] for r in rows}), rows=len(rows))
    rep['programs'] = {n: hashlib.sha256(p.read_bytes()).hexdigest() for n, p in elf.items()}; rep['command'] = 'python3 -B studies/patchreview/check.py speed   (the `all` rows are from the review of the patches as shipped)'
    f.write_text(json.dumps(rep, indent=1) + '\n')


if __name__ == '__main__': speed() if sys.argv[1:] == ['speed'] else main()
