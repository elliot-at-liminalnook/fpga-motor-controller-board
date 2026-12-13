"""Revision B secondary checks. See README.md. Offline unless explicitly provisioning."""
import argparse
import fcntl
import os
from pathlib import Path
import sys
from evidence import TOOLS, Run, RESULTS, collect, brief, report
from provenance import OUT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names', nargs='*', metavar='CHECK', help=', '.join(TOOLS))
    parser.add_argument('--archive', type=Path, help='actual local manufacturing ZIP')
    parser.add_argument('--report', action='store_true', help='validate existing evidence only')
    parser.add_argument('--summary', action='store_true', help='one line per upstream, no writes')
    args = parser.parse_args()
    keys = args.names or list(TOOLS)
    if not set(keys) <= TOOLS.keys() or len(keys)!=len(set(keys)):
        parser.error('Select check names once from '+', '.join(TOOLS))
    if args.summary:
        for row in collect(args.archive):
            print('SECONDARY', row['tool'], row['status'].upper(), '·',
                  ' / '.join(c['name']+' '+c['status'] for c in row['cases']))
        return 0
    if not __debug__:
        parser.error('Assertions must be enabled')
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'serial.lock').open('a') as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error('Another secondary run is active')
        RESULTS.mkdir(exist_ok=True,parents=True)
        if not args.report:
            for key in keys:
                print('BEGIN',key,flush=True)
                Run(key, args.archive).execute()
        rows = collect(args.archive)
        (RESULTS/'SUMMARY.md').write_text(report(rows))
        if args.report:
            for r in rows:
                if r['key'] in keys:
                    print(brief(r))
        print('Evidence',RESULTS/'SUMMARY.md')
        return 0 if all(r['status']=='pass' for r in rows if r['key'] in keys) else 1


if __name__=='__main__':
    sys.exit(main())
