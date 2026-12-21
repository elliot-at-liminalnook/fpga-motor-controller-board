"""Run selected historical software regressions in a private copy of checkpoint D.

The verified tools and held B archive are inputs. No fetching, export, flash,
schematic, layout or physical tests. Command failures always fail the run.
"""
import argparse
import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import time

from ..baseline import ROOT, BASE, verify
from . import toolchain
from revc.held import ARCHIVE

ARM = frozenset(('revc.m4run', 'revc.m4drive', 'revc.aperture', 'revc.m4zero',
                 'revc.flight', 'revc.alignment'))
GROUPS = {
    'reference': (
        'revc.commercial', 'revc.catalog_motor', 'revc.actuator',
        'revc.native motor', 'revc.native charge', 'revc.native bridge',
        'revc.native permission', 'revc.model', 'revc.baseline', 'revc.partner_check',
        'revc.integrated', 'revc.m4run', 'revc.m4drive', 'revc.aperture',
        'revc.m4zero', 'revc.residual', 'revc.command_fit', 'revc.identify', 'revc.commission',
        'revc.messages', 'revc.queue_faults', 'revc.alignment', 'revc.network_clock', 'revc.bus_time',
        'revc.fleet', 'revc.native permit', 'revc.synchrony', 'revc.flight',
        'revc.junction', 'revc.coast_spice', 'revc.reject', 'revc.stall',
        'revc.guard', 'revc.formal_run guard', 'revc.harness', 'revc.grants',
        'revc.support', 'revc.fall', 'revc.island', 'revc.sharing', 'revc.work_mix',
        'revc.winding_cycle', 'revc.cycle_mean',
        'revd.audit', 'revd.market.screen', 'revd.market.trials --summary',
        'revd.market.gears --summary', 'revd.market.length --summary', 'revd.market.resilience',
    ),
    'motion': (
        'revc.dyno', 'revc.shortlist', 'revc.force.probes', 'revc.force.settling',
        'revc.force.reference', 'revc.force.friction', 'revc.routed_arm',
        'revc.approach', 'revc.progress', 'revc.arm_loss', 'revc.command_fit',
    ),
}
INPUTS = (ARCHIVE.relative_to(ROOT), Path('revc/out/architecture-pkg'),
          *(Path('board/rev-b/out/independent') / name
            for name in ['packages', 'src/sby', 'src/motulator', 'src/Xyce',
                         'provenance/nix', 'nix/store']))


def stamp():
    return datetime.datetime.now(datetime.UTC).isoformat(timespec='seconds')


def stage(folder):
    # Everything executed comes from a named revision and its verified dependencies.
    with sp.Popen(['git', 'archive', BASE], cwd=ROOT, stdout=sp.PIPE) as producer:
        sp.run(['tar', '-xf', '-', '--no-same-owner'], stdin=producer.stdout, cwd=folder,
               check=True)
        if producer.wait():
            raise RuntimeError('git archive failed')
    for name in INPUTS:
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if (ROOT/name).is_symlink() or target.exists():
            raise ValueError(name)
        sp.run(['cp', '-a', '--reflink=auto', ROOT/name, target], check=True)


def run(group):
    verify()
    libraries = toolchain.prepare()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               MKL_NUM_THREADS='1', MPLBACKEND='Agg', PYTHONDONTWRITEBYTECODE='1')
    out = ROOT / 'reve/out'
    out.mkdir(exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix='past-'+group+'-', dir=out))
    print('Logging to', run_dir.relative_to(ROOT), flush=True)
    results = []
    with tempfile.TemporaryDirectory(prefix='src-', dir=run_dir) as work:
        stage(Path(work))
        arm = toolchain.wrapper(work, libraries)
        for i, name in enumerate(GROUPS[group], 1):
            start = stamp()
            then = time.monotonic()
            print(f'{start} {i}/{len(GROUPS[group])} {name}', flush=True)
            path = run_dir / f'{i:02}.txt'
            with path.open('wb') as log:
                prefix = arm if group == 'motion' or name in ARM else []
                p = sp.run([*prefix, sys.executable, '-B', '-m', *name.split()], cwd=work,
                           env=env, stdout=log, stderr=sp.STDOUT)
            body = path.read_bytes()
            row = dict(command=name, utc=start, seconds=round(time.monotonic()-then, 2),
                       status=p.returncode, log_sha256=sha256(body).hexdigest())
            results.append(row)
            (run_dir/'results.json').write_text(json.dumps(dict(base=BASE, group=group,
                results=results), indent=2)+'\n')
            print('rc', row['status'], row['seconds'], 's', flush=True)
            if p.returncode:
                print(body[-680:].decode(errors='replace'), flush=True)
    verify()
    if any(row['status'] for row in results):
        sys.exit('Failed prior regressions. Review logs.')
    print(f'{len(results)} archived outcomes reproduced in {group}.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('group', choices=GROUPS)
    run(ap.parse_args().group)
