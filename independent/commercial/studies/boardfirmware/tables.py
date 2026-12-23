"""The page's tables from the stored results. `python3 -B -m independent.commercial.studies.boardfirmware.tables` writes them into the page between their marks; the test compares. SPDX-License-Identifier: MIT"""
import json, re
from .board import HERE
PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/BOARDFIRMWARE.md'
load = lambda n: json.loads((HERE / f'results/{n}.json').read_text())
def md(head, rows): return '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in (head, ['---'] * len(head), *rows))
n0 = lambda x: f'{x:,.0f}'
LOADS = {'answers': 'plain answers', 'one register at a time': 'one register at a time', 'padding': 'padding only', 'full': 'one long answer', 'half words': '16 bit numbers', 'words': '32 bit numbers', 'orders': 'orders', 'anything': 'random bytes', 'random pieces': 'random valid pieces'}


def found():
    p, f, s = load('proof')['planted'], load('flips'), load('search')['planted']; bits = f['before_the_repair']; n = max(x['drive_let_go'] for x in bits); m = max(x['bits'] for x in bits); now = max(x['drive_let_go'] for x in f['sets'] if 'drive_let_go' in x)
    old = f['loose_before_the_repair']; few = f['limits_before_the_repair']; assert p['SB_OLD_LOOP'] and s['SB_OLD_LOOP'] and old['woke'] and not f['loose']['woke'] and p['SB_OLD_BLIND'] and s['SB_OLD_BLIND'] and few['drive_missed'] and not f['limits']['drive_missed']
    assert p['SB_OLD_GO'] and p['SB_OLD_ON'] and s['SB_OLD_READY'] and s['SB_OLD_WARM'] and s['SB_OLD_PUSH'] and p['SB_OLD_PUSH']
    return md(['What failed', 'Found by', 'Repair'], [
        ['**A loose contact undid a stop.** The stop button wire open for 105 ms, then closed, passed for a person. So did a supply of that wire that came 115 ms late', 'review', 'A start button of its own with two contacts. One must go high and the other low'],
        [f'One wrong memory bit undid a stop with nobody at the button: {n} of {n0(m)} bits', 'turning every bit, with a robot computer that keeps asking', f'The two notes that can wake a joint are now 8 bit code words. {now} of {n0(m)} bits'],
        ['A joint ran on with its branch switched off by damaged memory', 'solver', 'Branch not on: brake'],
        ['In "ready", a drive could push its joint through the closed brake for 10 s and nobody looked', 'writing the rule down, then search and solver', 'More than 0.05 rad, or a serious word from the watcher: reset'],
        ['In "ready", a drive stayed awake for ever if nobody asked for its brake', 'search', 'Back to reset after 10 s'],
        ['A brake could open before the motion watcher had warmed up', 'search', 'The order waits for watcher and angle'],
        ['The watcher never saw the angle if its pulses always came in the other half millisecond. The brake then never opened', 'four-joint recording for the emulator', 'A pulse from the last 2 ms counts'],
        ['In "ready", a missing joint angle blinded the rule against pushing. The drive stayed awake for 10 s', 'review', 'No angle for 20 ms, or a watcher word that asks for more than a closed brake: reset'],
        [f'{few["drive_missed"]} of {few["bits"]} bits in the stored limits, the number of joints, left four drives awake with no rule looking at them', 'review', 'A joint that runs but is not in the list counts as damage. All drives are reset once the brakes had their time'],
        ['One of the two brake switches could open up to 5 ms late, because its timer took a new order only at the end of its period', 'review, in the reference manual', 'The order counts at once. The emulator now copies this timer rule and catches the old setting']])


def emulator():
    r = load('emulator'); return md(['Recording', 'Steps', 'Steps with another order', 'Steps with other memory'], [[{'healthy': 'healthy lowering', 'planned stop': 'planned stop', 'drive program stops': 'drive program stops; clock counter goes round', 'motor angle jumps': 'motor angle jumps'}[x['tape']], n0(x['steps']), x['orders_differ'], x['state_differs']] for x in r['tapes']] + [[f'four joints, {len(r["longest"])} kinds of full bus', n0(sum(x['steps'] for x in r['longest'])), sum(x['orders_differ'] for x in r['longest']), sum(x['state_differs'] for x in r['longest'])], [f'random memory at power-up, {len(r["dirty"])} times', n0(sum(x['steps'] for x in r['dirty'])), sum(x['orders_differ'] for x in r['dirty']), sum(x['state_differs'] for x in r['dirty'])]])


def cost():
    r = load('emulator'); b = r['build']; w = max(r['longest'], key=lambda x: x['worst_cycles']); one = max(x['worst_cycles'] for x in r['tapes']) / 170
    return md(['', 'Found', 'Room'], [['Longest step, one joint, normal bus', f'{one:.0f} µs', '500 µs'], [f'Longest step, four joints, 12 full frames ({LOADS[w["frames"]]})', f'{w["worst_cycles"] / 170:.0f} µs', '500 µs'], ['Deepest stack, measured', f'{r["stack_bytes"]} bytes', ''], ['Deepest stack, added up from the compiler\'s own figures', f'{b["stack_bound_bytes"]} bytes', ''], ['Memory for data', f'{n0(b["ram_bytes"])} bytes', '81,920 bytes used of SRAM1'], ['Program', f'{n0(b["flash_bytes"])} bytes', '524,288 bytes'], ['Power-up to the first step', f'{r["tapes"][0]["start_up_ms"]:.2f} ms', ''], ['Program hangs: the processor\'s own watchdog bites after', f'{r["hang"]["fed_to_bite_ms"]:.2f} ms', f'{r["hang"]["hand_ms"]:.2f} ms by hand']]).replace('81,920 bytes used of SRAM1', '81,920 bytes')


def bits():
    r = load('flips'); g = {}
    for x in r['sets']: g.setdefault(x['moment'], []).append(x)
    rows = []
    for m, xs in g.items():
        tried = sum(x['bits'] for x in xs)
        rows.append([m, n0(tried), sum(x.get('brake_ordered_open', 0) for x in xs) if 'brake_ordered_open' in xs[0] else 'already open', sum(x['stop_missed'] for x in xs) if 'stop_missed' in xs[0] else 'no stop due', sum(x['false_stop'] for x in xs) if 'false_stop' in xs[0] else ''])
    return md(['Moment', 'Wrong bits tried, one at a time', 'Brake ordered open', 'Stop missed', 'Stopped for nothing'], rows)


def cover():
    m = load('mutants'); r = load('proof')['rules']; kind = lambda k: sum(x['rule'].startswith(k) for x in r); u = load('unnoticed')['rows']; bits = sum('rong bit' in x['rule'] for x in r); same = sum(x['result'] == 'no difference' for x in u); assert len(u) == len(m['not_noticed'])
    return md(['Solver', 'Number'], [['Rules: a stop must follow', kind('duty')], ['Rules: a healthy joint may work', kind('work')], ['Rules: timers count what they should', kind('counts')], ['Rules: what must never happen', len(r) - bits - kind('duty') - kind('work') - kind('counts')], ['Checks with wrong bits', bits], ['**Mistakes planted by a script, one at a time**', m['changes']], ['Noticed by at least one check', m['noticed']], ['Not noticed, and the solver shows that nothing the board does would change', same], ['Not noticed, and something would change', len(u) - same]])


def tried():
    r = load('search'); return md(['Joints', 'States reached', 'Rules checked', 'Rules broken'], [[k, n0(r[k]['states']), len(r[k]['properties']), sum(x['broken'] > 0 for x in r[k]['properties'])] for k in ('one', 'two')] + [['old or planted mistakes, each alone', '', f'{len(r["planted"])} mistakes', f'{sum(bool(v) for v in r["planted"].values())} found']])


def wires():
    f = load('flips'); a, b, c, d = f['loose'], f['loose_before_the_repair'], f['limits'], f['restarts']
    return md(['Trouble, with nobody at the button', 'Tried', 'A drive woke', 'With the old rule'], [['One wire gives way or shorts for 1 ms to 2 s, then recovers, after a planned stop of four joints', a['tried'], len(a['woke']), len(b['woke'])], ['A supply of the button wires comes 5 to 500 ms late at power-up', a['late'], len(a['late_woke']), len(b['late_woke'])], ['The processor restarts', d['moments'], d['drive_let_go'], 'not tried']])


def stored():
    c = load('flips')['limits']; return md(['One wrong bit in the stored limits, four joints running', 'Slowest found', 'By hand, at most'], [['Every brake ordered closed', f'{c["brake_closed_ms"]:.1f} ms', f'{c["hand_ms"]:.1f} ms'], ['Every drive told to let go', f'{c["drive_let_go_ms"]:.1f} ms', f'{c["hand_let_go_ms"]:.1f} ms'], ['Bits missed', f'{c["brake_missed"] + c["drive_missed"]} of {c["bits"]}', '']])


def joint():
    r = load('injoint'); d = {}
    for x in r['confirmation']: d.setdefault(x['case'], {}).setdefault(x['machine'], {})[x['board']] = x
    rows = []
    for c, v in d.items():
        if c == 'nothing wrong':
            s = lambda b: sum(bool(x[b]['stopped']) for x in v.values()); m = lambda b: max(x[b]['planned_stop_mm'] for x in v.values()); rows.append(['none, then a planned stop', f'{s("model")} / {s("program")} before the planned stop', f'{m("model"):.1f} / {m("program"):.1f} mm', f'{max(abs(x["program"]["planned_stop_mm"] - x["model"]["planned_stop_mm"]) for x in v.values()):.1f} mm', '']); continue
        v = {k: x for k, x in v.items() if {x['model']['outcome'], x['program']['outcome']} != {'no effect'}}
        ok = lambda b: sum(x[b]['outcome'] == 'stopped' for x in v.values()); far = lambda b: max(x[b]['moved_mm'] for x in v.values()); t = [abs(x['program']['noticed_ms'] - x['model']['noticed_ms']) for x in v.values() if x['program']['noticed_ms'] is not None and x['model']['noticed_ms'] is not None]
        rows.append([c, f'{ok("model")} / {ok("program")} of {len(v)}', f'{far("model"):.1f} / {far("program"):.1f} mm', f'{max(abs(x["program"]["moved_mm"] - x["model"]["moved_mm"]) for x in v.values()):.1f} mm', f'{max(t):.1f} ms' if t else 'nobody noticed'])
    return md(['Fault', 'Stopped, of the machines where it had an effect: model / program', 'Farthest moved: model / program', 'Largest difference on one machine', 'Largest difference in when it was noticed'], rows)


def leg():
    return md(['Freeze at', 'Board', 'Frozen joint, beyond a planned stop', 'Other joints, beyond a planned stop', 'Supply cut after'], [[f'{x["t"]:.2f} s', x['board'], f'{x["frozen_beyond_mm"]:.1f} mm', f'{x["healthy_beyond_mm"]:.1f} mm', 'never' if x['cut_ms'] is None else f'{x["cut_ms"]:.0f} ms'] for x in load('injoint')['leg']])


def all(): return dict(found=found(), cover=cover(), tried=tried(), wires=wires(), stored=stored(), emulator=emulator(), cost=cost(), bits=bits(), joint=joint(), leg=leg())


if __name__ == '__main__':
    t = PAGE.read_text()
    for k, v in all().items(): t, n = re.subn(rf'(<!-- {k} -->\n)(?:.*?\n)??(<!-- end -->)', lambda m: m[1] + v + '\n' + m[2], t, flags=re.S); assert n == 1, k
    PAGE.write_text(t)
