#!/usr/bin/env python3
"""Generate and audit a local Rev A review set. Never transmits files.

The schematic, source PCB and all copper stay in their original form.
The ten circular routed holes are exported once, as NPTH drills. Only
drilling and the profile use a temporary copy with the circles converted.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import pcbnew as pcb

import layout as L
import manufacturing

LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts'
NO_PASTE = {'J9','J14'}
HOLD = 'ENGINEERING REVIEW ONLY. NOT RELEASED FOR FABRICATION OR ASSEMBLY.'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(*args):
    subprocess.run(['kicad-cli',*map(str,args)],check=True,timeout=1200)


def mm(n):
    return round(n / 1e6, 6)


def holes(board):
    """Collect source holes. Values in integer micrometres, CAD Y down."""
    def entry(p,d):
        return (round(p.x/1000),round(p.y/1000),round(d/1000))
    plated=Counter()
    fill=Counter()
    for t in board.GetTracks():
        if isinstance(t,pcb.PCB_VIA):
            require(t.TopLayer()==pcb.F_Cu and t.BottomLayer()==pcb.B_Cu,'blind or buried via')
            k=entry(t.GetPosition(),t.GetDrillValue())
            plated[k]+=1
            fill[k]+=1
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            d=pad.GetDrillSize()
            if not d.x:
                continue
            require(d.x==d.y and pad.GetAttribute()==pcb.PAD_ATTRIB_PTH,'unexpected footprint drill')
            k=entry(pad.GetPosition(),d.x)
            plated[k]+=1
            if d.x==200000:
                fill[k]+=1
    require(max(plated.values())==1,'duplicate plated holes')
    routed=Counter(entry(g.GetCenter(),g.GetRadius()*2) for g in board.GetDrawings()
                   if g.GetLayer()==pcb.Edge_Cuts and g.GetShape()==pcb.SHAPE_T_CIRCLE)
    expect=Counter((round(x*1000),round(y*1000),3200) for x,y in L.MOUNT_HOLES)
    for j in ('J12','J13'):
        f=board.FindFootprintByReference(j)
        require(f and 'DF40' in f.GetFPID().GetLibItemName().wx_str(),f'socket {j}')
        x,y=f.GetPosition()
        for sign in (-1,1):
            expect[round(x/1000),round(y/1000+sign*L.MODULE_HOLE_ALONG*1000),1700]+=1
    require(routed==expect and len(routed)==10,f'missing or extra mechanical hole {routed-expect}, {expect-routed}')
    require(not set(plated)&set(routed),'same hole in both drill files')
    return plated,fill,routed


def cam_copy(board,path):
    circles=[g for g in board.GetDrawings() if g.GetLayer()==pcb.Edge_Cuts and g.GetShape()==pcb.SHAPE_T_CIRCLE]
    for i,g in enumerate(circles,1):
        center=g.GetCenter()
        d=g.GetRadius()*2
        fp=pcb.FOOTPRINT(board)
        fp.SetReference('MH'+str(i))
        fp.SetFPID(pcb.LIB_ID('Review','MechanicalHole'))
        fp.SetValue('NPTH')
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcb.FP_BOARD_ONLY|pcb.FP_EXCLUDE_FROM_BOM|pcb.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(center)
        pad=pcb.PAD(fp)
        pad.SetAttribute(pcb.PAD_ATTRIB_NPTH)
        pad.SetShape(pcb.PAD_SHAPE_CIRCLE)
        pad.SetSize(pcb.VECTOR2I(d,d))
        pad.SetDrillSize(pcb.VECTOR2I(d,d))
        pad.SetLayerSet(pcb.LSET.AllCuMask())
        pad.SetPosition(center)
        fp.Add(pad)
        board.Add(fp)
        board.Remove(g)
    pcb.SaveBoard(str(path),board)


def read_drills(path):
    text=path.read_text()
    require('METRIC' in text and text.strip().endswith('M30'),'invalid drill header/end')
    sizes={}
    hits=Counter()
    tool=None
    for line in text.splitlines():
        if not line or line.startswith(';') or line in ('M48','FMAT,2','METRIC','%','G90','G05','M30','T0'):
            continue
        m=re.fullmatch(r'T(\d+)C([.\d]+)',line)
        if m:
            sizes[int(m[1])]=round(float(m[2])*1000)
            continue
        if re.fullmatch(r'T\d+',line):
            tool=int(line[1:])
            continue
        m=re.fullmatch(r'X([-.\d]+)Y([-.\d]+)',line)
        require(m and tool in sizes,'unexpected drill record '+line)
        hits[round(float(m[1])*1000),-round(float(m[2])*1000),sizes[tool]]+=1
    return hits


def drill_match(actual,expected):
    # KiCad may round a half micrometre in either direction in Excellon.
    extra=actual-expected
    missing=expected-actual
    for x,y,d in extra.elements():
        near=[k for k in missing if missing[k] and k[2]==d and math.hypot(k[0]-x,k[1]-y)<=1.415]
        require(len(near)==1,f'unmatched drill {(x,y,d)}')
        missing[near[0]]-=1
    require(not sum(missing.values()),f'missing drills {missing.most_common(3)}')


def write_csv(path,headers,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def export(src,out):
    fab=out/'fabrication'
    assy=out/'assembly'
    for folder in (fab,assy):
        folder.mkdir()
        (folder/'HOLD.txt').write_text(HOLD+'\nSource SHA256 '+digest(src)+'\n')
    b=pcb.LoadBoard(str(src))
    plated,fill,routed=holes(b)
    command('pcb','export','gerbers','--layers',LAYERS,'--subtract-soldermask','--no-protel-ext','-o',str(fab)+'/',src)
    command('pcb','export','pos','--format','csv','--units','mm','--exclude-dnp','-o',assy/'positions.csv',src)
    with tempfile.TemporaryDirectory() as directory:
        scratch=Path(directory)
        copy=scratch/src.name
        cam_copy(b,copy)
        command('pcb','export','drill','--excellon-separate-th','--generate-report','--generate-map','-o',str(fab)+'/',copy)
        command('pcb','export','gerbers','--layers','Edge.Cuts','--no-protel-ext','-o',str(scratch)+'/',copy)
        shutil.copyfile(scratch/'dual-Edge_Cuts.gbr',fab/'dual-Edge_Cuts.gbr')
    for label,expected in [('PTH',plated),('NPTH',routed)]:
        drill_match(read_drills(fab/f'dual-{label}.drl'),expected)
    write_csv(fab/'hole-treatment.csv',['X_mm_right','Y_mm_down','drill_mm','treatment'],
              ([x/1000,y/1000,d/1000,'NPTH' if (x,y,d) in routed else
                'PTH fill and cap' if (x,y,d) in fill else 'PTH leave open']
               for x,y,d in sorted(plated+routed)))
    return dict(plated=len(plated),fill_and_cap=len(fill),open_plated=len(plated-fill),unplated=len(routed))


FUNCTIONS={
    'F_Cu':'Copper,L1,Top','In1_Cu':'Copper,L2,Inr','In2_Cu':'Copper,L3,Inr','B_Cu':'Copper,L4,Bot',
    'F_Paste':'Paste,Top','F_Silkscreen':'Legend,Top','F_Mask':'Soldermask,Top',
    'B_Mask':'Soldermask,Bot','Edge_Cuts':'Profile,NP'
}


def verify_layers(fab,board):
    j=json.loads((fab/'dual-job.gbrjob').read_text())
    names={f'dual-{key}.gbr' for key in FUNCTIONS}
    require({f.name for f in fab.glob('*.gbr')}==names,'unexpected Gerber set')
    require({f['Path'] for f in j['FilesAttributes']}==names,'missing layer in job file')
    copper=[s['Thickness'] for s in j['MaterialStackup'] if s['Type']=='Copper']
    require(copper==[.07,.035,.035,.07],'wrong job file copper weights')
    counts={}
    for layer,kind in FUNCTIONS.items():
        text=(fab/f'dual-{layer}.gbr').read_text()
        require('%TF.FileFunction,'+kind+'*%' in text and '%MOMM*%' in text and
                '%FSLAX46Y46*%' in text and text.strip().endswith('M02*'),layer+' header or end')
        require('%TF.SameCoordinates,Original*%' in text,layer+' changed origin')
        if layer=='Edge_Cuts':
            # The mechanical holes must appear only in the drill file.
            plot=text.split('G04 APERTURE END LIST*')[-1].strip().splitlines()
            require(plot==['D10*','X0Y0D02*','X300000000Y0D01*','X300000000Y-146000000D01*',
                           'X0Y-146000000D01*','X0Y0D01*','M02*'],'profile has extra or missing geometry')
        if layer not in ('F_Cu','F_Paste','F_Mask','B_Mask'):
            continue
        refs=set(re.findall(r'%TO\.[CP],([^*,]+)',text))
        lid=board.GetLayerID(layer.replace('_','.'))
        expect={fp.GetReference() for fp in board.GetFootprints() if any(p.IsOnLayer(lid) for p in fp.Pads())}
        require(refs==expect,f'{layer} references differ: {refs^expect}')
        counts[layer]=len(refs)
    return counts


def purchasing(row):
    """Compare assembly instructions with the schematic value."""
    value,fp,_,order,rating=row[3:8]
    if fp.startswith("R_0603") and "NTC" not in value:
        import resistors
        nominal,tol=resistors.decode(order)
        m=re.fullmatch(r"([0-9.]+)([kM]?)(?: [0-9.]+%)?",value)
        require(m and abs(nominal-float(m[1])*{"":1,"k":1000,"M":1e6}[m[2]])<1e-6,
                "resistance "+value)
        require(tol<=(.1 if '0.1%' in value else 1.) and rating.startswith(f"{tol:g}% tolerance"),
                "resistor tolerance "+value)
    if fp.startswith("C_") and re.fullmatch(r"[0-9.]+[pnu] [0-9.]+V (X7R|C0G)",value):
        import ceramics
        require(order==ceramics.select(value,fp), "capacitor part "+value)
        spec=re.search(r"([0-9.]+)V (X7R|C0G)",value)
        buy=re.match(r"at least ([0-9.]+) V (X7R|C0G)",rating)
        require(spec and buy and float(buy[1])>=float(spec[1]) and buy[2]==spec[2],
                "capacitor rating "+value)


def placements(assy,board,bom):
    with bom.open() as f:
        lines=list(csv.reader(f))[1:]
    ordered={}
    for row in lines:
        purchasing(row)
        refs=row[2].split()
        if row[14]=='none' or row[2] in ('(loose)','(module)'):
            continue
        require(len(refs)==int(row[1]),'wrong BOM quantity '+row[2])
        for ref in refs:
            require(ref not in ordered,'duplicate BOM '+ref)
            ordered[ref]=row
    with (assy/'positions.csv').open() as f:
        rows=list(csv.DictReader(f))
    require(len(rows)==len(ordered) and {r['Ref'] for r in rows}==set(ordered),
            'placement/BOM mismatch '+str(set(ordered)^{r['Ref'] for r in rows}))
    method=Counter()
    build=[]
    for r in rows:
        ref=r['Ref']
        fp=board.FindFootprintByReference(ref)
        src=ordered[ref]
        require(fp and fp.GetLayer()==pcb.F_Cu and r['Side']=='top',ref+' side or reference')
        require(fp.GetValue()==r['Val']==src[3] and fp.GetFPID().GetLibItemName().wx_str()==r['Package']==src[4],
                f"{ref} value/package mismatch {r['Val']}, {src[3]}, {r['Package']}, {src[4]}")
        x,y=map(mm,fp.GetPosition())
        require(math.hypot(float(r['PosX'])-x,float(r['PosY'])+y)<.00001 and
                abs(math.remainder(float(r['Rot'])-fp.GetOrientationDegrees(),360))<.0001,
                ref+' placement, origin or rotation mismatch')
        paste=any(p.IsOnLayer(pcb.F_Paste) for p in fp.Pads())
        drilled=any(p.GetDrillSize().x>.25e6 for p in fp.Pads())
        require(paste==(ref not in NO_PASTE),ref+' unexpected stencil selection')
        process=('through-hole, no stencil' if not paste else
                 'through-hole reflow review' if drilled else 'surface mount')
        method[process]+=1
        build.append([ref,src[0],r['Val'],r['Package'],x,y,r['Rot'],process,src[5],src[6],src[14]])
    write_csv(assy/'placement-review.csv',
              ['Ref','BOM_line','Value','Package','X_mm_right','Y_mm_down','KiCad_rotation_deg',
               'process','specified_part','pricing_basis_only','pricing_quality'],build)
    shutil.copyfile(bom,assy/'bom.csv')
    return dict(placed=len(rows),process=dict(method))


def audit(src,bom,out):
    board=pcb.LoadBoard(str(src))
    totals=placements(out/'assembly',board,bom)
    totals['plotted_refs']=verify_layers(out/'fabrication',board)
    return totals


def planted(src,bom,out):
    """Check actual output readers by corrupting copies, never the evidence."""
    b=pcb.LoadBoard(str(src))
    passed=[]
    def reject(label,reader,match):
        try:
            reader()
        except ValueError as exc:
            require(match in str(exc),f'{label} failed for the wrong reason: {exc}')
            passed.append(label)
        else:
            raise AssertionError('undetected defect '+label)
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        fab=root/'fabrication'
        assy=root/'assembly'
        shutil.copytree(out/'fabrication',fab)
        shutil.copytree(out/'assembly',assy)
        p=fab/'dual-NPTH.drl'
        p.write_text(re.sub(r'^X.*\n','',p.read_text(),count=1,flags=re.M))
        reject('omitted spacer drill',lambda: drill_match(read_drills(p),holes(b)[2]),'missing drill')
        edge=fab/'dual-Edge_Cuts.gbr'
        edge.write_text(edge.read_text().replace('M02*','X800000Y0D01*\nM02*'))
        reject('extra machining path',lambda:verify_layers(fab,b),'profile')
        p=fab/'dual-In2_Cu.gbr'
        p.write_bytes((fab/'dual-In1_Cu.gbr').read_bytes())
        reject('inner copper swap',lambda:verify_layers(fab,b),'In2_Cu')
        with bom.open() as f:
            parts=list(csv.reader(f))[1:]
        prec=next(r for r in parts if r[3]=="10k 0.1%").copy()
        prec[7]="1% tolerance"
        reject("relaxed precision divider",lambda:purchasing(prec),"resistor tolerance")
        cap=next(r for r in parts if r[3]=="100n 50V X7R").copy()
        cap[7]="at least 10 V X7R"
        reject("relaxed bypass capacitor",lambda:purchasing(cap),"capacitor rating")
        cap[6]="CC0603KRX7R9BB103"
        reject("decade error in capacitor order code",lambda:purchasing(cap),"capacitor part")
        pos=assy/'positions.csv'
        rows=list(csv.reader(pos.read_text().splitlines()))
        index=next(i for i,r in enumerate(rows) if r[0]=='J13')
        rows[index][5]=str(float(rows[index][5])+180)
        write_csv(pos,rows[0],rows[1:])
        reject('half turn socket',lambda:placements(assy,b,bom),'J13 placement')
        del rows[index]
        write_csv(pos,rows[0],rows[1:])
        reject('missing socket',lambda:placements(assy,b,bom),'placement/BOM mismatch')
    return passed


def check_erc(report):
    """Keep every finding visible. Only these reviewed pin pairs are expected."""
    allowed = {frozenset(pair) for pair in (
        ('U1.29', 'U11.12'), ('U22.29', 'U32.12'),
        ('U56.3', '#FLG02.1'), ('U56.4', '#FLG02.1'),
        ('U57.3', '#FLG02.1'), ('U57.4', '#FLG02.1'))}
    seen = set()
    for sheet in report['sheets']:
        for issue in sheet['violations']:
            require(issue['severity']=='warning' and issue['type']=='pin_to_pin',
                    f'unreviewed ERC finding {issue}')
            pins = set()
            for item in issue['items']:
                m = re.match(r'Symbol (\S+) Pin (\S+) ', item['description'])
                require(m, f'unrecognized ERC description {item}')
                pins.add('.'.join(m.groups()))
            pair = frozenset(pins)
            require(len(issue['items'])==2 and pair in allowed and pair not in seen,
                    f'unreviewed pin conflict {issue}')
            seen.add(pair)
    return sorted(sorted(pair) for pair in seen)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path,help='new local review directory')
    args=parser.parse_args()
    out=args.out.resolve()
    require(not out.exists(),'choose a new output path, no review files will be overwritten')
    here=Path(__file__).resolve().parent
    src=here/'kicad/dual.kicad_pcb'
    bom=here/'out/bom.csv'
    sources=[src,src.with_suffix('.kicad_sch'),src.with_suffix('.kicad_pro'),src.with_suffix('.kicad_dru')]
    sources.extend(src.parent/name for name in ('channel.kicad_sym','sym-lib-table','fp-lib-table'))
    before={f.name:digest(f) for f in sources}
    bom.parent.mkdir(exist_ok=True)
    checks=manufacturing.check(src)
    require(all(v['pass_check'] for v in checks['checks'].values()),'failed construction checks')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        root=Path(d)/'review'
        root.mkdir()
        # layoutcheck reads KiCad's XML. Never trust a stale out/ from
        # another drawing, including in a fresh source archive.
        command('sch','export','netlist','--format','kicadxml','-o',here/'out/dual.xml',
                src.with_suffix('.kicad_sch'))
        for script in ('bom','fixture','layoutcheck'):
            with (root/(script+'.txt')).open('w') as log:
                result = subprocess.run(['python3','-u',str(here/(script+'.py'))],stdout=log,
                                        stderr=subprocess.STDOUT,cwd=here)
            if result.returncode:
                lines=(root/(script+'.txt')).read_text().splitlines()
                raise RuntimeError(script+' failed\n'+'\n'.join(
                    [line for line in lines if 'FAIL' in line]+lines[-15:]))
        command('pcb','drc','--schematic-parity','--severity-all','--exit-code-violations',
                '--format','json','-o',root/'drc.json',src)
        command('sch','erc','--severity-all','--format','json','-o',root/'erc.json',src.with_suffix('.kicad_sch'))
        warnings=check_erc(json.loads((root/'erc.json').read_text()))
        result={'notice':HOLD,'erc_warning_pairs':warnings,'source_sha256':before,'construction':checks,
                'kicad':subprocess.check_output(['kicad-cli','version'],text=True).strip()}
        result.update(export(src,root))
        result.update(audit(src,bom,root))
        result['planted_checks']=planted(src,bom,root)
        shutil.copyfile(here/'out/fixture.csv',root/'assembly/fixture.csv')
        for name in ('MANUFACTURING.md','TEST-POINTS.md','CAM.md'):
            shutil.copyfile(here/name,root/name)
        require(before=={f.name:digest(f) for f in sources},'design changed during export')
        (root/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
        (root/'HOLD.txt').write_text(HOLD+'\nRead CAM.md and MANUFACTURING.md. Owner review required.\n')
        (root/'SHA256SUMS').write_text(''.join(
            f'{digest(f)}  {f.relative_to(root)}\n' for f in sorted(root.rglob('*')) if f.is_file()))
        root.rename(out)
    print(HOLD)
    print(f"{out}: {result['placed']} fitted positions, {result['plated']} PTH, {result['unplated']} NPTH")


if __name__=='__main__':
    main()
