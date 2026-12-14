"""Read actual B schematic, board, exported positions and billing rows.

Keep every instance, physical pad and electrical pin. Expected functions and
dimensions are deliberately absent here. They come from the maker register.
"""
from collections import Counter,defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
DESIGN=HERE.parent
ROOT=DESIGN.parents[1]
BASE='RevB-H'
OUT=DESIGN/'out'/'qualification'
SRC=DESIGN/'kicad'
BOARD=SRC/f'{BASE}.kicad_pcb'
ELEC=DESIGN/'out'/'electrical'
PADS={'TEST_PAD':12,'WIRE_6MM2':14}


def digest(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def table(path,records):
    if not records:
        raise ValueError('Empty table '+str(path))
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


def write(path,data):
    path.write_text(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False)+'\n')


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,strict=True))


def index(records,key):
    result={}
    for r in records:
        i=r[key]
        if not i or i in result:
            raise ValueError(f'Missing or repeated {key} {i}')
        result[i]=r
    return result


def mm(v):
    return [round(t*1.e-6,6) for t in v]


def unpack(path):
    import pcbnew as k
    board=k.LoadBoard(str(path))
    obs=[]
    shapes={getattr(k,'PAD_SHAPE_'+tag):tag for tag in
            ['CIRCLE','OVAL','RECT','ROUNDRECT','TRAPEZOID','CUSTOM','CHAMFERED_RECT']}
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        x,y=mm(fp.GetPosition())
        deg=round(fp.GetOrientationDegrees(),6)
        c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
        lid=fp.GetFPID()
        land=str(lid.GetLibNickname())+':'+str(lid.GetLibItemName())
        fields={p.GetName():p.GetText() for p in fp.GetFields()}
        pads=[]
        for a in fp.Pads():
            u,v=mm(a.GetPosition())
            delta=round((a.GetOrientationDegrees()-deg)%180,5)
            w,h=mm(a.GetSize())
            if delta not in (0.,90.):
                raise ValueError('Unsupported pad rotation at '+ref)
            local=[round(c*(u-x)-s*(v-y),6),round(s*(u-x)+c*(v-y),6)]
            layers=[n for n in ('F.Cu','F.Mask','F.Paste','B.Cu','B.Mask','B.Paste')
                    if a.GetLayerSet().Contains(getattr(k,n.replace('.','_')))]
            paste=mm(a.GetSolderPasteMargin(k.F_Paste))
            if delta:
                w,h=h,w
                paste=paste[::-1]
            if a.GetNumber() and a.GetOffset().x**2+a.GetOffset().y**2:
                raise ValueError('Offset pad, extend reader '+ref)
            pads.append(dict(pin=a.GetNumber(),signal=a.GetPinFunction(),kind=a.GetPinType(),
                       net=a.GetNetname(),x=u,y=v,xywh=local+[w,h],layers=layers,
                       shape=shapes[a.GetShape()],drill=mm(a.GetDrillSize()),
                       corner_mm=round(a.GetRoundRectCornerRadius()*1.e-6,6) if shapes[a.GetShape()]=='ROUNDRECT' else 0.,
                       mask_margin_mm=round(a.GetSolderMaskExpansion(k.F_Mask)*1.e-6,6) if 'F.Mask' in layers else None,
                       paste_margin_mm=paste if 'F.Paste' in layers else None))
        obs.append(dict(ref=ref,value=fp.GetValue(),footprint=land,mpn=fields.get('MPN',''),
                  maker=fields.get('Manufacturer',''),function=fields.get('Function',''),
                  x=x,y=y,deg=deg,side='bottom' if fp.IsFlipped() else 'top',dnp=fp.IsDNP(),
                  no_bom=fp.IsExcludedFromBOM(),no_place=fp.IsExcludedFromPosFiles(),
                  board_only=fp.IsBoardOnly(),pads=pads))
    return index(obs,'ref')


def schematic(xml):
    doc=ET.parse(xml)
    items=[]
    for a in doc.findall('./components/comp'):
        fields={v.get('name'):v.text for v in a.findall('./fields/field')}
        pins=[p.get('num') for p in a.findall('./units/unit/pins/pin')]
        if not pins or len(set(pins))!=len(pins):
            raise ValueError('Empty or repeated symbol pin '+a.get('ref'))
        items.append(dict(ref=a.get('ref'),value=a.findtext('value'),maker=fields.get('Manufacturer'),
                  mpn=fields.get('MPN'),function=fields.get('Function'),footprint=a.findtext('footprint'),
                  dnp=any(v.get('name')=='dnp' for v in a.findall('property')),
                  pins={k:None for k in pins}))
    parts=index(items,'ref')
    for net in doc.findall('./nets/net'):
        for node in net.findall('node'):
            ref,pin=node.get('ref'),node.get('pin')
            slot=parts[ref]['pins']
            if slot[pin] is not None:
                raise ValueError('Duplicate net assignment on '+ref+'.'+pin)
            name=node.get('pinfunction')
            suffix='_'+pin
            if not name.endswith(suffix):
                raise ValueError('Changed symbol pin annotation on '+ref+'.'+pin)
            slot[pin]=dict(net=net.get('name'),signal=name[:-len(suffix)],kind=node.get('pintype'))
    return parts


def bill(path):
    parts=[]
    for g in rows(path):
        refs=g['References'].split()
        if int(g['Quantity'])!=len(refs) or not refs or g['Fit'] not in ['DNP','Fit']:
            raise ValueError(f"Invalid quantity or option in {g['Manufacturer_PN']}")
        for ref in refs:
            parts.append(dict(ref=ref,maker=g['Manufacturer'],mpn=g['Manufacturer_PN'],
                footprint=g['Footprint'],dnp=g['Fit']=='DNP',value=g['Value']))
    return index(parts,'ref')


def expose(src,output):
    output.mkdir(parents=True,exist_ok=True)
    def cli(*args):
        subprocess.run(['kicad-cli',*args],stdout=subprocess.DEVNULL,check=True,timeout=150)
    cli('sch','export','netlist','--format','kicadxml','-o',output/'fresh.xml',src/f'{BASE}.kicad_sch')
    for tag,flags in [('all',[]),('fitted',['--exclude-dnp'])]:
        cli('pcb','export','pos','--format','csv','--units','mm','--side','both',
            '--use-drill-file-origin','-o',output/f'{BASE}-{tag}.csv',*flags,src/f'{BASE}.kicad_pcb')


def observe(folder,src):
    expose(src,folder)
    print('Reading independent KiCad exports',flush=True)
    data=unpack(src/f'{BASE}.kicad_pcb')
    write(folder/'board.json',data)
    return data


def reconcile(board,xml,bom,places,connection_rows,all_rows,fitted_rows):
    """A missing, duplicated or unexpectedly excluded reference must fail."""
    place=index(places,'Reference')
    all_parts=index(all_rows,'Ref')
    populated=index(fitted_rows,'Ref')
    conn={}
    pin_numbers=defaultdict(set)
    for a in connection_rows:
        key=a['Ref'],a['Pin']
        if key in conn:
            raise ValueError('Repeated connection '+str(key))
        conn[key]=a
        pin_numbers[key[0]].add(key[1])
    issues=defaultdict(list)
    def check(ref,ok,why):
        if not ok:
            issues[ref].append(why)
    holes={k for k,v in board.items() if v['board_only']}
    marks={k for k,v in xml.items() if v['maker']=='PCB'}
    optional={k for k,v in xml.items() if v['dnp']}
    should=set(xml)-marks
    def exact(actual,want,kind):
        for ref in sorted(set(actual)^set(want)):
            check(ref,False,kind+(' unexpected' if ref in actual else ' missing'))
    exact(board,set(xml)|holes,'PCB')
    exact(place,set(board),'coordinate record')
    exact(bom,set(xml),'bill')
    exact(all_parts,should,'all placements')
    exact(populated,should-optional,'fitted placements')
    for ref in set(a for a,b in conn)-set(xml):
        check(ref,False,'connection without symbol')
    check('BOARD',optional=={'R2304'},'different option set, review default build')
    check('BOARD',Counter(xml[k]['mpn'] for k in marks)==PADS,'unreviewed copper features')
    check('BOARD',len(holes)==20,'mechanical hole count changed')
    check('BOARD',len({f['function'] for f in xml.values()})==len(xml),'duplicate function')
    pins=[]
    total=npads=0
    for ref,f in sorted(board.items()):
        marker=ref in marks
        mechanical=ref in holes
        check(ref,f['side']=='top','unexpected assembly side')
        check(ref,f['no_bom']==mechanical and f['no_place']==(mechanical or marker),
              'incorrect place or bill exclusion')
        if ref in place:
            row=place[ref]
            check(ref,row['Function']==(ref if mechanical else f['function']) and
                  math.dist([f['x'],f['y']],[float(row['X_mm']),float(row['Y_mm'])])<.000002 and
                  abs(math.remainder(f['deg']-float(row['Degrees']),360.))<.00001,
                  'coordinate log differs from board')
        for att,source in [('all',all_parts),('fitted',populated)]:
            if ref not in source:
                continue
            row=source[ref]
            check(ref,row['Side']==f['side'] and row['Package']==f['footprint'].split(':',1)[1]
                  and row['Val']==f['value'],att+' placement name, package or side')
            check(ref,math.dist([f['x'],f['y']],[float(row['PosX']),-float(row['PosY'])])<.000002
                  and abs(math.remainder(f['deg']-float(row['Rot']),360.))<.00001,
                  att+' placement coordinates or rotation')
        if mechanical:
            check(ref,ref not in xml and not f['mpn'] and len(f['pads'])==1 and
                  f['pads'][0]['drill'][0]>0. and not f['pads'][0]['net'],'invalid mechanical exclusion')
        if ref not in xml:
            continue
        for tag,source in [('schematic',xml),('bill',bom)]:
            if ref not in source:
                continue
            for k,v in source[ref].items():
                if k!='pins':
                    check(ref,f[k]==v,f'{tag} {k} differs from board')
        a=xml[ref]['pins']
        check(ref,pin_numbers[ref]==set(a),'connection list and symbol pin count')
        padset=Counter(p['pin'] for p in f['pads'] if p['pin'])
        expected=Counter(list(a))
        if ref=='J2401':
            expected['SH']+=1
        check(ref,padset==expected,'pad numbers or multiplicity')
        for p in f['pads']:
            i=p['pin']
            if not i:
                check(ref,not p['net'] and (not ('F.Cu' in p['layers']) or p['drill'][0]>0.),
                      'unidentified copper or connected aperture')
                continue
            npads+=1
            check(ref,i in a and a[i] is not None and all(p[k]==a[i][k] for k in ('signal','net','kind')),
                  'PCB connection or pin function '+i)
        for pin,node in a.items():
            total+=1
            item=conn.get((ref,pin))
            if node is None or not item:
                check(ref,False,'missing node '+pin)
                continue
            opened=node['net'].startswith('unconnected-')
            check(ref,opened==('no_connect' in node['kind']),'NC status '+pin)
            check(ref,item['Part']==f['mpn'] and item['Key']==f['function'] and
                  item['Net']==('NC' if opened else node['net']) and item['Signal']==node['signal']
                  and item['Type']==node['kind'].removesuffix('+no_connect'),'pin log '+pin)
            pins.append(dict(ref=ref,manufacturer=f['maker'],mpn=f['mpn'],use=f['function'],
                pin=pin,observed=node['signal'],kind=node['kind'],net=node['net'],
                physical_pad_count=padset.get(pin,0),intentional_open=opened))
    counts=dict(schematic=len(xml),footprints=len(board),mechanical=len(holes),features=len(marks),
                orderable=len(should),fitted=len(populated),dnp=len(optional),symbol_pins=total,
                connected_or_named_pads=npads,intentional_open=sum(p['intentional_open'] for p in pins),
                all_codes=len({(a['maker'],a['mpn']) for a in xml.values()}),
                component_codes=len({(xml[k]['maker'],xml[k]['mpn']) for k in should}))
    return dict(counts=counts,mismatches=dict(issues),optional=sorted(optional),mechanical=sorted(holes),
                features=sorted(marks)),pins


def run(folder,*,src=SRC,assembly=ELEC,archive=False,reuse=False):
    folder.mkdir(parents=True,exist_ok=True)
    layout=DESIGN/'out/physical/placement.csv'
    if archive:
        layout=assembly/'placement.csv'
    source={k.name:digest(k) for k in sorted(src.glob('*.kicad_sch'))}
    source[BOARD.name]=digest(src/BOARD.name)
    key=folder/'source.json'
    if reuse:
        if json.loads(key.read_text())!=source:
            raise ValueError('Stale observation cache')
        board=json.loads((folder/'board.json').read_text())
    else:
        board=observe(folder,src)
        write(key,source)
    xml=schematic(folder/'fresh.xml')
    where=assembly if archive else folder
    allfile=where/f'{BASE}-all.csv'
    fitfile=where/f'{BASE}-fitted.csv'
    report,pins=reconcile(board,xml,bill(assembly/'parts.csv'),rows(layout),rows(assembly/'connections.csv'),
                          rows(allfile),rows(fitfile))
    issues=report['mismatches']
    if xml!=schematic(assembly/'netlist.xml'):
        issues.setdefault('BOARD',[]).append('stored XML differs from fresh KiCad export')
    for path in [allfile,fitfile]:
        if rows(path)!=rows(folder/path.name):
            issues.setdefault('BOARD',[]).append('changed '+path.name)
    if archive:
        for name in ['connections.csv','parts.csv']:
            if rows(assembly/name)!=rows(ELEC/name):
                issues.setdefault('BOARD',[]).append('archive differs in '+name)
        if rows(layout)!=rows(DESIGN/'out/physical/placement.csv'):
            issues.setdefault('BOARD',[]).append('archive placement record')
        live={k.name:digest(k) for k in sorted(SRC.glob('*.kicad_sch'))}
        live[BOARD.name]=digest(BOARD)
        if source!=live:
            issues.setdefault('BOARD',[]).append('archive sources differ from design')
    report.update(archive=archive,board_sha256=source[BOARD.name],files={p.name:digest(p) for p in
          [layout,assembly/'parts.csv',assembly/'connections.csv',assembly/'netlist.xml',allfile,fitfile]})
    table(folder/'observed-pins.csv',pins)
    write(folder/'reconciliation.json',report)
    print(report['counts'],len(issues),'discrepancies',flush=True)
    return board,report,pins


if __name__=='__main__':
    data,report,pins=run(OUT/'live')
    if report['mismatches']:
        raise SystemExit(str(list(report['mismatches'].items())[:5]))
