"""Read exact TI order-code packing drawings. Report angles in a drawing frame only.

Positive angles turn counterclockwise on a board viewed from the top. See
CARRIERS.md for the limits of the nominal pocket versus maximum package check.
"""
from collections import Counter
import math
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

from inventory import BOARD,DESIGN,ROOT,digest,table,write
from part_evidence import HERE,LIVE,need,read,sets,verify_sha,observe

sys.path.insert(0,str(DESIGN/'independent'))
from drawings import pattern

SOURCE=HERE/'ti-carriers.json'
REPORT='https://www.ti.com/packaging/docs/carriermaterial/downloadCarrierReport?OPN='
# Top view, rightward motion of tape. Sprocket holes at the top.
TO_TOP_LEFT={'Q1':0,'Q2':90,'Q3':-90,'Q4':180}
LIMIT=.000501
COLUMNS='drawing pins per_reel diameter_mm reel_width_mm A0_mm B0_mm K0_mm P1_mm W_mm pin1'.split()


def extract(src):
    path=ROOT/src['path']
    verify_sha(path,src['sha256'])
    return subprocess.check_output(['pdftotext','-layout',path,'-'],text=True).split('\f')


def record(t,opn,drawing,*,sheet=False):
    need(len(t)==13,'Unknown tape table format '+opn)
    package=t[2] if sheet else t[1]
    match=re.fullmatch(r'([A-Z]+)(\d+)[A-Z]',drawing)
    need(match and package==match[1] and int(t[3])==int(match[2]),'Package or pin count '+opn)
    values=[int(x) for x in t[3:5]]+[float(x) for x in t[5:12]]
    need(all(math.isfinite(x) and x>0 for x in values) and t[-1] in TO_TOP_LEFT,
         'Invalid size or orientation '+opn)
    return (package,*values,t[-1])


def carrier(pages,opn,drawing):
    need(pages[0].strip().splitlines()[0].strip()=='Carrier Material Report for '+opn,
         'Wrong carrier report '+opn)
    hits={}
    for i,page in enumerate(pages,1):
        lines=page.splitlines()
        for j,line in enumerate(lines):
            tok=line.split()
            if not tok or tok[-1] not in TO_TOP_LEFT:
                continue
            # Device names wrap across rows independently of the type column.
            ident=tok[0]
            for s in lines[j+1:j+5]:
                if not s.strip() or s.split()[-1] in TO_TOP_LEFT or len(s)-len(s.lstrip())>=10:
                    break
                ident+=s.split()[0]
            need(ident==opn,'Wrapped order code differs '+ident+' vs '+opn)
            values=record(tok,opn,drawing)
            hits.setdefault(values,[]).append(i)
    need(hits and len({r[-1] for r in hits})==1,'Unknown or mixed tape orientations '+opn)
    return hits


def datasheet(pages,opn,drawing):
    hits={}
    for i,page in enumerate(pages,1):
        for line in page.splitlines():
            tok=line.split()
            if tok and tok[0]==opn and tok[-1] in TO_TOP_LEFT:
                values=record(tok,opn,drawing,sheet=True)
                hits.setdefault(values,[]).append(i)
    return hits


def page_list(values):
    return ', '.join(str(n) for n in sorted(set(values)))


def compare(opn,device,pockets,book):
    # Engineers compare both lists, including duplicate and extra reel options.
    # A missing row in a data sheet is never evidence for a packing angle.
    need(not (book.keys()-pockets.keys()),'Unmatched data sheet tape row '+opn)
    dim=device['dimensions']
    x=max(dim['lead_span_x_mm'][1],dim['body_x_mm'][1])
    y=dim['body_y_mm'][1]
    z=dim['max_height_mm']
    result=[]
    for row,pp in sorted(pockets.items()):
        rec=dict(zip(COLUMNS,row,strict=True))
        a,b=(y,x) if rec['pin1'] in ('Q2','Q3') else (x,y)
        gaps=[round(rec[k+'_mm']-v,5) for k,v in zip(('A0','B0','K0'),(a,b,z))]
        result.append(dict(mpn=opn,package=device['package'],**rec,carrier_pages=page_list(pp),
            carrier_entries=len(pp),data_sheet_pages=page_list(book.get(row,[])),
            data_sheet_entries=len(book.get(row,[])),max_a_mm=a,max_b_mm=b,max_z_mm=z,
            spare_a_mm=gaps[0],spare_b_mm=gaps[1],spare_k_mm=gaps[2],
            review_nominal=bool(min(gaps)<=0)))
    return result


def top(x,y,angle):
    r=math.radians(angle)
    return x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r)


def position(p,device,rows):
    ref=p['ref']
    need(p['side']=='top' and p['maker']=='Texas Instruments' and rows
         and all((v['mpn'],v['package'])==(p['mpn'],device['package']) for v in rows),
         'Wrong side, maker or order '+ref)
    expected=pattern('TI_'+device['package'])
    q,={v['pin1'] for v in rows}
    angle=(p['deg']+TO_TOP_LEFT[q])%360
    need(expected['pin1']=='top-left','Unsupported mounting view '+ref)
    error=0.
    for label,xywh in expected['pads'].items():
        pin,=[a for a in p['pads'] if a['pin']==label]
        x,y=top(*xywh[:2],-TO_TOP_LEFT[q])
        if label=='1':
            need((1+int(x>0)+2*int(y>0))==int(q[-1]) and x*y!=0,'Pin 1 corner '+ref)
            first=pin
        dx,dy=top(x,y,angle)
        error=max(error,abs(dx+p['x']-pin['x']),abs(dy+p['y']-pin['y']))
    need(error<=LIMIT,'Rotated or mirrored placement '+ref)
    return dict(ref=ref,mpn=p['mpn'],package=device['package'],pin1=q,
                marking=device['marking'],options=len(rows),sheet_matches=sum(bool(r['data_sheet_pages']) for r in rows),
                sheet_pages=page_list(int(n) for r in rows for n in r['data_sheet_pages'].split(', ') if n),
                x_mm=p['x'],y_mm=p['y'],board_deg=p['deg'],drawing_ccw_deg=round(angle,6),
                pad1_x_mm=first['x'],pad1_y_mm=first['y'],total_centres=len(expected['pads']),
                worst_centre_um=round(1.e3*error,6),
                min_spare_a_mm=min(r['spare_a_mm'] for r in rows),
                min_spare_b_mm=min(r['spare_b_mm'] for r in rows),
                min_spare_k_mm=min(r['spare_k_mm'] for r in rows),
                review_nominal=any(r['review_nominal'] for r in rows))


def run():
    revision,_=observe(LIVE)
    parts=read(LIVE/'board.json')
    ti=read(LIVE/'ti.json')
    need(ti['board_sha256']==revision and not any(ti['failures'].values()),'Stale TI review')
    devices=ti['devices']
    reports=read(SOURCE)
    sets(devices,reports,'TI packing sources')
    sets(devices,{p['mpn'] for p in parts.values() if p['maker']=='Texas Instruments'},'TI orders')
    inputs=[SOURCE,LIVE/'board.json',LIVE/'ti.json',Path(__file__).resolve(),
            DESIGN/'independent/drawings.py',HERE/'ti.py',HERE/'ti-sources.json']
    records={}
    for opn,dev in sorted(devices.items()):
        rpt=reports[opn]
        need(rpt['url']==REPORT+quote(opn,safe=''),'Order-code URL '+opn)
        inputs.extend(ROOT/d['path'] for d in (rpt,dev['source']))
        pockets=carrier(extract(rpt),opn,dev['package'])
        page_ids=page_list(i for pp in pockets.values() for i in pp)
        need(rpt['pages']=='Tape and reel, PDF '+page_ids,'Page locator '+opn)
        sheet=datasheet(extract(dev['source']),opn,dev['package'])
        records[opn]=compare(opn,dev,pockets,sheet)
    places=[position(p,devices[p['mpn']],records[p['mpn']]) for ref,p in sorted(parts.items())
            if p['mpn'] in devices]
    reels=[t for v in records.values() for t in v]
    table(LIVE/'carriers.csv',reels)
    table(LIVE/'carrier-placements.csv',places)
    summary=dict(orders=len(records),entries=sum(r['carrier_entries'] for r in reels),options=len(reels),
        sheet_entries=sum(r['data_sheet_entries'] for r in reels),sheet_options=sum(bool(r['data_sheet_pages']) for r in reels),
        without_sheet_tape=[k for k,v in records.items() if not any(r['data_sheet_pages'] for r in v)],
        centres=sum(r['total_centres'] for r in places),worst_um=max(r['worst_centre_um'] for r in places),
        positions=len(places),quadrant=Counter(r['pin1'] for r in places),
        review=Counter(r['mpn'] for r in places if r['review_nominal']))
    print(summary)
    write(LIVE/'carriers.json',dict(board_sha256=revision,
        inputs={str(path.relative_to(ROOT)):digest(path) for path in inputs},
        files={k:digest(LIVE/k) for k in ('carriers.csv','carrier-placements.csv')},**summary))


if __name__=='__main__':
    run()
