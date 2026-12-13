"""Check order-specific component sheets on the manufacturers' public sites."""
from pathlib import Path
import csv
import datetime
import hashlib
import re
import subprocess
import time
from urllib.parse import urlsplit
from design import HERE,OUT,circuit
from references import CACHE,TEXT,extract,capture

SPEC='https://yageogroup.com/download/specsheet/'
SHEETS={
    'wslp':('https://www.vishay.com/docs/30122/wslp.pdf','WSLP1206'),
    'tft-wel':('https://www.thin-film.com/wp-content/uploads/2023/04/TFT-DMS-530-1.pdf','WEL1206'),
}
PARTS=CACHE/'revb-parts'


def address(name):
    if name in SHEETS:
        return SHEETS[name]
    assert re.fullmatch('[A-Z0-9-]+',name),name
    return SPEC+name,name


def get(name):
    url,needle=address(name)
    path=PARTS/(name+'.pdf')
    if not path.is_file():
        tmp=TEXT/(name+'.pending')
        time.sleep(.4)
        res=capture('curl','--proto','=https','--fail','--silent','--show-error','--connect-timeout','6',
                    '--max-time','15','--max-filesize','15500000','-o',tmp,'-w','%{http_code}',url)
        if res!='200' or not tmp.read_bytes().startswith(b'%PDF-'):
            raise ValueError(f'No maker PDF at {url}')
        if not re.search(r'Pages:\s+[1-9]',capture('pdfinfo',tmp)):
            raise ValueError(f'No pages from {url}')
        if needle not in capture('pdftotext','-layout',tmp,'-'):
            raise ValueError(f'No {needle} in PDF')
        tmp.rename(path)
    extract(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def report():
    # Keep new records outside the automatically generated TI table.
    entries=['# Passive part references','',
         'Use the fitted order code to look up a maker sheet. The SHA-256 hashes identify the copies in '
         'the local cache. The table also includes rejected and alternative components. A document match '
         'confirms that the document names the component. It cannot establish stock, board temperature, '
         'effective capacitance, pulse life or delivery.','',
         '| Maker document | Retrieved in UTC | SHA-256 |','| --- | --- | --- |']
    for f in sorted(PARTS.glob('*.pdf')):
        day=datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).date()
        url,_=address(f.stem)
        entries.append(f'| [{f.stem}]({url}) | {day} | {hashlib.sha256(f.read_bytes()).hexdigest()} |')
    (HERE/'passives.md').write_text('\n'.join(entries)+'\n')


if __name__=='__main__':
    import sys
    PARTS.mkdir(exist_ok=True,parents=True)
    TEXT.mkdir(exist_ok=True,parents=True)
    names=sys.argv[1:] or sorted(set(SHEETS)|{p.mpn for p in circuit().parts.values()
                                            if p.maker in ('KEMET','Yageo')}|{'CC1206JKNPOBBN222'})
    misses=[]
    for n in names:
        try:
            print(n,get(n)[:12],flush=True)
        except (subprocess.CalledProcessError,ValueError) as e:
            print(n,str(e))
            misses.append(n)
    report()
    if misses:
        print('No validated file',misses)
