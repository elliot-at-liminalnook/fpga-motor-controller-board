"""Exercise the actual 96 MHz clock supervisor with controlled MCY defects."""
from collections import Counter
from pathlib import Path
import argparse
import csv
import sqlite3
import sys
import tempfile
from . import upstream as u,mutation_compare
from .held import HERE,WORK,EVIDENCE,need,digest,canonical,data_hash
from .baseline import save,tab

LOCK='mutation-packages.txt'
PIN='ac75d0b50f60e75ad029c18d6d2a4156fed340a74cc756aecee2791cc7347d51'
FILES=['rtl/repeat_clock.sv','mutation/config.mcy','mutation/grade.py','mutation/drive.cpp']
COMMAND="""ulimit -c 0
(yosys -V; verilator --version; g++ --version|head -1) > versions.txt
python3 -B /tool/mcy.py init
python3 -B /tool/mcy.py run -j 1 -v
python3 -B /tool/mcy.py status > summary.log
"""


def simulate(folder,mnt,env):
    for file in FILES:(folder/Path(file).name).write_bytes((HERE/file).read_bytes())
    u.isolate(['bash','-euc',COMMAND],folder,mnt,timeout=330,env=env)
    with (folder/'grade.csv').open() as inp:rows=list(csv.DictReader(inp))
    catalog=(folder/'database/mutations.txt').read_text().splitlines()
    status=[]
    for r in rows:
        j=int(r['id'])
        need(r['operation']==catalog[j-1],'Selector identity')
        status.append((j,r['status']))
        need((r['operation']=='mutate -mode none')==(r['status']=='ORIGINAL'),'MCY control')
    db=sqlite3.connect((folder/'database/db.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)
    try:need(sorted(status)==sorted(db.execute("SELECT mutation_id,result FROM results WHERE test='probe'")),
             'Mutation database disagreement')
    finally:db.close()
    counts=Counter(r['status'] for r in rows)
    need(len(rows)==len(set(catalog))==256 and counts['ORIGINAL']==1,'MCY size')
    print(dict(counts),flush=True)
    return rows,dict(counts)


def experiment():
    src,source=u.source('mcy')
    need(u.FINGERPRINTS.setdefault(LOCK,PIN)==PIN,'Changed tool list')
    with u.dependencies(LOCK) as (packages,tools):
        folder=Path(tempfile.mkdtemp(dir=WORK,prefix='mutate-'))
        print('Local mutation log',folder,flush=True)
        lib='/packages/usr/lib'
        env=dict(LD_LIBRARY_PATH=lib,PATH='/packages/usr/bin:/usr/bin',
                 PYTHONPATH=lib+f'/python{sys.version_info.major}.{sys.version_info.minor}/site-packages',
                 VERILATOR_ROOT='/packages/usr/share/verilator',PYTHONDONTWRITEBYTECODE='1')
        mnt={'/tool':src,'/packages':packages}
        rows,counts=simulate(folder,mnt,env)
        files=['database/mutations.txt','mutate.ys','selected.v','bits.v','grade.csv']
        info=dict(upstream=source,tools=tools,version=(folder/'versions.txt').read_text().splitlines(),
                  inputs={f:digest(HERE/f) for f in FILES+['upstream.py','mutations.py']},
                  counts=counts,results={f:digest(folder/f) for f in files})
        info['equivalence']=mutation_compare.prove(folder,rows)
        return rows,info


def verify(record=False):
    rows,info=experiment()
    info['table']=data_hash(tab(rows).encode())
    save(EVIDENCE/'clock-mutations.csv',tab(rows),record)
    save(EVIDENCE/'clock-mutations.json',canonical(info),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
