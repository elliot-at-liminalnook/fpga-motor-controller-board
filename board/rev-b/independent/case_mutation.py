"""Run MCY against the full-width Revision B loaded-axis support guard."""
from collections import Counter
import csv
from pathlib import Path
import shutil
import sqlite3
from arch_runtime import inputs as deps,mounts,environment
from provenance import HERE,DESIGN
from isolate import launch
from mutation.equivalence import validate as validate_proof

RTL=DESIGN.parents[1]/'revb/rtl'
LOCK=HERE/'mutation-packages.txt'
FIX=HERE/'mutation'
PRIMARY=(RTL/'support_guard.sv',RTL/'support_test.cpp',RTL/'support_edges.hpp')
METHOD=('MCY, seed 918273. Verilate one Yosys design with controlled mutations. '
        'Run the original full-width support simulation before the new boundary checks. '
        'Only assertion failures count as detections. Separately prove surviving selectors '
        'equivalent to the original RTL after reset by Yosys induction. This covers only the '
        'support guard in a synchronous two-state model, not the rest of the FPGA or board.')


def inputs():
    return [*deps(LOCK),*PRIMARY,FIX/'config.mcy',FIX/'score.py',FIX/'equivalence.py']


def adapt(source):
    """Only select the mutant and distinguish assertion hits from simulator errors."""
    marker='Vsupport_guard g;'
    main='int main(){'
    extra='  support_edges();'
    for k in [marker,main,extra]:
        if source.count(k)!=1:
            raise ValueError('Support bench changed. Review the MCY observation points.')
    reporting=r'''
#include <cstdlib>
static const char *subset="EXISTING";
#undef assert
#define assert(check) do { if(!(check)){ \
  std::cerr<<subset<<" "<<__FILE__<<":"<<__LINE__<<" "<<#check<<"\n"; \
  std::exit(42); \
} } while(false)
'''
    return (source.replace(marker,marker+reporting)
            .replace(main,'int main(int argc,char **argv){\n'
                       '  if(argc!=2) return 3;\n  g.mutsel=std::atoi(argv[1]);')
            .replace(extra,'  subset="NEW";\n'+extra))


def check(rows,original):
    if (len(rows)!=len(original) or len(original)!=256 or
            {int(r['id']) for r in rows}!=set(range(1,257)) or
            {int(r['selector']) for r in rows}!=set(range(1,257)) or
            original.count('mutate -mode none')!=1 or len(set(original))!=256):
        raise ValueError('Require 255 distinct mutations and one control')
    numbers=Counter()
    modes=Counter()
    survivors=[]
    for r in rows:
        name=r['mutation']
        state=r['status']
        if name!=original[int(r['id'])-1]:
            raise ValueError('Lost MCY mutation identity')
        if (state not in ('ORIGINAL','EXISTING','NEW','SURVIVED') or
               (state=='ORIGINAL')!=(name=='mutate -mode none') or
               bool(r['assertion'])!=(state in ('EXISTING','NEW'))):
            raise ValueError('Bad classification')
        if state!='ORIGINAL':
            if not name.startswith('mutate -mode ') or ' -module support_guard ' not in name:
                raise ValueError('Unexpected design or mode')
            modes[name.split()[2]]+=1
        if state=='SURVIVED':
            survivors.append(int(r['id']))
        numbers[state]+=1
    if set(modes)!={'inv','const0','const1','cnot0','cnot1'}:
        raise ValueError('Check mutation spectrum')
    return dict(numbers),dict(modes),sorted(survivors)


def assess(folder):
    with (folder/'scores.csv').open() as f:
        rows=list(csv.DictReader(f))
    original=(folder/'database/mutations.txt').read_text().splitlines()
    count,modes,left=check(rows,original)
    before=count.get('EXISTING',0)
    extra=count.get('NEW',0)
    total=before+extra
    allowed,negative=validate_proof(folder)
    original_control,=[int(r['selector']) for r in rows if r['status']=='ORIGINAL']
    if sorted(int(r['selector']) for r in rows if int(r['id']) in left)!=sorted(set(allowed)-{0,original_control}):
        raise ValueError('Not all survivors were proved')
    old=100.*before/255.
    new=100.*total/255.
    return [dict(name='Controls',status='pass',detail='No mutation selected and MCY original each passed both tests. '
                    '255 distinct injected changes in the support guard. No simulator crash counted.',modes=modes),
            dict(name='Detection',status='pass' if total+len(left)==255 else 'disagreement',
                 detail=f'Original assertions detect {before}/255 ({old:.1f}%). New tests catch {extra} more. '
                   f'Combined {total}/255 ({new:.1f}%). Raw denominator includes all {len(left)} survivors. '
                   'Only the separate proof below disposes of those.',counts=count,survivors=left),
            dict(name='Output equivalence',status='pass',
                 detail=f'{len(left)} surviving changes and both controls have the same outputs after one reset edge. '
                   'Unbounded induction over all Boolean inputs and arbitrary allowed selectors at each clock. '
                   f'The reset fault at selector {negative} gave the required observable counterexample.',
                 selectors=allowed,negative=negative)]


def validate(record):
    path,=[name for name in record['files'] if Path(name).name=='scores.csv']
    folder=(RTL.parents[1]/path).parent
    required={'config.mcy','support_test.cpp','support_edges.hpp','support_guard.sv','mutations.txt',
              'scored.cpp','scores.csv','guard.v','bits.v','structure.log','relation.v','relation.ys','relation.log','mutate.ys','compile.log','versions.txt','summary.log'}
    if not required<={Path(q).name for q in record['files']}:
        raise ValueError('Incomplete MCY evidence')
    if record['cases']!=assess(folder):
        raise ValueError('Mutation summaries changed')


def run(job):
    work=job.work
    for p in [*PRIMARY,FIX/'config.mcy']:
        shutil.copyfile(p,work/p.name)
    (work/'scored.cpp').write_text(adapt((RTL/'support_test.cpp').read_text()))
    with mounts(LOCK) as packages:
        env=environment()
        env['VERILATOR_ROOT']='/packages/usr/share/verilator'
        args=['bash','-euc','''ulimit -c 0
(yosys -V; verilator --version; g++ --version|head -1; python3 -B -c "import click;print(click.__file__)") > versions.txt
python3 -B /tool/mcy.py init
python3 -B /tool/mcy.py run -j 1 -v
python3 -B /tool/mcy.py status > summary.log
python3 -B /adapter/mutation/equivalence.py
''']
        try:
            launch(job.tool,args,work,mounts=packages,env=env,directory='/work',
                   run_python=False,output=job.log,timeout=1000)
        finally:
            job.retain(*sorted(p for p in work.iterdir() if p.is_file()),
                       *sorted(p for p in (work/'database').glob('*') if p.suffix in ('.txt','.il','.ys','.log')))
    job.data['backends']=(work/'versions.txt').read_text().splitlines()
    with (work/'scores.csv').open() as f:
        scores=sorted((int(r['id']),r['status']) for r in csv.DictReader(f))
    db=sqlite3.connect((work/'database/db.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        if scores!=sorted(db.execute("SELECT mutation_id, result FROM results WHERE test='guard'")):
            raise ValueError('MCY and assertion log disagree')
        if scores!=sorted(db.execute("SELECT mutation_id, tag FROM tags")) or list(db.execute("SELECT * FROM queue")):
            raise ValueError('MCY results incomplete or incorrectly tagged')
    finally:
        db.close()
    for item in assess(work):
        job.case(**item)
