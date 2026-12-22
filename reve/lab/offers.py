"""Source-specific offers for installed comparisons. Nothing orders or signs in."""
from dataclasses import asdict
from decimal import Decimal
from . import merchants as m
from .merchants import s,csv,json,argparse,check,compare,csv_text,EVIDENCE,receipt,refresh,Offer

GROUPS=('supply','choke','replacement','shock','spillway','brushed')
ADDED=s.REFERENCE/'supply.psv'
SHORT=s.REFERENCE/'more_assembly.psv'
INPUTS=[*m.INPUTS,m.__file__,__file__,ADDED,SHORT,EVIDENCE/'merchants.json',
        *(p for g in GROUPS for p in (s.REFERENCE/(g+'.tsv'),EVIDENCE/(g+'-sources.json')))]
TRACE=EVIDENCE/'offers.csv'
BRAND='Texas Instruments'


def load(key,path):
    with path.open()as stream:
        records=list(csv.DictReader(stream,delimiter='|'))
    check(len({r[key]for r in records})==len(records)>0,'offer key')
    return records


def lcsc(index,code):
    """Read the exact distributor SKU. Related items can follow it in the same file."""
    def field(block,name):
        return json.JSONDecoder().raw_decode(block.split('"'+name+'":',1)[1])[0]
    part=index['mpn']
    raw=(s.CACHED/(index['id']+'.html')).read_text()
    marker='"productCode":"'+code+'","productModel":"'+part+'"'
    check(raw.count(marker)==1,'exact match at LCSC')
    obj=raw.split(marker)[1].split('"productCode":')[0]
    tiers=[(r['ladder'],r['usdPrice'])for r in field(obj,'productPriceList')]
    return field(obj,'stockNumber'),m.prices(tiers)


def raw():
    """Extract additional offers from reviewed pages only. Check original source bytes first."""
    add=s.entries('supply')
    for group in ('supply','brushed','replacement'):
        s.verify(group,local=True)
    rows=[]
    batch=[(key,rec['url'].split('/')[-1],*rec['locator'].split(' | ')[:2])
           for key,rec in add.items() if key.startswith('ejlc')]
    batch.append(('swpa8040','C36418','Sunlord','SWPA8040S680MT'))
    for key,code,maker,mpn in batch:
        info=refresh.parse((s.CACHED/(key+'.html')).read_bytes(),dict(code=code,maker=maker,mpn=mpn))
        rows.append(dict(id=key,company=maker,mpn=mpn,stock=info['overseasStockCount'],
            package=info['componentSpecificationEn'],category=info['componentLibraryType'],
            assembly=info['assemblyMode'],route=info['route'],minimum=info['leastPatchNumber'],
            fixed_loss=info['lossNumber'],large_ratio=info['largeUsageLossRatio'],
            preorder_min=info['preMinPurchaseNum'],preorder=info['canPresaleNumber'],
            usd_at_quantity=m.prices(info['tiers']),warning=info.get('unverified','')))
    for key,code,part in (('ekttc','C2687963','CSD19536KTT'),('e1210','C2677136','LMG1210RVRR')):
        stock,prices=lcsc(dict(id=key,mpn=part),code)
        rows.append(dict(id=key,company=BRAND,mpn=part,stock=stock,usd_at_quantity=prices))
    def row(entries):
        line='|'.join(str(k) if k is not None else '' for k in entries)
        check(line.count('|')==len(rows[0])-1 and '\n' not in line,'connector')
        return line+'\n'
    return row(rows[0])+''.join(row(r.get(k,'')for k in rows[0])for r in rows)


def index():
    src={key:r for group in GROUPS for key,r in s.entries(group).items()}
    out=m.read()
    for item in load('id',ADDED)+load('id',SHORT)+[
       dict(id='ser222',company='Coilcraft',mpn='SER2915H-222KL',stock=-1,
            usd_at_quantity='1=3.56 250=3.26 500=2.77 1000=2.34 2500=2.13 5000=1.96')]:
        key=item['id']
        loc=src['estdio' if key=='edk5848371' else key]
        part=item['mpn']
        check(key not in out and part in loc['locator'],'code mismatch '+key)
        channel={'ser222':'factory','ekttc':'distributor','e1210':'distributor'}.get(key)
        channel=channel or ('dist' if key.startswith('edk') else 'assembly')
        if channel=='assembly':
            check((key=='swpa8040' or (loc['locator'].split(' | ')[:2]==[item['company'],part]
                  and loc['url'].endswith('/C'+key[4:]))) and loc['type']=='html','assembly offer')
        elif channel=='dist':
            check(loc['url'].endswith('/'+part+'/'+key[3:])and loc['type']=='web','indexed SKU')
        options=tuple((int(k),Decimal(v))for k,v in (z.split('=')for z in item['usd_at_quantity'].split()))
        check(m.prices(options)==item['usd_at_quantity'],'nonmonotone tier')
        out[key]=Offer(key,channel,item['company'],part,int(item['stock']),options,loc['url'],
               item.get('indexed_age','public page'),item.get('package',''),item.get('category',''),
               item.get('assembly',''),item.get('route',''),int(item.get('minimum')or 0),
               int(item.get('fixed_loss')or 0),float(item.get('large_ratio')or 0),item.get('warning',''))
    return out


def run(record=False,local=False):
    for g in GROUPS:s.verify(g)
    if local:
        m.snapshot()
        check(raw()==SHORT.read_text(),'added offers changed')
    catalog=index()
    rows=[]
    for k,q in catalog.items():
        both=[a for a in catalog.values()if a.name==q.name and a.key!=k]
        rows.append(dict(asdict(q),tiers=m.prices(q.tiers),date=m.DATES,
              same=' '.join(a.key for a in both if a.maker==q.maker),
              conflicting=' '.join(a.key for a in both if a.maker!=q.maker),
              checked='page bytes' if q.channel in ('assembly','distributor')else 'indexed or manual'))
    compare(TRACE,csv_text(rows),record)
    n=dict(total=len(rows),stocked=sum(bool(q.tiers)and q.stock>0 for q in catalog.values()),
           assembly=sum(q.channel=='assembly'for q in catalog.values()))
    receipt('offers',INPUTS,n,record,[TRACE])
    print(n)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--local',action='store_true')
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
