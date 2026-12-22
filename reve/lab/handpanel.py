"""Run locked Reference and D on all predeclared E1 hand pages in isolated scratch."""
import argparse
import gzip
from hashlib import sha256
import json
from multiprocessing import get_context
import os
from pathlib import Path
import time

from . import handbase as base
from .handbase import h,EVIDENCE,BASE,manifest,receipt,check,rapid,digest
from .records import compare,canonical

INPUTS=[*base.INPUTS,__file__,EVIDENCE/'handbase.json']
LOT='confirmation'
CHOICES=('reference','robust')


def target(role,supp):
    return EVIDENCE/('grip_'+role+('_extra' if supp else '_common')+'.jsonl.gz')


def read(role,supp):
    with gzip.open(target(role,supp),'rt') as f:return [json.loads(line) for line in f]


def check_rows(rows,role,keys):
    check(h.keys(rows)==keys,('missing pair',role))
    for r in rows:
        pg,i=r['page'],r['pair']
        check(pg in h.NORMAL+h.RARE and r['robot']==i//h.PAIRS and r['design']==role
          and r['seed']==base.seed(LOT,pg) and len(r['axes'])==2 and 'exception' not in r,
          ('membership',pg,i))
        only=pg in h.RARE
        for j,item in enumerate(r['axes']):
            check(item['axis']==2*i+j,'axis order')
            h.validate(item['jobs'],() if only else h.AXIS,'refusal' in item['station'])
        h.validate(r['jobs'],(7,) if only else h.JOINT,any('refusal' in x['station'] for x in r['axes']))


def encode(rows):
    return gzip.compress(''.join(map(h.T.pack,rows)).encode(),compresslevel=6,mtime=0)


def regular(role,page,i):
    label=base.stock() if role=='robust' else 'reference'
    callback=rapid.accelerated if role=='robust' else None
    return h.case(role,label,i,base.seed(LOT,page),page,only=page in h.RARE,runner=callback)


def batch(task,callback=regular):
    group,role,directory,try_cache=task
    home=Path(directory)
    label=role+'-'+str(group[0][0])+'-'+str(group[0][1])
    path=home/(label+'.gz')
    control=home/(label+'.sha256')
    if try_cache and path.exists() and control.is_file() and digest(path)==control.read_text():
        rows=[json.loads(x) for x in gzip.decompress(path.read_bytes()).splitlines()]
        check_rows(rows,role,group)
        return rows
    rows=[callback(role,p,i) for p,i in group]
    check_rows(rows,role,group)
    scratch=path.with_suffix('.'+str(os.getpid()))
    scratch.write_bytes(encode(rows))
    scratch.replace(path)
    control.write_text(digest(path))
    return rows


def membership(role,extra):
    if not extra:return h.places(h.NORMAL)
    if role=='reference':return h.places(h.RARE)
    rows=read('reference',True)
    check_rows(rows,'reference',h.places(h.RARE))
    return h.keys([x for x in rows if x['jobs']['7']['success']])


def collect(role,ids,workers,resume,depends,worker=batch,block=12,pages=None):
    stamp=sha256(canonical(dict(inputs=manifest(depends),cohort=ids,lot=LOT,role=role,
           width=block)).encode()).hexdigest()
    folder=BASE/'panel'/stamp
    folder.mkdir(parents=True,exist_ok=True)
    groups=[(ids[i:i+block],role,str(folder),resume) for i in range(0,len(ids),block)]
    if pages:
        groups=[g for g in groups if any(p in pages for p,i in g[0])]
        ids=[x for g in groups for x in g[0]]
    data=[]
    now=time.monotonic()
    with get_context('fork').Pool(workers) as pool:
        for i,part in enumerate(pool.imap(worker,groups)):
            data.extend(part)
            if i<3 or (i+1)%8==0 or i+1==len(groups):
                print(role,len(data),'of',len(ids),'elapsed',round(time.monotonic()-now,1),flush=True)
    check_rows(data,role,ids)
    return data


def run(role,workers=1,resume=False,record=False,pages=None):
    check(role in CHOICES and 1<=workers<=4,'campaign')
    if pages:
        check(set(pages)<=set(h.NORMAL+h.RARE) and not record,'partial cannot record')
    inputs=list(INPUTS)
    if role!='reference':inputs.extend([target('reference',True),EVIDENCE/'grip_reference.json'])
    with base.linked():
        base.load()
        outcomes=[]
        for extra in (False,True):
            if pages and not set(pages).intersection(h.RARE if extra else h.NORMAL):continue
            ids=membership(role,extra)
            output=target(role,extra)
            rows=collect(role,ids,workers,resume,inputs,pages=pages)
            if pages:continue
            compare(output,encode(rows),record)
            outcomes.append(dict(n=len(rows),successful_7=sum(x['jobs']['7']['success'] for x in rows),
                 refused=sum(any('refusal' in a['station'] for a in x['axes']) for x in rows)))
        if pages:return
        receipt('grip_'+role,inputs,dict(lot=LOT,groups=outcomes),record,
                [target(role,extra) for extra in (False,True)])
        print(role,outcomes,flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('role',choices=CHOICES)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--pages',type=int,nargs='+')
    cli.add_argument('--resume',action='store_true')
    run(**vars(cli.parse_args()))
