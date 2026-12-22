"""Costed gate alternatives under the same one-sided purchasing rules."""
from decimal import Decimal
from contextlib import contextmanager
from . import installed as b
from .installed import sh,cc,s,check,receipt,argparse,EVIDENCE,csv
from .offers import Offer,refresh,lcsc
from unittest.mock import patch
INPUTS=[*b.INPUTS,b.__file__,__file__,EVIDENCE/'installed.json',
         'reve/reference/drivers.tsv',EVIDENCE/'drivers-sources.json','docs/rev-e/GATES-TEST.md']
NAMES={'small':'LMG1205YFXR','interlock':'UCC27282DRCR'}
CATALOG=s.REFERENCE/'drivers.psv'


def scan():
    results=[]
    sources=s.verify('drivers',local=True)['sources']
    for key,doc in sources.items():
        if not key.startswith('ejlc'):continue
        maker,mpn,_=doc['locator'].split(' | ')
        r=refresh.parse((s.CACHED/(key+'.html')).read_bytes(),dict(
              code='C'+key[4:],maker=maker,mpn=mpn))
        results.append(dict(id=key,mpn=mpn,channel='assembly',count=r['overseasStockCount'],
            category=r['componentLibraryType'],route=r['route'],mode=r['assemblyMode'],
            package=r['componentSpecificationEn'],minimum=r['leastPatchNumber'],
            loss=r['lossNumber'],ratio=r['largeUsageLossRatio'],
            tiers=sh.a.m.prices(r['tiers'])))
    stock,tiers=lcsc(dict(id='e1210t',mpn='LMG1210RVRT'),'C2862667')
    results.append(dict(id='e1210t',mpn='LMG1210RVRT',channel='distributor',count=stock,tiers=tiers))
    results.append(dict(id='edk7173738',mpn=NAMES['small'],channel='dist',count=3217,
                      tiers='1=3.60000 10=2.71100 25=2.48800 100=2.24290 250=2.12592 500=2.10376 3000=1.92577'))
    def row(entries):
        text='|'.join(str(entries.get(k,''))for k in results[0])
        check(text.count('|')==len(results[0])-1 and '\n'not in text,'fields')
        return text+'\n'
    return '|'.join(results[0])+'\n'+''.join(map(row,results))


def catalog():
    data=sh.a.load('id',CATALOG)
    src=s.entries('drivers')
    result={}
    for x in data:
        key=x['id']
        order=x['mpn']
        ref=src[key]
        check(order in ref['locator']and key not in sh.OFFERS,'unique driver SKU')
        tiers=tuple((int(k),Decimal(v))for k,v in (z.split('=')for z in x['tiers'].split()))
        check(x['tiers']==sh.a.m.prices(tiers),'tiers')
        result[key]=Offer(key,x['channel'],'Texas Instruments',order,int(x['count']),tiers,
                ref['url'],'public page'if ref['type']=='html' else 'indexed',
                x['package'],x['category'],x['mode'],x['route'],int(x['minimum']or 0),
                int(x['loss']or 0),float(x['ratio']or 0))
    return result


@contextmanager
def alternative():
    devices={k+'_gate':dict(sh.ASSORTMENT['gate'],mpn=order,item=k+'_gate',joints=12 if k=='small'else 11,
                 purpose='Integrated bootstrap and independent inputs. Verify gate charge')
                 for k,order in NAMES.items()}
    labels={'small':'G','interlock':'S'}
    topology={k:('joint',v,'hybrid','star','kits',4,'gate supply and shutdown')
            for k,v in labels.items()}
    sh.candidates.cache_clear()
    try:
        with patch.dict(sh.OFFERS,catalog()),patch.dict(sh.ASSORTMENT,devices),\
             patch.dict(b.STAGE,{'G':'6*gan 3*small_gate','S':'6*fet 3*interlock_gate'}),\
             patch.dict(b.VARIANTS,topology):
            yield
    finally:
        sh.candidates.cache_clear()


def run(record=False,local=False):
    if local:check(scan()==CATALOG.read_text(),'changed gate driver offer')
    rows=[];parts=[];modules=[]
    with alternative():
        for k in NAMES:
            for n in b.QTY:
                for change in sh.CHANGES:
                    d,q,items,_=b.build(k,n,change)
                    if change==sh.BASE:
                        modules+=q
                        parts+=items
                    rows.append(d)
    output=cc.write('price_drivers',[('costs',rows,True),('modules',modules,False),
                    ('offers',parts,True)],record)
    receipt('price_drivers',INPUTS+[CATALOG],dict(offer_count=len(catalog()),jobs=len(rows)),record,output)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    run(**vars(parser.parse_args()))
