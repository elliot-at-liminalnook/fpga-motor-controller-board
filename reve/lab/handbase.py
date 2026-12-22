"""Rebuild C and D motion programs in private E scratch. Check exact matched trials."""
import argparse
from contextlib import contextmanager,ExitStack
from functools import lru_cache
from unittest.mock import patch
import json
import time
from revc.force.affordable import integrate as coupled
from revd import panel as h,fixture as f,rapid,results as score
from revd.market import optimize

from . import cohort
from .records import OUT,ROOT,EVIDENCE,digest,receipt,check,manifest

BASE=OUT/'fingers'
SEARCH=h.T.EVIDENCE/'market_search.json'
MARKET=h.T.EVIDENCE/'market_pairs.jsonl.gz'
EVIDENCE_D='revd/evidence/market_tasks.json'
CALIBRATION='docs/rev-d/HOLDOUT.md'
PANEL='docs/rev-e/HAND-PANEL.md'
PROTOCOL='docs/rev-c/force/affordable/PROTOCOL.md'
PRIOR=[mod.__file__ for mod in (coupled,coupled.lab,coupled.B,coupled.C.B,coupled.C,
            coupled.J,score,h.P,h,rapid,h.L,h.L.C,h.L.M,h.L.A,h.L.coach,h.T,f,optimize)]
INPUTS=[*PRIOR,__file__,cohort.__file__,cohort.PATH,MARKET,SEARCH,EVIDENCE_D,
        PROTOCOL,CALIBRATION,PANEL,h.PLANS,'revd/market/goods.csv','revd/market/specs.json']
MODULES=[(coupled.lab,'base'),(coupled.B,'embed'),(coupled.C.B,'prior'),(f,'fixture')]
NORMAL=h.NORMAL
EXTRA=h.RARE


def seed(lot,page):
    check(page in NORMAL+EXTRA,'unplanned page')
    return int(cohort.rng(lot,11000+page,'task',31000).integers(1,1<<30))


@lru_cache(None)
def stock():
    inspection=json.loads(SEARCH.read_text())['selection']
    return optimize.recipe('robust',inspection)


def sources():
    return dict(original=coupled.lab.manifest(),embed=coupled.B.manifest('sim'),
                previous=coupled.C.B.manifest('sim'),experiment=json.loads(f.manifest()))


def clear():
    for mod,_ in MODULES:mod.native.cache_clear()
    f.binary.cache_clear()


@contextmanager
def linked():
    """Enter only in an isolated process or around the whole worker pool."""
    with ExitStack() as stack:
        clear()
        for module,name in MODULES:
            stack.enter_context(patch.object(module,'OUT',BASE/name))
        try:yield
        finally:clear()


def build():
    check(coupled.lab.OUT==BASE/'base' and f.OUT==BASE/'fixture','unbound output')
    metadata=sources()
    coupled.build()
    f.build()
    check(sources()==metadata,'changed source')
    binaries=[coupled.B.library_path('sim')[0],coupled.C.B.library_path('sim')[0],
              f.binary()[0]/'fixture.so',coupled.lab.OUT/'build'/
              coupled.lab.data_hash(coupled.lab.canonical(metadata['original']).encode())[:24]/'trial.so']
    return dict(libraries=manifest(binaries),programs=metadata)


def load():
    check(coupled.lab.OUT==BASE/'base' and f.OUT==BASE/'fixture','unbound output')
    meta=json.loads((EVIDENCE/'handbase.json').read_text())
    check(meta['inputs']==manifest(meta['inputs']),'changed hand sources')
    chain=meta['results']['chain']
    check(chain['libraries']==manifest(chain['libraries']) and
          h.T.pack(sources())==h.T.pack(chain['programs']),
          'rebuild finger programs')
    coupled.lab.native()
    coupled.C.B.native('sim')
    coupled.B.native('sim')
    f.native()


def run(record=False):
    seeds={seed(lot,page) for lot in cohort.LOTS for page in NORMAL+EXTRA}
    check(len(seeds)==len(cohort.LOTS)*len(NORMAL+EXTRA) and
          optimize.TEST not in seeds,'seed collision')
    old=h.T.data('market_pairs')
    valid=[r for r in old if r['design']=='robust' and
           all('refusal' not in a['station'] for a in r['axes'])]
    declined=[r for r in old if r['design']=='robust' and
           any('refusal' in a['station'] for a in r['axes'])]
    chosen=[next(r for r in old if r['design']=='reference'),valid[0],valid[1],declined[0]]
    with linked():
        chain=build()
        for r in chosen:
            role=r['design']
            t=time.process_time()
            got=h.case(role,stock() if role=='robust' else 'reference',r['pair'],optimize.TEST,0,
                        runner=rapid.accelerated if role=='robust' else None)
            check(h.T.pack(got)==h.T.pack(r),('matched hand changed',role,r['pair']))
            print(role,r['pair'],round(time.process_time()-t,3),'CPU seconds',flush=True)
    receipt('handbase',INPUTS,dict(chain=chain,matched=[[r['design'],r['pair']] for r in chosen],
          duplicates=0,size=h.BATCH,layout=stock().layout.drive),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
