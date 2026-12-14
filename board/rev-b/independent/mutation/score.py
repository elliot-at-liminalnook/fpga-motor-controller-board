"""Single MCY batch. A covered change requires an explicit assertion hit.

Run the ordinary simulation first, then the extra boundary vectors in the
same process. Crashes, hangs and compiler errors invalidate the whole batch.
"""
import csv
import os
from pathlib import Path
import shutil
import subprocess

ROOT=Path('/work')


def run(cmd,timeout,log):
    with (ROOT/log).open('w') as f:
        subprocess.run(cmd,check=True,timeout=timeout,stdout=f,stderr=subprocess.STDOUT)


def trial(idx):
    r=subprocess.run([str(ROOT/'model'/'Vsupport_guard'),str(idx)],text=True,timeout=12,
                     capture_output=True)
    if r.returncode==0 and r.stdout.startswith('PASS loaded handoff') and not r.stderr:
        return 'SURVIVED',''
    if r.returncode==42 and r.stderr.startswith(('NEW ','EXISTING ')) and not r.stdout:
        category,hit=r.stderr.strip().split(' ',1)
        if '\n' not in hit:
            return category,hit
    raise ValueError(f'Unexpected exit {idx} {r.returncode} {r.stdout[:150]} {r.stderr[:250]}')


def main():
    ids=list(map(int,os.environ['MUTATIONS'].split()))
    lines=Path('input.txt').read_text().splitlines()
    original=(ROOT/'database/mutations.txt').read_text().splitlines()
    if len(ids)!=256 or len(original)!=256 or set(ids)!=set(range(1,257)):
        raise ValueError('Use one complete batch')
    for n,(line,ident) in enumerate(zip(lines,ids,strict=True),1):
        if line!=str(n)+' '+original[ident-1]:
            raise ValueError('MCY mutation order changed')
    shutil.copyfile('input.txt',ROOT/'batch.txt')
    run(['bash','/tool/scripts/create_mutated.sh','--ctrl','--ctrl-width','10',
         '--output','guard.v'],40,'assemble.log')
    for file in ['guard.v','mutate.ys','mutate.log']:
        shutil.copyfile(file,ROOT/file)
    # Mutation selectors can read one bit and conditionally modify a
    # different bit on the same bus. Split the vectors before structural
    # cycle checks and simulation. Reject even one residual logic loop.
    run(['yosys','-Q','-p','read_verilog /work/guard.v; hierarchy -check -top support_guard; '
         'proc; techmap; opt_clean; splitnets; check -assert; scc -expect 0; '
         'write_verilog -noattr /work/bits.v'],40,'structure.log')
    run(['verilator','--cc','--exe','--build','--top-module','support_guard',
         '-j','1','--Mdir','/work/model','/work/bits.v','/work/scored.cpp'],
        160,'compile.log')
    build=(ROOT/'compile.log').read_text()
    if any('%Warning-'+kind in build for kind in ('LATCH','UNOPTFLAT','MULTIDRIVEN')):
        raise ValueError('Review mutated logic before scoring')
    if trial(0)!=('SURVIVED',''):
        raise ValueError('The no-selector control failed')
    with (ROOT/'scores.csv').open('w',newline='') as f,Path('output.txt').open('w') as out:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['id','selector','status','assertion','mutation'])
        for selector,ident in enumerate(ids,1):
            change=original[ident-1]
            category,hit=trial(selector)
            if change=='mutate -mode none':
                if category!='SURVIVED':
                    raise ValueError('The original design failed')
                category='ORIGINAL'
            w.writerow([ident,selector,category,hit,change])
            print(selector,category,file=out)
            f.flush()


if __name__=='__main__':
    main()
