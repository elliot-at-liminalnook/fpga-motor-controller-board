"""Build the KiCad electrical model and require a complete XML pin round trip.

No script-generated ERC exemptions. The explicit --partial switch outputs a separate
test design in out/ with an instrumented boundary. The final project has no fixture.
"""
import argparse
import collections
import json
import math
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET

import lands
import project
from design import BASE, CAD, OUT, LIB, TYPE, uid, circuit, Part, Pin, Page, G, V, A, P

GRID = 1.27
ROOT = uid('schematic')
HEADER = '(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0")'
BORDER = '(stroke (width 0) (type default))'


def q(s):
    return json.dumps(str(s),ensure_ascii=False)


def pos(x,y):
    return f'{x*GRID:.3f} {y*GRID:.3f}'


def prop(k,v,x,y,hide=False,size=1.27):
    h=' (hide yes)' if hide else ''
    return f'(property {q(k)} {q(v)} (at {pos(x,y)} 0) (effects (font (size {size} {size})){h}))'


def note(key,x,y,msg,size=1.9):
    return (f'(text {q(msg)} (exclude_from_sim no) (at {pos(x,y)} 0) '
            f'(effects (font (size {size} {size})) (justify left bottom)) (uuid "{uid("note",key,x,y)}"))')


def poly(points):
    pts=' '.join(f'(xy {pos(x,y)})' for x,y in points)
    return f'(polyline (pts {pts}) (stroke (width 0.254) (type default)) (fill (type none)))'


def symbol_name(p):
    if p.key.startswith("SOM.J"):
        return "Primer_25K_"+p.key.split(".")[-1]
    if p.ref.startswith('#'):
        return 'ORIGIN'
    if p.sym=='C' and p.pins['1'].name=='+':
        return 'CP'
    return p.sym


def draw_symbol(p):
    """Positions in schematic grid units. Pin order follows package numbers around the perimeter."""
    name=symbol_name(p)
    count=len(p.pins)
    rows=(count+1)//2
    small = name in ('R','C','CP','ORIGIN','TP')
    flag = name=='ORIGIN'
    prefix = '#FLG' if flag else p.ref.rstrip('0123456789')
    w=3 if small else max(7,min(16,math.ceil(max(len(s.name) for s in p.pins.values())*.68)+3))
    h=1 if small else rows+1
    xterm = w+2
    lines=[f'(symbol "{name}"', '(power)' if flag else '',
           '(pin_numbers (hide yes)) (pin_names (offset 0) (hide yes))' if small else '(pin_names (offset 1.016))',
           '(exclude_from_sim no) (in_bom yes) (on_board yes)',
           prop("Reference",prefix,0,h+2,flag),prop("Value",name,0,-h-2),
           prop("Footprint","",0,0,True),prop("Datasheet","",0,0,True),f'(symbol "{name}_0_1"']
    if name in ['C','CP']:
        for s in [-1,1]:
            lines += [poly([(s*3,0),(s*.38,0)]),poly([(s*.38,-1.5),(s*.38,1.5)])]
        if name=='CP':
            lines.extend([poly([(-2,1),(-1,1)]),poly([(-1.5,.5),(-1.5,1.5)])])
    elif name in ['ORIGIN','TP']:
        lines.append(poly([(-3,0),(-1,0),(0,1),(1,0),(0,-1),(-1,0)]))
    else:
        lines.append(f'(rectangle (start {pos(-w,h)}) (end {pos(w,-h)}) (stroke (width .254) (type default)) (fill (type background)))')
    lines.append(f') (symbol "{name}_1_1"')
    pads={}
    for i,(n,pin) in enumerate(p.pins.items()):
        left=i<rows
        y = 0 if small else rows-1-2*(i if left else count-1-i)
        x = -xterm if left else xterm
        lines.append(f'(pin {TYPE[pin.mode]} line (at {pos(x,y)} {0 if left else 180}) (length 2.54) '
                     f'(name {q(pin.name)} (effects (font (size 1.016 1.016)))) (number {q(n)} (effects (font (size 1.016 1.016)))))')
        pads[n] = (x,-y,-1 if left else 1)
    lines.append(') (embedded_fonts no))')
    return '\n'.join(line for line in lines if line), pads,h


def grid(parts,library):
    """Place parts in reading order. Four columns, balanced using contiguous bins."""
    sizes=[2*library[symbol_name(p)][2]+10 for p in parts]
    for limit in range(max(max(sizes),math.ceil(sum(sizes)/4)),165):
        columns=[[]]
        height=0
        for p,n in zip(parts,sizes):
            if height+n>limit:
                columns.append([])
                height=0
            columns[-1].append((p,n))
            height+=n
        if len(columns)<=4:
            break
    else:
        raise ValueError(f'Split sheet at {parts[0].key}, heights {sizes}')
    for i,col in enumerate(columns):
        x=49+77*i
        gap=min(8,(161-sum(n for p,n in col))//max(1,len(col)-1))
        y=34
        for p,n in col:
            yield p,x,y+n//2
            y+=n+gap


def attach(key,x,y,d,net):
    if net is None:
        return f'(no_connect (at {pos(x,y)}) (uuid "{uid(key,"NC")}"))'
    end=pos(x+3*d,y)
    assert len(net)<=27,(key,net)
    return (f'(wire (pts (xy {pos(x,y)}) (xy {end})) {BORDER} (uuid "{uid(key,"wire")}"))\n'
            f'(global_label {q(net)} (shape passive) (at {end} {180 if d<0 else 0}) (effects (font (size 1.016 1.016)) '
            f'(justify {"right" if d<0 else "left"})) (uuid "{uid(key,"global")}"))')


def path(page):
    return '/'+ROOT+'/'+uid('sheet',page.name)


def instance(p):
    return uid('part',p.key)


def part(page,p,x,y,lib):
    name=symbol_name(p)
    _,pads,h=lib[name]
    invisible=p.ref.startswith('#')
    lines=[f'(symbol (lib_id "{LIB}:{name}") (at {pos(x,y)} 0) (unit 1) (exclude_from_sim no) (in_bom yes) '
           f'(on_board yes) (dnp {"yes" if p.dnp else "no"}) (uuid "{instance(p)}")',
           prop('Reference',p.ref,x,y-h-2,invisible),
           prop('Value',p.value,x,y+h+2,False,1.12),
           prop('Footprint',p.fp if p.land else '',x,y,True),prop('Datasheet','',x,y,True)]
    if not invisible:
        lines += [prop('Function',p.key,x,y,True),prop('Manufacturer',p.maker,x,y,True),
                  prop('MPN',p.mpn,x,y,True),prop('Source',p.source,x,y,True)]
    wires=[]
    for n,pin in p.pins.items():
        lines.append(f'(pin {q(n)} (uuid "{uid(p.key,n)}"))')
        dx,dy,d=pads[n]
        wires.append(attach((p.key,n),x+dx,y+dy,d,pin.net))
    lines.append(f'(instances (project "{BASE}" (path "{path(page)}" (reference "{p.ref}") (unit 1)))))')
    return '\n'.join(lines+wires)


def title(name):
    return f'(title_block (title {q(name)}) (rev "B  /  H") (company "Dual motor controller") (comment 1 "ENGINEERING HOLD     |     NO FABRICATION OR POWER"))'


def build(c,where,partial):
    lands.write(c,where)
    project.save(where)
    pages = list(c.pages.values())
    external = c.power.copy()
    if partial:
        for net in [G,V,A,P]:
            external.setdefault(net,'Partial-design test feed')
    flags=[]
    for i,(net,desc) in enumerate(sorted(external.items()),1):
        flags.append(Part('power.'+net,f'#FLG{i:03d}',desc,'PWR_FLAG','','','',desc,{'1':Pin('PWR_FLAG','v',net)}))
    for k in range(0,len(flags),36):
        pages.append(Page(f'Feeds_{k//36+1}','Passive power sources',
                          ('Power flags declare connector, shunt and filtered feeds to the electrical checker.',
                           'Each flag has a source recorded in power-origin.csv. No flag creates a physical supply.'),flags[k:k+36]))
    lib={}
    for page in pages:
        for p in page.parts:
            src=draw_symbol(p)
            name=symbol_name(p)
            assert lib.setdefault(name,src)==src,(p.key,name)
    symbols='\n'.join(v[0] for k,v in sorted(lib.items()))
    (where/(LIB+'.kicad_sym')).write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'+symbols+'\n)\n')
    (where/'sym-lib-table').write_text('(sym_lib_table (version 7)\n  (lib (name "'+LIB+'")(type "KiCad")'
                                       '(uri "$'+'{KIPRJMOD}/'+LIB+'.kicad_sym")(options "")(descr "Board symbols"))\n)\n')
    root=[f'{HEADER} (uuid "{ROOT}") (paper "A2")',title('Revision B H   /   Circuit index'),'(lib_symbols)',
          note('index',13,19,'REVISION B     /     DUAL MOTOR DRIVE     /     H' + ('     /     PARTIAL' if partial else ''),4),
          note('index',13,26,'ENGINEERING HOLD     •     Review only     •     No production order or powered test',2),
          note('index',13,31,'A and B identify motors.  U, V and W identify phase leads.  Double-click a sheet to open the complete circuit section.',1.75)]
    for i,page in enumerate(pages):
        sheet=uid('sheet',page.name)
        short=page.name+'.kicad_sch'
        x,y=14+(i%5)*89,42+(i//5)*15
        assert y<278,(page.name,i)
        root.extend([f'(sheet (at {pos(x,y)}) (size {pos(83,10)}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) '
                     f'(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0)) (uuid "{sheet}")',
                     f'(property "Sheetname" {q(page.name)} (at {pos(x+1,y-1)} 0) (effects (font (size 1.524 1.524)) (justify left bottom)))',
                     prop('Sheetfile',short,x,y+10,True),
                     f'(instances (project "{BASE}" (path "/{ROOT}" (page "{i+2}")))))',
                     note('index',x+3,y+6,f'{i+2:02d}     {page.title}',1.56)])
        body=[f'{HEADER} (uuid "{uid("file",page.name)}") (paper "A3")',title(page.title),'(lib_symbols']
        for sym in sorted({symbol_name(p) for p in page.parts}):
            body.append(lib[sym][0].replace(f'(symbol "{sym}"',f'(symbol "{LIB}:{sym}"',1))
        body+=[')',note(page.name,14,18,page.title,3.15)]
        for j,msg in enumerate(page.notes):
            body.append(note(page.name,14,24+j*4,msg,1.72))
        for p,x,y in grid(page.parts,lib):
            body.append(part(page,p,x,y,lib))
        body.append('(embedded_fonts no))')
        (where/short).write_text('\n'.join(body)+'\n')
    root.extend(['(sheet_instances (path "/" (page "1")))','(embedded_fonts no))'])
    (where/(BASE+'.kicad_sch')).write_text('\n'.join(root)+'\n')


def readback(c,xml):
    root = ET.parse(xml).getroot()
    parts={p.attrib['ref']:p for p in root.findall('./components/comp')}
    assert set(parts)==set(c.byref),sorted(set(parts)^set(c.byref))[:10]
    for ref,p in parts.items():
        assert (p.findtext('value'),p.findtext('footprint'))==(c.byref[ref].value,c.byref[ref].fp),ref
    table={}
    for net in root.findall('./nets/net'):
        for nd in net.findall('node'):
            key=nd.attrib['ref'],nd.attrib['pin']
            assert key not in table,key
            name=net.attrib['name']
            table[key]=None if name.startswith('unconnected-(') else name
    wanted={(p.ref,n):pin.net for p in c.parts.values() for n,pin in p.pins.items()}
    errors=[(k,wanted.get(k),table.get(k)) for k in wanted.keys()|table.keys() if wanted.get(k)!=table.get(k)]
    assert not errors,(len(errors),sorted(errors)[:10])
    return f'{len(parts)} components, {len(wanted)} pin assignments, {len(c.nets())} named nets'


def verify(c,where,out,partial=False):
    out.mkdir(parents=True, exist_ok=True)
    path=where/(BASE+'.kicad_sch')
    subprocess.run(['kicad-cli','sch','erc','--format','json','--severity-all','-o',out/'erc.json',path],check=True)
    subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',out/'netlist.xml',path],check=True)
    print('KiCad XML matches',readback(c,out/'netlist.xml'))
    issues = [(s['path'],v) for s in json.loads((out/'erc.json').read_text())['sheets'] for v in s['violations']]
    if issues:
        print('ERC findings',collections.Counter(v['type'] for s,v in issues))
        for s,v in issues[:4]:
            print(s,v['description'],', '.join(i['description'] for i in v.get('items',[])))
        if not partial:
            raise SystemExit('ERC is not clean')
    else:
        print('ERC clean')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--partial',action='store_true')
    cli.add_argument('--leg',action='store_true')
    cli.add_argument('--read-only',action='store_true')
    args=cli.parse_args()
    partial=args.partial or args.leg
    c=circuit('AU' if args.leg else None)
    out=OUT/('partial' if partial else 'electrical')
    where=out/'kicad' if partial else CAD
    if not args.read_only:
        build(c,where,partial)
    c.pinlog(out)
    if not args.leg:
        import module
        module.export(c,out)
    verify(c,where,out,partial)
