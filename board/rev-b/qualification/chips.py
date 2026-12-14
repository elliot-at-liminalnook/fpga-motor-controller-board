"""Maker dimensions and overlap for YAGEO Group order-specific passive sheets.

Only use text printed in the first-page drawing and specifications. A
library size, value or copied design field is never a dimensional source.
"""
from pathlib import Path
import math
import re
import sys
import subprocess
from inventory import DESIGN,ROOT,digest,write,table,OUT

# C, Y, X in manufacturer notation. B is the recommended medium-density
# mounting option. V1/V2 are checked against the actual courtyard separately.
PATTERNS={
    'C1210J155K1RACAUTO':('1012',13,'3B',1.49,1.42,2.91,4.95,3.41),
    'C0805J104K1RACAUTO':('1012',13,'3B',.89,1.24,1.56,3.57,2.11),
    'C1206C222JAGACTU':('1003',12,'3',1.50,1.15,1.80,4.70,2.30),
    'C1206C102KGRACTU':('1010',9,'3',1.50,1.15,1.80,4.70,2.30)}
FAMILIES={
    '1012':('KEM_C1012_X7R_OPENMODE_SMD','10/25','521381b50477119b676c65d886e01e3571c68ca39420a50a435d1ee5818cb48e'),
    '1010':('KEM_C1010_X7R_HV_SMD','2026-03-03','cdf5fe20a6c7c93df4c7e8653a8e63d113b9d600b83eddaf8339b77e9f85db78'),
    '1003':('KEM_C1003_C0G_SMD','2025-02-20','02d179914aeb9585eb2229ba8e18ef9d6b01c77c056de2af295d6950a2a5cc0d')}


def land_sheet(code):
    key,page,number,c,y,x,v1,v2=PATTERNS[code]
    label,date,want=FAMILIES[key]
    path=ROOT/'docs'/'datasheets'/'revb'/f'kemet-c{key}.pdf'
    if digest(path)!=want:
        raise ValueError('Check the original maker revision for '+code)
    return dict(url='https://yageogroup.com/content/datasheet/asset/file/'+label,revision=date,
            pages=f'{page}, table {number} density B',path=str(path.relative_to(ROOT)),
            sha256=want,C_mm=c,Y_mm=y,X_mm=x,V1_mm=v1,V2_mm=v2)

sys.path.insert(0,str(DESIGN))
from passive_check import parse,number
SOURCE=ROOT/'docs'/'datasheets'/'revb-parts'
MAKERS=('Yageo','KEMET')
PAIR='Nonpolarized two-terminal component. Either orientation is electrically equivalent.'


def intervals(text):
    """Signed length, width, thickness and electrode tolerances from the printed table."""
    fields={}
    for line in text.replace('\u200b','').splitlines():
        m=re.match(r'\s*(L|W|T|B[12]?)\s+([\d.]+)mm\s+\+/-([\d.]+)mm(\s|$)',line)
        if m:
            name,value,error=m.groups()[:3]
            if name in fields or not 0<float(error)<float(value):
                raise ValueError('Ambiguous or nonpositive dimension '+name)
            v=float(value)
            e=float(error)
            fields[name]=[round(v-e,6),round(v+e,6)]
    if set(fields) not in [{'L','W','T','B'},{'L','W','T','B1','B2'}]:
        raise ValueError('Missing length or terminal dimensions '+str(fields))
    return fields


def read_sheet(maker,code):
    if maker not in MAKERS or not re.fullmatch('[A-Z0-9-]+',code):
        raise ValueError('Invalid manufacturer query')
    log=(DESIGN/'passives.md').read_text()
    path=SOURCE/(code+'.pdf')
    hashcode=digest(path)
    url='https://yageogroup.com/download/specsheet/'+code
    registered=[row for row in log.splitlines() if f'[{code}]({url})' in row]
    if len(registered)!=1 or hashcode not in registered[0]:
        raise ValueError('Unmatched maker sheet or hash '+code)
    text=subprocess.check_output(['pdftotext','-layout','-f','1','-l','1',path,'-'],text=True)
    body=intervals(text)
    sheet=parse(code,text)
    if bool(sheet.watt)!=('B2' in body):
        raise ValueError('Termination diagram changed '+code)
    clean=' '.join(text.replace('\u200b','').split())
    temp=re.search(r'Temperature Range ([-+0-9]+)/([+0-9]+)°C',clean)
    date=re.search(r'Generated (\d\d?/\d\d?/\d{4})',clean)
    if not temp or not date or not clean.startswith(code+' '):
        raise ValueError('Wrong order code, missing temperature range or issue date '+code)
    # The order-specific YAGEO site carries both legacy brands.
    name='KEMET' if re.fullmatch(r'C\d{4}.+',code) else 'Yageo'
    if maker!=name:
        raise ValueError('Brand family mismatch '+code)
    return dict(maker=maker,code=code,url=url,sha256=hashcode,path=str(path.relative_to(ROOT)),
            revision='Generated '+date[1]+' (no revision code)',pages='1, outline, dimensions and specifications',
            dims_mm=body,case=sheet.size,component='resistor' if sheet.watt else 'capacitor',
            land_source=land_sheet(code) if maker=='KEMET' else None,
            nominal=sheet.val,unit='ohm' if sheet.watt else 'F',tolerance=sheet.tol,
            DC_limit_V=sheet.volt,W_at_70C=sheet.watt or None,coefficient=sheet.temp,
            temperature_C=list(map(int,temp.groups())),polarity=PAIR)


def axis_overlap(land,dim,side,dx=0.):
    """Worst X intersection on the centerline for an end electrode.

    For a fixed length the shortest electrode is worst. The intersection
    of two intervals is concave before clipping, so either endpoint of
    the length or translation range bounds the minimum.
    """
    x,y,w,h=land['xywh']
    start,stop=side*x-w/2.,side*x+w/2.
    b=dim['B2' if 'B2' in dim else 'B'][0]
    val=min(min(stop,l/2+q)-max(start,l/2+q-b) for l in dim['L'] for q in [-dx,dx])
    return round(val,6),round(stop-dim['L'][1]/2.,6),round(h-dim['W'][1],6)


def inspect(f,d):
    dim=d['dims_mm']
    errors=[]
    if f['footprint'].split('_')[-2]!=d['case']:
        errors.append('case')
    val,*extra=f['value'].split()
    if not math.isclose(number(val),d['nominal'],abs_tol=0.,rel_tol=1.e-9):
        errors.append('circuit value')
    if d['component']=='capacitor':
        if 'C0G' in extra and d['coefficient']!='C0G':
            errors.append('specified dielectric')
        if str(d['DC_limit_V'])!=extra[0].rstrip('V').replace('k','000'):
            errors.append('printed voltage')
    pads=sorted(f['pads'],key=lambda v:v['pin'])
    if [p['pin'] for p in pads]!=['1','2']:
        raise ValueError('Unexpected chip terminals at '+f['ref'])
    screen=[]
    drawing=d.get('land_source')
    # Only this reviewed change to maker pitch is permitted. C1012 p13
    # gives a 0.54 mm gap, inconsistent with the 0.60 DC rule.
    move=.06 if d['code']=='C0805J104K1RACAUTO' else 0.
    for p,side in zip(pads,[-1,1]):
        if p['drill']!=[0.,0.] or set(p['layers'])!={'F.Cu','F.Paste','F.Mask'}:
            errors.append('unexpected drill or layer '+p['pin'])
        if (p['paste_margin_mm']!=[0.,0.] or p['mask_margin_mm']!=.025 or
            p['shape'] not in ['RECT','ROUNDRECT'] or p['xywh'][1]!=0.):
            errors.append('assembly shape or margin '+p['pin'])
        if drawing:
            c,y,x=[drawing[k+'_mm'] for k in ['C','Y','X']]
            if abs(p['xywh'][0]-side*(c+move))>.001 or math.dist(p['xywh'][2:],[y,x])>.001:
                errors.append('pad dimensions or reviewed pitch at pin '+p['pin'])
        overlap,toe,width=axis_overlap(p,dim,side)
        shift=axis_overlap(p,dim,side,.10)[0]
        screen.append([overlap,toe,width,shift])
    overlap,toe,width,shift=map(min,zip(*screen))
    if min(overlap,toe)<=0.:
        errors.append('possible end overhang or lost contact')
    gap=pads[1]['xywh'][0]-pads[0]['xywh'][0]-.5*sum(p['xywh'][2] for p in pads)
    if move and gap<.60:
        errors.append('traction separation')
    if gap<.125:
        errors.append('mask web')
    return dict(ref=f['ref'],maker=d['maker'],code=d['code'],function=f['function'],
            footprint=f['footprint'],land_x_mm=pads[0]['xywh'][2],land_y_mm=pads[0]['xywh'][3],
            gap_mm=round(gap,6),
            center_delta_mm=round(abs(pads[0]['xywh'][0])-drawing['C_mm'],6) if drawing else '',
            min_overlap_mm=overlap,min_toe_mm=toe,width_spare_mm=width,
            overlap_with_point1_mm_shift=shift,max_height_mm=dim['T'][1],value=f['value'],
            pitch_exception_mm=2*move,
            result='discrepancy' if errors else 'partial' if move else 'verified within scope',
            problems=' | '.join(errors))


def solve(board,folder):
    specs={}
    points=[]
    for ref,f in sorted(board.items()):
        if f['maker'] not in MAKERS:
            continue
        code=f['mpn']
        if code not in specs:
            specs[code]=read_sheet(f['maker'],code)
        if f['maker']!=specs[code]['maker']:
            raise ValueError('Repeated code with another maker')
        points.append(inspect(f,specs[code]))
    write(folder/'chip-sources.json',specs)
    table(folder/'chip-lands.csv',points)
    print('Read',len(specs),'maker sheets and',len(points),'land pairs')
    return specs,points


if __name__=='__main__':
    import json
    folder=OUT/'live'
    _,results=solve(json.loads((folder/'board.json').read_text()),folder)
    fail=[r['ref'] for r in results if r['problems']]
    if fail:
        raise SystemExit(str(fail[:20]))
