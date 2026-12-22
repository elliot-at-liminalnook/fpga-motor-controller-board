"""Every state of the stop circuit, sound and with one part stuck: when RUN is missing, can the motor still be driven? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.forkspec.logic        (from independent/commercial; writes logic.json)
OUR MODEL, exhaustive. The driver's rule is from its data sheet, DRV8323 SLVSDJ3D p. 32 tables 1 and 2: with ENABLE low nothing drives. In three-input mode a low INL opens the phase whatever INH says.
In six-input mode, the mode it wakes in, INH high turns the upper transistor on."""
import itertools, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARTS = ('RUN wire or buffer', 'latch', 'all-off gate', 'enable gate')
DESIGN = {'all-off line only': lambda en, hiz, run, q: (en, hiz & run), 'enable line only': lambda en, hiz, run, q: (en & run, hiz), 'both lines, both from the latch': lambda en, hiz, run, q: (en & q, hiz & q), 'both lines, one from the latch (chosen)': lambda en, hiz, run, q: (en & q, hiz & run)}
def driven(mode3, en, inl, inh): return bool(en and (inl if mode3 else (inh or inl)))
def after(name, stuck, mode3, en, hiz, inh, back=False):
    """RUN has been taken away, and with back=True has returned while the processor is frozen (no new ENABLE edge)."""
    run = 1 if stuck == PARTS[0] else 0; q = 1 if stuck == PARTS[1] else run          # the latch follows a missing RUN down
    if back: run = 1                                                                   # RUN returns, the latch does not
    e, l = DESIGN[name](en, hiz, run, q)
    if stuck == PARTS[2]: l = 1
    if stuck == PARTS[3]: e = 1
    return driven(mode3, e, l, inh)
def table():
    out = []
    for name in DESIGN:
        for stuck in (None, *PARTS):
            for back in (False, True):
                bad = {m: sum(after(name, stuck, m, en, hiz, inh, back) for en, hiz, inh in itertools.product((0, 1), repeat=3)) for m in (1, 0)}
                out.append(dict(design=name, stuck_on=stuck, run_back=back, driven_states_of_8=dict(three_input=bad[1], six_input=bad[0])))
    return out
if __name__ == '__main__':
    t = table(); (HERE / 'logic.json').write_text(json.dumps(dict(label='our model, all states', rows=t), indent=1) + '\n')
    for r in t: print(r['design'].ljust(42), str(r['stuck_on']).ljust(20), 'RUN back' if r['run_back'] else 'RUN gone', r['driven_states_of_8'])
