"""The tables of USEIT.md from the stored results. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.fresh2.tables            writes them into the page (repository root)"""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/USEIT.md'
WHAT = {'health wire quiet: brake': 'The stop board sees that the health wire is quiet and orders the brake to close', 'drive has gone quiet or reports a fault': 'A slower check finds that the drive no longer answers', 'reset': 'The board resets the drive', 'supply cut': 'The board cuts the supply'}

SAYS = {'stopped': 'STOPPED: a board, the drive or the brake ended the motion', 'finished': 'NOBODY NOTICED: the arm finished its move, so this job hid the fault', 'fell': 'FELL', 'left': 'Left its plan upwards', 'refused': 'Cannot be played, and says so'}


def made():
    w = json.loads((HERE / 'results/watch.json').read_text()); n = json.loads((HERE / 'results/numbers.json').read_text()); c = json.loads((HERE / 'results/clean.json').read_text()); e = json.loads((HERE / 'results/every.json').read_text()); f, p = w['frozen'], w['planned_stop']
    rows = [(0, 'The program freezes. The transistors keep pushing')] + [(ms, WHAT[t]) for ms, t in w['events']] + [(f['push_ended_ms'], 'The guard timer has switched the transistors off. The motor no longer pushes'), (f['brake_grips_ms'], 'The brake grips')]
    ev = '| After the fault | What happens |\n|---:|---|\n' + ''.join(f'| {ms:g} ms | {t} |\n' for ms, t in sorted(rows, key=lambda r: r[0]))
    mid = lambda x: sum(x['swings_mm']) / 2
    st = f"| | Furthest the hand gets, mm | It then swings around, mm |\n|---|---:|---:|\n| Program frozen | **{f['moved_mm']:.0f}** | {mid(f):.0f} |\n| Planned stop from the same moment | {p['moved_mm']:.0f} | {mid(p):.0f} |\n"
    how = [v['ending'] for v in e['faults'].values()]; ev2 = '| What the guide says | Faults |\n|---|---:|\n' + ''.join(f'| {t} | {how.count(k)} |\n' for k, t in SAYS.items() if how.count(k))
    mo = '| Frozen at, s | Furthest the hand gets, mm | Planned stop, mm | Past the end of its plan, mm |\n|---:|---:|---:|---:|\n' + ''.join(f"| {float(t):g} | {v['moved_mm']:.0f} | {v['planned_mm']:.0f} | {v['past_plan_mm']:.0f} |\n" for t, v in sorted(e['moments'].items(), key=lambda q: float(q[0])))
    nu = '| Verdict | Numbers |\n|---|---:|\n' + ''.join(f'| {k.capitalize()} | {v} |\n' for k, v in n['count'].items())
    wr = '| Page | Published | Verdict | Why |\n|---|---|---|---|\n' + ''.join(f"| {r['page'].split('.')[0].capitalize()} | {r['published'].replace('|', '/').replace('**', '')} | {r['verdict'].capitalize()} | {r['remark']} |\n" for r in n['rows'] if r['verdict'] != 'holds')
    br = '| Trouble | Now |\n|---|---|\n' + ''.join(f"| {r['what']} | {r['now']} |\n" for r in c['broke'])
    return dict(broke=br, watch=ev, stop=st, every=ev2, moments=mo, numbers=nu, wrong=wr)


if __name__ == '__main__':
    t = PAGE.read_text()
    for k, v in made().items(): t = re.sub(rf'(<!-- table {k} -->\n).*?(<!-- end -->)', lambda m: m[1] + v + m[2], t, flags=re.S)
    PAGE.write_text(t)
