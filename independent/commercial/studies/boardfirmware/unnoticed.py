"""The changes that no rule noticed (results/mutants.json): do they change anything? Two copies of the function, one as it is and one changed, start from memories that agree and get the same readings. The solver looks for a step after which they no longer agree.
"Agree" leaves out three things that nothing decides on: the reason kept for the log, the age of a press when no press is noted, and the time since the brake opened when it is closed. Agreeing once and staying so in every step means the same orders for ever. SPDX-License-Identifier: MIT
    LD_LIBRARY_PATH and PYTHONPATH as in run_all.sh; python3 -B -m independent.commercial.studies.boardfirmware.unnoticed"""
import copy, json
import z3
from . import board
from .prove import BFACT, C, DB, DJ, FACT, HERE, W16, at, changes, put, rules_hash, text
STAGE = {v: k for k, v in board.STAGE.items()}


def alike(joint, a, b):
    free = {'why': z3.BoolVal(True), 'n_open': z3.And([a['stage'] != STAGE[k] for k in ('ready', 'opening', 'run')])} if joint else {'n_ack': a['ack'] == 0}
    return z3.And([z3.Or(a[k] == b[k], free.get(k, z3.BoolVal(False))) for k in a])


def fits(joint, d):
    """What prove.py has shown for every state that can be reached."""
    codes = list(board.STAGE if joint else board.BRANCH); a = [z3.Or([d['stage'] == k for k in codes]), d['guard'] == ~d['stage']] + [z3.ULE(d[k], 0xffff) for k in d if k in W16]
    return a + ([z3.Implies(d['stage'] == STAGE['ready'], z3.And(z3.ULE(d['n_open'], 20000), z3.ULE(d['n_silent'], 40)))] if joint else [z3.Or(d['ack'] == 0, d['ack'] == 0xa6), z3.Implies(d['ack'] == 0xa6, z3.ULE(d['n_ack'], 20000))])


def main():
    c = C(); r = json.loads((HERE / 'results/mutants.json').read_text()); assert r['program_sha256'] == board.source() and r['rules_sha256'] == rules_hash(); todo = [(n, *x) for n in ('sb_joint', 'sb_branch') for x in changes(c.f[n])]; rows = []
    for x in r['not_noticed']:
        n, path, new, what = todo[x['at']]; assert (n, text(at(c.f[n], path)), what) == (x['function'], x['place'], x['change']); joint = n == 'sb_joint'; V = lambda p, ks: {k: z3.BitVec(f'{p}.{k}', 32) for k in ks}
        a, b = V('a', DJ if joint else DB), V('b', DJ if joint else DB); f, h = V('f', FACT), V('h', BFACT); more = {} if joint else V('m', ('idle', 'cut')); m = copy.copy(c); m.f = dict(c.f, **{n: put(c.f[n], path, new)})
        mem = lambda d: {('d', k): v for k, v in d.items()} | ({('f', k): v for k, v in f.items()} if joint else more) | {('b', k): v for k, v in h.items()}
        out = lambda q, d: (lambda z: {k: z['d', k] for k in d})(q.run(n, mem(d))); s = z3.Solver(); s.set('timeout', 60000)
        s.add(*fits(joint, a), *fits(joint, b), alike(joint, a, b), *[z3.ULE(v, 1) for v in (*h.values(), *more.values())], *[z3.ULE(v, {'says': 3, 'coil': 3, 'watch': 3, 'why': 11}.get(k, 1)) for k, v in f.items()], z3.Implies(f['watch'] != 0, f['why'] != 0), z3.Not(alike(joint, out(c, a), out(m, b))))
        g = s.check(); rows.append({k: x[k] for k in ('at', 'function', 'place', 'change')} | dict(result={'unsat': 'no difference', 'sat': 'difference'}.get(str(g), str(g)))); print(rows[-1]['at'], rows[-1]['result'], x['place'][:70], x['change'], {k: v for d in (a, b, h, more) for k, v in ((str(q), s.model().eval(q)) for q in d.values()) if str(v) != '0'} if g == z3.sat else '', flush=True)
    return dict(what='changes that no rule noticed, against the function as it is', label='proof over our source', program_sha256=board.source(), rules_sha256=rules_hash(), rows=rows)


if __name__ == '__main__': (HERE / 'results/unnoticed.json').write_text(json.dumps(main(), indent=1) + '\n')
