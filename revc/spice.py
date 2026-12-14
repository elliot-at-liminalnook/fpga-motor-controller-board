"""Run fresh C-only decks under local ngspice and signed serial Xyce."""
import csv
import json
from functools import lru_cache
from math import isfinite
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from .upstream import IMPORT,CACHE,source,isolate
from .held import WORK,HERE,digest,data_hash,need

PINS={
    'nix_runtime.py':'c5d42eab7a0d5a183e5a2cbe3e7180ca7d6bead853410317a6648fcd3a24ed0c',
    'xyce-runtime.json':'577d9c47ef8d7ce629755296c76c29fe314e5a2cf5b56654a12c1acdd286057a',
    'provenance.py':'63b5fad11876f3933b48b93360b810c4201a7212dc76c12a1fc45084104afe36',
}
NG='/usr/bin/ngspice'
NG_SHA='3e0f126c93dc66ac2b80ac3043eba5c57b0ee545aa323cdc06f59b3d86f6a70e'


@lru_cache(maxsize=1)
def validate():
    # Verify the Nix packages in place. No install, fetch or maintenance actions.
    for name,sha in PINS.items():
        need(digest(IMPORT/name)==sha and not (IMPORT/name).is_symlink(),'Unpinned verifier input '+name)
    _,upstream=source('Xyce')
    code="""import json,sys
from pathlib import Path
sys.path.append(sys.argv[1])
import nix_runtime as verifier
items=verifier.runtime(Path(sys.argv[1])/'xyce-runtime.json',prepare=False,fetch=False)
print(json.dumps({name:str(path) for name,path in items.items()}))
"""
    paths=json.loads(sp.check_output([sys.executable,'-I','-B','-c',code,str(IMPORT)],text=True))
    manifest=json.loads((IMPORT/'xyce-runtime.json').read_text())
    files={dest:Path(path) for dest,path in paths.items()}
    need(set(files)=={'/nix/store/'+x for x in manifest['packages']},'Runtime pins')
    top,=manifest['top']
    exe='/nix/store/'+top+'/bin/Xyce'
    need(digest(Path(NG))==NG_SHA,'Changed ngspice')
    packages=sp.check_output(['pacman','-Q','ngspice'],text=True).strip()
    sp.run(['pacman','-Qkk','ngspice'],check=True,capture_output=True,text=True)
    info=dict(xyce=upstream,packages=len(files),nix_pins=PINS,exe=exe,
              ngspice=dict(package=packages,sha256=NG_SHA,
                       upstream='https://ngspice.sourceforge.io/',contributors='ngspice team and Berkeley',
                       license='Berkeley and component notices in the ngspice distribution'))
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        status=isolate([exe,'-v'],Path(d),files)
        need('7.10' in status.stdout+status.stderr,'Unexpected Xyce')
    return info,files


def solve(name,body,output,duration,step,xyce,initial=True,method='trap',reltol=1.e-6):
    info,files=validate()
    need(duration>step>0. and output and method in ('trap','gear'),'Analysis parameters')
    raw=' '.join(output)
    solver='xyce' if xyce else 'ngspice'
    title='Revision C '+name
    transient=f'.tran {step:.13g} {duration:.13g} 0 {step:.13g}'+(' UIC' if initial else '')
    if xyce:
        alg='gear' if method=='gear' else 'trap'
        control=(f'.options timeint method={alg} reltol={reltol:.9g} abstol=1e-10\n'
                 f'{transient}\n.print tran format=csv precision=14 file=trace.csv {raw}')
        command=[info['exe'],'-quiet','input.cir']
    else:
        control=(f'.options method={method} reltol={reltol:.9g} abstol=1e-10 vntol=1e-7\n'
                 f'{transient}\n.control\nset numdgt=15\nset wr_singlescale\nrun\n'
                 f'wrdata trace.csv {raw}\nquit\n.endc')
        command=[NG,'-n','-b','input.cir']
    deck=title+'\n'+body.rstrip()+'\n'+control+'\n.end\n'
    with tempfile.TemporaryDirectory(dir=WORK,prefix=solver+'-') as d:
        work=Path(d)
        (work/'input.cir').write_text(deck)
        job=isolate(command,work,files if xyce else {},timeout=90)
        log=job.stdout+'\n'+job.stderr
        path=work/'trace.csv'
        need(path.is_file() and 'aborted' not in log.lower(),solver+' '+name+' '+log[-1100:])
        lines=path.read_text().splitlines()
    if xyce:
        data=csv.reader(lines)
        header=next(data)
        need([s.upper() for s in header]==['TIME']+[s.upper() for s in output],str(header))
    else:
        data=[line.split() for line in lines]
    rows=[tuple(map(float,row)) for row in data if row]
    need(len(rows)>2 and rows[-1][0]>=duration*(1.-1.e-6) and
         all(len(r)==len(output)+1 and all(map(isfinite,r)) for r in rows)
         and all(a[0]<=b[0] for a,b in zip(rows,rows[1:])),solver+' short or invalid trace')
    audit=dict(solver=solver,sha256=data_hash(deck.encode()),steps=len(rows),
               warnings=[s.strip() for s in log.splitlines() if 'warning' in s.lower()])
    return rows,audit
