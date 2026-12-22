"""Prints every table of SHAKE.md from results.json, and writes them between the report's markers. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.shake.report [write]       (from independent/commercial)
"""
import json, re, sys
from . import model as M, study as S
DOC = M.ROOT.parents[1] / 'docs/independent-commercial/topics/SHAKE.md'
M_SAY = lambda k: S.SAY.get(k) or S.INSIDE_SAY[k]
pc = lambda x: 'under 1%' if 0 < x < .005 else 'over 99%' if .995 < x < 1 else f'{100 * x:.0f}%'
usd = lambda x: f'{x:,.0f}'; k_ = lambda x: f'${x / 1000:,.0f}k'
WHO = dict(finger='Finger', arm='Arm', leg='Leg', robot='Whole robot')


def tables(o):
    t = {}; R = M.ROUTES; head = '| | Stock plus add-ons | Revised finger board | Changed copy | Full custom |\n|---|---:|---:|---:|---:|'
    row = lambda a, d: f'| {a} | ' + ' | '.join(pc(d[r]) for r in R) + ' |'
    t['wins'] = '\n'.join([head] + [row(WHO[c], o['main'][c]['best_with_hindsight']) for c in WHO])
    t['loss'] = '\n'.join([head] + [f'| {WHO[c]} | ' + ' | '.join(k_(o['main'][c]['average_loss'][r]) for r in R) + ' |' for c in WHO])
    say = dict(main='Both wishes, as drawn', without_wishes='No weight on either', only_openness='Openness only', only_simulation='Simulation only', strong_openness='Openness at the top of our range, no simulation', strong_both='Both at the top of our range')
    t['wishes'] = '\n'.join(['| Whole robot | Stock plus add-ons | Revised finger board | Changed copy | Full custom |\n|---|---:|---:|---:|---:|'] + [row(s, o[k]['robot']['best_with_hindsight']) for k, s in say.items()])
    name = dict(zip(M.ROUTES, ('stock', 'revised board', 'changed copy', 'custom'))); plan = lambda p: name[p[0]] + ' everywhere' if len(set(p)) == 1 else ', '.join(f'{WHO[c].lower()}: {name[r]}' for c, r in zip(M.CLASSES, p))
    free = o['own_reasons']['free_time_no_hurry']; t['reasons'] = '\n'.join(['| Owner\'s view | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Cheapest on average |\n|---|---:|---:|---:|---:|---|'] + [row(a, d['best_with_hindsight']) + f" {plan(d['lowest_average'])} |" for a, d in (('As drawn', o['main']['robot']), ('Design time is free and there is no hurry', dict(best_with_hindsight=free['share'], lowest_average=free['lowest_average'])), ('Usable arms and legs are beyond price', o['arms_and_legs_priceless']['robot']), ('The same, and the current check works', o['arms_and_legs_priceless_checked']['robot']))])
    names = [a for a in o['resolve'] if a != 'nothing (control)']; f = lambda a, c, w: o['resolve'][a][c][w]
    order = sorted(names, key=lambda a: (-f(a, 'robot', 'flip'), -f(a, 'robot', 'worth'))); o['order'] = order
    g = lambda a, w: o['resolve_free'][a][w]; show = sorted([a for a in names if f(a, 'robot', 'flip') > 0 or g(a, 'flip') > 0], key=lambda a: -g(a, 'worth')); o['unknowns_free'] = len(show); show = show[:10]
    t['unknowns'] = '\n'.join(['| Unknown | Knowing it changes the plan, time as drawn | the same, time free | What that is worth, time free |\n|---|---:|---:|---:|'] + [f"| {a[0].upper() + a[1:]} | {pc(f(a, 'robot', 'flip'))} | {pc(g(a, 'flip'))} | ${usd(g(a, 'worth'))} |" for a in show])
    t['push'] = '\n'.join(['| How far we push | Own judgement only: changed copy | custom | Plus what the owner values: changed copy | custom | Plus everything measurable: changed copy | custom |\n|---|---:|---:|---:|---:|---:|---:|'] + [f'| {pc(float(x))} | ' + ' | '.join(f"{pc(o['push'][g][x]['robot']['share'][r])}" for g in ('judged', 'judged_and_owner', 'all') for r in ('fork', 'custom')) + ' |' for x in o['push']['all']])
    t['one push'] = '\n'.join(['| One input at its worst end for us | Set to | Changed copy or custom best | Average lead of stock over full custom |\n|---|---:|---:|---:|'] + [f"| {d['says'][0].upper() + d['says'][1:]}{dict(hour_usd=' (the hour alone)', month_usd=' (the wait alone)').get(k, '')} | {d['end']:g} | {pc(d['own'])} | {k_(d['gap']['custom'])} |" for k, d in list(o['one_push'].items())[:8]])
    t['learn'] = '\n'.join(['| Time free. After learning, in this order | Plan right for the finger | for the whole robot | Average cost of still being wrong, robot |\n|---|---:|---:|---:|'] + [f"| {d['learned'][0].upper() + d['learned'][1:]} | {pc(d['finger']['right'])} | {pc(d['robot']['right'])} | ${usd(d['robot']['regret'])} |" for d in o['together_free']])
    t['limit'] = '\n'.join(['| Work of the hand | Fingertips worth $15,000 | $50,000 | $100,000 | $200,000 |\n|---|---:|---:|---:|---:|'] + [f'| {s} | ' + ' | '.join((lambda x: 'never' if x is None else f'{x:g} mA')(o['noise_limit_mA'][f'{a} {b}']) for b in (15000., 50000., 100000., 200000.)) + ' |' for a, s in ((.3, 'Holding a grip'), (1., 'Our mix of ten jobs'), (2.6, 'One-gram steps'))])
    s = o['spread']; t['spread'] = '\n'.join(['| Middle draw, with the range holding 8 in 10 | Stock plus add-ons | Revised finger board | Changed copy | Full custom |\n|---|---:|---:|---:|---:|',
        '| Finger points lost, of 100 | ' + ' | '.join('{1:.0f} ({0:.0f} to {2:.0f})'.format(*s['points_lost'][r]) for r in R) + ' |', '| Extra hours, whole robot | ' + ' | '.join('{1:,.0f} ({0:,.0f} to {2:,.0f})'.format(*[round(x, -1) for x in s['hours'][r]]) for r in R) + ' |',
        '| Development cash | ' + ' | '.join('${1:,.0f} ({0:,.0f} to {2:,.0f})'.format(*[round(x, -2) for x in s['usd'][r]]) for r in R) + ' |', '| Runaways in 500 h, watcher on | ' + ' | '.join(f"{s['runaways_likely'][r][0]:.3f}" for r in R) + ' |'])
    say = dict(published='As published on 2026-12-22, 07:52 UTC', **{k: f'{i}. {x}' for i, (k, x) in enumerate(M.CHANGES.items(), 1)}); four = lambda d: ' | '.join(pc(d['share'][r]) for r in R)
    t['changes'] = '\n'.join(['| Rules, each added to those above | Stock plus add-ons | Revised finger board | Changed copy | Full custom |\n|---|---:|---:|---:|---:|'] + [f"| {s} | {four(o['changes'][k]['as_drawn'])} |" for k, s in say.items()])
    t['changes free'] = '\n'.join(['| Design time free, no hurry | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Cheapest on average |\n|---|---:|---:|---:|---:|---|'] + [f"| {s} | {four(o['changes'][k]['free_time'])} | {plan(o['changes'][k]['free_time']['lowest_average'])} |" for k, s in say.items()])
    f_ = o['fragile']; rows = [(k, e, x) for k, d in f_['rows'].items() for e, x in d.items()]; name_ = lambda k: (lambda s: s[0].upper() + s[1:])(M_SAY(k))
    o['flips_as_drawn'] = [(k, e) for k, e, x in rows if x['as_drawn']['lowest_average'] != f_['base']['as_drawn']['lowest_average']]; gap = lambda x: x['free_time']['behind']; money = lambda x: f"{'-' if x < 0 else ''}${usd(abs(round(x, -2)))}"
    group = lambda p: 'stock everywhere' if set(p) == {'stock'} else 'Revision E on some or all joints' if 'custom' in p else 'our own version of the open board on some or all joints'; o['moves'] = {}
    for n in ('stock everywhere', 'our own version of the open board on some or all joints', 'Revision E on some or all joints'): z = [x for k, e, x in rows if group(x['free_time']['lowest_average']) == n]; o['moves'][n] = [len(z), sum(abs(gap(x)) > 3000 for x in z)]
    t['moves'] = '\n'.join([f"| Cheapest on average, time free | Of the {len(rows)} single moves | Of those, stock leads or trails by over $3,000 |\n|---|---:|---:|"] + [f"| {n[0].upper() + n[1:]} | {a} | {b} |" for n, (a, b) in o['moves'].items()])
    t['fragile'] = '\n'.join(['| One guess, moved alone | Set to | Stock costs more than the best other plan by | Cheapest on average, free time |\n|---|---:|---:|---|'] + [f"| {name_(k)} | {x['at']:g} | {money(gap(x))} | {plan(x['free_time']['lowest_average'])} |" for k, e, x in sorted(rows, key=lambda q: -gap(q[2])) if gap(x) > 3000])
    low = sorted(rows, key=lambda q: q[2]['as_drawn']['share']['stock'])[:6]; t['weakest'] = '\n'.join(['| One guess, moved alone | Set to | Stock plus add-ons | Revised finger board | Changed copy | Full custom |\n|---|---:|---:|---:|---:|---:|'] + [f"| {name_(k)} | {x['at']:g} | {four(x['as_drawn'])} |" for k, e, x in low])
    what = dict(base='Our result', cheap_swap='The old, cheap resistor swap would have worked', board_sure='Larger resistors are certain to work', same_loop='Every route has a 0.25 ms force loop', fast_noise_5='Fast noise hurts twice as much', reve_noise='Revision E is as noisy, in steps, as a c1', reve_loop='Revision E gets the same force loop as a bought drive', own_checks_sure='Our checks always work on own boards, not always on bought ones',
                check_sure='The moteus current check works for certain', check_never='The moteus current check fails', own_sure='Revision E\'s own stop is certain, as we said before', stops_never='Neither drive\'s own stop works', weak_same='A weak wrong output moves the hand equally far on both drives', strong='Weak wrong outputs do not count, only 70% of full voltage and more', strong_sure='The same, and the current check works', strong_never='The same, and the current check fails',
                strong_never_own_sure='The same, it fails, and Revision E\'s own stop is certain', one_board='Only the first stop board counts, with a 22 ms brake, as before', pause='The allowance counts all movement after the fault, not the distance off the plan', reve_no_travel='Revision E goes no further than a healthy stop after any fault')
    t['views'] = '\n'.join(['| Suppose that | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Cheapest on average, as drawn | the same, time free |\n|---|---:|---:|---:|---:|---|---|'] + [f"| {s} | {four(o['views'][k]['as_drawn'])} | {plan(o['views'][k]['as_drawn']['lowest_average'])} | {plan(o['views'][k]['free_time']['lowest_average'])} |" for k, s in what.items()])
    cases = [(a, k, b) for b, x in (('as_drawn', 'Design time paid'), ('free_time', 'Design time free, no hurry')) for k, a in (('base', x), ('check_sure', x + ', check works'), ('check_never', x + ', check fails'), ('strong_sure', x + ', only strong wrong outputs count, check works'), ('strong_never', x + ', only strong wrong outputs count, check fails'))]
    t['cases'] = '\n'.join(['| Case | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Average cost, same order | Cheapest on average |\n|---|---:|---:|---:|---:|---|---|'] + [(lambda d: f"| {a} | {four(d)} | {' / '.join(k_(d['average_loss'][r]) for r in R)} | {plan(d['lowest_average'])} |")(o['cases'][k][b]) for a, k, b in cases])
    b = o['revised_board']; rng = lambda x, n: '{1:,.0f} ({0:,.0f} to {2:,.0f})'.format(*[round(a, n) for a in x])
    t['board'] = '\n'.join(['| Quieter fingers | As we first costed it | Now: a revised c1 | Changed copy, fingers only |\n|---|---:|---:|---:|', f"| Hours | {rng(b['old']['hours'], 0)} | {rng(b['alone']['hours'], -1)} | {rng(b['copy_fingers']['hours'], -1)} |",
        f"| Development cash, USD | {rng(b['old']['usd'], -1)} | {rng(b['alone']['usd'], -2)} | {rng(b['copy_fingers']['usd'], -2)} |", f"| Weeks waiting for boards | 0 | {rng(b['alone']['weeks'], 0)} | {rng(b['copy_fingers']['weeks'], 0)} |",
        f"| Chance that a board needs no replacement | not asked | {pc(b['more_than_one'])} | {pc(b['more_than_one'])} |", '| Chance that it ends up quiet and safe | 60% | 60% | 100% before, 60% now |'])
    a = 0; rows = []
    for i, d in enumerate(o['first_tests']): a += d['usd']; rows.append(f"| {i} | {d['name']} | ${usd(d['usd'])} | {d['hours']:g} | ${usd(a)} |")
    t['cost'] = '\n'.join(['| Step | What | New cash | Hours | Cash so far |\n|---|---|---:|---:|---:|'] + rows); return t


def fill(text, new):
    """Replace what stands between each table's markers and nothing else. An empty pair is fine, a missing one is an error."""
    outside = lambda t: re.sub(r'(<!-- (?!end)[^>]* -->\n).*?(<!-- end -->)', r'\1\2', t, flags=re.S); before = outside(text)
    for k, body in new.items():
        text, n = re.subn(rf'(<!-- {k} -->\n).*?(<!-- end -->)', lambda m: m[1] + body + '\n' + m[2], text, flags=re.S)
        if n != 1: raise ValueError(f'{n} markers for {k}')
    if outside(text) != before: raise ValueError('text outside the tables changed')
    return text


def write(o): DOC.write_text(fill(DOC.read_text(), tables(o)))


def show(o):
    for k, x in tables(o).items(): print(f'\n== {k}\n{x}')
    print(json.dumps({k: o[k] for k in ('hour_value', 'arm_value', 'own_reasons', 'closed', 'common', 'repeat', 'noise_limit_mA')}, indent=1)); print({k: (v['robot']['lowest_average'], round(v['robot']['regret_of_lowest_average']), round(v['robot']['right_share'], 3)) for k, v in o.items() if isinstance(v, dict) and 'robot' in v and 'lowest_average' in v['robot']}); print({c: o['main'][c]['lowest_average'] for c in o['main']})
    print({g: {x: (o['push'][g][x]['robot']['lowest_average'], o['push'][g][x]['finger']['lowest_average']) for x in o['push'][g]} for g in o['push']}); print('control', o['resolve']['nothing (control)'])


if __name__ == '__main__': (write if 'write' in sys.argv else show)(json.loads((M.HERE / 'results.json').read_text()))
