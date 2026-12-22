"""Charge both damping parts on each switch. Keep the inlet resistor on the same order."""
from . import price_drivers as d
from .price_drivers import b,sh,check,cc,s,receipt,EVIDENCE,patch,argparse,Decimal,Offer
from contextlib import contextmanager
INPUTS=[*d.INPUTS,d.CATALOG,d.__file__,__file__,EVIDENCE/'price_drivers.json',
        'reve/reference/returns.tsv',EVIDENCE/'returns-sources.json',
        'docs/rev-e/NETWORK-TEST.md']
ORDER='C0805C102J1GACTU'
KEY='ejlc2167273'
TIERS='1=0.0334 200=0.0263 600=0.0224 4000=0.0201 8000=0.0181 20000=0.017'


def offer(local=False):
    field=s.entries('returns')[KEY]
    cap=Offer(KEY,'assembly','KEMET',ORDER,811,
        tuple((int(k),Decimal(v))for k,v in (t.split('=')for t in TIERS.split())),
        field['url'],'public page','0805','expand','smtWeld','Economic and Standard',5,10,.004)
    check(field['url'].endswith('/C2167273') and ORDER in field['locator'],'order code')
    if local:
        s.verify('returns',local=True)
        data=d.refresh.parse((s.CACHED/(KEY+'.html')).read_bytes(),
                         dict(code='C2167273',maker='KEMET',mpn=ORDER))
        check((data['overseasStockCount'],data['leastPatchNumber'],
              data['lossNumber'],data['largeUsageLossRatio'],data['route'],
              data['assemblyMode'],data['componentLibraryType'],data['componentSpecificationEn'],
              sh.a.m.prices(data['tiers']))==
              (cap.stock,cap.minimum,cap.loss,cap.ratio,cap.route,cap.mode,cap.category,cap.package,TIERS),
              'offer changed')
    return cap


@contextmanager
def damped():
    cap=dict(item='class1',company='KEMET',mpn=ORDER,joints=2,xray=0,grams=.013,
             purpose='1 nF 100 V C0G across switch through 2 ohms. Pulse qualification pending')
    with d.alternative():
        with patch.dict(sh.OFFERS,{KEY:offer()}),patch.dict(sh.ASSORTMENT,{'class1':cap}),\
             patch.dict(b.STAGE,{'G':b.STAGE['G']+' 6*damp 6*class1'}),\
             patch.dict(b.VARIANTS,{'damped':(*b.VARIANTS['small'][:-1],'damping pulse and gate supply')}):
            yield


def run(record=False,local=False):
    offer(local)
    results=[];stocks=[];modules=[]
    with damped():
        for n in b.QTY:
            for condition in sh.CHANGES:
                r,mats,parts,_=b.build('damped',n,condition)
                results.append(r)
                if condition==sh.BASE:
                    stocks+=parts
                    modules+=mats
    files=cc.write('damped_cost',[('costs',results,False),('modules',modules,False),
               ('offers',stocks,True)],record)
    receipt('damped_cost',INPUTS,dict(axes=b.QTY,configurations=len(results)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--local',action='store_true')
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
