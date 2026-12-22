"""Read committed Revision E files at one fixed commit. Read-only git, never the working tree. SPDX-License-Identifier: MIT"""
import csv, gzip, io, json, subprocess
from functools import lru_cache
from pathlib import Path
NEW = '173ec1f66fd700e1ae16ae53c46ef8adc9e7aa80'          # newest commit at the start of this study, 2026-12-22 09:37:45 UTC
OLD = '0058b8ec1c68fe114283521ef4935cce0ad97ad7'          # where studies/revenew stopped
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
def git(*a): return subprocess.run(['git', '-C', str(ROOT), *a], check=True, capture_output=True).stdout
@lru_cache(None)
def raw(path, at=NEW): return git('show', f'{at}:{path}')
def text(path):
    d = raw(path); return (gzip.decompress(d) if path.endswith('.gz') else d).decode()
@lru_cache(None)
def table(name):
    """Rows of reve/evidence/NAME.csv, or of its .gz."""
    try: t = text(f'reve/evidence/{name}.csv')
    except subprocess.CalledProcessError: t = text(f'reve/evidence/{name}.csv.gz')
    return list(csv.DictReader(io.StringIO(t)))
def receipt(name): return json.loads(text(f'reve/evidence/{name}.json'))
def num(r, k):
    try: return float(r[k])
    except (ValueError, KeyError): return None
def pick(rows, **k): return [r for r in rows if all(r[a] == str(b) for a, b in k.items())]
def commits(): return [x.split('\t') for x in git('log', '--reverse', '--format=%h%x09%cI%x09%s', f'{OLD}..{NEW}').decode().splitlines()]
