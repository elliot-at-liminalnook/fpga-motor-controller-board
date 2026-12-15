"""Static indexed USD price tiers for C comparisons. No order or network access."""
import csv
from .held import HERE, need

PRICES = HERE/'reference/interface-prices.csv'


def prices(path=PRICES):
    book = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            mpn = r['part']
            keys = {int(k[4:]):float(v) for k,v in r.items() if k.startswith('USD_') and v}
            tiers = sorted(keys.items())
            need(mpn and mpn not in book and r['source'].startswith('https://') and mpn in r['source'],
                 'Part identity or URL')
            need(tiers and tiers[0][0]==1 and min(keys.values())>0 and
                 all(a[1]>=b[1] for a,b in zip(tiers,tiers[1:])), 'Price tier order')
            book[mpn] = (tiers,r['source'])
    return book


BOOK = prices()


def tier(mpn,n,book=BOOK):
    need(type(n) is int and n>=1 and mpn in book,'Unpriced part or quantity '+mpn)
    return max((qty,price) for qty,price in book[mpn][0] if n>=qty)


def unit(mpn,n):
    return tier(mpn,n)[1]
