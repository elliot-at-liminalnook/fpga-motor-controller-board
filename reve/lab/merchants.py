"""Normalize assembly inventories independently of indexed distribution offers."""
import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal
import json
from math import ceil
from revd.market import refresh
from . import sources as s
from .records import EVIDENCE,check,receipt,compare,csv_text


DISTRIBUTOR=s.REFERENCE/'dist.psv'
SNAPSHOT=s.REFERENCE/'assembly.psv'
INPUTS=[__file__,refresh.__file__,s.__file__,DISTRIBUTOR,SNAPSHOT,*(p for group in
    ('assembly','dist','shops') for p in (s.REFERENCE/(group+'.tsv'),EVIDENCE/(group+'-sources.json')))]
DATES='2026-12-22'


def prices(tiers):
    prev=0
    prior=Decimal('Infinity')
    for n,v in tiers:
        check(type(n) is int and n>prev and Decimal(str(v))>0 and Decimal(str(v))<=prior,'invalid tier')
        prev=n
        prior=Decimal(str(v))
    check(not tiers or tiers[0][0]==1,'non-unit first tier')
    return ' '.join(f'{q}={v}' for q,v in tiers)


def snapshot(verify=True):
    """Recompute from the original 48 pages. Do not use a failed URL as zero stock."""
    source=s.verify('assembly',local=True)
    rows=[]
    for key,item in source['sources'].items():
        maker,mpn,_=item['locator'].split(' | ')
        code=item['url'].split('/')[-1]
        check(key=='ejlc'+code[1:] and code.startswith('C'),'supplier ID')
        raw=(s.CACHED/(key+'.html')).read_bytes()
        d=refresh.parse(raw,dict(maker=maker,mpn=mpn,code=code))
        check(d['sha256']==item['sha256'],'bytes drift')
        rows.append(dict(id=key,company=maker,mpn=mpn,stock=d['overseasStockCount'],
            package=d['componentSpecificationEn'],category=d['componentLibraryType'],
            assembly=d['assemblyMode'],route=d['route'],minimum=d['leastPatchNumber'],
            fixed_loss=d['lossNumber'],large_ratio=d['largeUsageLossRatio'],
            preorder_min=d['preMinPurchaseNum'],preorder=d['canPresaleNumber'],
            usd_at_quantity=prices(d['tiers']),warning=d.get('unverified','')))
    def line(values):
        check(all('|' not in str(v) and '\n' not in str(v) for v in values),'bad field')
        return '|'.join('' if v is None else str(v) for v in values)+'\n'
    data=line(rows[0].keys())+''.join(line(r.values()) for r in rows)
    if verify:check(data==SNAPSHOT.read_text(),'review change to assembly record')
    return data


@dataclass(frozen=True)
class Offer:
    key:str
    channel:str
    maker:str
    name:str
    stock:int
    tiers:tuple
    url:str
    age:str
    package:str=''
    category:str=''
    mode:str=''
    route:str=''
    minimum:int=0
    loss:int=0
    ratio:float=0.
    warning:str=''

    def order(self,n):
        if type(n) is not int or n<1:raise ValueError('positive part count')
        return max(self.minimum,n+max(self.loss,ceil(n*self.ratio)))

    def unit(self,n):
        if not self.tiers:raise ValueError('no verified price')
        return next(v for t,v in reversed(self.tiers) if n>=t)

    def can_cover(self,n):
        return self.stock>=self.order(n) and bool(self.tiers)


def read():
    out={}
    for group,path in [('assembly',SNAPSHOT),('dist',DISTRIBUTOR)]:
        source=s.entries(group)
        with path.open()as f:rows=list(csv.DictReader(f,delimiter='|'))
        check(set(r['id']for r in rows)==set(source) and len(rows)==len(source),'coverage')
        for r in rows:
            key=r['id']
            o=source[key]
            options=tuple((int(k),Decimal(v))for k,v in (z.split('=')for z in r['usd_at_quantity'].split()))
            check(prices(options)==r['usd_at_quantity'],'tiers')
            need=r['mpn']
            check(need in o['locator'] and int(r['stock'])>=0 and key not in out,'record identity')
            if group=='assembly':
                check(o['locator'].split(' | ')[:2]==[r['company'],need] and
                      o['url'].endswith('/C'+key[4:]) and o['type']=='html','assembly key')
                check(bool(r['warning'])==bool(not options),'price conflict')
            else:
                check(o['url'].endswith('/'+key[3:]) and '/'+need.replace('#','-')+'/' in o['url']
                      and o['type']=='web','distributor identity')
            out[key]=Offer(key,group,r['company'],need,int(r['stock']),options,o['url'],
                  r.get('indexed_age','public page'),r.get('package',''),r.get('category',''),
                  r.get('assembly',''),r.get('route',''),int(r.get('minimum') or 0),
                  int(r.get('fixed_loss') or 0),float(r.get('large_ratio') or 0),r.get('warning',''))
    return out


def run(record=False,local=False):
    if local:snapshot()
    for group in ('assembly','dist','shops'):
        meta=s.verify(group)
        check(meta['observed_utc']==DATES,'price or inventory date')
    catalog=read()
    table=[]
    for item in catalog.values():
        same=[p for p in catalog.values() if p.name==item.name and p.key!=item.key]
        table.append(dict(key=item.key,checked_utc=DATES,source=item.channel,company=item.maker,
                code=item.name,package=item.package,stock=item.stock,price_1=item.unit(1) if item.tiers else '',
                price_100=item.unit(100) if item.tiers else '',stock_for_24=int(item.can_cover(24)),
                category=item.category,method=item.mode,route=item.route,
                other_offer=' '.join(p.key for p in same if p.maker==item.maker),
                different_maker=' '.join(p.key for p in same if p.maker!=item.maker),
                warning=item.warning,age=item.age,link=item.url))
    path=EVIDENCE/'merchants-parts.csv'
    compare(path,csv_text(table),record)
    count=dict(total=len(table),ambiguous=sum(bool(r['warning']) for r in table),
       collisions=sum(bool(r['different_maker']) for r in table),unique=len({(q.maker,q.name) for q in catalog.values()}))
    receipt('merchants',INPUTS,count,record,[path])
    print(count)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--local',action='store_true')
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
