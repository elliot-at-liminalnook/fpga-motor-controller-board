"""Rebuild the local Revision B checks and held manufacturing review, serially.

Every line in rebuild-steps.json is a Python command, an @secondary check
or one of four named operations below. Never evaluate the lines in a shell.
The board generator is separate. Read the saved editable design as supplied.
"""
import argparse
import ast
import csv
import re
from datetime import datetime,timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
DESIGN=HERE.parent
STEPS=json.loads((HERE/'rebuild-steps.json').read_text())
PCB=DESIGN/'kicad/RevB-H.kicad_pcb'
BEFORE=('e9a251477492f507ddeaa20f3119c6eaa5364455','a226ccad1ae0c361fdc0289e1aace5de5d41a6620c7ce8a4f3ce96b56903e42e')
DRC="""from layout import drc,CAD,BASE
r=drc(CAD/(BASE+'.kicad_pcb'),parity=True)
issues={k:len(r[k]) for k in ('violations','unconnected_items','schematic_parity')}
print('DRC, connections and schematic',issues)
if any(issues.values()): raise ValueError(issues)"""
PY=['python3','-B','-u']


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def reference():
    rev,sha=BEFORE
    path=DESIGN/'out/reference-link'/PCB.name
    if path.exists():
        if digest(path)!=sha:
            raise ValueError('Unexpected reference at '+str(path))
        return
    data=subprocess.check_output(['git','show',rev+':board/rev-b/kicad/'+PCB.name],cwd=DESIGN)
    if hashlib.sha256(data).hexdigest()!=sha:
        raise ValueError('Wrong earlier PCB')
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('xb') as f:
        f.write(data)


def stages(first,last):
    ordered=list(STEPS)
    if ordered.index(first)>ordered.index(last):
        raise ValueError('Start stage follows end stage')
    return ordered[ordered.index(first):ordered.index(last)+1]


def args_for(step,archive):
    if step=='DRC':
        return [*PY,'-c',DRC]
    if step=='LOOPS':
        return ['bash','fields/loop_sequence.sh']
    if step=='ARCHIVE':
        return [*PY,'manufacturing/package.py']
    if step=='REFERENCE':
        return []
    secondary=step.startswith('@')
    args=shlex.split(step[1:] if secondary else step)
    if 'ZIP' in args:
        if not archive:
            raise ValueError('The exact archive is required')
        args[args.index('ZIP')]=str(archive)
    return ['independent/run.sh',*args] if secondary else [*PY,*args]


def archive_path(line):
    prefix='Run the independent comparison on '
    if not line.startswith(prefix):
        raise ValueError('Missing manufacturing ZIP identity')
    result=Path(line[len(prefix):]).resolve()
    if (result.parent!=(DESIGN/'out/manufacturing').resolve() or
            not result.name.startswith('RevB-H-manufacturing-review-HOLD-') or
            not result.name.endswith('-'+digest(result)[:12]+'.zip')):
        raise ValueError('Incorrect archive location, hold or digest')
    return result


DETECTOR='fields/detect_joint.py'
# Solver failures retained on the reviewed e6318867 board. A new board or
# a new failure needs explicit triage before a held export can follow it.
REVIEWED='e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6'
KNOWN={(p+'_loose',c,l) for p in ('p','n') for c in ('cold','late') for l in (4.,12.)}
KNOWN.update([('p_sharp','coupling',4.),('n_normal','study',4.),
              ('n_normal','study',12.),('n_weak','leak',4.)])


def detector_failure(board,text,detail):
    """Accept only completion of the known diagnostic, never its result."""
    if board!=REVIEWED:
        return False
    marker=re.fullmatch(r'RuntimeError: Only ([1-9][0-9]?) of 32 solved, missing (\[.*\])',text.strip().splitlines()[-1] if text.strip() else '')
    if marker is None:
        return False
    failed=ast.literal_eval(marker[2])
    expected={(p+'_'+name,key,l) for p in ('p','n') for name,key in (
            ('normal','study'),('loose','cold'),('loose','late'),('weak','leak'),
            ('sharp','coupling'),('normal_full','study')) for l in (
            (0.,) if name=='normal_full' else (0.,4.,12.))}
    logged=[(a,b,float(c)) for a,b,c in re.findall(r'(?m)^UNRESOLVED (\w+) (\w+) ([.0-9]+)$',text)]
    if not failed or not set(failed)<=KNOWN or failed!=logged:
        return False
    with detail.open() as f:
        rows=list(csv.DictReader(f))
    ok={(v['pulse'],v['case'],float(v['lead_nH'])) for v in rows}
    return (all(v['pcb']==board for v in rows) and len(ok)==len(rows)==int(marker[1])
            and len(failed)+len(rows)==32 and expected-ok==set(failed))


def workflow(names,target,log):
    board=digest(PCB)
    archive=target
    sealed=digest(archive) if archive else None
    secondary=[]
    unresolved=[]
    def record(stage,step,rc,started):
        log.write(json.dumps(dict(stage=stage,step=step,returncode=rc,board_sha256=board,
                       elapsed_s=round(time.monotonic()-started,3),
                       finished=datetime.now(timezone.utc).isoformat(),
                       archive_sha256=sealed))+'\n')
        log.flush()
    for stage in names:
        for step in STEPS[stage]:
            print('Running',stage,step,flush=True)
            start=time.monotonic()
            cmd=args_for(step,archive)
            known=False
            if step=='REFERENCE':
                reference()
                rc=0
            elif step==DETECTOR:
                path=DESIGN/'out/fields/desaturation/joint/coupled.csv'
                before=path.stat().st_mtime_ns if path.is_file() else None
                attempt=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                print(attempt.stdout,end='',flush=True)
                rc=attempt.returncode
                if (rc==1 and path.is_file() and path.stat().st_mtime_ns!=before
                        and detector_failure(board,attempt.stdout,path)):
                    known=True
            elif step=='ARCHIVE':
                with subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True) as child:
                    last=''
                    for line in child.stdout:
                        print(line,end='',flush=True)
                        if line.strip():
                            last=line.strip()
                    rc=child.wait()
                if not rc:
                    archive=archive_path(last)
                    sealed=digest(archive)
            else:
                rc=subprocess.run(cmd).returncode
            if archive and digest(archive)!=sealed:
                record(stage,step,1,start)
                raise ValueError('The held ZIP changed during verification')
            record(stage,step,rc,start)
            if digest(PCB)!=board:
                raise ValueError('The board changed. Repeat affected steps on one revision.')
            if rc:
                if known:
                    print('FAILED. Known detector solve gaps retained. Continuing only for held review.',flush=True)
                    unresolved.append((step,rc))
                elif step.startswith('@'):
                    # Finish the other comparisons and build the held review.
                    # Failure is sticky even when a later summary looks better.
                    secondary.append((step,rc))
                else:
                    raise RuntimeError(f'Primary check failed at {step} ({rc})')
    if archive:
        print('ENGINEERING HOLD',digest(archive),archive)
    if secondary:
        print('Unresolved independent checks. Read out/independent/results/SUMMARY.md',secondary)
    if unresolved:
        print('FAILED primary simulations. No release.',unresolved)
    return int(bool(secondary or unresolved))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--from-stage',choices=STEPS,default=next(iter(STEPS)))
    p.add_argument('--through',choices=STEPS,default='readback')
    p.add_argument('--archive',type=Path,help='Existing held ZIP. Use with --from-stage readback.')
    p.add_argument('--list',action='store_true',help='Show commands without writing or running checks')
    a=p.parse_args()
    names=stages(a.from_stage,a.through)
    if a.list:
        for stage in names:
            print(stage)
            for step in STEPS[stage]:
                print(' ',step)
        return 0
    if not __debug__:
        p.error('Assertions required')
    if (a.from_stage=='readback')!=bool(a.archive):
        p.error('An existing archive is used only for an isolated readback')
    target=a.archive.resolve(strict=True) if a.archive else None
    os.chdir(DESIGN)
    os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    # Lock before extracting the verified local geometry libraries. Preserve
    # that lock across exec and close it automatically in child processes.
    output=DESIGN/'out/qualification'
    output.mkdir(exist_ok=True,parents=True)
    lockfile=output/'run.lock'
    desc=os.environ.pop('REVB_REBUILD_DESCRIPTOR',None)
    if desc is None:
        lock=lockfile.open('a')
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        os.set_inheritable(lock.fileno(),True)
        os.environ['REVB_REBUILD_DESCRIPTOR']=str(lock.fileno())
        os.execvp('bash',['bash','-c','set -e; source geometry_env.sh; exec python3 -B -u qualification/rebuild.py "$@"',
                         'rebuild','--from-stage',a.from_stage,'--through',a.through,
                         *(['--archive',str(target)] if target else [])])
    with os.fdopen(int(desc),'a') as lock:
        os.set_inheritable(lock.fileno(),False)
        if not os.path.samestat(os.fstat(lock.fileno()),lockfile.stat()):
            raise ValueError('Lost the workflow lock')
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        import shapely
        if shapely.__version__!='2.2.0':
            raise ValueError('Check the isolated geometry tools')
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
        with (output/('workflow-'+stamp+'.jsonl')).open('x') as f:
            return workflow(names,target,f)


if __name__=='__main__':
    sys.exit(main())
