"""Single isolated MCY job. A crash or tool error is never a detected change."""
from pathlib import Path
import csv
import os
import subprocess as sp
import shutil

ROOT=Path('/work')


def command(args,log):
    with (ROOT/log).open('w') as out:sp.run(args,stdout=out,stderr=sp.STDOUT,timeout=140,check=True)


def trial(n):
    job=sp.run(['/work/model/Vrepeat_clock',str(n)],text=True,capture_output=True,timeout=8)
    if not job.stderr and job.returncode==0 and job.stdout=='pass\n':return 'SURVIVED',''
    if job.returncode==42 and not job.stdout and len(job.stderr.splitlines())==1:
        key,what=job.stderr.strip().split(' ',1)
        if key in ('NORMAL','HAZARD','BOUNDARY'):return key,what
    raise ValueError(f'Unexpected return {n}: {job.returncode} {job.stdout[:80]} {job.stderr[:160]}')


ids=list(map(int,os.environ['MUTATIONS'].split()))
lines=Path('input.txt').read_text().splitlines()
changes=(ROOT/'database/mutations.txt').read_text().splitlines()
if sorted(ids)!=list(range(1,257)) or len(set(changes))!=len(changes) or len(changes)!=256:
    raise ValueError('Unexpected mutation population')
for j,(line,ident) in enumerate(zip(lines,ids,strict=True),1):
    if line!=str(j)+' '+changes[ident-1]:raise ValueError('Selector order')
command(['bash','/tool/scripts/create_mutated.sh','--ctrl','--ctrl-width','10','--output','selected.v'],'build.log')
shutil.copyfile('selected.v',ROOT/'selected.v')
shutil.copyfile('mutate.ys',ROOT/'mutate.ys')
command(['yosys','-Q','-p','read_verilog /work/selected.v; hierarchy -check -top repeat_clock; '
        'proc; techmap; opt_clean; splitnets; check -assert; scc -expect 0; write_verilog -noattr /work/bits.v'],
        'structure.log')
command(['verilator','--cc','--exe','--build','--top-module','repeat_clock','-j','1',
         '--Mdir','/work/model','/work/bits.v','/work/drive.cpp'],'verilate.log')
if trial(0)!=('SURVIVED',''):raise ValueError('Unselected control')
with (ROOT/'grade.csv').open('w',newline='') as stream,Path('output.txt').open('w') as output:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['id','selector','status','first_difference','operation'])
    for select,ident in enumerate(ids,1):
        result,why=trial(select)
        code=changes[ident-1]
        if code=='mutate -mode none':
            if result!='SURVIVED':raise ValueError('Control failed')
            result='ORIGINAL'
        w.writerow([ident,select,result,why,code])
        print(select,result,file=output)
        stream.flush()
