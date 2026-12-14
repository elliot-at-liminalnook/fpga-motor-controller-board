"""Reconcile order-specific sheets with manufacturer family books.

Manual transcriptions and locators in datasheet-log.md and LANDS.md.
No input from symbol, catalog or footprint libraries. See tests_order.py.
"""
import json
import math
import re
from inventory import BOARD,OUT,ROOT,digest,table,write
from chip_circuits import FAMILIES as RESISTORS
from chips import land_sheet

YBOOKS=dict(RESISTORS,
    gpnp=('fab457c0c995f44e07c258ed96f7fef55aff3112de8edf3905d2e2a8abbb63c8',
          'https://yageogroup.com/content/datasheet/asset/file/UPY-GP_NP0_16V-TO-250V',
          'Yageo NP0, V.22, 25 Nov 2025'),
    gphc=('c0cecd6c43bc22efe714f99be02b8ffcf5613a8b21ebc74cb1063509d7833cb0',
          'https://yageogroup.com/content/datasheet/asset/file/UPY-GPHC_X7R_6_3V-TO-250V',
          'Yageo X7R, V.29, 6 Nov 2026'))

# Closed ranges in mm, copied independently of the single-code sheets.
RES={
 '0402':([.95,1.05],[.45,.55],[.30,.40],[.1,.3],[.15,.35]),
 '0603':([1.5,1.7],[.7,.9],[.35,.55],[.1,.4],[.1,.4]),
 '0805':([1.9,2.1],[1.15,1.35],[.4,.6],[.15,.55],[.15,.55])}
CERAMIC={
 'DA':([1.5,1.7],[.7,.9],[.7,.9],[.2,.6],.4),
 'EB':([1.8,2.2],[1.05,1.45],[1.05,1.45],[.25,.75],.7),
 'G3':([2.8,3.6],[2.2,2.8],[1.8,2.2],[.25,.75],1.4),
 'GC':([2.8,3.6],[2.2,2.8],[2.3,2.7],[.25,.75],1.0)}
# Case and suffix determine which drawing to use. The capacitance,
# voltage and dielectric must agree independently with the exact sheet.
KEMET={
 'C0805J104K1RACAUTO':('C1012','DG','1, 2, 4 lower, 8 table 1B, 9 table 2A',
                 ([1.7,2.3],[.95,1.55],[1.10,1.4],[.25,.75],.60)),
 'C1210J155K1RACAUTO':('C1012','FS','1, 2, 4 lower, 8 table 1B, 9 table 2A',
                 ([2.9,3.7],[2.3,2.9],[2.2,2.8],[.35,.85],1.50)),
 'C1206C222JAGACTU':('C1003','EE','1, 2, 3, 6 table 1A, 10 table 2A',
                 ([3.,3.4],[1.4,1.8],[1.,1.2],[.25,.75],1.50)),
 'C1206C102KGRACTU':('C1010','EF','1, 2, 3, 4 table 1A, 7 table 2A',
                 ([3.,3.4],[1.4,1.8],[1.05,1.35],[.25,.75],1.50))}


def ohm(s):
    val=re.fullmatch(r'(\d{1,4})([RKM])(\d{0,3})',s)
    if not val:
        raise ValueError('Unrecognized resistor value '+s)
    return float(val[1]+'.'+val[3])*{'R':1,'K':1.e3,'M':1.e6}[val[2]]


def farad(s):
    return int(s[:2])*10**int(s[-1])*1.e-12


def maker_entry(s):
    code=s['code']
    caution=''
    groups={}
    resistor=re.fullmatch(r'(RC|RT)(0402|0603|0805)(FR-|BRD)07([0-9RKM]+)L',code)
    cap=re.fullmatch(r'CC(0603|0805|1210)(J|K)(R|K)(NPO|X7R)([06789])(BN|BB)(\d{3})',code)
    if resistor:
        group,case,spec,val=resistor.groups()
        fine=group=='RT'
        if (spec=='BRD')!=fine or (fine and case!='0603'):
            raise ValueError('Unexpected precision or reel '+code)
        value=ohm(val)
        if not (1.<=value<=(1.e6 if fine else 1.e7)):
            raise ValueError('Review resistor range '+code)
        source=YBOOKS[group.lower()]
        pages='2 ordering, 4 drawing, 5 ratings'
        grade='0.1%' if fine else '1%'
        temp=25 if fine else 200 if value<=10. else 100
        groups={'coefficient':f'-/+{temp} ppm/C','W_at_70C':{'0402':.063,'0603':.10,'0805':.125}[case]}
        # The 0402 rating is rounded on the individual PDF.
        voltage={'0402':50,'0603':75,'0805':150}[case]
        rule=dict(zip(('L','W','T','B1','B2'),RES[case],strict=True))
        reel='7 inch paper, standard power, L ordering suffix'
        outline=group+case
        separation=None
        maker='Yageo'
        if val=='55K6':
            caution='E192 by request. Confirm this precise value or use a screened alternate divider.'
    elif cap:
        case,tol,tape,die,volts,end,v=cap.groups()
        stable=die=='NPO'
        if stable!=(end=='BN') or stable!=(tol=='J'):
            raise ValueError('Review dielectric and termination '+code)
        if tape!=('R' if case=='0603' else 'K'):
            raise ValueError('Review tape style '+code)
        reel='7 inch '+('paper or PE' if tape=='R' else 'blister')+' tape'
        voltage={'6':10,'7':16,'8':25,'9':50,'0':100}[volts]
        value=farad(v)
        grade='5%' if stable else '10%'
        groups={'coefficient':'C0G' if stable else 'X7R'}
        source=YBOOKS['gpnp' if stable else 'gphc']
        if stable:
            if case!='0603' or voltage!=50 or v not in ('560','101','131','221','331','102','332'):
                raise ValueError('Review NP0 row '+code)
            if v=='131':
                caution='130 pF is outside E12. Supplier lists the exact part. Confirm reel and lead time.'
            pages='2 ordering, 3 outline, 5 and 7 thickness'
            outline='0603 NP0'
            dims=CERAMIC['DA']
        else:
            keys={
                **{('0603',50,x):('DA',5) for x in ('222','332','103','153','333','473','104')},
                ('0603',25,'105'):('DA',5),('0805',25,'225'):('EB',6),
                ('0805',10,'475'):('EB',6),('0805',16,'106'):('EB',6),
                ('1210',100,'225'):('G3',8),('1210',25,'226'):('GC',8)}
            outline,page=keys[case,voltage,v]
            dims=CERAMIC[outline]
            pages=f'2 ordering, 3 outline, {page} thickness, 15 table 13'
        rule=dict(zip('LWTB',dims[:4],strict=True))
        separation=dims[4]
        maker='Yageo'
    elif code in KEMET:
        family,outline,pages,dims=KEMET[code]
        d=land_sheet(code)
        source=(d['sha256'],d['url'],'KEMET '+family+' '+d['revision'])
        rule=dict(zip('LWTB',dims[:4],strict=True))
        separation=dims[4]
        case=code[1:5]
        grade={'J':'5%','K':'10%'}[code[9]]
        voltage={'A':250,'G':2000,'1':100}[code[10]]
        value=farad(code[6:9])
        groups={'coefficient':{'G':'C0G','R':'X7R'}[code[11]]}
        maker='KEMET'
        reel='7 inch '+('automotive flexible termination' if code.endswith('AUTO') else 'commercial unmarked')
    else:
        raise ValueError('Unreviewed order '+code)
    expected=dict(maker=maker,case=case,tolerance=grade,DC_limit_V=voltage,**groups)
    errors=[k for k,v in expected.items() if s[k]!=v]
    if not math.isclose(value,s['nominal'],rel_tol=1.e-9):
        errors.append('value')
    dim=s['dims_mm']
    if set(rule)!=set(dim):
        errors.append('incomplete dimension set')
    for k,(a,b) in rule.items():
        if k=='B' and k in dim and a<=dim[k][0]<=dim[k][1]<=b:
            continue
        if dim.get(k)!=[a,b]:
            errors.append('dimension '+k)
    return dict(maker=maker,code=code,packing=reel,outline=outline,
        dimensions_mm=json.dumps(rule,sort_keys=True),min_end_separation_mm=separation,
        family=source[2],family_pages=pages,family_url=source[1],family_sha256=source[0],
        single_code_sha256=s['sha256'],result='discrepancy' if errors else 'partial' if caution else 'verified within scope',
        errors=' / '.join(errors),next=caution)


def run(folder):
    for k,(sha,_,_) in YBOOKS.items():
        if digest(ROOT/'docs'/'datasheets'/'revb'/('yageo-'+k+'.pdf'))!=sha:
            raise ValueError('Changed family sheet '+k)
    source=folder/'chip-sources.json'
    docs=json.loads(source.read_text())
    rec=json.loads((folder/'reconciliation.json').read_text())
    if rec['board_sha256']!=digest(BOARD) or rec['mismatches']:
        raise ValueError('Check current inventory')
    results=[maker_entry(d) for k,d in sorted(docs.items())]
    path=folder/'chip-families.csv'
    table(path,results)
    write(folder/'chip-families.json',dict(board=rec['board_sha256'],sheets=digest(source),
         csv=digest(path),count=len(results)))
    for r in results:
        if r['errors'] or r['next']:
            print(r['code'],r['errors'],r['next'])
    if any(r['errors'] for r in results):
        raise ValueError('Resolve conflicts between drawings')
    print(len(results),'individual drawings compared with manufacturer families')


if __name__=='__main__':
    run(OUT/'live')
