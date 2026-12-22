"""Turn each design's own parts list into one table, bom.csv: design, refs, qty, value, maker part number, LCSC number.
Parts marked do-not-fit are dropped. Nothing is substituted here; substitutions live in subs.csv.
Usage (from independent/commercial): bin/light python3 -B -m studies.buildopen.bom"""
import csv,io,pathlib,re,subprocess,zipfile,shutil
import xml.etree.ElementTree as ET
from collections import defaultdict
from .geom import HW,R,WORK
HERE=pathlib.Path(__file__).resolve().parent
clean=lambda s:re.sub(r'[\u200e\u200f\u202a-\u202e]','',s or '').strip()
def kicad(name,folder,top):
    d=WORK/('sch-'+name); shutil.rmtree(d,ignore_errors=True); shutil.copytree(folder,d); out=d/'bom.csv'
    subprocess.run(['kicad-cli','sch','export','bom','-o',str(out),'--exclude-dnp','--fields','Reference,Value,MPN,Footprint,${QUANTITY}','--group-by','Value,MPN,Footprint',str(d/top)],check=True,capture_output=True)
    for r in csv.DictReader(out.open()):
        if r['Value'].startswith('DNP'): continue
        yield r['Reference'],int(r['QUANTITY'] if 'QUANTITY' in r else r['${QUANTITY}']),r['Value'],clean(r['MPN']),''
def eagle(brd):
    g=defaultdict(list)
    for e in ET.parse(brd).getroot().findall('.//board/elements/element'):
        a={x.get('name'):x.get('value') or '' for x in e.findall('attribute')}
        if a.get('POPULATE','1') in ('0','no','NO') or a.get('BOM')=='no': continue
        pn=a.get('MPN') or a.get('MANUFACTURER_PART_NUMBER') or a.get('MP') or ''
        if not pn and re.search('PAD|MOUNT|SHORT|FIDUCIAL|TP|LOGO|HOLE|TESTPOINT|TEXT',(e.get('package') or '')+(e.get('value') or ''),re.I): continue
        g[(e.get('value'),pn)].append(e.get('name'))
    for (v,pn),refs in g.items(): yield ','.join(refs),len(refs),v,clean(pn),''
def xlsx(path):
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; z=zipfile.ZipFile(path)
    ss=[''.join(t.text or '' for t in si.iter(ns+'t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(ns+'row'):
        d={}
        for c in row:
            v=c.find(ns+'v')
            if v is not None: d[re.sub(r'\d','',c.get('r'))]=ss[int(v.text)] if c.get('t')=='s' else v.text
        yield d
def text(path,enc): return list(csv.DictReader(io.StringIO(path.read_text(encoding=enc,errors='replace'))))
def rows():
    for n,d,t in (('moteus-c1','c1','moteus_c1.kicad_sch'),('moteus-r5','r5','moteus_r5.kicad_sch'),('moteus-x1','x1','moteus_x1.kicad_sch')):
        for r in kicad(n,HW/d,t): yield (n,*r)
    for n,f in (('moteus-n1',HW/'n1/moteus_n1.brd'),('moteus-r4.11',HW/'controller/r4.11/controller.brd')):
        for r in eagle(f): yield (n,*r)
    for r in text(R/'VESC6_OPEN_HARDWARE/FABRICATION/RELEASE1/bom/VESC6_OPEN_HARDWARE-bom.csv','utf-8-sig'):
        if r['Value']!='DNP' and r['JLCPCB Part #']: yield 'VESC6-open',r['Designator'],int(r['Qty']),r['Value'],'',r['JLCPCB Part #']
    for r in text(R/'Cheap-FOCer-2/bom.csv','utf-8-sig'):
        if r['LCSC Part #']: yield 'CheapFOCer2',r['Designator'],int(r['Quantity']),r['Comment'].strip(),'',r['LCSC Part #']
    p=next((R/'3phase_integrated/New Version').glob('*connector/Parts (1).xlsx')); L=list(xlsx(p))
    for d in L[2:]:
        v=list(d.values())
        if d.get('A','').isdigit():
            refs=d.get('E',''); yield 'MiniCheetah-V4',refs,int(d['A']),d.get('B',''),clean(d.get('F','')),''
    L=list(xlsx(R/'open-motor-driver-initiative/hardware/udriver3/uOmodri_BOM.xlsx')); H={v:k for k,v in L[0].items()}
    for d in L[1:]:
        q=max((x for x in d if x in H.values()),default=None); n=d.get(H['Qty/PCB'],'')
        if n.isdigit(): yield 'uOmodri',d.get('A','').strip(),int(n),d.get('B',''),clean(d.get('D','')),''
    for r in text(next((R/'SimpleFOC-DriveShield/BOM').glob('*.csv')),'utf-16'):
        yield 'SimpleFOC-DriveShield',r['Designator'],int(r['Quantity']),r['Name'],clean(r['Manufacturer Part']),clean(r['Supplier Part'])
    for r in text(R/'ODriveHardware/v3/v3.4docs/BOM_v3.4_48V.csv','latin1'):
        if r.get('Quantity') and not re.match('FID|H1,',r['Designator']): yield 'ODrive-v3.4-48V',r['Designator'],int(r['Quantity']),clean(r['Comment'].replace('\xb5','u')),clean(r['LibRef']),''
def main():
    out=list(rows())
    with (HERE/'bom.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow('design refs qty value mpn lcsc'.split()); w.writerows(out)
    t=defaultdict(lambda:[0,0,0])
    for d,refs,q,v,m,l in out: t[d][0]+=1; t[d][1]+=q; t[d][2]+= not(m or l)
    for d,x in t.items(): print(d,'lines %d parts %d lines without a part number %d'%tuple(x))
if __name__=='__main__': main()
