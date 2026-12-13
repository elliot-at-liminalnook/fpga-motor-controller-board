"""Local manufacture file export and sealed ZIP readback. All variants on hold."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

HERE=Path(__file__).resolve().parent
DESIGN=HERE.parent
sys.path.insert(0,str(DESIGN))
import design as d

BASE=d.BASE
LAYERS='F.Cu In1.Cu In2.Cu In3.Cu In4.Cu B.Cu F.Mask B.Mask F.Paste B.Paste F.SilkS B.SilkS Edge.Cuts'.split()
BOARD=d.CAD/f'{BASE}.kicad_pcb'
GERBERS={k:f"fabrication/{BASE}-{k.replace('.','_').replace('SilkS','Silkscreen')}.gbr" for k in LAYERS}
DRILLS=[f'fabrication/{BASE}-{suffix}.drl' for suffix in ('PTH','NPTH')]
ALL=f'assembly/{BASE}-all.csv'
FITTED=f'assembly/{BASE}-fitted.csv'
IPC=f'fabrication/{BASE}.ipc'
LIST='SHA256SUMS'
ID='IDENTITY.json'
DEST=d.OUT/'manufacturing'
HOLD='ENGINEERING HOLD · LOCAL REVIEW ONLY'
CAUTION=('No purchase, distribution, fabrication, assembly, programming or powered testing. '
         'No voltage, current, cooling or safety rating. Retain independent mechanical support.')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sources():
    return [p for p in sorted(d.CAD.rglob('*')) if p.is_file() and (
        p.suffix in ('.kicad_sch','.kicad_dru','.kicad_pro','.kicad_pcb','.kicad_sym','.kicad_mod')
        or p.name in ('fp-lib-table','sym-lib-table')) and not p.name.startswith(('~','#','.'))]


def hashes(src):
    return {p.relative_to(d.CAD).as_posix():sha(p) for p in src}


def run(*args,cwd=None):
    result=subprocess.run(['kicad-cli',*map(str,args)],cwd=cwd,timeout=600,text=True,
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f'KiCad failed on {args[0:3]} — {result.stdout[-800:]}')
    return result.stdout.strip()


def cam(out):
    fab=out/'fabrication'
    assembly=out/'assembly'
    drawings=out/'drawings'
    for folder in (fab,assembly,drawings):
        folder.mkdir()
    k=out/'source'
    board=k/BOARD.name
    print('Exporting filled copper and coatings',flush=True)
    run('pcb','export','gerbers','-o',str(fab)+'/', '--layers',','.join(LAYERS),
        '--use-drill-file-origin','--no-protel-ext',board)
    run('pcb','export','drill','-o',str(fab)+'/', '--format','excellon','--excellon-units','mm',
        '--excellon-oval-format','route','--excellon-separate-th','--drill-origin','plot',
        '--generate-map','--map-format','pdf','--generate-report','--report-path',drawings/'holes.txt',board)
    for pdf in fab.glob('*.pdf'):
        pdf.rename(drawings/pdf.name)
    for path,flags in [(ALL,[]),(FITTED,['--exclude-dnp'])]:
        run('pcb','export','pos','-o',out/path,'--format','csv','--units','mm',
            '--side','both','--use-drill-file-origin',*flags,board)
    run('pcb','export','ipcd356','-o',out/IPC,board)
    d.circuit().pinlog(assembly)
    expected={*GERBERS.values(),*DRILLS,IPC,f'fabrication/{BASE}-job.gbrjob'}
    got={f.relative_to(out).as_posix() for f in fab.iterdir()}
    if got!=expected:
        raise ValueError(f'Fabrication file mismatch, different entries {got^expected}')
    for name in [*expected,ALL,FITTED,'drawings/holes.txt']:
        if not (out/name).stat().st_size:
            raise ValueError(f'Empty file {name}')


def identifier(source_hashes,stage):
    return dict(stage=stage,restriction=HOLD,board_sha256=source_hashes[BOARD.name],
                source_sha256=source_hashes,utc=datetime.now(timezone.utc).isoformat(),
                commit=subprocess.check_output(['git','-C',str(DESIGN),'rev-parse','HEAD'],text=True).strip(),
                layers=GERBERS,kicad=run('version'))


def zip_tree(out,archive):
    paths=sorted(p for p in out.rglob('*') if p.is_file())
    if (out/LIST).exists() or any(p.is_symlink() for p in out.rglob('*')):
        raise ValueError('Unexpected existing manifest or symlink')
    (out/LIST).write_text(''.join(f'{sha(p)}  {p.relative_to(out).as_posix()}\n' for p in paths))
    with ZipFile(archive,'x',compression=ZIP_DEFLATED,compresslevel=6) as z:
        for p in [out/LIST,*paths]:
            entry=ZipInfo(p.relative_to(out).as_posix(),(2026,12,13,0,0,0))
            entry.external_attr=(stat.S_IFREG | 0o644)<<16
            z.writestr(entry,p.read_bytes(),compress_type=ZIP_DEFLATED)


def unpack(archive,folder):
    """Require canonical names, ordinary members, a one-to-one manifest and bounded size."""
    folder.mkdir(parents=True,exist_ok=False)
    seen=set()
    with ZipFile(archive) as z:
        if len(z.filelist)>5000 or sum(i.file_size for i in z.filelist)>800*1024**2:
            raise ValueError('Oversized review package')
        for item in z.infolist():
            name=item.filename
            p=PurePosixPath(name)
            if (not name or item.orig_filename!=name or p.is_absolute() or '..' in p.parts or
                '\\' in name or ':' in name or any(ord(x)<32 for x in name) or
                p.as_posix()!=name or name.casefold() in seen or item.flag_bits&1 or
                not stat.S_ISREG(item.external_attr>>16) or item.file_size>240*1024**2):
                raise ValueError('Unsafe or duplicate archive member '+name[:80])
            seen.add(name.casefold())
            target=folder/name
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as f,z.open(item) as src:
                shutil.copyfileobj(src,f)
            if target.stat().st_size!=item.file_size:
                raise ValueError('Wrong extracted size')
    if not (folder/LIST).exists():
        raise ValueError('Missing SHA-256 manifest')
    data=sorted(f for f in folder.rglob('*') if f.is_file() and f!=folder/LIST)
    expected=''.join(f'{sha(f)}  {f.relative_to(folder).as_posix()}\n' for f in data)
    if (folder/LIST).read_bytes()!=expected.encode():
        raise ValueError('Manifest mismatch')
    return len(data)


def verify_source(folder):
    identity=json.loads((folder/ID).read_text())
    local=hashes(sources())
    if (identity['restriction']!=HOLD or identity['board_sha256']!=sha(BOARD) or
        identity['source_sha256']!=local or identity['layers']!=GERBERS or
        {f.relative_to(folder/'source').as_posix():sha(f) for f in (folder/'source').rglob('*')
         if f.is_file()}!=local):
        raise ValueError('Wrong source, layer list or engineering status')
    if {f.relative_to(folder).as_posix() for f in (folder/'fabrication').rglob('*') if f.is_file()}!={
            *GERBERS.values(),*DRILLS,IPC,f'fabrication/{BASE}-job.gbrjob'}:
        raise ValueError('Fabrication file set mismatch')
    return identity


def build(full=None):
    DEST.mkdir(exist_ok=True,parents=True)
    source=sources()
    ref=hashes(source)
    stage='manufacturing-review' if full else 'cam-trial'
    name=f"{BASE}-{stage}-HOLD-{sha(BOARD)[:12]}"
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        root=Path(tmp)
        out=root/'package'
        out.mkdir()
        for path in source:
            target=out/'source'/path.relative_to(d.CAD)
            target.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(path,target)
        (out/ID).write_text(json.dumps(identifier(ref,stage),indent=2)+'\n')
        (out/'READ-ME-FIRST.md').write_text(f'# {HOLD}\n\n{CAUTION}\n\n'
            'Trial export for independent file comparison. Full review and assembly instructions pending.\n')
        cam(out)
        if full:
            full(out)
        # KiCad writes local window preferences beside a board even for a read-only export.
        (out/'source'/f'{BASE}.kicad_prl').unlink(missing_ok=True)
        if ref!=hashes(sources()):
            raise ValueError('Board changed during export')
        archive=root/(name+'.zip')
        zip_tree(out,archive)
        count=unpack(archive,root/'unpacked')
        verify_source(root/'unpacked')
        digest=sha(archive)
        dest=DEST/f'{name}-{digest[:12]}.zip'
        archive.rename(dest)
        print(count,'members plus manifest',digest,dest,flush=True)
        return dest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trial',action='store_true',required=True)
    parser.parse_args()
    build()
