"""Read public product pages. No API, accounts, credentials, uploads or executing page scripts."""
import csv, hashlib, json, re, time, argparse
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).parent


def parse(data, row):
    # Join JSON text fragments from the server-rendered public catalogue.
    src = data.decode()
    pieces = re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', src)
    s = ''.join(json.loads(p) for p in pieces)
    code = row['code']
    offers = []
    tiers = {}
    for obj in re.findall(r'\{[^{}]*"componentCode":"' + re.escape(code) + r'"[^{}]*\}', s):
        try:
            d = json.loads(obj)
        except ValueError:
            continue
        if 'overseasStockCount' in d:
            offers.append(d)
        if 'startNumber' in d and 'productPrice' in d:
            q, p = d['startNumber'], d['productPrice']
            if q in tiers and tiers[q] != p:
                raise ValueError('ambiguous tiers')
            tiers[q] = p
    offers = sorted(offers, key=lambda o:len(o), reverse=True)
    if not offers or any(any(o[k] != offers[0][k] for k in o.keys() & offers[0].keys()) for o in offers):
        raise ValueError('missing or conflicting primary offer')
    o = offers[0]
    if (o['componentModelEn'], o['componentBrandEn']) != (row['mpn'], row['maker']):
        raise ValueError('identity mismatch '+repr((o['componentModelEn'], o['componentBrandEn'])))
    # Fields retain vendor semantics. Pre-order minimum differs from placement minimum.
    result = {k:o.get(k) for k in ('componentSpecificationEn','componentLibraryType',
        'overseasStockCount','canPresaleNumber','initialPrice','lossNumber',
        'largeUsageLossRatio','preMinPurchaseNum','leastPatchNumber','assemblyMode',
        'noBuyReason','dataManualUrl')}
    body = ' '.join(re.sub('<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', '', src, flags=re.S)).split())
    t = re.search(r'PCBA Type (Economic and Standard|Standard|Economic)\b',body)
    result['route'] = t.group(1) if t else None
    if tiers.get(1) != o.get('initialPrice'):
        result['unverified']='price conflict · excluded from pricing'
        tiers={}
    return dict(result, tiers=sorted(tiers.items()), sha256=hashlib.sha256(data).hexdigest())


def refresh():
    out = {}
    with (ROOT/'chips.csv').open() as f:
        for r in csv.DictReader(f):
            if not re.fullmatch(r'C[0-9]+',r['code']):
                raise ValueError('invalid product')
            url = 'https://jlcpcb.com/partdetail/'+r['code']
            item = dict(r,url=url,observed=datetime.now(timezone.utc).isoformat(timespec='seconds'))
            try:
                with urlopen(url,timeout=14) as response:
                    item.update(parse(response.read(3000000),r))
            except (ValueError,OSError,KeyError) as error:
                item['unverified'] = str(error)
            print(r['key'],item.get('unverified',item.get('overseasStockCount')),item.get('route'),flush=True)
            out[r['key']] = item
            time.sleep(1.2)
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('candidate',type=Path)
    args=p.parse_args()
    with args.candidate.open('x') as target:
        json.dump(refresh(),target,indent=2,ensure_ascii=False)
        target.write('\n')
