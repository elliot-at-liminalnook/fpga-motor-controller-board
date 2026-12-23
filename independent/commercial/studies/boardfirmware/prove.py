"""Proves rules about the two decide functions for the REAL times and full 16 bit timers. SPDX-License-Identifier: MIT

    LD_LIBRARY_PATH=$R PYTHONPATH=$(ls -d $R/python3*/site-packages) python3 -B -m independent.commercial.studies.boardfirmware.prove       (R = independent/commercial/data/raw/boardfirmware/root/usr/lib, from fetch.sh)

z3 (MIT) is a solver: asked for values that break a rule, it finds some or shows that there are none. It reads fw/decide.h itself, through the small translator below; `same()` checks that translation against the compiled C on random states.
Each rule is proved for ONE step from any state that obeys INVARIANT, and INVARIANT is proved for power-up and kept by every step. So the rules hold after any number of steps. One joint and the branch are exact; the other joints may say anything."""
import ctypes as ct, json, random, re, subprocess as sp, sys, time
import z3
from . import board
from .board import HERE
W32 = {'stage', 'guard'}; W16 = {'n_health', 'n_silent', 'n_closed', 'n_reset', 'n_good', 'n_open', 'n_press', 'n_ack', 'n_step'}
BV = lambda v: z3.BitVecVal(v, 32)
DJ = [n for n, _ in board.Dj._fields_]; DB = [n for n, _ in board.Db._fields_]
FACT = 'pulses pulse_now angle turning says reset_high reset_odd logic_odd coil watch why pull drift open_ask warm'.split(); BFACT = 'run d1 loop live flow on go cutting clamp rail start_ask stop_ask sound full'.split()


class C:
    """Just enough C for decide.h: unsigned numbers, if, else, assignment, do { } while (0)."""
    def __init__(self, defines=()):
        head = (HERE / 'fw/stopboard.h').read_text(); self.k = {}
        for e in re.findall(r'enum \{(.*?)\};', head, re.S):
            n = 0
            for x in re.sub(r'/\*.*?\*/', '', e, flags=re.S).split(','):
                x = x.strip()
                if x: a, _, v = x.partition('='); n = int(v) if v else n; self.k[a.strip()] = n; n += 1
        t = sp.run(['gcc', '-E', '-P', *(f'-D{d}' for d in defines), '-include', str(HERE / 'fw/stopboard.h'), str(HERE / 'fw/decide.h')], capture_output=True, text=True, check=True).stdout; self.f = {}
        for name in ('sb_joint', 'sb_branch'):
            i = [m.end() for m in re.finditer(name + r'\([^;{]*\)\s*(?=\{)', t)][-1]; self.t = re.findall(r'0x[0-9a-fA-F]+[uU]?|\w+|->|&&|\|\||[=!<>]=|[-+^~!<>=?:;(){}]', t[i:]); self.i = 0; self.f[name] = self.stmt()
    def p(self): return self.t[self.i]
    def eat(self, x=None):
        a = self.t[self.i]; self.i += 1
        if x and a != x: raise SyntaxError(f'{x} wanted, {a} found near {self.t[self.i - 8:self.i + 4]}')
        return a
    def stmt(self):
        a = self.p()
        if a == '{':
            self.eat(); b = []
            while self.p() != '}': b.append(self.stmt())
            self.eat(); return ('do', b)
        if a == ';': self.eat(); return ('do', [])
        if a == 'if':
            self.eat(); self.eat('('); c = self.ex(); self.eat(')'); y = self.stmt(); n = ('do', [])
            if self.p() == 'else': self.eat(); n = self.stmt()
            return ('if', c, y, n)
        if a == 'do': self.eat(); b = self.stmt(); self.eat('while'); self.eat('('); self.eat('0'); self.eat(')'); self.eat(';'); return b
        w = None
        if a in ('uint32_t', 'uint8_t', 'uint16_t'): w = int(a[4:-2]); self.eat()
        v = self.lhs()
        if w and self.p() == ';': self.eat(); return ('new', v, w)
        self.eat('='); e = self.ex(); self.eat(';'); return ('set', v, e, w)
    def lhs(self):
        par = self.p() == '(' and self.eat(); a = self.eat()
        if self.p() == '->': self.eat(); a = (a, self.eat())
        if par: self.eat(')')
        return a
    LEVELS = [('||',), ('&&',), ('^',), ('==', '!='), ('<', '>', '<=', '>='), ('+', '-')]
    def ex(self):
        c = self.bi(0)
        if self.p() == '?': self.eat(); a = self.ex(); self.eat(':'); return ('?', c, a, self.ex())
        return c
    def bi(self, n):
        if n == len(self.LEVELS): return self.un()
        a = self.bi(n + 1)
        while self.p() in self.LEVELS[n]: o = self.eat(); a = (o, a, self.bi(n + 1))
        return a
    def un(self):
        a = self.p()
        if a in '!~': self.eat(); return (a, self.un())
        if a == '(':
            self.eat()
            if self.p() in ('uint8_t', 'uint16_t', 'uint32_t'): w = int(self.eat()[4:-2]); self.eat(')'); return ('cut', w, self.un())
            e = self.ex(); self.eat(')'); return e
        a = self.eat()
        if re.match(r'\d', a): return ('n', int(a.rstrip('uU'), 0))
        if a in self.k: return ('n', self.k[a])
        if self.p() == '->': self.eat(); return ('v', (a, self.eat()))
        return ('v', a)

    def run(self, name, mem):
        """mem: {'x' or ('d', 'stage'): 32 bit value}. Returns the memory after the call."""
        M = z3.is_true; m = dict(mem); width = {}
        fit = lambda v, w: z3.simplify(v & BV((1 << w) - 1)) if w < 32 else v
        truth = lambda b: z3.If(b, BV(1), BV(0))
        def ev(e, m):
            o = e[0]
            if o == 'n': return BV(e[1])
            if o == 'v': return m[e[1]]
            if o == 'cut': return fit(ev(e[2], m), e[1])
            if o == '!': return truth(ev(e[1], m) == 0)
            if o == '~': return ~ev(e[1], m)
            if o == '?': return z3.If(ev(e[1], m) != 0, ev(e[2], m), ev(e[3], m))
            a, b = ev(e[1], m), ev(e[2], m)
            return {'||': lambda: truth(z3.Or(a != 0, b != 0)), '&&': lambda: truth(z3.And(a != 0, b != 0)), '^': lambda: a ^ b, '==': lambda: truth(a == b), '!=': lambda: truth(a != b), '<': lambda: truth(z3.ULT(a, b)), '>': lambda: truth(z3.UGT(a, b)), '<=': lambda: truth(z3.ULE(a, b)), '>=': lambda: truth(z3.UGE(a, b)), '+': lambda: a + b, '-': lambda: a - b}[o]()
        def go(s, m):
            if s[0] == 'do':
                for x in s[1]: m = go(x, m)
                return m
            if s[0] == 'new': width[s[1]] = s[2]; m = dict(m); m[s[1]] = BV(0); return m
            if s[0] == 'set':
                k = s[1]
                if s[3]: width[k] = s[3]
                w = (32 if k[1] in W32 else 16 if k[1] in W16 else 8) if isinstance(k, tuple) else width.get(k, 8); m = dict(m); m[k] = z3.simplify(fit(ev(s[2], m), w)); return m
            c = z3.simplify(ev(s[1], m) != 0)
            if z3.is_true(c): return go(s[2], m)
            if z3.is_false(c): return go(s[3], m)
            a, b = go(s[2], m), go(s[3], m); return {k: a[k] if a[k] is b.get(k) else z3.If(c, a[k], b[k]) if k in b else a[k] for k in a}
        return go(self.f[name], m)


class Fact(ct.Structure): _fields_ = [(n, ct.c_uint8) for n in FACT]
class BFact(ct.Structure): _fields_ = [(n, ct.c_uint8) for n in BFACT]


def same(c, defines=(), n=400, seed=7):
    """The translation and the compiled C give the same answer from random states."""
    L = board.lib(*defines); R = random.Random(seed); S = [board.STAGE, board.BRANCH]; odd = 0
    near = [0, 1, 2, 3, 5, 6, 7, 8, 9, 15, 16, 17, 18, 39, 40, 41, 89, 90, 91, 92, 93, 199, 200, 201, 19999, 20000, 20001, 65534, 65535]
    for k in range(n):
        j = k % 2; T = [board.Dj, board.Db][j]; d = T(); word = R.choice(list(S[j]))
        for a, _ in T._fields_: setattr(d, a, word if a == 'stage' else ~word & 0xffffffff if a == 'guard' else R.choice(near) if a in W16 else R.randrange(2))
        if R.random() < .1: d.guard ^= 1 << R.randrange(32)
        b = BFact(*[R.randrange(2) if R.random() < .5 else int(x in ('run', 'd1', 'loop', 'live', 'on', 'sound')) for x in BFACT]); mem = {('d', a): BV(getattr(d, a)) for a, _ in T._fields_} | {('b', a): BV(getattr(b, a)) for a in BFACT}
        if j == 0:
            f = Fact(*[R.randrange({'says': 4, 'coil': 4, 'watch': 4, 'why': 12}.get(x, 2)) if R.random() < .4 else int(x in ('pulses', 'pulse_now', 'angle', 'says', 'warm')) for x in FACT]); mem |= {('f', a): BV(getattr(f, a)) for a in FACT}; L.sb_joint(ct.byref(d), ct.byref(f), ct.byref(b)); m = c.run('sb_joint', mem)
        else: i, q = R.randrange(2), R.randrange(2); mem |= {'idle': BV(i), 'cut': BV(q)}; L.sb_branch(ct.byref(d), ct.byref(b), i, q); m = c.run('sb_branch', mem)
        odd += any(z3.simplify(m['d', a]).as_long() != getattr(d, a) for a, _ in T._fields_)
    return dict(states=n, different=odd)


def prove(defines=(), ms=60000):
    c = C(defines); GO, ACK = (BV(1), BV(1)) if 'SB_OLD_GO' in defines else (BV(0x5a), BV(0xa6)); V = lambda n: z3.BitVec(n, 32); code = {v: BV(k) for k, v in board.STAGE.items()}; B = {v: BV(k) for k, v in board.BRANCH.items()}; T = lambda n: BV({'ASK': 6, 'MUTE': 16, 'HOLD': 90, 'OBEY': 2, 'CUT': 8, 'TRUST': 40, 'READY': 20000, 'PRESS': 200, 'LOOSE': 40}[n])
    j = {a: V('j.' + a) for a in DJ}; g = {a: V('g.' + a) for a in DB}; f = {a: V('f.' + a) for a in FACT}; b = {a: V('b.' + a) for a in BFACT}; idle_o, cut_o, person, held = V('others idle'), V('others cut'), V('person'), V('held')
    lim = {'says': 3, 'coil': 3, 'watch': 3, 'why': 11}; world = [z3.ULE(v, lim.get(a, 1)) for a, v in f.items()] + [z3.ULE(v, 1) for v in (*b.values(), idle_o, cut_o)] + [b['on'] == z3.If(g['stage'] == B['on'], BV(1), BV(0)), b['go'] == z3.If(g['go'] == GO, BV(1), BV(0)), b['cutting'] == g['cutting']]
    IN = lambda x, *n: z3.Or([x == (code | {'b.' + k: v for k, v in B.items()})[k] for k in n])
    def step(j, g):
        m = c.run('sb_joint', {('d', k): v for k, v in j.items()} | {('f', k): v for k, v in f.items()} | {('b', k): v for k, v in b.items()}); j2 = {a: m['d', a] for a in DJ}; mine = z3.If(IN(j2['stage'], 'off', 'limp', 'reset'), BV(1), BV(0))
        m = c.run('sb_branch', {('d', k): v for k, v in g.items()} | {('b', k): v for k, v in b.items()} | {'idle': mine & idle_o, 'cut': j2['cut'] | cut_o}); g2 = {a: m['d', a] for a in DB}
        h2 = z3.If(b['loop'] == 0, z3.If(z3.ULT(held, 0xffff), held + 1, held), BV(0)); starts = z3.And(g['stage'] != B['charge'], g2['stage'] == B['charge'])      # the ghost: has a person pressed long enough since the last start?
        return j2, g2, z3.If(starts, BV(0), z3.If(z3.And(b['loop'] == 0, z3.UGT(h2, T('PRESS'))), BV(1), person)), h2
    def inv(j, g, person, held):
        return {'codes are whole': z3.And(j['guard'] == ~j['stage'], g['guard'] == ~g['stage'], IN(j['stage'], *code), IN(g['stage'], *('b.' + k for k in B))), 'timers fit': z3.And([z3.ULE(v, 0xffff) for a, v in {**j, **{'g' + k: x for k, x in g.items()}}.items() if a.lstrip('g') in W16 or a in W16] + [z3.ULE(held, 0xffff)]),
                'flags are 0 or 1': z3.And([z3.ULE(x, 1) for x in (j['ran'], j['cut'], g['keep'], g['cutting'], person)] + [z3.Or(g['go'] == 0, g['go'] == GO), z3.Or(g['ack'] == 0, g['ack'] == ACK)]), 'a remembered press was a real one': z3.And(z3.Implies(g['ack'] == ACK, person == 1), g['n_press'] == held),
                'a paused joint is not yet late': z3.Implies(j['stage'] == code['braked'], z3.And(z3.ULE(j['n_closed'], T('HOLD')), z3.UGE(j['n_closed'], 1))), 'an unanswered silence is not yet late': z3.Implies(IN(j['stage'], 'ready'), z3.ULE(j['n_open'], T('READY')))}
    j2, g2, p2, h2 = step(j, g); before = inv(j, g, person, held); after = inv(j2, g2, p2, h2); s, n = j['stage'], j2['stage']; opened, opens = IN(s, 'opening', 'run'), IN(n, 'opening', 'run'); idle = lambda x: IN(x, 'off', 'limp', 'reset')
    hold = z3.And(list(before.values())); rank = lambda x: z3.If(x == code['ready'], BV(5), z3.If(x == code['opening'], BV(4), z3.If(x == code['run'], BV(3), z3.If(x == code['braked'], BV(2), z3.If(x == code['limp'], BV(1), BV(0))))))
    counters = [(j[a], j2[a]) for a in DJ if a in W16] + [(g[a], g2[a]) for a in DB if a in W16]
    rules = {f'kept: {k}': v for k, v in after.items()} | {
        'a stop never becomes weaker without a new start': z3.Or(z3.ULE(rank(n), rank(s)), z3.And(g['go'] == GO, idle(s), n == code['ready'])),
        'a new start needs a press and release by a person since the last start': z3.Implies(z3.And(g['stage'] != B['charge'], g2['stage'] == B['charge']), z3.And(person == 1, b['loop'] == 1)),
        'a joint is let go again only at the end of such a start': z3.Implies(g2['go'] == GO, z3.And(g['stage'] == B['charge'], g2['stage'] == B['on'])),
        'no new start while any joint is not at rest': z3.Implies(z3.And(g['stage'] != B['charge'], g2['stage'] == B['charge']), z3.And(idle(n), idle_o == 1)),
        'a brake opens only for an order, with the watcher warm and the angle seen': z3.Implies(z3.And(opens, z3.Not(opened)), z3.And(s == code['ready'], f['open_ask'] == 1, f['warm'] == 1, f['angle'] == 1, b['run'] == 1, b['sound'] == 1)),
        'an open brake stays open only with branch, run latch, angle, limits and branch volts good': z3.Implies(z3.And(opens, opened), z3.And(b['on'] == 1, b['run'] == 1, f['angle'] == 1, b['sound'] == 1, b['live'] == 1, b['stop_ask'] == 0)),
        'after the first 20 ms an open brake needs pulses in this very step': z3.Implies(z3.And(opens, s == code['run']), f['pulses'] == 1),
        'a drive that never pulses gets its brake closed within 20.5 ms': z3.Implies(z3.And(s == code['opening'], j['ran'] == 0, f['pulses'] == 0, z3.UGE(j['n_open'], T('TRUST'))), z3.Not(opens)),
        'a pause becomes a stopped drive at 45.5 ms, never later': z3.Implies(z3.And(s == code['braked'], n == code['braked']), z3.And(j2['n_closed'] == j['n_closed'] + 1, z3.ULE(j2['n_closed'], T('HOLD')))),
        'a drive that is fine holds the load until the brake had its 45 ms': z3.Implies(z3.And(s == code['braked'], z3.ULT(j['n_closed'], T('HOLD')), f['pulses'] == 1, f['pull'] == 0, f['drift'] == 0, b['clamp'] == 0), z3.And(n == code['braked'])),
        'a silent drive without pulses is in reset within 3.5 ms': z3.Implies(z3.And(IN(s, 'run', 'braked', 'limp'), f['pulses'] == 0, f['says'] == 0, b['go'] == 0, z3.UGE(j['n_health'], T('ASK'))), n == code['reset']),
        'the branch is cut only when this joint has been told to brake': z3.Implies(z3.And(g['stage'] != B['cut'], g2['stage'] == B['cut']), z3.Not(opens)),
        'a drive that moves its joint against the closed brake is in reset in the same step': z3.Implies(z3.And(s == code['ready'], z3.Or(f['drift'] == 1, f['watch'] == 3)), n == code['reset']),
        'nobody asks: the drive is off after 10 s': z3.Implies(z3.And(s == code['ready'], n == code['ready']), z3.ULE(j2['n_open'], T('READY'))),
        'after a cut only a new start or the main contactor follows': z3.Implies(g['stage'] == B['cut'], z3.Or([g2['stage'] == B[k] for k in ('cut', 'drop', 'charge')])),
        'a dropped main contactor stays dropped': z3.Implies(g['stage'] == B['drop'], g2['stage'] == B['drop']),
        'no timer ever goes round': z3.And([z3.Or(z3.UGE(y, x), y == 0, y == x) for x, y in counters] + [z3.Implies(x == 0xffff, z3.Or(y == 0xffff, y == 0)) for x, y in counters if x is not None] + [z3.Implies(z3.And(b['loop'] == 0, g['n_press'] == 0xffff), g2['n_press'] == 0xffff)])}
    out = []
    def ask(name, given, claim):
        q = z3.SolverFor('QF_BV'); q.set('timeout', ms); q.add(*given, z3.Not(claim)); t = time.time(); r = q.check(); row = dict(rule=name, result='proved' if r == z3.unsat else 'BROKEN' if r == z3.sat else 'no answer')
        if r == z3.sat:
            m = q.model(); show = lambda v: m.eval(v, True).as_long(); row['example'] = dict(joint=board.STAGE.get(show(s), hex(show(s))), then=board.STAGE.get(show(n), hex(show(n))), branch=board.BRANCH.get(show(g['stage']), '?'), branch_then=board.BRANCH.get(show(g2['stage']), '?'), facts={k: show(v) for k, v in {**f, **{'b.' + k: v for k, v in b.items()}}.items() if show(v)}, timers={k: show(v) for k, v in j.items() if k in W16})
        out.append(row); return row
    zero = [v == 0 for k, v in j.items() if k not in W32] + [v == 0 for k, v in g.items() if k not in W32] + [person == 0, held == 0, j['stage'] == code['off'], j['guard'] == ~code['off'], g['stage'] == B['off'], g['guard'] == ~B['off']]; ask('true at power-up: all of the above', zero, hold)
    for k, v in rules.items(): ask(k, [*world, hold], v)
    # damage: any wrong bits in one of the two words of a joint, before the step
    hurt = V('hurt'); jd = dict(j, stage=j['stage'] ^ hurt); m = c.run('sb_joint', {('d', k): v for k, v in jd.items()} | {('f', k): v for k, v in f.items()} | {('b', k): v for k, v in b.items() if k != 'go'} | {('b', 'go'): BV(0)}); ask('ANY wrong bits in the stored stage: the joint is in reset one step later', [*world, hold, hurt != 0], m['d', 'stage'] == code['reset'])
    m = c.run('sb_joint', {('d', k): v for k, v in dict(j, guard=j['guard'] ^ hurt).items()} | {('f', k): v for k, v in f.items()} | {('b', k): v for k, v in b.items() if k != 'go'} | {('b', 'go'): BV(0)}); ask('ANY wrong bits in its copy: the same', [*world, hold, hurt != 0], m['d', 'stage'] == code['reset'])
    # one wrong bit in any number the two functions keep, then one step with any inputs
    one = [hurt != 0, hurt & (hurt - 1) == 0]; awake = lambda x: IN(x, 'ready', 'opening', 'run', 'braked')
    def damaged(j1, g1):
        g1w = [b['on'] == z3.If(z3.And(g1['stage'] == B['on'], g1['guard'] == ~g1['stage']), BV(1), BV(0)), b['go'] == z3.If(g1['go'] == GO, BV(1), BV(0)), z3.Implies(z3.Or(g1['cutting'] != 0, g1['guard'] != ~g1['stage']), b['cutting'] != 0)]
        m = c.run('sb_joint', {('d', k): v for k, v in j1.items()} | {('f', k): v for k, v in f.items()} | {('b', k): v for k, v in b.items()}); jj = {a: m['d', a] for a in DJ}; mine = z3.If(IN(jj['stage'], 'off', 'limp', 'reset'), BV(1), BV(0))
        m = c.run('sb_branch', {('d', k): v for k, v in g1.items()} | {('b', k): v for k, v in b.items()} | {'idle': mine & idle_o, 'cut': jj['cut'] | cut_o}); return jj, {a: m['d', a] for a in DB}, g1w
    free = world[:-3]; size = lambda a: 32 if a in W32 else 16 if a in W16 else 8
    for who, a in [('joint', a) for a in DJ] + [('branch', a) for a in DB]:
        jj, gg, w = damaged(dict(j, **{a: j[a] ^ hurt}) if who == 'joint' else j, dict(g, **{a: g[a] ^ hurt}) if who == 'branch' else g); quiet = [*free, *w, hold, *one, z3.ULE(hurt, (1 << size(a)) - 1)]
        ask(f'one wrong bit in {who} {a}: no stopped joint wakes, no brake opens without an order', [*quiet, g['go'] == 0], z3.And(z3.Implies(z3.Not(awake(s)), z3.Not(awake(jj['stage']))), z3.Implies(z3.Not(opened), z3.Or(z3.Not(IN(jj['stage'], 'opening', 'run')), f['open_ask'] == 1))))
        if who == 'branch': ask(f'one wrong bit in branch {a}: no new start without a person', quiet, z3.Implies(z3.And(gg['stage'] == B['charge'], g['stage'] != B['charge']), person == 1))
    return out


PLANTS = ('SB_OLD_GO', 'SB_OLD_PUSH', 'SB_PLANT_WRAP', 'SB_PLANT_GUARD', 'SB_PLANT_REOPEN', 'SB_PLANT_NOPERSON', 'SB_PLANT_CUTFIRST', 'SB_OLD_READY', 'SB_OLD_WARM', 'SB_OLD_ON')
def main():
    r = dict(program_sha256=board.source(), solver='z3 ' + z3.get_version_string(), translation=same(C()), rules=prove(), planted={})
    for p in PLANTS: r['planted'][p] = [x['rule'] for x in prove((p,)) if x['result'] != 'proved']
    return r
if __name__ == '__main__':
    r = main(); (HERE / 'results/proof.json').write_text(json.dumps(r, indent=1) + '\n')
    print(r['translation']); [print(x['result'], x['rule'], x.get('example', '')) for x in r['rules']]; [print(k, v) for k, v in r['planted'].items()]
