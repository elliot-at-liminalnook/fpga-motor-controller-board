"""Read the held Revision B archives with the Python standard library alone.

This checks that two files agree. Original design and simulation verification
still requires the workspace. Do not render or run any content from the ZIP.
"""
import argparse
from collections import Counter,defaultdict
import csv
import hashlib
from io import BytesIO,StringIO
import json
import math
from pathlib import Path
from xml.etree import ElementTree as xml
from zipfile import ZipFile

HOLD='ENGINEERING HOLD · LOCAL REVIEW ONLY'
CHECKS='feed thermal fab si xyce formal orientation sensitivity loop volume clearance motor mutation'.split()


def require(test,context):
    if not test:
        raise ValueError(context)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def tree(blob):
    with ZipFile(BytesIO(blob)) as z:
        names=set(z.namelist())
        require(len(names)==len(z.infolist()) and 'SHA256SUMS' in names,'Missing list or duplicate ZIP member')
        require(all(not Path(k).is_absolute() and '..' not in Path(k).parts for k in names),'Unexpected path')
        # These checkpoints expand to roughly 125 and 49 MB. Read in memory.
        require(sum(k.file_size for k in z.infolist())<512*1024**2,'Review archive size before opening')
        files={name:z.read(name) for name in names}
    checks=[line.split('  ',1) for line in files.pop('SHA256SUMS').decode().splitlines()]
    require(len(checks)==len(files) and {n:h for h,n in checks}=={n:digest(b) for n,b in files.items()},
            'Wrong checksums or incomplete member list')
    return files


def table(blob):
    return list(csv.DictReader(StringIO(blob.decode())))


def index(rows,key):
    answer={r[key]:r for r in rows}
    require(len(rows)==len(answer),'Duplicate '+key)
    return answer


def assembly(files,tables):
    """Trace positions directly to the schematic XML, drawing, order and machine CSVs."""
    def records(key):
        return table(files['assembly/'+key+'.csv'])
    root=xml.fromstring(files['assembly/netlist.xml'])
    components=root.findall('components/comp')
    parts={e.get('ref'):e for e in components}
    require(len(parts)==len(components),'Repeated schematic reference')
    sites=index(tables['positions'],'ref')
    drawings=index(table(files['drawings/index.csv']),'ref')
    planned=index(records('placement'),'Reference')
    full=index(records('RevB-H-all'),'Ref')
    fitted=index(records('RevB-H-fitted'),'Ref')
    require(sites.keys()==drawings.keys()==planned.keys(),'Drawing or planned positions')
    require(set(parts)=={k for k,v in sites.items() if v['action']!='mount'},'Schematic population')
    require(set(full)=={k for k,v in sites.items() if v['action'] in ('fit','omit')},'All placements')
    require(set(fitted)=={k for k,v in sites.items() if v['action']=='fit'},'Fitted placements')
    pins=Counter((u.get('ref'),u.get('pin'),n.get('name')) for n in root.findall('nets/net')
                 for u in n.findall('node') if u.get('ref') in parts)
    require(pins==Counter((r['ref'],r['pin'],r['raw_net']) for r in tables['pins']),'Schematic pin or net')
    labels={'mpn':'code','manufacturer':'maker','drawing_page':'page'}
    for ref,a in sites.items():
        fields='degrees x_mm y_mm pin1_x_mm pin1_y_mm pin1_net value zone footprint action side'.split()
        require(all(a[k]==drawings[ref][labels.get(k,k)] for k in [*fields,*labels]),'Drawing '+ref)
        identity=(a['manufacturer'],a['mpn'],a['value'],a['footprint'])
        if ref in parts:
            p=parts[ref]
            attrs={q.get('name'):q.text for q in p.findall('fields/field')}
            require(identity==(attrs['Manufacturer'],attrs['MPN'],p.findtext('value'),p.findtext('footprint')),
                    'Schematic part '+ref)
        placement=planned[ref]
        require(all(float(a[k])==float(placement[name]) for k,name in
                    [('x_mm','X_mm'),('y_mm','Y_mm'),('degrees','Degrees')]),'Planned position '+ref)
        for variant in (full,fitted):
            if ref not in variant:
                continue
            v=variant[ref]
            # Values exported to six decimals. Allow one last-place unit in
            # millimetres and degrees. Machine Y is positive up.
            require((a['footprint'].split(':',1)[-1],a['value'],a['side'])==(v['Package'],v['Val'],v['Side'])
                    and abs(float(a['x_mm'])-float(v['PosX']))<=1.e-6
                    and abs(float(a['y_mm'])+float(v['PosY']))<=1.e-6
                    and abs(math.remainder(float(a['degrees'])-float(v['Rot']),360))<=1.e-6,
                    'Machine placement '+ref)
    ordered=[]
    for name in ('component-bom','lands-only'):
        for r in records(name):
            refs=r['References'].split()
            require(len(refs)==int(r['Quantity']),'Order quantity '+r['Manufacturer_PN'])
            for ref in refs:
                a=sites[ref]
                require((a['manufacturer'],a['mpn'],a['value'],a['footprint'])==
                        (r['Manufacturer'],r['Manufacturer_PN'],r['Value'],r['Footprint'])
                        and (ref in full)==(name=='component-bom') and
                        r['Fit']==('DNP' if a['action']=='omit' else 'Fit'),'Order or variant '+ref)
                ordered.append(ref)
    require(Counter(ordered)==Counter(parts.keys()),'Missing or repeated order reference')
    return len(fitted)


def artwork(db,tables):
    """The offline drawings show the component side. Retain the back layers in the tables."""
    shapes=db['shapes']
    require(shapes.keys()==db['positions'].keys(),'Missing dimensional views')
    front=Counter((r['ref'],r['layer'],r['pin'],r['net'],*[float(r[k+'_mm']) for k in ('x','y','w','h','radius')])
                  for r in tables['pads'] if r['layer'] in ('F_Cu','F_Paste'))
    holes=Counter((r['ref'],float(r['x_mm']),float(r['y_mm']),float(r['hole_mm'])) for r in tables['holes'])
    mask=Counter((r['ref'],r['outline_mm']) for r in tables['mask'] if r['layer']=='F_Mask')
    require(Counter((ref,*p) for ref,s in shapes.items() for p in s['pads'])==front,'Report copper or paste')
    require(Counter((ref,*p) for ref,s in shapes.items() for p in s['holes'])==holes,'Report drill')
    require(Counter((ref,p) for ref,s in shapes.items() for p in s['mask'])==mask,'Report mask')
    def lead(r):
        return (r['ref'],r['mpn'],r['package'],float(r['pin']),r['net'],r['trial'],r['model'],
                float(r['common_mm2']),float(r['print_gap_mm']),float(r['exposed_gap_mm']))
    trials=Counter((*lead(r),r['artwork']) for r in tables['leads'])
    rendered=Counter((*lead(r),'|'.join(r['polygons'])) for records in db['narrow'].values() for r in records)
    require(trials==rendered,'Lead artwork or stated overlap differs from trial')
    require(set(db['encounters'])==set(db['summary']['opposing_nets']['candidates']),'Missing contact views')


def viewer(text,tables,summary,plots):
    """Read embedded data as JSON. No JavaScript or browser is needed."""
    marker='<script id="audit" type="application/json">'
    require(text.count(marker)==1,'Missing or ambiguous report data')
    db=json.loads(text.split(marker,1)[1].split('</script>',1)[0])
    require(db['summary']==summary,'Wrong report summary')
    def as_csv(row):
        return {k:'' if x is None else str(x) for k,x in row.items()}
    for name,key in [('positions','ref'),('parts','mpn'),('uses','ref')]:
        require({k:as_csv(r) for k,r in db[name].items()}==index(tables[name],key),'Report '+name)
    for name,sheet,key in [('contacts','pins','ref'),('sources','sources','mpn')]:
        groups=defaultdict(list)
        for r in tables[sheet]:
            groups[r[key]].append(r)
        require(groups=={k:list(map(as_csv,v)) for k,v in db[name].items()},'Report '+sheet)
    keys=set()
    for row in tables['checks']:
        ref,k=row['ref'],row['check']
        require(row['mpn']==db['positions'][ref]['mpn'] and row['scope']==db['headings'][k] and
                row['status'] in db['levels'] and db['checks'][ref][k]==[row[v] for v in ('status','evidence','next')],
                'Report finding '+ref+' '+k)
        keys.add((ref,k))
    require(len(keys)==len(tables['checks']) and keys=={(r,k) for r in db['uses'] for k in db['headings']}
            and keys=={(r,k) for r,v in db['checks'].items() for k in v},'Missing or repeated report finding')
    artwork(db,plots)
    trials={('local20','primary'),('local30','primary'),('study','primary'),
            ('study','lower_frame'),('study','constant')}
    for ref,cases in db['narrow'].items():
        by_pin=defaultdict(set)
        for r in cases:
            by_pin[r['package'],r['pin']].add((r['trial'],r['model']))
            require(len(r['polygons'])==5,'Missing lead overlay '+ref)
        require(by_pin and all(v==trials for v in by_pin.values()) and len(cases)==len(trials)*len(by_pin),
                'Missing or repeated lead trial '+ref)
        if ref=='U2401':
            require(('RMQ0024A',5) in by_pin,'Missing initial lead view')
    for ref,cases in db['encounters'].items():
        require(len({(r['pin'],r['net'],r['other_pin'],r['other_net']) for r in cases})==1 and
                all(len(r['polygons'])==6 for r in cases),'Inconsistent contact view '+ref)
    return len(keys)


def review(bundle,archive=None,seal=None):
    data=bundle.read_bytes()
    require(seal is None or digest(data)==seal,'Wrong outer ZIP')
    outer=tree(data)
    ck=json.loads(outer['CHECKPOINT.json'])
    raw=outer[ck['archive']]
    require(digest(raw)==ck['archive_sha256'] and
            (archive is None or archive.read_bytes()==raw),'Wrong manufacturing ZIP')
    inner=tree(raw)
    ident=json.loads(inner['IDENTITY.json'])
    require(ck['restriction']==ident['restriction']==HOLD and ident['commit']==ck['export_commit']
            and ident['stage']=='manufacturing-review' and
            digest(inner['source/RevB-H.kicad_pcb'])==ident['board_sha256']==ck['board_sha256'],
            'Wrong design, source or restriction')
    prefix='qualification/'
    docs={n[len(prefix):]:b for n,b in outer.items() if n.startswith(prefix)}
    audit=json.loads(docs.pop('manifest.json'))
    require(audit['files']=={n:digest(b) for n,b in docs.items()},'Component report file list')
    summary=json.loads(docs['summary.json'])
    report=json.loads(docs['fabrication.json'])
    evidence=outer['independent/fab.json']
    fab=json.loads(evidence)
    require(report['evidence_sha256']==digest(evidence) and report['status']==fab['status']=='pass'
            and summary['source_commit']==ck['export_commit'] and summary['release']=='ENGINEERING HOLD',
            'Fabrication readback or engineering hold')
    for record in (audit,summary,report,fab):
        require(all(record[k]==ck[k] for k in ('board_sha256','archive_sha256')),'Wrong board or archive')
    counts=Counter()
    for key in CHECKS:
        r=json.loads(outer['independent/'+key+'.json'])
        require(r['key']==key and r['board_sha256']==ck['board_sha256'] and r['finished'],
                'Incomplete independent record '+key)
        counts[r['status']]+=1
    require(dict(counts)==ck['independent'],'Independent summary')
    tables={n:table(docs[n+'.csv']) for n in audit['records']}
    require(audit['records']=={k:len(v) for k,v in tables.items()},'Component report row counts')
    fitted=assembly(inner,tables)
    plots={k:table(docs['evidence/plotted-'+k+'.csv']) for k in ('pads','holes','mask','leads')}
    decisions=viewer(docs['index.html'].decode(),tables,summary,plots)
    print(HOLD,'· ZIP contents agree.',len(tables['positions']),'sites,',fitted,'fitted,',
          len(tables['pins']),'pins,',decisions,'component checks.')
    print('Independent results preserved',dict(counts))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    parser.add_argument('--archive',type=Path,help='Check a separate copy of the manufacturing ZIP')
    parser.add_argument('--sha256',help='Expected outer digest from the handover')
    args=parser.parse_args()
    review(args.bundle,args.archive,args.sha256)
