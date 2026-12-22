"""Read public stock and price breaks from JLCPCB's assembly parts catalogue (jlcpcb.com/parts), one part at a time.
Read only: a keyword search, no login, no design file, no cart. Raw answers go to data/raw/buildopen/jlc (git-ignored).
Writes catalogue.csv. Usage (from independent/commercial): RTIMEOUT=1200 bin/light python3 -B -m studies.buildopen.catalogue [--offline]"""
import csv,datetime,json,pathlib,re,sys,time,urllib.request
HERE=pathlib.Path(__file__).resolve().parent; RAW=HERE.parents[1]/'data/raw/buildopen/jlc'
URL='https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
norm=lambda s:re.sub(r'[^A-Z0-9]','',(s or '').upper())
def ask(key,offline=False):
    f=RAW/(re.sub(r'[^A-Za-z0-9._-]','_',key)+'.json')
    if f.exists(): return json.loads(f.read_text())
    if offline: return None
    q=urllib.request.Request(URL,json.dumps(dict(keyword=key,currentPage=1,pageSize=25)).encode(),{'Content-Type':'application/json','User-Agent':'Mozilla/5.0 (X11; Linux x86_64)'})
    with urllib.request.urlopen(q,timeout=40) as r: d=json.loads(r.read())
    lst=((d.get('data') or {}).get('componentPageInfo') or {}).get('list') or []
    keep=[dict(lcsc=c.get('componentCode'),mpn=c.get('componentModelEn'),brand=c.get('componentBrandEn'),stock=c.get('stockCount'),kind=c.get('componentLibraryType'),
        package=c.get('componentSpecificationEn'),what=(c.get('describe') or '')[:160],minimum=c.get('minPurchaseNum'),
        tiers=[[p['startNumber'],p['productPrice']] for p in c.get('componentPrices') or []]) for c in lst]
    out=dict(key=key,read=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),code=d.get('code'),hits=keep)
    RAW.mkdir(parents=True,exist_ok=True); f.write_text(json.dumps(out,ensure_ascii=False,indent=0)); time.sleep(1.0); return out
def pick(key,ans):
    if not ans: return None
    if re.fullmatch(r'C\d+',key): good=[h for h in ans['hits'] if h['lcsc']==key]
    else:
        n=norm(key); good=[h for h in ans['hits'] if norm(h['mpn'])==n] or [h for h in ans['hits'] if norm(h['mpn']).startswith(n) and len(norm(h['mpn']))<=len(n)+4]
    return max(good,key=lambda h:(bool(h['tiers']),h['stock'] or 0),default=None)
def subs(): return {r['part']:r for r in csv.DictReader((HERE/'subs.csv').open())}
def keys():
    s=subs(); k={}
    for r in csv.DictReader((HERE/'bom.csv').open()):
        p=r['lcsc'] or r['mpn']
        if p: k.setdefault(p,None)
        if p in s and s[p]['use']: k.setdefault(s[p]['use'],None)
    for r in s.values():
        if r['use']: k.setdefault(r['use'],None)
    return list(k)
def main():
    off='--offline' in sys.argv; rows=[]; miss=[]
    for key in keys():
        if key.startswith('MF-'): continue
        a=ask(key,off); h=pick(key,a)
        if not h: miss.append(key); rows.append([key,'','','','','','','','',(a or {}).get('read','')]); continue
        rows.append([key,h['lcsc'],h['mpn'],h['brand'],h['stock'],h['kind'],h['package'],h['what'][:70],' '.join(f'{a}:{b}' for a,b in h['tiers']),a['read']])
    with (HERE/'catalogue.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow('key lcsc mpn brand stock kind package what tiers_USD read_UTC'.split()); w.writerows(rows)
    print(len(rows),'parts;',len(miss),'not listed:',*miss,sep='\n ')
if __name__=='__main__': main()
