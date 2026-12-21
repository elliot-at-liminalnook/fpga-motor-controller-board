"""Validate the small source indices. Keep other people's documents local.

Missing or changed local bytes are a distinct result from price or product
claims reviewed on a live page. No network or download on ordinary runs.
"""
import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile
from urllib.parse import urlsplit

from .records import ROOT, check, canonical, compare, digest, EVIDENCE

CACHED = ROOT/'docs/datasheets/rev-e'
REFERENCE = ROOT/'reve/reference'


def entries(group):
    check(re.fullmatch('[a-z][a-z0-9_]*', group), 'invalid source group')
    path = REFERENCE/(group+'.tsv')
    items = {}
    with path.open() as f:
        for row in csv.DictReader(f, delimiter='\t'):
            check(set(row) == {'id', 'type', 'url', 'locator'} and all(row.values()),
                  f'incomplete source in {path}')
            key = row['id']
            url = urlsplit(row['url'])
            check(re.fullmatch('[a-z][a-z0-9_]*', key) and key not in items,
                  f'duplicate or invalid {key}')
            check(row['type'] in {'html', 'txt', 'pdf', 'png', 'web', 'data'} and
                  url.scheme == 'https' and url.hostname and '.' in url.hostname and
                  url.netloc == url.hostname and len(row['locator']) >= 8, f'check {key}')
            items[key] = row
    check(items, path)
    return items


def validate(path, kind):
    check(path.is_file() and not path.is_symlink()
          and 32 < path.stat().st_size <= 50000000, f'missing or invalid {path}')
    with path.open('rb') as f:
        head = f.read(4096)
    if kind == 'pdf':
        check(head.startswith(b'%PDF-'), f'expected PDF {path.name}')
    elif kind == 'png':
        check(head.startswith(b'\x89PNG\r\n\x1a\n'), f'expected PNG {path.name}')
    elif kind == 'html':
        check(b'<html' in head.lower() and b'cf-chl-' not in head.lower()
              and b'Access Denied' not in head, f'expected public page {path.name}')
    elif kind == 'txt':
        check(b'<html' not in head.lower(), f'expected text {path.name}')
    return digest(path)


def fetch(row, path):
    # The curator must review the public URL first. No cookie jar or redirects.
    CACHED.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=CACHED) as tmp:
        sp.run(['curl', '-q', '-fsS', '--proto', '=https', '--max-time', '80',
                '--max-filesize', '50000000', row['url']], stdout=tmp, check=True)
        validate(Path(tmp.name), row['type'])
        path.hardlink_to(tmp.name)


def verify(group, local=False, acquire=False, record=None):
    items = entries(group)
    file = EVIDENCE/(group+'-sources.json')
    if record:
        observed = date.fromisoformat(record).isoformat()
        data = dict(observed_utc=observed, sources={})
    else:
        data = json.loads(file.read_text())
        date.fromisoformat(data['observed_utc'])
        check(set(items) == set(data['sources']), 'source IDs changed')
    checked = []
    for key, row in items.items():
        path = CACHED/(key+'.'+row['type'])
        if not record:
            pinned = data['sources'][key]
            check(row == {k:pinned[k] for k in row}, f'changed {key} metadata')
            token = pinned['sha256']
            check((token is None if row['type'] == 'web'
                   else re.fullmatch('[a-f0-9]{64}', token)), f'changed {key} digest')
        if row['type'] != 'web' and (record or acquire or local):
            if not path.exists() and acquire:
                fetch(row, path)
            sha = validate(path, row['type'])
            checked.append(key)
            if not record:
                check(token == sha, f'{key} changed. Inspect the source and its engineering use.')
        else:
            sha = None
        if record:
            data['sources'][key] = {**row, 'sha256': sha}
    if record:
        compare(file, canonical(data), True)
    missing = [k for k in items if k not in checked]
    print(group, len(items), 'metadata rows,', len(checked), 'local byte checks,',
          len(missing), 'documents skipped', *(missing if local or record or acquire else []))
    return data


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('group')
    ap.add_argument('--record', metavar='YYYY-MM-DD', help='date the sources were reviewed in UTC')
    ap.add_argument('--local', action='store_true', help='require and compare all pinned files')
    ap.add_argument('--fetch', action='store_true', help='retrieve missing listed files over HTTPS')
    args = ap.parse_args()
    verify(args.group, args.local, args.fetch, args.record)
