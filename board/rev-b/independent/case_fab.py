"""Run the independent Gerber comparator on a clean extraction and seeded faults."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys

from evidence import DESIGN, PCB, path_label
from provenance import read, sha
from isolate import launch
sys.path.insert(0,str(DESIGN))
from manufacturing import cam

METHOD=('Unmodified kicad-fab-check in a Linux network namespace. Compare the extracted '
        'archive with a fresh export from the local project. Use all six copper layers, '
        'both mask, paste and legend sides, outline, plated and non-plated holes, IPC-D-356 '
        'and the all-parts placement export. Both raster checks use 40 pixels/mm. '
        'Use zero offset and no exemptions. Compare original data too. A matching pair '
        'cannot detect a design fault common to both exports.')
PIXELS=40
FAULTS=('same','neck_cut','via_cut','short')


def inputs():
    return [Path(cam.__file__),*cam.sources(),*sorted(DESIGN.glob('*.py'))]


def config():
    return f"""# Local owner project and its held export. No third-party design files.
name = "dualmotor"
title = "Rev B H engineering hold"
board = "/input/RevB-H.kicad_pcb"
out = "/work/readback"
[reference]
dir = "/archive"
drill = {json.dumps(cam.DRILLS)}
placement = "{cam.ALL}"
placement_units = "mm"
netlist = "{cam.IPC}"
px_per_mm = {PIXELS}
connectivity_px_per_mm = {PIXELS}
offset = [0.0, 0.0]
[reference.layers]
"""+''.join(f'"{layer}" = "{path}"\n' for layer,path in cam.GERBERS.items())


def fixture(job):
    print('Checking a clean fixture, cut neck, disconnected via and bridge',flush=True)
    launch(job.tool,['/tool/tests/connectivity_tests.py',*FAULTS],job.work,output=job.log,timeout=780)
    result={}
    for name in FAULTS:
        p=job.work/'connectivity-tests'/name/'run'/'report.json'
        raw=read(p)
        c=raw['checks']['connectivity']
        counts=(len(c['lost']),len(c['shorts']))
        valid=(c['ok']==raw['gate']==(name=='same') and
               counts==dict(same=(0,0),neck_cut=(1,0),via_cut=(1,0),short=(0,1))[name])
        job.retain(p)
        result[name]=dict(gate=raw['gate'],lost=counts[0],short=counts[1],ok=valid)
    job.case('Upstream planted errors','pass' if all(c['ok'] for c in result.values()) else 'disagreement',
             ', '.join(f"{k} {c['lost']} opens and {c['short']} shorts" for k,c in result.items())+
             '. Only the clean fixture should pass.',counts=result)


def unstamp(path):
    """Normalize four specific KiCad time fields only. Keep coordinates, nets and aperture data."""
    b=path.read_bytes()
    if path.suffix in ('.csv','.ipc'):
        return b
    b=re.sub(rb'(?m)^(%TF\.CreationDate,|; #@! TF\.CreationDate,)\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:[-+]\d\d:\d\d|Z)(?=\*%$|$)',rb'\1<date>',b)
    b=re.sub(rb'(?m)^((?:; DRILL file KiCad [0-9.]+|G04 Created by KiCad \(PCBNEW [0-9.]+\)) date )\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d(?=\*$|$)',rb'\1<date>',b)
    return b


def exact(root,fresh,checks):
    pairs=[(name,fresh/checks['layers'][layer]['kicad_file']) for layer,name in cam.GERBERS.items()]
    for p in [*cam.DRILLS,cam.IPC,cam.ALL]:
        expected=Path(p).name if p!=cam.ALL else f'{cam.BASE}-pos.csv'
        pairs.append((p,fresh/expected))
    return {name:unstamp(root/name)==unstamp(p) for name,p in pairs}


def components(root):
    def rows(name):
        with (root/name).open() as f:
            return list(csv.DictReader(f))
    all_parts=rows(cam.ALL)
    placed=rows(cam.FITTED)
    bom=rows('assembly/parts.csv')
    refs={r['Ref'] for r in all_parts}
    markings={r for a in bom if a['Fit']=='DNP' for r in a['References'].split()}
    known={r for a in bom for r in a['References'].split()}
    if (len(refs)!=len(all_parts) or not refs<=known or
        len(known)!=sum(int(a['Quantity']) for a in bom) or
        placed!=[r for r in all_parts if r['Ref'] not in markings]):
        raise ValueError('Placement/BOM reconciliation failed')
    return dict(all_placed=len(refs),fitted=len(placed),components=len(known),
                excluded=sorted(known-refs),no_fit=sorted(markings))


def verdict(ok):
    return 'pass' if ok else 'disagreement'


def run(job):
    if not job.archive or not job.archive.is_file():
        job.case('Archive','skipped','Supply --archive with the local manufacturing ZIP.')
        return
    original=job.archive.resolve()
    job.data['archive']=path_label(original)
    job.data['archive_sha256']=sha(original)
    root=job.work/'archive'
    count=cam.unpack(original,root)
    identity=cam.verify_source(root)
    job.retain(original,root/cam.LIST,root/cam.ID)
    job.data['stage']=identity['stage']
    job.case('Unpacked ZIP and project','pass',
             f"{identity['stage']} SHA-256 {job.data['archive_sha256']}. Verified {count} files "
             'against the manifest and checked every KiCad source against the live project.')
    parts=components(root)
    job.case('Placement and fit split','pass',f"{parts['all_placed']} in the full position file, "
             f"{parts['fitted']} after omitting unpopulated parts. "
             f"{len(parts['excluded'])} wire or test lands lack a machine placement.",**parts)
    design=job.work/'design.toml'
    design.write_text(config())
    job.retain(design)
    base=job.work/'readback'
    print('Solving copper connectivity and comparing all manufacturing layers',flush=True)
    try:
        launch(job.tool,['/tool/check.py','/work/design.toml'],job.work,board=PCB,
               mounts={'/archive':root,**{'/input/'+f.name:f for f in cam.sources()
                   if f.suffix in ('.kicad_pro','.kicad_dru')}},output=job.log,timeout=1800)
    except subprocess.CalledProcessError as exc:
        if exc.returncode!=1 or not (base/'report.json').exists() or read(base/'report.json')['gate']:
            raise
    raw=read(base/'report.json')
    job.retain(base/'report.json',base/'report.md')
    checks=raw['checks']
    job.data['kicad']=raw['kicad']
    if raw['kicad']!=identity['kicad'] or raw['alignment']['shift_mm']!=[0.,0.]:
        raise ValueError('KiCad version or origin changed')
    for layer in cam.LAYERS:
        c=checks['layers'].get(layer)
        if not c or not c['gated']:
            job.case(layer,'skipped','No independent comparison.')
            continue
        job.case(layer,verdict(c['ok'] and c['patches']==0),
                 f"{c['patches']} differing regions at {PIXELS} pixels/mm. "
                 f"Unexplained area {c['unexplained_area_mm2']} mm².",patches=c['patches'])
    for key in ('drill','netlist','placement','tiny_features'):
        hit=checks.get(key)
        if not hit or hit['ok'] is None:
            job.case(key,'skipped','No result in the upstream report.')
        else:
            job.case(key,verdict(hit['ok']),' '.join(hit['output'])[:350])
    conn=checks.get('connectivity')
    if not conn or conn['ok'] is None:
        job.case('Copper connections','unsupported',' '.join((conn or {}).get('output',[])))
    else:
        ends=conn['end_points']
        ok=(conn['ok'] and ends['used']>0 and ends['used']==ends['holes']+ends['pads']
            and not conn['only_at_the_grid_limit'] and not conn['no_copper_on_board_count'])
        job.case('Copper connections',verdict(ok),
                 f"{ends['used']} used of {ends['pads']} pad and {ends['holes']} hole endpoints. "
                 f"{len(conn['lost'])} opens, {len(conn['shorts'])} shorts, "
                 f"{len(conn['only_at_the_grid_limit'])} at the grid limit.",endpoints=ends,
                 groups=conn['groups'],pixel_um=1000/PIXELS,peak_mb=conn['peak_mb'])
    job.case('Upstream gate',verdict(raw['gate']),f"KiCad {raw['kicad']}. See the full comparison report.")
    match=exact(root,base/'fab',checks)
    job.case('Exact data replay',verdict(all(match.values())),
             f"{sum(match.values())} of {len(match)} files match after normalizing creation times. "
             'Check any difference even below one pixel.',match=match)
    fixture(job)
    if job.data['archive_sha256']!=sha(original):
        raise ValueError('Package changed during readback')


def validate(record):
    if record['files'].get(record['archive'])!=record['archive_sha256']:
        raise ValueError('Archive SHA-256 not bound to evidence')
