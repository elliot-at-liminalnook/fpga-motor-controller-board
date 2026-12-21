"""Small, explicit receipts. Recording is a separate opt-in operation."""
import csv
from hashlib import file_digest, sha256
import io
import json
from pathlib import Path
import sys

from ..baseline import ROOT, BASE

EVIDENCE = ROOT/'reve/evidence'
OUT = ROOT/'reve/out'
DOCS = ROOT/'docs/rev-e'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with Path(path).open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def manifest(paths):
    return {str(p.relative_to(ROOT)): digest(p)
            for p in sorted({(ROOT/p).resolve(strict=True) for p in paths})}


def canonical(data):
    return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)+'\n'


def csv_text(rows):
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
    w.writeheader()
    for row in rows:
        check(row.keys() == rows[0].keys(), 'row columns changed')
        w.writerow(row)
    return f.getvalue()


def compare(path, data, record=False):
    """Never write into a prior study or partially refresh tracked tables on test."""
    path = Path(path).resolve()
    check(path.is_relative_to(EVIDENCE) or path.is_relative_to(DOCS), path)
    body = data if isinstance(data, bytes) else data.encode('utf-8')
    if record:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    elif not path.exists() or path.read_bytes() != body:
        raise ValueError(f'Missing or changed {path.name}, new SHA256 {sha256(body).hexdigest()}')
    return sha256(body).hexdigest()


def receipt(name, inputs, summary, record=False, outputs=()):
    data = dict(baseline=BASE, inputs=manifest([*inputs, __file__]),
                outputs=manifest(outputs), python=sys.version.split()[0], results=summary)
    return compare(EVIDENCE/(name+'.json'), canonical(data), record)
