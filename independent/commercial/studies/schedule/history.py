"""How often and how fast open drive makers replaced a board, and what this project's own history shows. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.schedule.history [--verify]      (from independent/commercial; writes history.json)

--verify checks each date against commit history cloned (blob-less) into data/raw/schedule/git. Dates are commit dates, not delivery dates.
"""
from pathlib import Path
import csv, datetime as dt, json, statistics as st, subprocess, sys
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; RAW = ROOT / 'data/raw/schedule/git'; REPO = ROOT.parents[1]
PIN = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
rows = lambda n: list(csv.DictReader((HERE / n).read_text().splitlines()))
day = dt.date.fromisoformat
TODAY, TOO_NEW = day('2026-12-21'), 180                             # a design younger than this many days cannot show a replacement yet


def gaps(revs):
    """Days between consecutive revisions of one board line."""
    out = []
    for a, b in zip(revs, revs[1:]):
        if a['line'] == b['line']: out.append(dict(line=a['line'], frm=a['rev'], to=b['rev'], days=(day(b['date']) - day(a['date'])).days))
    return out


def verify():
    bad = []
    for r in rows('revisions.csv') + [dict(line=x['line'], rev='first', date=x['first_seen'], commit=x['commit'], repo=x['repo']) for x in rows('lines.csv') if x['repo']]:
        d = RAW / r['repo']
        if d.exists():
            got = subprocess.run(['git', '-C', str(d), 'log', '-1', '--format=%cs', r['commit']], capture_output=True, text=True).stdout.strip()
            if got != r['date']: bad.append((r['line'], r['rev'], got))
    return bad


def counted(x):
    """Only first boards old enough to have been replaced. A line with no date rests on its maker's own statement."""
    return x['origin'] in ('new', 'derived') and (not x['first_seen'] or (TODAY - day(x['first_seen'])).days >= TOO_NEW)


def project():
    d = [x for x in subprocess.run(['git', '-C', str(REPO), 'log', PIN, '--format=%as'], capture_output=True, text=True, check=True).stdout.split()]
    return dict(pin=PIN, first=min(d), last=max(d), commits=len(d), days_with_commits=len(set(d)), calendar_days=(day(max(d)) - day(min(d))).days + 1,
                routed_boards=2, routed_boards_held_by_own_review=2, boards_built=0, release_gates=10, release_gates_closed=0, gates_needing_hardware=7,
                note='Gates needing hardware is our reading of VERIFICATION.md V1-V10 at the pin: V1 to V7. V9 (manufacture and compute) is mostly rebuild checks plus a factory acceptance. V8 (recorder) and V10 (reproducibility) are not hardware tests.')


def report():
    g = gaps(rows('revisions.csv')); d = [x['days'] for x in g]; L = [x for x in rows('lines.csv') if counted(x)]; c = lambda f: [sum(x['first_board_respun'] == 'yes' for x in L if f(x)), sum(1 for x in L if f(x))]
    return dict(label='counted by us from public commit history', gaps=g, median_gap_weeks=round(st.median(d) / 7, 1), quartile_gap_weeks=[round(q / 7, 1) for q in st.quantiles(d, n=4)[::2]],
                first_board_respun=dict(all=c(lambda x: 1), new_design=c(lambda x: x['origin'] == 'new'), derived=c(lambda x: x['origin'] == 'derived')),
                not_counted=[x['line'] for x in rows('lines.csv') if not counted(x)],
                moteus_days=dict(first_order_to_first_motor_power=(day('2018-11-20') - day('2018-11-04')).days, first_order_to_r3_firmware=(day('2019-02-23') - day('2018-11-04')).days,
                                 first_order_to_r4_3=(day('2020-02-28') - day('2018-11-04')).days, boards_ordered_by_r4_3=7),
                project=project())


if __name__ == '__main__':
    if '--verify' in sys.argv: print('dates that do not match the clone:', verify())
    r = report(); (HERE / 'history.json').write_text(json.dumps(r, indent=1) + '\n'); print(json.dumps({k: v for k, v in r.items() if k != 'gaps'}, indent=1)); print([x['days'] for x in r['gaps']])
