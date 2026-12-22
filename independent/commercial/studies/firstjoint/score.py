"""Compares a bench recording with a prediction that may no longer change. SPDX-License-Identifier: MIT

  bin/light python3 -B -m studies.firstjoint.score check SHA256                 is predictions.json still the one that was written down?
  bin/light python3 -B -m studies.firstjoint.score judge BENCH.json SHA256 [NARROW.json NARROW_SHA256]

BENCH.json: made_utc, made_by ('hardware' or anything else), joint, unit_id, sources {name: {file, sha256, made_utc}}, values {name: [value, low, high]}.
The hash is typed in from paper or from FIRSTJOINT.md, not read from the file it protects. It is a checksum: it shows a change, not WHEN the prediction was made.
Dates are typed by hand and believed. Only a copy of the hash kept by someone else, or a commit, proves the order."""
import datetime, hashlib, json, sys
from pathlib import Path
from . import predict as P
HERE = Path(__file__).resolve().parent


class Refused(Exception): "This comparison would prove nothing."


def blind(sha=None, path=HERE / 'predictions.json'):
    d = json.loads(Path(path).read_text())
    if P.digest(d) != d.get('sha256'): raise Refused('the prediction file was edited after it was made')
    if sha is not None and d['sha256'] != sha: raise Refused('this is another prediction than the one written down')
    return d


def when(t):
    x = datetime.datetime.fromisoformat(t.replace('Z', '+00:00'))
    if x.tzinfo is None: raise Refused(f'{t}: say which time zone')
    return x


def mark(v, lo, hi):
    """v: [value, low, high] with the instrument's own range. Fail and pass only when the whole range agrees."""
    if not v[1] <= v[0] <= v[2]: raise Refused(f'{v}: write value, low, high')
    return 'inside' if lo <= v[1] and v[2] <= hi else 'OUTSIDE' if v[2] < lo or v[1] > hi else 'cannot tell'


def judge(bench, sha, narrow=None, narrow_sha=None, path=HERE / 'predictions.json', root=None, now_files=None):
    pred = blind(sha, path); t = when(bench['made_utc'])
    if t <= when(pred['made_utc']): raise Refused('recorded before the prediction was made')
    if t > datetime.datetime.now(datetime.timezone.utc): raise Refused('recorded in the future: set the clock')
    if bench['joint'] != pred['joint']: raise Refused('another joint than the predicted one: make a new prediction')
    for k in bench['values']:
        s = bench.get('sources', {}).get(k)
        if not s: raise Refused(f'{k}: name the recording it comes from')
        p = Path(root or '.') / s['file']
        if 'made_utc' not in s: raise Refused(f'{k}: give the date and time of its own recording')
        if when(s['made_utc']) <= when(pred['made_utc']): raise Refused(f"{k}: recorded before the prediction was made")
        if when(s['made_utc']) > t: raise Refused(f"{k}: recorded after the file that quotes it, or the clock is wrong")
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != s['sha256']: raise Refused(f"{k}: {s['file']} is missing or changed")
    out = dict(evidence='measurement, one joint' if bench['made_by'] == 'hardware' else f"PRACTICE, not a measurement (made by {bench['made_by']})", blind={}, narrow={}, then=[])
    for k, v in pred['blind'].items():
        if k not in bench['values']: out['blind'][k] = 'not measured'; continue
        out['blind'][k] = m = mark(bench['values'][k], v['low'], v['high'])
        if m == 'OUTSIDE': out['then'].append(f"{k}: {v['outside_means']}. Change: {v['then_change']}")
    if narrow is not None:
        if P.digest(narrow) != narrow['sha256'] or narrow['sha256'] != narrow_sha: raise Refused('the narrow prediction was edited, or is not the one written down')
        if narrow['blind_sha256'] != pred['sha256']: raise Refused('the narrow prediction belongs to another blind one')
        new = {k for k, v in (now_files or P.files()).items() if pred['simulator'].get(k) != v} | set(pred['simulator']) - set(now_files or P.files()); odd = {k for k in pred['simulator'] if narrow['simulator'].get(k) != pred['simulator'][k]}
        if odd: raise Refused(f"the simulator changed between the two predictions: {', '.join(sorted(odd)[:3])}. Make both again, before recording")
        if new: out['then'].append(f"note: the simulator changed since ({', '.join(sorted(new)[:3])}). This score is for the old one")
        late = {k for k in narrow['spans'] if k in bench['values'] and when(bench['sources'][k]['made_utc']) <= when(narrow['made_utc'])}
        if late: raise Refused(f"{', '.join(sorted(late))}: recorded before the narrow prediction")
        for k, s in narrow['spans'].items():
            if k not in bench['values']: out['narrow'][k] = 'not measured'
            elif not s['useful']: out['narrow'][k] = 'cannot tell: the gear was measured too coarsely'
            else:
                out['narrow'][k] = m = mark(bench['values'][k], s['low'], s['high'])
                if m == 'OUTSIDE': out['then'].append(f"{k}: THE SIMULATION IS WRONG HERE. Change: {pred['narrow']['then_change'][k]}")
    n = list(out['narrow'].values()); out['verdict'] = 'SIMULATION WRONG' if 'OUTSIDE' in n else 'INPUTS WRONG' if 'OUTSIDE' in out['blind'].values() else 'SURVIVED on this one joint' if n and all(x == 'inside' for x in n) else 'NOT DECIDED'
    return out


def main(a):
    try:
        if a[:1] == ['check'] and len(a) == 2: blind(a[1]); print('unchanged'); return 0
        if a[:1] == ['judge'] and len(a) in (3, 5):
            n = json.loads(Path(a[3]).read_text()) if len(a) == 5 else None; r = judge(json.loads(Path(a[1]).read_text()), a[2], n, a[4] if n else None, root=Path(a[1]).parent)
            print(f"{r['verdict']}   ({r['evidence']})"); [print(f'  {w:7s}{k:18s}{v}') for w in ('blind', 'narrow') for k, v in r[w].items()]; [print('  ' + x) for x in r['then']]; return 0
    except Refused as e: print(f'REFUSED: {e}'); return 2
    print(__doc__); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
