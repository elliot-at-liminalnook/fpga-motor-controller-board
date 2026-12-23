"""Recount the headline results in README.md from the recorded trials.

Run from anywhere: python3 site/check_claims.py
Needs only Python 3.9 or later. Exits 1 if a published number no longer matches.

This applies the published rules to stored measurements. It doesn't rerun the
simulations or show how a real hand would behave.
"""
import csv, gzip, io, json, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRIP = ROOT / 'site/public/data/controller-results.zip'
SLIP = ROOT / 'revd/evidence/market_gears.jsonl.gz'
EARLIER = ROOT / 'revc/force/affordable/evidence/joint/slides.jsonl'


def grip(rows, score):
    """Simulated hands that passed both a +1 and a -1 gram-force change.

    "step" is the stored verdict on the change itself. "complete" also needs the
    total force to stay on target. This recounts verdicts; it can't recheck them.
    """
    pairs = {}
    for r in rows:
        if abs(float(r['command_gf'])) == 1:
            pairs.setdefault((r['seed'], r['index']), []).append(r[score] == '1')
    return sum(len(v) == 2 and all(v) for v in pairs.values()), len(pairs)


def caught(t):
    """The rules for a catch, applied to one slip trial's measurements."""
    return bool(t.get('moved') and t['detected'] and not t['false'] and t['control_valid'] and not t['trip']
                and t['recovered']            # settled a quarter of a second after the slide began
                and t['slide_mm'] <= 2        # slid no more than 2 mm
                and t['peak_N'] <= 7.5        # squeezed no harder than 7.5 N on each side
                and t['travel_mm'] <= 8       # stayed within the fingers' travel
                and t['held_min_mm'] >= 18)   # stayed off the table


def slip(trials):
    """Lifted, tried, caught and sliding objects for the 100:1 gripper (named "robust" in the records).

    Slides count only objects the gripper had lifted. The write-up counts 32 slides,
    which includes 10 objects that had already failed the lift. Fixed 2026-12-23.
    """
    jobs = [t['jobs'] for t in trials if t['design'] == 'robust']
    held = [j['7'] for j in jobs if j['6']['success']]
    return len(held), len(jobs), sum(map(caught, held)), sum(t.get('moved', 0) for t in held)


def earlier(trials):
    """Slides an earlier design noticed, fully recovered and faced."""
    full = [t for t in trials if t['alarm'] and t['slide_mm'] <= 2 and t['travel_mm'] <= 8
            and t['peak_N'] <= 7.5 and t['height_mm'] >= 18 and t['speed_mm_s'] < 1]
    return sum(t['alarm'] for t in trials), len(full), len(trials)


def load():
    with zipfile.ZipFile(GRIP) as z:
        rows = list(csv.DictReader(io.StringIO(z.read('grip.csv').decode())))
    with gzip.open(SLIP, 'rt') as f:
        gears = [json.loads(line) for line in f]
    return rows, gears, [json.loads(line) for line in EARLIER.read_text().splitlines()]


def report(rows, gears, slides):
    lifted, tried, saved, slid = slip(gears)
    noticed, full, faced = earlier(slides)
    return [
        ('Simulated hands that changed a strong grip by 1 gram-force', grip(rows, 'step'), (24, 24)),
        ('Hands that also kept their total force on target', grip(rows, 'complete'), (19, 24)),
        ('Objects a low-cost gripper lifted', (lifted, tried), (110, 120)),
        ('Lifted objects that then slid, and were caught', (saved, slid), (3, 22)),
        ('Slides an earlier design noticed', (noticed, faced), (40, 46)),
        ('Slides that design fully recovered', (full, faced), (0, 46)),
    ]


def main():
    ok = True
    for name, found, published in report(*load()):
        match = found == published
        ok &= match
        print(f'{found[0]:>4} of {found[1]:<4} {name}' + ('' if match else f'  MISMATCH: published {published[0]} of {published[1]}'))
    print('\nThe recorded trials match the published numbers.' if ok else '\nSome published numbers do not match the recorded trials.')
    print('These are simulations. Nothing here has been tested on real hardware.')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
