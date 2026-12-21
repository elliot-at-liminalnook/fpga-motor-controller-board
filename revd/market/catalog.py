"""Offline normalization. Stock refers to one offer, never to a whole part family."""
from datetime import date
import json,csv
from .optimize import GOODS,ROOT,SPECS,STEEL
from ..study import require

JLC=json.loads((ROOT/'jlc.json').read_text())
ASOF='2026-12-21'
PRIOR=ROOT.parents[1]/'revc/force/affordable/team/econ/prices.csv'


def catalog():
    records={}
    for k,r in GOODS.items():
        tiers=[[int(t),float(p)] for t,p in (s.split(':') for s in r['usd'].split())]
        records[k]=dict(r,stock=int(r['stock']) if r['stock'] else None,
            pack=int(r['pack']),tiers=tiers,observed='2026-12-16' if k=='long' else ASOF,
            grade='public listing' if tiers else 'identity or family only')
    for key,r in JLC.items():
        records[key]=dict(key=key,role=r['role'],maker=r['maker'],mpn=r['mpn'],sku=r['code'],
            seller='JLCPCB',pack=1,tiers=r['tiers'],stock=r['overseasStockCount'],url=r['url'],
            terms=' · '.join(filter(None,[r['componentSpecificationEn'],r['route'],
                r['componentLibraryType'],r['noBuyReason'],r.get('unverified')])),
            grade='assembly listing',observed=r['observed'][:10],sheet=r['dataManualUrl'])
    with PRIOR.open() as f:
        for row in list(csv.reader(f))[1:]:
            k=row[0]
            if k in ('drv8833','ads131m08','mt6701','stm32g431'):
                require(JLC[k]['code'] in row[6] and JLC[k]['mpn'] in row[1],'LCSC identity')
                records[k]['distributor']=dict(seller='LCSC',url=row[6],observed=row[5],
                    usd=row[3],terms=row[7],stock=None)
    for k,parameters in SPECS.items():
        records[k]['spec']=parameters.copy()
    for k in ('g50','g75','g100'):
        records[k]['spec'].update(V=6,free_A=.15,stall_A=1.5,mass_g=9.5,
            typical_rpm_band=.2,typical_no_load_current_band=.5,
            source=records[k]['url']+'/specs',model='revd/drives.py',
            drawing='https://www.pololu.com/file/0J949/micro-metal-gearmotors-dimensions.pdf')
    for k,t in STEEL.items():
        records[k]['spec']=dict(width_mm=12.7,length_mm=304.8,thickness_mm=round(t*1000,4),
                                proof_MPa=None,model='revd/market/optimize.py')
    for r in records.values():
        require(date.fromisoformat(r['observed'])<=date.fromisoformat(ASOF) and
            r['pack']>0 and r['url'].startswith('https://') and
            (r['stock'] is None or r['stock']>=0),'source')
        require(all(q>0 and p>0 for q,p in r['tiers']) and
            sorted(set(q for q,p in r['tiers']))==[q for q,p in r['tiers']],'tier')
    return records


def check_stock(part,qty,asof=ASOF):
    require(qty>=1,'demand')
    age=(date.fromisoformat(asof)-date.fromisoformat(part['observed'])).days
    require(age>=0,'future observation')
    if age>7:return 'stale'
    if part['stock'] is None:return 'unknown'
    if part['stock']<qty:return 'short'
    return 'listed'


def assembly_ok(item,qty,route):
    if item['seller']!='JLCPCB':return False
    a=JLC[item['key']]
    return (route in ('Standard','Economic') and route in (a['route'] or '') and
       a['assemblyMode']=='smtWeld' and not a.get('unverified') and not a['noBuyReason']
       and check_stock(item,qty)=='listed')
