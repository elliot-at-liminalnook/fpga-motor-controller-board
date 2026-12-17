"""One serialized study with deterministic task order. Put the heavy lock outside."""
from __future__ import annotations
from multiprocessing import get_context
from pathlib import Path
import hashlib
import json
import gzip
import time
from revc.force.affordable import integrate as I

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE/'evidence'
OUT = HERE/'out'


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def pack(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'


def check_or_save(path, text, record):
    payload=text.encode()
    compressed=path.suffix=='.gz'
    if record:
        path.parent.mkdir(parents=True,exist_ok=True)
        temp=path.with_suffix(path.suffix+'.tmp')
        temp.write_bytes(gzip.compress(payload,compresslevel=6,mtime=0) if compressed else payload)
        temp.replace(path)
    else:
        stored=path.read_bytes()
        require((gzip.decompress(stored) if compressed else stored)==payload, f'drift in {path}')
    print(path.name,'sha256 uncompressed',hashlib.sha256(payload).hexdigest(),flush=True)


def data(name):
    with gzip.open(EVIDENCE/(name+'.jsonl.gz'),'rt') as f:
        return [json.loads(line) for line in f]


def collect(func, tasks, workers=5, every=16):
    start=time.monotonic()
    result=[]
    with get_context('fork').Pool(workers) as pool:
        for i,chunk in enumerate(pool.imap(func,tasks),1):
            result.extend(chunk)
            if i%every==0:
                print(func.__name__, i, 'elapsed seconds',round(time.monotonic()-start,1),flush=True)
    return result


def evidence(name,rows,record):
    check_or_save(EVIDENCE/(name+'.jsonl.gz'),''.join(map(pack,rows)),record)
