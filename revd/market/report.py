"""Derive all shopping views and the static local report from the same rows."""
import argparse,csv,io,json
from .basket import PARTS,SIZES,DRIVES,SCENARIOS,quote,study
from .catalog import ROOT
from .. import study as T

DEST=ROOT.parents[1]/'docs/rev-d/commercial.html'


def read(stem):
    return json.loads((T.EVIDENCE/('market_'+stem+'.json')).read_text())


def compare():
    tasks=read('tasks')
    length=read('length')
    offers={}
    for k in DRIVES:
        for n in SIZES:
            for shock in SCENARIOS:
                if shock=='weak' and k!='robust':continue
                offers[f'{k}.{n}.{shock}']=quote(n,k,shock)
    winners={k.rsplit('.',1)[0]:dict(name=v['provisional']) for k,v in read('supply').items()
             if k.endswith('.precision')}
    return dict(winners=winners,gears=read("gears"),parts=PARTS,offers=offers,station=study()['station'],tasks=tasks,
                length=length,stock=study()['test'],motors=study()['selection']['motors'])


def table(data):
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow('design axes scenario group line manufacturer ordering_code supplier sku demand_units pack_size buy_packs surplus_units pack_USD total_USD evidence availability url'.split())
    for b in data['offers'].values():
        if b['scenario']!='base':continue
        for line in b['lines']:
            key=line['key']
            p=PARTS.get(key,{})
            w.writerow([b['design'],b['axes'],b['scenario'],line['group'],key,p.get('maker'),
                p.get('mpn'),line['source'],p.get('sku'),line['need'],p.get('pack',1),
                line['buy'],line['spare'],line['rate'],line['cash'],line['kind'],line['state'],p.get('url')])
    return f.getvalue()


def render(data):
    view=(ROOT/'view.html').read_text()
    payload=json.dumps(data,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    return view.replace('__PAYLOAD__',payload)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    data=compare()
    T.check_or_save(T.EVIDENCE/'market_baskets.csv',table(data),args.record)
    T.check_or_save(T.EVIDENCE/'market_catalog.json',T.pack(PARTS),args.record)
    T.check_or_save(DEST,render(data),args.record)
