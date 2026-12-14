"""Read exact-order passive pack labels and the diode change notice.

Manufacturer files stay in the local cache. Never open the spreadsheet in
an office application. This reader accepts only a digest-pinned XML subset.
"""
from collections import Counter,defaultdict
import hashlib
import json
import re
import subprocess
from zipfile import ZipFile
import xml.etree.ElementTree as ET

from inventory import BOARD,ROOT,digest,table,write,rows
from part_evidence import HERE,LIVE,read,need,sets,verify_sha

BAT='BAT54H,115'
TIMING='CC0603JRNPO9BN131'
REGISTER=HERE/'packing-sources.json'


def strip(text):
    return ' '.join(text.replace('\u200b','').split())


def pages(file,first=1,last=1):
    return subprocess.check_output(['pdftotext','-layout','-f',str(first),'-l',str(last),file,'-'],text=True)


def notice_row(path):
    verify_sha(path,'91ec5ec09579ac06275ee71990475066d700e02cb7b1866e4dc93f7c80ccdc3c')
    with ZipFile(path) as z:
        def xml(key):
            f=z.getinfo('xl/'+key+'.xml')
            need(f.file_size<4000000,'Document member size')
            data=z.read(f)
            need(b'<!DOCTYPE' not in data and b'<!ENTITY' not in data,'Unexpected XML')
            return ET.fromstring(data)
        workbook=xml('workbook')
        tab=workbook.find('.//{*}sheet')
        need(tab.get('name')=='PCN' and tab.get('sheetId') is not None,'Wrong notice sheet')
        rel=next(v for k,v in tab.attrib.items() if k.endswith('}id'))
        rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        need(any(v.get('Id')==rel and v.get('Target')=='worksheets/sheet1.xml' for v in rels),
             'Unexpected sheet link')
        strings=[''.join(i.itertext()) for i in xml('sharedStrings')]
        sheet=xml('worksheets/sheet1')
        d={}
        for cell in sheet.findall('.//{*}c'):
            k=cell.get('r')
            if k not in ('C195','E195','H195','J195'):
                continue
            need(k not in d and cell.get('t')=='s' and cell.find('{*}f') is None,'Wrong product record')
            d[k]=strings[int(cell.findtext('{*}v'))]
    need(d==dict(C195='BAT54H',E195='SOD123F',H195='BAT54H-Q',J195='SOD123F'),'Wrong product change')
    return d


def ordering(record):
    need(hashlib.sha256(record['fact'].encode()).hexdigest()==record['fact_sha256'],'Changed observation')
    name,plating,date=record['fact'].splitlines()
    need(name.split(' | ')==['934059278115',BAT,'BAT54H','SOD123F (SOD2)','RFS','1'],
         'Wrong device number or moisture level')
    need(plating.split(' | ')[1:4]==['Tin solder','Tin (Sn)','7440-31-5'],'Unverified finish')
    need(date=='Report created on 2026-12-13 14:06:06 CET+0100','Order report date')
    need(record['source_sha256'] is None and len(record['normalized_report_sha256'])==64,
         'Unarchived declaration must have a text hash only')


def check_bat(inputs):
    refs=read(REGISTER)
    ordering(refs['order'])
    src=HERE/'maker-online.json'
    web=read(src)
    inputs.extend([REGISTER,src])
    notice,cross,carrier,sheet=[ROOT/doc['path'] for doc in
                                 (refs['notice'],refs['cross'],web['bat-carrier'],web['bat-current'])]
    for key in ['notice','cross']:
        verify_sha(ROOT/refs[key]['path'],refs[key]['sha256'])
    for key in ['bat-current','bat-carrier']:
        verify_sha(ROOT/web[key]['path'],web[key]['sha256'])
    inputs.extend([notice,cross,carrier,sheet])
    need(refs['cross']['url'] in ''.join(pages(notice,2,2).split()),'Unrelated notice and matrix')
    locations=notice_row(cross)
    need('SOD123F 115 115 or X 180 x 8 3000' in strip(pages(carrier)) and
         'Cathode band in Q1/T1-Q2/T3' in strip(pages(carrier,2,2)),'Diode carrier')
    data=strip(pages(sheet,2,2))
    need('BAT54H SOD123F' in data and 'BAT54H AG' in data,'Diode type or marking')
    return dict(terminal='Tin post-plating in manufacturer declaration',msl='1',code=BAT,package='SOD123F',
        marking='AG, cathode band at pin 1',reel_mm=180,tape_mm=8,quantity=3000,
        location=locations,charge='Commercial part. Confirm delivered reel, finish and applicable date codes.')


def dim(text,key):
    m=re.findall(r'\b'+key+r'\s+([.0-9]+)mm\s+\+/-([.0-9]+)mm\b',text)
    need(len(m)==1,'Missing printed size '+key)
    base,spread=map(float,m[0])
    return [round(base-spread,5),round(base+spread,5)]


def chip(spec,family,text):
    code=spec['code']
    text=strip(text)
    need(text.startswith(code+' '),'Incorrect order sheet')
    values=json.loads(family['dimensions_mm'])
    printed={k:dim(text,k) for k in values}
    for k,(lo,hi) in printed.items():
        need(0.<lo<=hi and spec['dims_mm'][k]==[lo,hi] and values[k][0]<=lo<=hi<=values[k][1],
             'Exact sheet outside family envelope '+code+' '+k)
    tape=re.search(r'Packaging T&R, (\d+)mm(?:, (Paper|Plastic) Tape)?',text)
    qty=re.search(r'Packaging Quantity (\d+)',text)
    msl=re.search(r'\bMSL (\d+)',text)
    life=re.search(r'Shelf Life (\d+) Weeks',text)
    finish=re.search(r'Termination (Tin|Flexible Termination)\b',text)
    need(tape and finish and '7 inch' in family['packing'],'Review reel details '+code)
    size=int(tape[1])
    need(size==(180 if spec['maker']=='KEMET' else 178),'Wrong nominal reel '+code)
    need((finish[1]=='Flexible Termination')==code.endswith('AUTO'),'Wrong flexible termination '+code)
    if spec['component']=='capacitor':
        need(tape[2]==('Paper' if code.startswith('CC0603') else 'Plastic') and qty,
             'Wrong capacitor tape or count '+code)
    if code==TIMING:
        need('Capacitance 130 pF' in text and 'Tolerance 5%' in text and 'Voltage DC 50 VDC' in text
             and qty[1]=='4000' and printed['B']==[.2,.5],'Timing capacitor packing or specifications')
    return dict(code=code,exact_file_sha256=spec['sha256'],maker=spec['maker'],case=spec['case'],
               reel_mm=size,tape=tape[2] or '',quantity=qty[1] if qty else '',termination=finish[1],
               shelf_weeks=life[1] if life else '',msl=msl[1] if msl else '',
               max_height_mm=printed['T'][1],max_length_mm=printed['L'][1],max_width_mm=printed['W'][1],
               lead_mm=json.dumps({k:v for k,v in printed.items() if k.startswith('B')},sort_keys=True),
               narrower=', '.join(k for k,v in printed.items() if v!=values[k]),
               scope='Printed first page. Blank fields have no result here. Verify against incoming material.')


def packing_key(code):
    if code.startswith('RT'):
        return 'yageo-rt',6,'Table 3'
    if code.startswith('RC'):
        return 'yageo-rc',7,'Table 4'
    if code.startswith('CC'):
        return ('yageo-gpnp',16,'Table 14') if 'NPO' in code else ('yageo-gphc',10,'Table 8 and footnote')
    if code.endswith('AUTO'):
        return 'kemet-c1012',10,'Table 2B'
    if code=='C1206C102KGRACTU':
        return 'kemet-c1010',7,'Table 2A'
    if code=='C1206C222JAGACTU':
        return 'kemet-c1003',10,'Table 2A'
    raise ValueError('No reel reference for '+code)


def packing_row(book,code,outline):
    """Use the 7 inch column, including manufacturer quantity exceptions."""
    family,page,table=packing_key(code)
    text=strip(book).replace(',','')
    if family=='yageo-rc':
        m=re.search(code[:6]+r' (\d+) (\d+) (\d+) --- --- ---',text)
        need(m and 'PAPER TAPING REEL (R)' in text and '7" (178 mm)' in text,'RC tape order')
        return int(m[1]),'Paper',178
    if family=='yageo-rt':
        need(code.startswith('RT0603') and 'RT0100 RT0201 RT0402 RT0603' in text and
             'Paper/PE taping reel (R) 7" (178 mm) 10000 10000 10000 5000' in text,'RT reel')
        return 5000,'Paper/PE',178
    if family.startswith('kemet'):
        m=re.search(outline+r' '+code[1:5]+r' [0-9.]+\s*±\s*[0-9.]+ 0 0 (\d+) (\d+)',text)
        need(m and table in text,'KEMET outline or packaging '+outline)
        return int(m[1]),'Plastic',180
    need('180 MM / 7 INCH' in text and table.split(' and')[0] in text,'Wrong book or reel')
    if code.startswith('CC0603'):
        need('0603 0.8 ± 0.1 mm 8 mm 4000 ---' in text,'CC0603 thickness class')
        return 4000,'Paper',180
    if code.startswith('CC0805'):
        section=text.split('0805 0.85 ±',1)[1].split('1206',1)[0]
        need('1.25 ± 0.2 mm 8 mm --- 3000' in section and outline=='EB','CC0805 thickness class')
        return 3000,'Plastic',180
    section=text.split('1210 1.25 ±',1)[1].split('1.15 ± 0.15 mm 12 mm',1)[0]
    if code=='CC1210KKX7R0BB225':
        need('2.0 ± 0.2 mm 8 mm --- 2000' in section and outline=='G3','2.0 mm capacitor class')
        return 2000,'Plastic',180
    need(code=='CC1210KKX7R8BB226' and outline=='GC' and
         '1000 2.5 ± 0.2/0.3 mm 8 mm --- --- --- 500*' in section and
         '22uF 10V to 25V' in text,'Wrong capacitor reel or missing pack exception')
    return 500,'Plastic',180


def match_reel(record,family,book):
    code=record['code']
    _,page,loc=packing_key(code)
    qty,tape,size=packing_row(book,code,family['outline'])
    compare=record['quantity'] and int(record['quantity'])!=qty
    need(tape==record['tape'] or not record['tape'],'Carrier construction mismatch')
    return dict(family_quantity=qty,family_tape=tape,family_reel_mm=size,
                nominal_difference_mm=size-record['reel_mm'],packing_page=page,packing_table=loc,
                quantity_conflict=bool(compare))


def run(folder):
    source=folder/'chip-sources.json'
    family=folder/'chip-families.csv'
    cache=folder/'board.json'
    items=read(source)
    fam={r['code']:r for r in rows(family)}
    sets(items,fam,'Passive orders')
    inputs=[source,family,cache,HERE/'packing.py']
    bat=check_bat(inputs)
    parts=defaultdict(list)
    for p in read(cache).values():
        parts[p['mpn']].append(p)
    need(len(parts[BAT])==12 and len(parts[TIMING])==1,'Changed high priority population')
    books={}
    records=[]
    for code,spec in sorted(items.items()):
        pdf=ROOT/spec['path']
        verify_sha(pdf,spec['sha256'])
        inputs.append(pdf)
        fitted=sum(not p['dnp'] for p in parts[code])
        rec=chip(spec,fam[code],pages(pdf))
        stem,page,_=packing_key(code)
        book=ROOT/'docs/datasheets/revb'/(stem+'.pdf')
        if book not in books:
            books[book]=pages(book,page,page)
            inputs.append(book)
        verify_sha(book,fam[code]['family_sha256'])
        rec.update(match_reel(rec,fam[code],books[book]))
        records.append(dict(**rec,placements=len(parts[code]),fit=fitted))
    need(len(records)==81 and sum(t['placements'] for t in records)==854,'Incomplete passive reel table')
    dest=folder/'chip-packing.csv'
    table(dest,records)
    key='packing'
    write(folder/(key+'.json'),dict(board_sha256=digest(BOARD),files={dest.name:digest(dest)},diode=bat,
          inputs={str(p.relative_to(ROOT)):digest(p) for p in sorted(inputs)},
          scope='Vendor declarations, exact pages and relative package checks. No lot inspection or availability claim.'))
    for k in ('narrower','quantity','reel_mm','termination','msl','shelf_weeks','family_quantity','quantity_conflict'):
        print(k,Counter(t[k] for t in records))
    print('Nexperia cross-reference',bat['location'])


if __name__=='__main__':
    run(LIVE)
