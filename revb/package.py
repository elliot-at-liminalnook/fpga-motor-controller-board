"""Local engineering snapshot, never a production or fabrication bundle."""
import hashlib,io,subprocess,tarfile,zipfile
from pathlib import Path
from cases import ROOT,check
from tempfile import TemporaryDirectory

repo=ROOT.parent
out=repo/'board/rev-b/out'

def git(*args):
    return subprocess.check_output(['git',*args],cwd=repo)

def build():
    revision=git('rev-parse','HEAD').decode().strip()
    check(not git('diff','HEAD','--name-only'),'tracked changes')
    data={}
    with tarfile.open(fileobj=io.BytesIO(git('archive',revision))) as tar:
        for obj in tar:
            if obj.isdir():continue
            check(obj.isfile() and not obj.name.startswith('/') and '..' not in Path(obj.name).parts,obj.name)
            data[obj.name]=tar.extractfile(obj).read()
    for name in ['Handbook.html','Compare.html','coupon/leg.pdf','coupon/leg.kicad_sch',
                 'coupon/erc.json','coupon/nets.xml','regression/INDEX.md','regression/plan.json',
                 'regression/make.rc','regression/make.txt','regression/results.jsonl']:
        data['board/rev-b/out/'+name]=(out/name).read_bytes()
    import json
    logs=[json.loads(line) for line in (out/'regression/results.jsonl').read_text().splitlines()]
    check(len(logs)==110,'missing logs')
    for row in logs:
        name=row['log']
        check(name==Path(name).name,'log path')
        b=(out/'regression'/name).read_bytes()
        check(hashlib.sha256(b).hexdigest()==row['sha256'],name)
        data['board/rev-b/out/regression/'+name]=b
    data['START-HERE.txt']=f"""Revision B engineering HOLD
Local source commit {revision}
Open board/rev-b/out/Handbook.html for review and revb/README.md for reproduction.
No fabrication, orders, sharing, programming or powered tests.
A sources in this archive are held historical references. No release is implied.
Use a full clone for Git history checks. Local tools and restricted vendor files are excluded.
Verify from this directory with sha256sum -c SHA256SUMS --quiet
""".encode()
    manifest=''.join(f'{hashlib.sha256(b).hexdigest()}  {name}\n' for name,b in sorted(data.items()))
    data['SHA256SUMS']=manifest.encode()
    target=out/f'RevB-HOLD-{revision[:10]}.zip'
    with TemporaryDirectory(dir=out) as d:
        p=Path(d)/target.name
        with zipfile.ZipFile(p,'w') as z:
            for name,b in sorted(data.items()):
                z.writestr(zipfile.ZipInfo('RevB-HOLD/'+name),b,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(p) as z:
            check(len(z.namelist())==len(data),'entry count')
            for name,b in data.items():check(z.read('RevB-HOLD/'+name)==b,name)
        p.replace(target)
    print(len(data)-1,'files plus manifest',target,hashlib.sha256(target.read_bytes()).hexdigest())

if __name__=='__main__':build()
