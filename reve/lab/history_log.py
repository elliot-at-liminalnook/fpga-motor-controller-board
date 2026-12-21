"""Offline verification of the historical replay log. Clock times describe that run only."""
import argparse
import datetime
import json
from pathlib import Path
import re

from .history import BASE, GROUPS
from .records import check, compare, canonical, digest, EVIDENCE

FILE = EVIDENCE / 'past.json'
MISSING = {'revc.m4run','revc.m4drive','revc.aperture','revc.m4zero','revc.flight',
           'revc.coast_spice','revc.network_clock'}


def validate(log, folder=None):
    fields = {'command','utc','seconds','status','log_sha256'}
    for name, group in zip(('environment','reference','motion'),
                            ('reference','reference','motion'),strict=True):
        d = log[name]
        check(d['base']==BASE and group==d['group'], 'wrong source tree')
        expected=GROUPS[group]
        if name=='environment':
            expected=tuple(x for x in expected if x!='revc.alignment')
        observed=d['results']
        check(tuple(x['command'] for x in observed)==expected, 'command set')
        for i,x in enumerate(observed,1):
            check(x.keys()==fields and 0<=x['seconds']<6200 and
                  datetime.datetime.fromisoformat(x['utc']).utcoffset()==datetime.timedelta(0)
                  and re.fullmatch('[a-f0-9]{64}',x['log_sha256']), 'receipt data')
            check(x['status']==int(name=='environment' and x['command'] in MISSING),
                  f'unexpected status {name} {i}')
            if folder is not None:
                check(x['log_sha256']==digest(folder[name]/f'{i:02}.txt'), 'run log changed')
    latest=log['reference']['results']+log['motion']['results']
    print(len(latest),'calls,',len({x['command'] for x in latest}),'distinct commands,',
          round(sum(x['seconds'] for x in latest)/60,1),'minutes,',
          len(MISSING),'initial execution failures recovered.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--logs',nargs=3,type=Path,metavar=('INITIAL','REFERENCE','MOTION'))
    ap.add_argument('--record',action='store_true')
    args=ap.parse_args()
    if args.logs:
        folders=dict(zip(('environment','reference','motion'),args.logs,strict=True))
        data={k:json.loads((p/'results.json').read_bytes()) for k,p in folders.items()}
        validate(data,folders)
        compare(FILE,canonical(data),args.record)
    else:
        check(not args.record, 'need original logs')
        validate(json.loads(FILE.read_bytes()))
