"""Complete local manufacturing review export and archive-to-source checks."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import cam
import assembly_maps as drawings
import printed_labels

sys.path.insert(0,str(cam.DESIGN/'qualification'))
import inventory as inv

LIVE=inv.OUT/'live'
HARDWARE=cam.DESIGN/'out'
ELECTRICAL=HARDWARE/'electrical'
PROP='BUILD-NOTES.md'
REVIEW='manufacturing-review'
QTY=['fit','omit','test','wire','mount']


def read(path):
    return json.loads(path.read_text())


def require(check,msg):
    if not check:
        raise ValueError(msg)


def rules(root):
    a=read(root/'verification/erc.json')
    b=read(root/'verification/drc.json')
    rev=read(root/cam.ID)
    for report in [a,b]:
        require(report['kicad_version']==rev['kicad'] and set(report['included_severities'])==
                {'error','warning','exclusion'},'Reduced rule coverage')
    require(a['sheets'] and all(not x['violations'] for x in a['sheets']),'Circuit rules')
    require(all(b[n]==[] for n in ['violations','unconnected_items','schematic_parity']),'Board rules')
    return dict(erc_sheets=len(a['sheets']),erc_ignored=[r['key'] for r in a['ignored_checks']],
                drc_ignored=[r['key'] for r in b['ignored_checks']])


def stack(src):
    text=(src/cam.BOARD.name).read_text()
    flat=' '.join(text.split())
    require(flat.count('(gr_rect ')==1 and '(gr_rect (start 0 0) (end 294 242)' in flat,
            'Review mechanical drawing against new outline')
    section=text.split('(stackup',1)[1].split('(copper_finish',1)[0]
    layers=[]
    for entry in section.split('(layer "')[1:]:
        name=entry.split('"')[0]
        if name.endswith('.Cu') or name.startswith('dielectric '):
            value=float(entry.split('(thickness ')[1].split(')')[0])
            layers.append(dict(layer=name,thickness_mm=value))
    require([x['layer'] for x in layers[::2]]==cam.LAYERS[:6] and len(layers)==11 and
            all(x['thickness_mm']==.035 for x in layers[::2]) and
            [x['thickness_mm'] for x in layers[1::2]]==[.1,.4,.39,.4,.1] and
            '(copper_finish "ENIG")' in flat and '(thickness 1.6)' in flat,'Change stack notes')
    require('(pad_to_mask_clearance 0.025)' in flat and '(solder_mask_min_width 0.075)' in flat and
            '(tenting (front yes) (back yes)' in flat,'Mask or hole process changed')
    design=read(src/(cam.BASE+'.kicad_pro'))['board']['design_settings']['rules']
    limits={'min_clearance':.15,'min_copper_edge_clearance':.5,'min_hole_clearance':.25,
        'min_hole_to_hole':.35,'min_track_width':.15,'min_via_diameter':.45,
        'min_through_hole_diameter':.2,'min_via_annular_width':.125}
    require(all(design[n]==v for n,v in limits.items()),'Manufacturing rules changed')
    return layers


def order(assembly):
    """Exclude wire lands and test pads while keeping fit variants separate."""
    groups=inv.rows(assembly/'parts.csv')
    parts=inv.bill(assembly/'parts.csv')
    orderable=[r for r in groups if r['Manufacturer_PN'] not in inv.PADS]
    features=[r for r in groups if r['Manufacturer_PN'] in inv.PADS]
    require(Counter(p['mpn'] for p in parts.values() if p['mpn'] in inv.PADS)==inv.PADS,
            'Features differ from reviewed exclusions')
    identity={(r['Manufacturer'],r['Manufacturer_PN']) for r in orderable}
    require(all(m and n for m,n in identity),'Missing ordering identity')
    require({p for p,x in parts.items() if x['dnp']}=={'R2304'},'Update population instructions')
    return {'component-bom.csv':orderable,'lands-only.csv':features},len(identity)


def layout(board,geoms):
    rows=drawings.make_index(board,geoms)
    expected=dict(fit=1130,omit=1,test=12,wire=14,mount=20)
    require(Counter(r['action'] for r in rows)==expected,'Update population numbers')
    require(all((x['pads'][0]['drill']==[v,v]) for x in board.values()
                if x['no_bom'] or x['mpn']=='WIRE_6MM2'
                for v in [4.4 if not x['no_bom'] else 3.2 if x['value']=='M3' else 1.7]),
            'Recheck wire and mounting geometry')
    require(sum(x['value']=='M3' for x in board.values())==16,'Chassis holes changed')
    require({(r['id'],float(r['x']),float(r['y']),float(r['w']),float(r['h']))
            for r in geoms if r['kind']=='interface'}=={('PadA',173.,48.,218.,32.),('PadB',173.,194.,218.,32.)},
            'Review insulation footprint')
    return rows


def directories(root):
    return root/'source',root/'assembly',root/'drawings',root/'verification'


def count_pdf(file,howmany):
    require(file.stat().st_size>1000,'Empty drawing '+str(file))
    return drawings.check_pdf(file,howmany)


def pages(root,rows):
    src,assembly,drawing,_=directories(root)
    counts={'assembly.pdf':17,'outline.pdf':2,'schematic.pdf':len(list(src.glob('*.kicad_sch')))}
    for name,want in counts.items():
        count_pdf(drawing/name,want)
    pages=subprocess.check_output(['pdftotext','-raw',drawing/'assembly.pdf','-'],timeout=90).decode().split('\f')
    names=[Counter(p.split()) for p in pages]
    # The right-hand key is an additional copy of the smallest references.
    # Its presence alone cannot cover a missing label inside the drawing.
    missing=[x['ref'] for x in rows if names[int(x['page'])-1][x['ref']]!=1+int(drawings.tiny(x))]
    require(not missing,'Missing assembly labels '+str(missing[:8]))
    ck=[r.name for r in drawing.glob('*.pdf') if r.name not in counts]
    require(len(ck)==2 and all(any(t in s for s in ck) for t in ('-NPTH','-PTH')),'Missing drill maps')
    for name in ck:
        count_pdf(drawing/name,1)
    return dict(pdf_pages=counts,drill_maps=sorted(ck),assembly_labels=len(rows),
                **printed_labels.labels(drawing/'assembly.pdf',rows))


def check_csv(path,expected):
    actual=inv.rows(path)
    want=[{k:str(v) for k,v in r.items()} for r in expected]
    require(actual==want,'Drawing, population or process mismatch in '+path.name)


def checked_inputs(rev):
    require(read(LIVE/'model-gaps.json')['board_sha256']==rev,'Outdated mechanical study')
    require(read(LIVE/'reconciliation.json')['board_sha256']==rev,'Outdated part inventory')
    switch=read(LIVE/'switch-duty.json')
    require(switch['board_sha256']==rev and switch['evidence']['gate-inspection.csv']==cam.sha(
            LIVE/'gate-inspection.csv'),'Outdated gate controls')
    return inv.rows(LIVE/'body-clearance.csv')


INTERFACES=['module-pins.csv','scan-order.csv','power-origin.csv']


def interfaces(assembly,board):
    """Read the signals an assembler or bring-up engineer would actually see."""
    for name in INTERFACES:
        check_csv(assembly/name,inv.rows(ELECTRICAL/name))
    def pins(ref):
        pads=[p for p in board[ref]['pads'] if p['pin']]
        out={int(p['pin']):'NC' if p['net'].startswith('unconnected-') else p['net'] for p in pads}
        require(len(pads)==len(out),'Duplicate interface pad '+ref)
        return out
    sockets={'J2502':'J1','J2501':'J2'}
    contacts={(r,k):v for r in sockets for k,v in pins(r).items()}
    module=inv.rows(assembly/'module-pins.csv')
    require(len(contacts)==len(module)==120,'Module contact count')
    for p in module:
        ref=p['Baseboard']
        require(sockets.get(ref)==p['Module'] and contacts.pop((ref,int(p['Pin'])),None)==p['Net'],
                'Wrong module assignment '+ref+' pin '+p['Pin'])
    # SN74HCS165, TI pin functions. H appears first at QH, then G to A.
    order=[]
    tail='GND'
    chain=[]
    for r in range(2801,2806):
        ref='U'+str(r)
        st=pins(ref)
        require(st[10]==tail and st[1]=='SCAN_LOAD' and st[2]=='SCAN_CLK' and st[15]=='GND',
                'Wrong serial link '+ref)
        tail=st[9]
        require(tail=='SCAN_Q'+str(r-2801),'Wrong scan output '+ref)
        chain.append((ref,st))
    for ref,st in reversed(chain):
        for q,n in zip('HGFEDCBA',[6,5,4,3,14,13,12,11],strict=True):
            order.append(dict(Bit=len(order),Register=ref,Input=q,Net=st[n]))
    check_csv(assembly/'scan-order.csv',order)
    rails=inv.rows(assembly/'power-origin.csv')
    nets={p['net'] for item in board.values() for p in item['pads'] if p['net']}
    require(len({r['Rail'] for r in rails})==len(rails)==27 and
            all(r['Rail'] in nets and r['Source'].strip() for r in rails),'Missing supply origin')
    return dict(module_contacts=len(module),scan_bits=len(order),power_origins=len(rails))


def extra_checks(root,board):
    src,assembly,drawing,ver=directories(root)
    rev=read(root/cam.ID)['board_sha256']
    geoms=checked_inputs(rev)
    info=rules(root)
    check_csv(ver/'stack-mm.csv',stack(src))
    expected,codes=order(assembly)
    require(codes==145,'Update ordering counts')
    for k,v in expected.items():
        check_csv(assembly/k,v)
    positions=layout(board,geoms)
    check_csv(drawing/'index.csv',positions)
    for k in ['gate-inspection.csv','body-clearance.csv']:
        require(cam.sha(LIVE/k)==cam.sha(assembly/k),'Changed '+k)
    for k in [PROP,'READ-ME-FIRST.md']:
        require(cam.HOLD in (root/k).read_text() and rev in (root/k).read_text(),'Missing restrictions or identity')
    require((root/'LICENSE').read_bytes()==(inv.ROOT/'LICENSE').read_bytes(),'Missing project license')
    return dict(**pages(root,positions),**interfaces(assembly,board),**info,codes=codes)


def instructions(root,identity):
    rev=identity['board_sha256']
    data=(cam.HERE/PROP).read_text()
    require(data.count('@BOARD@')==1 and data.count('@HOLD@')==1,'Invalid manufacturing notes')
    (root/PROP).write_text(data.replace('@BOARD@',rev).replace('@HOLD@',cam.HOLD))
    (root/'READ-ME-FIRST.md').write_text(f"""# {cam.HOLD}

**Use this local copy for review only.** {cam.CAUTION}

Board SHA-256 `{rev}` · KiCad {identity['kicad']}. [Read the process limits and open issues first]({PROP}).

- [Assembly guide](drawings/assembly.pdf) and [position index](drawings/index.csv) cover 1,177 board locations. [Mechanical drawing](drawings/outline.pdf) uses the same front view.
- [Component list](assembly/component-bom.csv) includes the full order codes. Leave R2304 open. [Wire lands and test points](assembly/lands-only.csv) are board features. The [full reconciliation list](assembly/parts.csv) includes both.
- [Schematic](drawings/schematic.pdf), [pin table](assembly/connections.csv) and [editable project](source/{cam.BASE}.kicad_pro) describe the circuit.
- `fabrication/` contains six copper layers, coating and legend layers, outline, plated and unplated drills, job file and IPC-D-356 test data.
- `verification/` contains rule checks on this exact export and the modeled layer stack. Keep the companion review evidence with this file. It contains the independent checks on this ZIP and the qualification gaps.
- `SHA256SUMS` covers every other file. `IDENTITY.json` records the source hashes. The companion records the archive hash separately to avoid self-reference.
""")
    shutil.copyfile(inv.ROOT/'LICENSE',root/'LICENSE')


def export(root):
    src,assembly,drawing,ver=directories(root)
    ver.mkdir()
    identity=read(root/cam.ID)
    rev=identity['board_sha256']
    geoms=checked_inputs(rev)
    inv.table(ver/'stack-mm.csv',stack(src))
    instructions(root,identity)
    sch=src/(cam.BASE+'.kicad_sch')
    pcb=src/cam.BOARD.name
    print('Drawing circuit and checking exported source',flush=True)
    cam.run('sch','export','pdf','--exclude-pdf-property-popups','-o',drawing/'schematic.pdf',sch)
    cam.run('sch','export','netlist','--format','kicadxml','-o',assembly/'netlist.xml',sch)
    cam.run('sch','erc','--format','json','--severity-all','-o',ver/'erc.json',sch)
    cam.run('pcb','drc','--format','json','--severity-all','--all-track-errors','--schematic-parity',
            '--refill-zones','-o',ver/'drc.json',pcb)
    for k in ['gate-inspection.csv','body-clearance.csv']:
        shutil.copyfile(LIVE/k,assembly/k)
    shutil.copyfile(HARDWARE/'physical/placement.csv',assembly/'placement.csv')
    for name,group in order(assembly)[0].items():
        inv.table(assembly/name,group)
    for name in ['module-pins.csv','scan-order.csv']:
        shutil.copyfile(ELECTRICAL/name,assembly/name)
    board=inv.unpack(pcb)
    require(board==read(LIVE/'board.json'),'Stale body and connection source')
    print('Drawing assembly and checking every label',flush=True)
    drawings.build(drawing,board,geoms,rev)
    summary=extra_checks(root,board)
    inv.write(ver/'review.json',dict(**summary,board_sha256=rev,restriction=cam.HOLD))


def readback(archive,folder):
    archive=Path(archive).resolve()
    seal=cam.sha(archive)
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root=Path(tmp)/'extracted'
        count=cam.unpack(archive,root)
        identity=cam.verify_source(root)
        require(identity['stage']==REVIEW,'Requires complete manufacturing review ZIP')
        src,assembly,drawing,ver=directories(root)
        board,report,pins=inv.run(folder,src=src,assembly=assembly,archive=True)
        require(not report['mismatches'],'Archived circuit or placement conflict')
        require(board==read(LIVE/'board.json') and inv.rows(folder/'observed-pins.csv')==
                inv.rows(LIVE/'observed-pins.csv'),'Archive inventory differs from qualification inputs')
        checks=extra_checks(root,board)
        expected=dict(**checks,board_sha256=report['board_sha256'],restriction=cam.HOLD)
        require(expected==read(ver/'review.json'),'Stale drawing or rule summary')
        require(seal==cam.sha(archive),'ZIP changed during inspection')
        result=dict(**expected,archive_sha256=seal,files=count,identity=identity,counts=report['counts'],
                    inventory={name:cam.sha(folder/name) for name in
                            ['board.json','observed-pins.csv','source.json','reconciliation.json']})
        inv.write(folder/'archive-review.json',result)
        print('Verified source correspondence, drawing labels and placement for',seal,flush=True)
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--read',type=Path,help='inspect an existing review archive')
    args=parser.parse_args()
    archive=args.read if args.read else cam.build(full=export)
    seal=cam.sha(archive)
    readback(archive,inv.OUT/('archive-'+seal[:12]))
    print('Run the independent comparison on',archive,flush=True)


if __name__=='__main__':
    main()
