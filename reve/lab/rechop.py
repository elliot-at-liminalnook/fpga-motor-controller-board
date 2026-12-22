"""Replay every identified internal limiter failure with added impedance and a time perturbation."""
import argparse
from dataclasses import replace
from multiprocessing import get_context
import csv
from . import series as study
from .series import m,b,r,INPUTS,check,TIGHT,EVIDENCE,write,receipt,digest
from .records import manifest

PRIOR=EVIDENCE/'interrupt_confirmation.json'
NEW=EVIDENCE/'series_confirmation.json'


def episodes():
    import gzip
    with gzip.open(EVIDENCE/'interrupt_confirmation-grips.csv.gz','rt') as f:
        for z in csv.DictReader(f):
            if z['device']=='r4990' and int(z['invalid']):
                yield z


def one(v):
    page,i=int(v['page']),int(v['pair'])
    seed,pair,_=r.devices(v['lot'],page,i)
    rows=[]
    for n,base in study.options('confirmation'):
        settings,a,_=next(g for g in m.modes(base) if g[2]==v['stress'])
        for parts,late in [(1,0),(4,0),(1,.5),(1,1.)]:
            drive=replace(a,steps=parts)
            y=study.prepare(n,replace(settings,delay_us=settings.delay_us+late),v['stress'],
                            pair,i,seed,drive)
            if base.label=='r4990' and parts==1 and not late:
                check(float(v['physical_A'])==y['physical_A'],'prior peak')
            rows.append(dict(page=page,pair=i,case=v['stress'],setting=base.label,
                  series=n,refine=parts,extra_us=late,**y))
    return rows


def run(record=False):
    with b.linked():
        check(digest(b.bench.directory()/'brush.so')==b.json.loads(PRIOR.read_text())['results']['source'],
            'comparator binary')
        with get_context('fork').Pool(3) as pool:
            rows=sum(pool.map(one,episodes()),[])
    files=write('rechop',[('tests',rows,False)],record)
    receipt('rechop',[*INPUTS,__file__,study.__file__,PRIOR,NEW,EVIDENCE/'interrupt_confirmation-grips.csv.gz',
                       study.SELECTION],dict(n=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
