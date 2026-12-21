"""Independent random streams, immutable task and lot definitions for E.

Device IDs and streams are for the experiment harness. They belong in
neither deployed inputs nor controller code.
"""
import argparse
from collections import Counter
import json

import numpy as np

from .records import ROOT, check, receipt
from .sources import REFERENCE

PATH=REFERENCE/'contract.json'
PLAN=json.loads(PATH.read_text())
LOTS=tuple(PLAN['seed_family'])
STREAMS=('motor','electronics','mechanics','observer','contact','noise',
         'link','calibration','task','fault','resample','drift','assembly')


def rng(lot, index, stream, run=0):
    """An ID selects one device, run selects other experiments on the same device.

    Reuse run=0 for shared mechanical parameters across every trial. Different
    disturbance processes must not change that draw.
    """
    check(lot in LOTS and stream in STREAMS, 'unregistered lot or stream')
    check(all(type(k) is int and 0<=k<2**32 for k in (index,run)), 'device/run index')
    seq=np.random.SeedSequence([PLAN['seed_family'][lot],index,STREAMS.index(stream),run])
    return np.random.Generator(np.random.PCG64DXSM(seq))


def counts(pairs):
    """A refusal is distinct from an acceptance without a valid independent result."""
    answer=Counter()
    for admitted, usable in pairs:
        check(type(admitted) is bool and (usable is None or type(usable) is bool),
              'admission and independent verdict')
        if usable is None:
            answer['admitted_unknown' if admitted else 'refused_unknown']+=1
        elif admitted:
            answer['accepted_good' if usable else 'accepted_defect']+=1
        else:
            answer['refused_good' if usable else 'refused_defect']+=1
    return {k:answer[k] for k in ('accepted_good','refused_good','accepted_defect',
                                  'refused_defect','admitted_unknown','refused_unknown')}


def score_install(rows):
    """Joint denominator includes every attempt. A disabled good device cannot win."""
    pairs = []
    won = 0
    for admitted, usable, completed in rows:
        check(completed is None or type(completed) is bool, 'physical result')
        pairs.append((admitted,usable))
        won += int(admitted is True and usable is True and completed is True)
    return dict(**counts(pairs), attempts=len(pairs), successful=won)


def run(record=False):
    s=PLAN['seed_family']
    check(len(set(s.values()))==len(LOTS)==4 and len(set(STREAMS))==len(STREAMS),
          'reused stream')
    check(PLAN['coordination']['epochs']>=1_000_000 and PLAN['local']['sample_to_output_us']<=50
          and PLAN['current']['min_correct_signs']>=29 and
          PLAN['tasks']['grip']['paired_min']>=128,'proposed screen changed')
    # Do not inspect physical holdouts to establish a reproducible generator signature.
    keys=[rng(lot,0,stream).bit_generator.random_raw(2).tolist()
          for lot in LOTS for stream in STREAMS]
    check(len({tuple(x) for x in keys})==len(keys),'stream collision')
    receipt('contract',[PATH,__file__,PLAN['tasks']['grip']['protocol'],
             'docs/rev-d/CONTRACT.md','docs/rev-d/HOLDOUT.md','docs/rev-e/EVALUATION.md'],
             dict(contract=PLAN['contract'], streams=STREAMS, numpy=np.__version__,
                  generator='PCG64DXSM', initial_words=keys),record)
    print(len(LOTS),'lot namespaces,',len(STREAMS),'processes per device')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
