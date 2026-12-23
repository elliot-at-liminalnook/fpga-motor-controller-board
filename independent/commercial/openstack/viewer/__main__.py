"""From the repository root, each behind independent/commercial/bin/light:

    python3 -B -m independent.commercial.openstack.viewer page                              the gallery page again from the stored recordings, a second
    ... viewer one 'gear slips' [--job lower] [--at 0.75] --out FILE.html                   film one fault on the nominal machine and write its page, about 10 s
    ... viewer film [NAME ...]                                                             film the gallery again, about 6 s a run
    ... viewer neighbours 'stop board loses power' 0 8                                    the same fault on machines 0 to 7, for the line that says how usual film 11 is, about 5 s a machine
    ... viewer list                                                                       faults and jobs that can be filmed
    ... viewer play REC.json.gz [...] --out FILE.html                                      a page from any recordings
    ... viewer table DATA.csv --kind measurement --source 'WHAT, WITH WHAT, WHEN' --hand 0.4 --title 'First bench day' --out FILE.html
                                                                                          a page from a table, for example of a real drive. --hand once per joint, --joined for a leg.
                                                                                          The page shows the --source text to everybody: no private name in a public file
    ... viewer board MEMORY.npz --kind simulation --source '...' --hand 0.4 --out FILE.html    a page from the stop board's memory (joint/recorder.py)

SPDX-License-Identifier: MIT"""
import argparse, csv, sys, zipfile
from pathlib import Path
from . import form, page
HERE = Path(__file__).resolve().parent


def main(argv=None):
    p = argparse.ArgumentParser(prog='viewer', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='do', required=True); s.add_parser('page'); s.add_parser('list'); a = s.add_parser('neighbours'); a.add_argument('case'); a.add_argument('first', type=int); a.add_argument('end', type=int); a = s.add_parser('film'); a.add_argument('names', nargs='*')
    a = s.add_parser('one'); a.add_argument('fault'); a.add_argument('--job', default='lower'); a.add_argument('--at', type=float, default=.75); a.add_argument('--out', required=True)
    a = s.add_parser('play'); a.add_argument('files', nargs='+'); a.add_argument('--out', required=True)
    for n in ('table', 'board'): a = s.add_parser(n); a.add_argument('file'); a.add_argument('--kind', choices=('simulation', 'measurement'), required=True); a.add_argument('--source', required=True, help='what was recorded, with what and when. Everybody who opens the page can read it'); a.add_argument('--hand', type=float, action='append', required=True, help='length of each arm, m'); a.add_argument('--title', default=None); a.add_argument('--joined', action='store_true'); a.add_argument('--out', required=True)
    o = p.parse_args(argv)
    if o.do == 'list':
        from ...joint.cases import CASES, JOBS
        print('faults:', *CASES, 'none', sep='\n  '); print('jobs:', *JOBS, sep='\n  '); return 0
    if o.do == 'neighbours':
        from . import film
        print(*film.neighbours(o.case, slice(o.first, o.end)), sep='\n'); return 0
    if o.do == 'film':
        from . import gallery
        for n in o.names or gallery.RUNS: f, r, _ = gallery.make(n); print(f.name, r['runs'][0]['end'])
        return 0
    if o.do == 'page': out = page.write(sorted((HERE / 'recordings').glob('*.json.gz')), HERE / 'gallery.html')
    elif o.do == 'play': out = page.write(o.files, o.out)
    else:
        if o.do == 'one':
            from ...joint.cases import CASES, JOBS
            from . import film
            if o.fault != 'none' and o.fault not in CASES or o.job not in JOBS: print('Unknown fault or job. `viewer list` shows them.', file=sys.stderr); return 2
            case = None if o.fault == 'none' else o.fault; r, _ = film.nominal('one', case, o.job, o.at, title=o.fault[0].upper() + o.fault[1:] if case else 'A planned stop', look=f'Job: {o.job}. Nominal machine.')
        else:
            from . import bring
            title = o.title or Path(o.file).name
            try: r = bring.table(o.file, 'table', title, o.kind, o.hand, source=o.source.strip(), joined=o.joined) if o.do == 'table' else bring.board(o.file, 'board', title, o.kind, o.hand, source=o.source.strip())
            except (ValueError, OSError, KeyError, csv.Error, zipfile.BadZipFile) as e: print(f'No page written. {Path(o.file).name}: {e.strerror if isinstance(e, OSError) and e.strerror else e}', file=sys.stderr); return 2
        out = Path(o.out); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page.html([form.dumps(r)]))
    print(out, f'{out.stat().st_size / 1e6:.2f} MB. Open it in a browser.'); return 0


if __name__ == '__main__': sys.exit(main())
