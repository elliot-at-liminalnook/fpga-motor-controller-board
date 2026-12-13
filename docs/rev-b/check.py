"""Check the plan in a full Git checkout. Never unpack or run archived code."""
from pathlib import Path
from hashlib import sha256
import argparse
import re
import subprocess
import sys
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
A='d4bed7c80af0bb3f086ff750c94e71110c54fe80'
ZIP='ab15c812790cbc1112ab6d2fff9019335a946e40cc574c7a251b56d74d21ab68'
FRAME=('01010701ffff0900e803000036d00595a0860100c0f2fcff88130000400d0300'
       'b80b000001003200'+'00'*24)

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def verify_zip(path):
    with path.open('rb') as stream:
        digest=sha256()
        for part in iter(lambda:stream.read(1024*1024),b''):
            digest.update(part)
    require(digest.hexdigest()==ZIP, 'original archive digest mismatch')
    with zipfile.ZipFile(path) as z:
        prefix='RevA-HOLD/'
        manifest=prefix+'SHA256SUMS'
        seen={manifest}
        require(A in z.read(prefix+'REVISION.txt').decode(),'review revision')
        for line in z.read(manifest).decode().splitlines():
            h,name=line.split('  ',1)
            name=prefix+name
            require(name not in seen and sha256(z.read(name)).hexdigest()==h, name)
            seen.add(name)
        names=[i.filename for i in z.infolist() if not i.is_dir()]
        require(set(names)==seen and len(names)==len(seen)==2293,'archive inventory')
    print('PASS A archive digest and 2292 files')

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True)

def baseline():
    # Allow new B files. No A engineering file may drift, even in the index.
    allow={'AGENTS.md','CLAUDE.md','README.md'}
    for cmd in [[],['--cached']]:
        changed=git('diff',*cmd,'--name-only','--no-renames','--diff-filter=MDT',A,'--').splitlines()
        require(set(changed)<=allow, 'A files changed '+str(set(changed)-allow))
    require(git('show',A+':Makefile')==(ROOT/'Makefile').read_text(),'Makefile')
    require(sha256((ROOT/'board/dual/kicad/dual.kicad_pcb').read_bytes()).hexdigest()==
            '9b7f66844be376359849adf430da5ff60fb5f60491509761838cba37cc753f00','board')
    paths=git('ls-files','--others','--exclude-standard').splitlines()+git(
        'diff','--name-only','--diff-filter=A',A,'--').splitlines()
    for p in paths:
        require(not re.fullmatch(r'(sim/[^/]+/(run|dual)|board/[^/]+/(budget|check|planted)|docs/reference/[^/]+/verify|docs/research/[^/]+|fpga/dual/tests/test_[^/]+)\.py',p),p)
    print('PASS A engineering sources, board and build boundary')

def documents():
    req=(ROOT/'REQUIREMENTS.md').read_text()
    matrix=(ROOT/'VERIFICATION.md').read_text()
    ids=re.findall(r'^\| ([A-Z]+\d+) \|.*?\| (V[0-9, V]+) \|$',req,re.M)
    gates=dict(re.findall(r'^### (V\d+).*?\n\n([^\n]+)',matrix,re.M))
    require(len(ids)==len(dict(ids))==21 and len(gates)==10,'trace register')
    for key,tests in ids:
        for t in tests.split(', '):
            require(key in re.findall(r'\b[A-Z]+\d+\b',gates[t]),(key,t))
    risks=re.findall(r'^\| (R\d+) P[01] .*?\| (V[0-9, V]+)\.',(HERE/'AUDIT.md').read_text(),re.M)
    require(len(dict(risks))==11 and all(t in gates for _,vs in risks for t in vs.split(', ')),'risk mapping')
    files=list(ROOT.glob('*.md'))+list(HERE.glob('*.md'))+list((ROOT/'revb').glob('*.md'))+[HERE/'review.html']
    count=0
    for p in files:
        s=p.read_text()
        for u in re.findall(r'\]\(([^)]+)\)|href="([^"]+)"',s):
            url=''.join(u)
            if '://' in url or url.startswith('mailto:'): continue
            name,_,anchor=url.partition('#')
            dst=(p.parent/name).resolve() if name else p
            require(dst.exists() and dst.is_relative_to(ROOT),(p,url))
            if anchor:
                body=dst.read_text()
                slugs=[re.sub(r'[^\w -]','',h.lower().strip()).replace(' ','-')
                       for h in re.findall(r'^#+ (.+)$',body,re.M)]
                require(anchor in slugs or 'id="'+anchor+'"' in body,(p,url))
            count+=1
    principle=next(l for l in git('show',A+':AGENTS.md').splitlines() if l.startswith('Engineering conservatism'))
    for file in ['CLAUDE.md','AGENTS.md']:
        require(principle in (ROOT/file).read_text(),file)
    print('PASS 21 requirements, 11 risks, 10 gates,',count,'local references and guidance')

def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    args=parser.parse_args()
    for program,expected in [('screen','RESULTS.md'),('robustness','CORNERS.md'),('precision','PRECISION.md'),('bus_load','AIRTIME.md'),('wire',None)]:
        output=subprocess.check_output([sys.executable,'-B',str(HERE/(program+'.py'))],text=True)
        require(output==((HERE/expected).read_text() if expected else FRAME+'\n'),program)
        print('PASS', program)
    documents()
    baseline()
    # Read back the local secondary coverage without starting solvers or
    # mistaking the preserved A archive for the B manufacturing ZIP.
    subprocess.run([sys.executable,'-B',str(ROOT/'board/rev-b/independent/suite.py'),
                    '--summary'],check=True)
    if args.archive: verify_zip(args.archive)
    else: print('SKIPPED original local ZIP, use --archive to include it')

if __name__=='__main__':
    run()
