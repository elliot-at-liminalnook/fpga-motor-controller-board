"""Plant every known fault, check that it is refused for the right reason, and record mistakes that slip through.

    bin/light python3 -B -m measurement.faults        (from independent/commercial; writes faults.json)      SPDX-License-Identifier: MIT
"""
from pathlib import Path
import json
from . import synth
from .score import score

# The first words a refusal must use for a fault of this kind. A refusal for some other reason does not count.
REASON = {'units': 'units:', 'sign': 'sign:', 'clipped': 'clipped:', 'clipped at full scale': 'clipped:', 'stuck': 'stuck:', 'gap': 'gap:', 'copied run': 'copied:', 'coarse 0.1 A register': 'coarse:',
          'coarse 1 ms clock': 'coarse:', 'motor left connected': 'setup:', 'missing note': 'missing note:', 'wrong column name': 'columns:', 'too few pairs': 'too short:', 'no zero check at the end': 'missing segment:', 'no zero before a pair': 'missing segment:', 'dose of a billionth': 'dose:', 'dose never reached the motor': 'dose:', 'cell reads 1.9% high': 'force check:', 'cell read 20 times a second': 'rate:',
          'gear friction larger than the job': 'unsuited joint:', 'twenty seconds only': 'too short:', 'idle computer': 'setup:', 'unsafe': 'unsafe:', 'no motor current': 'setup:', 'a third look': 'look:', 'no long run for drift': 'too short:',
          'answer before command': 'time:', 'unsafe energy': 'unsafe:', 'sampled too slowly': 'rate:', 'current sagged': 'setup:', 'no limit for this drive': 'no limit:'}


def caught(test, name):
    clean = score(synth.base(test, name)); bad = score(synth.plant(synth.base(test, name), synth.FAULTS[test][name]))
    want = REASON[name.split(':')[0]]
    return dict(clean=clean['verdicts'], refused=set(bad['verdicts'].values()) == {'INVALID'}, right_reason=any(p.startswith(want) for p in bad['problems']), said=bad['problems'][:3])


def table(): return {t: {f: caught(t, f) for f in synth.FAULTS[t]} for t in synth.FAULTS}


def slips():
    out = {}
    for name, (t, f) in synth.ESCAPES.items():
        a, b = score(synth.base(t, 'slip')), score(synth.plant(synth.base(t, 'slip'), f))
        out[name] = dict(test=t, before=a['verdicts'], after=b['verdicts'], change={k: [a['numbers'][k], v] for k, v in b['numbers'].items() if isinstance(v, float) and abs(v - a['numbers'][k]) > .05 * abs(a['numbers'][k])})
    return out


if __name__ == '__main__':
    t, s = table(), slips(); n = [x for v in t.values() for x in v.values()]
    out = dict(_about='OUR SIMULATION: faults planted in synthetic recordings. Made by measurement/faults.py.', planted=len(n), refused=sum(x['refused'] for x in n), right_reason=sum(x['refused'] and x['right_reason'] for x in n), faults=t, not_caught=s)
    Path(__file__).with_name('faults.json').write_text(json.dumps(out, indent=1) + '\n')
    print(out['planted'], out['refused'], out['right_reason'])
    for k, v in t.items():
        for f, x in v.items():
            if not (x['refused'] and x['right_reason']) or 'INVALID' in x['clean'].values(): print('MISS', k, f, x)
    for k, v in s.items(): print('slip', k, v)
