"""Apply specific manufacturer notices to exact orders and audit the source coverage.

A hit in a replacement column is not a discontinuation. A zero keyword count
cannot clear a part. Keep the remaining lot and errata review open in both cases.
"""
from collections import Counter,defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path
import re
import subprocess

from inventory import ROOT,digest,index,rows,table,write,PADS
from part_evidence import (HERE,LIVE,MISSING,PARTIAL,Sources,read,need,observe,
                           verify_sha,sets,unique)

PREVIOUS={'AM26LV32EIPWR':'AM26LV32EIPWR-P','UCC21750DWR':'UCC21750DW'}
JACK='7499010121A'
DIODE='BAT54H,115'
LINK='B40910A0107M100'
BUCK='LM5164DDAR'
# PCN 20240409000.1 page 1, independent of the layout examples in thermal_pad.py.
# Rotate the left drawing to put lead 1 in the upper left before comparing spans.
SITES={'ASH':('ASESH','4206322-6/L',(1.65,2.65),(2.40,3.10),127),
       'MEX':('FMX','4214849/B',(2.11,2.80),(2.71,3.40),125)}
SEARCH=('Part sheet','Device sheet','Package, ordering, pins and limits',
        'Current product check','Ordering and dimensions','Supplement','Land pattern')
TERMS={'errata':r'\berrat(?:a|um)\b','revision':r'\b(?:revision|change)\s+history\b',
       'notice':r'\b(?:product|process)\s+change\s+(?:notice|notification)\b',
       'withdrawal':r'\b(?:obsolete|end[ -]of[ -]life|discontinued|NRND)\b'}


@lru_cache(maxsize=None)
def pages(path,sha):
    verify_sha(path,sha)
    raw=subprocess.run(['pdftotext','-layout',str(path),'-'],check=True,capture_output=True,text=True).stdout
    return raw.rstrip('\f').split('\f')


def letters(text):
    return re.sub('[^A-Z0-9]','',text.upper())


def check_document(name,item,document,parts):
    """Check independently transcribed order, page and role against retained bytes."""
    date.fromisoformat(item['date'])
    need(item['url'].startswith('https://mm.digikey.com/') and item['orders'] and item['fact'].endswith('.'),
         'Missing citation '+name)
    need(letters(name) in letters(' '.join(document)),'Missing identifier '+name)
    need(all(0<int(page)<=len(document) for page in item['pages'].split(',')),'Notice page '+name)
    tokens=[set(t.split()) for t in document]
    sets(set.union(*tokens)&set(parts),item['orders'],'Order rows in '+name)
    for code,number in item['orders'].items():
        need(item['maker']==parts[code]['maker'] and 0<number<=len(tokens) and code in tokens[number-1],
             'Wrong manufacturer or exact row '+code+' '+name)
        if item['topic']=='Replacement':
            need(code in PREVIOUS and any(t.split()[:2]==[PREVIOUS[code],code]
                 for t in document[number-1].splitlines()),'Reversed discontinuance '+code)
        else:
            need('PDN Number' not in ' '.join(document),'Review withdrawal role '+name)
    if name=='20240409000.1':
        need(BUCK in item['orders'],'Missing LM5164 order')
        for key,(site,*_) in SITES.items():
            need(any(t.split()[:2]==[site,key] for t in document[1].splitlines()),'Wrong assembly origin '+key)


def regulator(patches,volumes):
    out=[]
    for code,(site,drawing,small,big,foil) in SITES.items():
        def select(seq):
            return [r for r in seq if r['ref']=='U801' and r['mpn']==BUCK and r['drawing']==drawing]
        shape=index([r for r in select(patches) if r['trial']=='center'],'size')
        sets(('minimum','maximum'),shape,'Underside spans')
        for name,dims in [('minimum',small),('maximum',big)]:
            need((float(shape[name]['width_mm']),float(shape[name]['length_mm']))==dims,
                 'Underside and notice disagree '+site+' '+name)
        v,=[r for r in select(volumes) if int(r['foil_um'])==foil and r['example_foil']=='True']
        w,h=[float(v[k]) for k in ('example_w_mm','example_h_mm')]
        need((w,h)==big,'Wrong example opening '+site)
        board=float(v['board_mm3'])
        ref=float(v['example_mm3'])
        need(abs(100*(board/ref-1)-float(v['vs_example_pct']))<.0001,'Volume mismatch')
        out.append(dict(ref='U801',mpn=BUCK,origin=code,assembly_site=site,notice='20240409000.1',
            drawing=drawing,minimum_w_mm=small[0],minimum_h_mm=small[1],maximum_w_mm=big[0],
            maximum_h_mm=big[1],foil_um=foil,example_mm3=ref,board_mm3=board,
            delta_pct=v['vs_example_pct'],outside_smallest_metal_pct=shape['minimum']['print_outside_common_pct'],
            lot_confirmed=False))
    return out


def screen(item):
    path=ROOT/item['path']
    doc=pages(path,item['sha256'])
    found={k:' '.join(str(i+1) for i,p in enumerate(doc) if re.search(regex,p,re.I))
           for k,regex in TERMS.items()}
    # Production status applies only to a whole code on its own ordering row.
    active=' '.join(str(i+1) for i,p in enumerate(doc) if any(
        line.split()[:3]==[item['mpn'],'Active','Production'] for line in p.splitlines()))
    if found['withdrawal']:
        need(active and item['kind']=='Package, ordering, pins and limits',
             'Review a possible withdrawal '+item['mpn'])
    if found['errata']:
        mentions={t.strip().lower() for p in doc for t in p.splitlines() if re.search(TERMS['errata'],t,re.I)}
        need(all(any(y in l for y in ['erratum@infineon.com','notification of documentation updates',
              'data sheets and errata','changes, updates, revisions or errata']) for l in mentions),
             'Inspect new erratum '+item['mpn'])
    return dict(mpn=item['mpn'],source_id=item['source_id'],pdf_sha256=item['sha256'],active_pages=active,
                text_pages=sum(bool(p.strip()) for p in doc),pdf_pages=len(doc),**found)


def citations(sources):
    matches=defaultdict(list)
    links={(row['mpn'],row['sha256']):row for row in sources.items if row['kind'].startswith('Change notice.')}
    for name,a in sources.changes.items():
        for code,page in a['orders'].items():
            link=links[code,a['sha256']]
            matches[code].append(dict(maker=a['maker'],mpn=code,notice=name,date=a['date'],
                topic=a['topic'],order_page=page,change_pages=a['pages'],source_id=link['source_id'],
                fact=a['fact'],sha256=a['sha256'],url=a['url']))
    return matches


def summaries(sources,parts,scans):
    hits=citations(sources)
    inputs=defaultdict(list)
    for s in scans:
        inputs[s['mpn']].append(s)
    sets(sources.parts,inputs,'Original sheet review')
    positions=Counter(x['mpn'] for x in parts.values())
    sets(sources.parts,positions,'Positions')
    result=[]
    for code,part in sorted(sources.parts.items()):
        reviewed=inputs[code]
        facts=[x['notice']+'. '+x['fact'] for x in sorted(hits[code],key=lambda x:x['date'])]
        if code==JACK:
            facts.append('Würth PCN_UtRJ45LAN_20240726 p1 corrects the temperature range from 0 to 70 °C to −40 to 85 °C. The hardware stayed the same.')
        if code==DIODE:
            facts.append('Nexperia CN-202308011F, PCN row 195, separates the BAT54H commercial and Q grades. Revision 4 p6 removes automotive qualification from BAT54H.')
        if code==LINK:
            facts.append('TDK June 2026 p9 retains the 125 °C rating and leaves 135 °C blank on the 80 V row.')
        flag=' '.join(x['source_id']+' p'+x['errata'] for x in reviewed if x['errata'])
        line=' '.join(facts) if facts else 'No applicable notice established from the retained set.'
        if flag:
            line+=' The errata keyword appears in support or notification details at '+flag+'.'
        if any(x['withdrawal'] for x in reviewed):
            page=next(x['active_pages'] for x in reviewed if x['withdrawal'])
            line+=' TI lists the exact code in active production on PDF p'+page+'. Withdrawal text applies to other codes.'
        result.append(dict(maker=part['maker'],mpn=code,positions=positions[code],
              documents=len(reviewed),notices=len(facts)-(code==LINK),errata_locations=flag,
              status=PARTIAL if facts else MISSING,evidence=line,
              next='Check the manufacturer’s current notices and errata for the exact suffix and lot. Record any outstanding changes.'))
    return result


def counts(sources,coverage,matches,scans):
    def linked(x):
        return int(x['notices'])>0
    return dict(orders=len(coverage),notices=len(sources.changes)+2,exact_rows=len(matches),
         parts_with_notices=sum(linked(x) for x in coverage),
         positions_with_notices=sum(int(x['positions']) for x in coverage if linked(x)),
         screened=len(scans),explicit_errata=sum(bool(r['errata']) for r in scans),
         status=dict(Counter(x['status'] for x in coverage)))


def validate(e):
    folder=e.folder
    actual=rows(folder/'manufacturer-changes.csv')
    scans=rows(folder/'revision-scan.csv')
    unique([(r['mpn'],r['notice']) for r in actual],'notice row')
    selected=[i for i in e.sources.items if i['kind'] in SEARCH and i['path'].lower().endswith('.pdf')]
    sets([(a['source_id'],a['mpn'],a['sha256']) for a in selected],
         [(a['source_id'],a['mpn'],a['pdf_sha256']) for a in scans],'Data sheet screening')
    unique([r['source_id'] for r in scans],'screened source')
    def equal(a,b,what):
        need([{k:str(v) for k,v in r.items()} for r in a]==b,'Changed '+what)
    equal([x for items in citations(e.sources).values() for x in items],actual,'notice citation')
    overview=rows(folder/'notice-review.csv')
    equal(summaries(e.sources,e.parts,scans),overview,'notice coverage')
    equal(regulator(rows(folder/'dda-patches.csv'),rows(folder/'dda-print.csv')),
          rows(folder/'regulator-sites.csv'),'regulator origin')
    need(read(folder/'notices.json')['counts']==counts(e.sources,overview,actual,scans),
         'Unreconciled notice summary')
    return index(overview,'mpn')


def run(folder=LIVE):
    rev,_=observe(folder)
    board=read(folder/'board.json')
    parts={r:x for r,x in board.items() if x['mpn'] and x['mpn'] not in PADS}
    sources=Sources(folder)
    sources.reconcile(board)
    files=[folder/f for f in ('board.json','dda-patches.csv','dda-print.csv','devices.json','ti.json','chip-sources.json')]
    files.extend(HERE/k for k in ['notices.py','part_evidence.py','changes.json','packing-sources.json','maker-sources.json'])
    for name,source in sources.changes.items():
        path=ROOT/source['path']
        files.append(path)
        check_document(name,source,pages(path,source['sha256']),sources.parts)
    jack=sources.other['files']['WE-PCN-20240726']
    need(JACK in pages(ROOT/jack['path'],jack['sha256'])[0].split(),'Wrong jack notice')
    from packing import check_bat
    check_bat(files)
    targets=[a for a in sources.items if a['kind'] in SEARCH and a['path'].lower().endswith('.pdf')]
    files.append(ROOT/jack['path'])
    files.extend(ROOT/a['path'] for a in targets)
    scans=[screen(a) for a in targets]
    coverage=summaries(sources,parts,scans)
    matches=[x for value in citations(sources).values() for x in value]
    sites=regulator(rows(folder/'dda-patches.csv'),rows(folder/'dda-print.csv'))
    names={}
    for name,data in [('revision-scan',scans),('manufacturer-changes',matches),
                      ('notice-review',coverage),('regulator-sites',sites)]:
        file=folder/(name+'.csv')
        table(file,data)
        names[file.name]=digest(file)
    stats=counts(sources,coverage,matches,scans)
    write(folder/'notices.json',dict(board_sha256=rev,inputs={str(p.relative_to(ROOT)):digest(p)
          for p in sorted(set(files))},files=names,counts=stats))
    print(stats)


if __name__=='__main__':
    run()
