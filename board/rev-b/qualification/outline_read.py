"""Read TI dimension callouts from the original PDF, independently of KiCad.

Top-left coordinates below locate text in PDF points on a pinned page.
Allow 1.5 points for font placement by Poppler, with zero tolerance on
dimension values. Keep this reader separate from ti.OUTLINES.
"""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET

from inventory import ROOT,table,write,digest
from part_evidence import HERE,LIVE,need,read,sets,verify_sha,observe
from ti import SPECS


# Drawing suffix and page coordinates for lead span, width, length, height,
# pitch, outside terminal width and terminal length. Multiple numbers in a
# vertical column give the two limits. A solitary x:y names one number.
FIELDS=('lead_span_x_mm','body_x_mm','body_y_mm','max_height_mm','pitch_mm',
        'terminal_width_mm','terminal_length_mm')
LOC={
 'PW0008A':('4221848/A','206:173,182 214:319,327 97:253,261 470:320 360:220 349:305,314 445:555,564'),
 'PW0014A':('4220202/B','199:162,171 208:357,366 91:268,276 450:359 362:202 359:343,351 398:576,584'),
 'PW0016A':('4220204/B','199:162,171 208:357,366 91:268,276 450:359 362:193 359:352,360 398:576,584'),
 'PW0020A':('4220206/A','199:141,150 208:379,387 91:268,276 450:380 362:175 359:370,379 398:576,584'),
 'DCT0008A':('4220784/D','212:157,165 222:342,351 108:256,265 475:343 367:207 354:322,331 419:562,570'),
 'DDA0008B':('4214849/B','204:133,141 213:317,326 107:233,241 479:319 346:177 332:305,314 450:563,572 210:593,602 113:514,522'),
 'LM5164DDAR':('4214849/B','226:176,183 233:321,328 149:255,262 443:323 335:211 327:312,319 420:515,522 231:539,546 154:476,483'),
 'D0008A':('4214825/C','187:151 196:350 78:254 477:353 351:185 343:339 329:574'),
 'DW0016B':('4221009/B','203:136,144 216:370,379 93:257,266 477:377 364:177 353:358,366 368:565,573'),
 'DWV0008A':('4218796/A','206:159+228:159 220:304,313 85:233,242 479:309 373:190 364:285,294 346:554,563'),
 'DBV0006A':('4214840/G','220:129,138 217:152,161 319:232,240 452:351 126:225 110:319,327 190:467,475'),
 'DBZ0003A':('4214838/F','230:151,160 232:175,183 333:262,270 442:170 108:272 135:341,350 213:509,517'),
 'DCK0003A':('4220745/F','232:168,177 232:193,201 315:268,276 444:197 119:272 135:324,333 214:508,516'),
 'DDC0006A':('4214841/E','225:150,159 225:173,182 331:266,274 451:154 133:246 343:352,361 199:524,533'),
 'DRL0008A':('4224486/G','242:329,338 242:133,141 325:236,245 136:388 165:205 139:314,322 169:454,463'),
 'RTE0016C':('4219117/B','258:137,146 258:137,146 348:220,229 146:356 160:469 374:568,577 281:619,627 252:437+274:437 252:437+274:437'),
 'RMQ0024A':('4221088/B','252:104,111 252:104,111 348:188,196 133:316 318:383&206:384 310:579,586 119:421&133:428 342:468 342:468'),
 'RZE0008A':('4228328/A','224:122,131 224:122,131 288:213,221 138:360 300:474 311:532,541 297:604,613'),
 'DQA0010A':('4220328/A','245:165,172 245:165,172 290:249,256 186:360 199:439 310:552,559 234:570,577'),
}
# UCC14141 has linework without a text layer in the inspected PDF.
# Independent visual reading of drawing 4225960/A, 05/2020. Page 53.
MANUAL={'UCC14141QDWNRQ1':('4225960/A',['9.97 10.63','7.4 7.6','12.73 12.93',
                                    '3.55','0.65','0.24 0.39','0.65 0.95'])}


def page_words(path,page):
    raw=subprocess.check_output(['pdftotext','-bbox','-f',str(page),'-l',str(page),path,'-'])
    node,=ET.fromstring(raw).findall('.//{*}page')
    return [(w.text,float(w.get('xMin')),float(w.get('yMin'))) for w in node.findall('{*}word')]


def read_at(words,pos):
    def at(x,y):
        hit=[w for w,u,v in words if abs(x-u)<=1.5 and abs(y-v)<=1.5]
        need(len(hit)==1,'Missing or ambiguous dimension at '+pos)
        return hit[0]
    marks=[]
    for element in re.split('[+&]',pos):
        x,yy=element.split(':')
        marks.extend(at(int(x),int(y)) for y in yy.split(','))
    return marks


def decode(marks,pos):
    raw=' '.join(marks).strip('[]')
    if re.fullmatch(r'\d+\.\d+\+\d+\.\d+ -\d+\.\d+',raw):
        nom,plus,minus=map(Decimal,re.split(r'\+| -',raw))
        pair=[nom-minus,nom+plus]
    elif '±' in raw or '+' in pos:
        nom,err=map(Decimal,re.split('±| ',raw))
        pair=[nom-err,nom+err]
    else:
        need(re.fullmatch(r'\d+\.\d+(?:[ -]\d+\.\d+)?',raw),'Check dimension '+raw)
        pair=sorted(map(Decimal,re.split('[ -]',raw)))
    need(min(pair)>0,'Nonpositive dimension at '+pos)
    return [float(q) for q in pair]


def inches(marks):
    """4214825/C p43 note 1. The bracketed mm values are rounded."""
    need(len(marks)==1 and bool(re.fullmatch(r'\.\d{3}(?:-\.\d{3})?',marks[0])),
        'Expected the controlling inch dimension')
    values=[Decimal(v)*Decimal('25.4') for v in marks[0].split('-')]
    need(min(values)>0 and values==sorted(values),'Lead span reversed')
    return list(map(float,values))


def audit(mpn,pkg,page,doc,entry):
    path=ROOT/doc['path']
    verify_sha(path,doc['sha256'])
    words=page_words(path,page)
    manual=mpn in MANUAL
    if manual:
        need(not words,'Recheck manual page '+mpn)
        drawing,values=MANUAL[mpn]
        sites=['visual']*len(values)
        marks=[s.split() for s in values]
    else:
        drawing,spec=LOC[mpn if mpn in LOC else pkg]
        sites=spec.split()
        joined=''.join(v for v,_,_ in words)
        need(pkg in joined and drawing in joined,'Check drawing '+mpn)
        marks=[read_at(words,s) for s in sites]
    expected=dict(entry['dimensions'])
    if entry['thermal_pad_xy_mm']:
        expected['thermal_x_mm'],expected['thermal_y_mm']=entry['thermal_pad_xy_mm']
    fields=[*FIELDS,*(['thermal_x_mm','thermal_y_mm'] if len(sites)>len(FIELDS) else [])]
    sets(expected,fields,'Dimension names '+mpn)
    for field,pos,v in zip(fields,sites,marks,strict=True):
        sizes=inches(v) if pkg=='D0008A' else decode(v,pos)
        original=expected[field]
        target=original if isinstance(original,list) else [original]
        yield dict(mpn=mpn,package=pkg,drawing=drawing,source=doc['path'],sha256=doc['sha256'],
                   pdf_page=page,field=field,read_method='manual' if manual else 'PDF text',
                   locations_pt=pos,units='inch' if pkg=='D0008A' else 'mm',printed=' '.join(v),results_mm=' '.join(map(str,sizes)),
                   record_mm=' '.join(map(str,target)),match=sizes==target)


def run():
    rev,_=observe(LIVE)
    current=read(LIVE/'ti.json')
    devices=current['devices']
    need(current['board_sha256']==rev,'Stale TI dimensions')
    inputs=[Path(__file__).resolve(),LIVE/'ti.json',HERE/'ti.py',HERE/'ti-sources.json']
    readings=[]
    for mpn,_,pkg,_,page,*_ in SPECS:
        d=devices[mpn]
        # TPS3700 has a DDC order code. Use the separately pinned DDC0006A
        # drawing in the TLV62569 sheet as already documented in TI.md.
        doc=d['source'] if page else d['extra'][0]
        inputs.append(ROOT/doc['path'])
        readings.extend(audit(mpn,pkg,page or 24,doc,d))
    sets(devices,{r['mpn'] for r in readings},'Package review')
    table(LIVE/'ti-outline.csv',readings)
    failures=[(r['mpn'],r['field'],r['printed'],r['record_mm']) for r in readings if not r['match']]
    result=dict(board_sha256=rev,orders=len(devices),drawings=len({r['drawing'] for r in readings}),
                readings=Counter(r['read_method'] for r in readings),failures=failures,
                inputs={str(k.relative_to(ROOT)):digest(k) for k in inputs},
                files={'ti-outline.csv':digest(LIVE/'ti-outline.csv')})
    write(LIVE/'ti-outline.json',result)
    print(result['orders'],result['drawings'],result['readings'],failures)
    need(not failures,'TI dimensions differ. Check ti-outline.csv')


if __name__=='__main__':
    run()
