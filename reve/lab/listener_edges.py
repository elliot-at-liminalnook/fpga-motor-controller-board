"""Which actual output pins must return their data before the receiver samples?"""
import argparse
import json
from unittest.mock import patch
from . import link_pins as p,narrow
from .rating import rows
from .link_pins import EVIDENCE,OUT,digest,check,compare,csv_text,receipt,f

INPUTS=[*p.INPUTS,*narrow.INPUTS,narrow.__file__,EVIDENCE/'narrow_fit.json',__file__]


def run(record=False):
    results=[]
    sources=f.pn.packages()
    with patch.object(f.up,'WORK',OUT):
        for name in ('listener','narrow'):
            data=json.loads((EVIDENCE/f'{name}_fit.json').read_text())['results']
            if name=='narrow':data=data['build']
            root=OUT/'route'/name/'ice40'
            settings=data['up5k']['settings']['builds']['ice40']
            check(digest(root/'map.json')==settings['mapped'],'wrong map')
            for r in rows(name+'-fit'):
                if r['chip']!='up5k':continue
                seed=int(r['seed'])
                ref=json.loads((root/f'report-up5k-{seed}.json').read_text())
                check(abs(next(iter(ref['fmax'].values()))['achieved']-float(r['achieved_MHz']))<.0001,
                      'stale timing')
                detailed=p.reroute(root,sources,seed,ref)
                paths=p.details(detailed,r)
                for quote in p.SLAVES:
                    margins=p.acquisition(quote,(paths['ss_n_ns'],paths['sclk_ns']),paths['input_ns'],2)
                    print(name,seed,paths['slow_in'],paths['slow_out'],margins,flush=True)
                    results.append(dict(name=name,seed=seed,**margins,**paths))
    check(len(results)==12,'missing timing')
    file=EVIDENCE/'listener-edges.csv'
    compare(file,csv_text(results),record)
    receipt('listener_edges',INPUTS,dict(sources=p.SLAVES,ns=p.ROUND,version=f.pn.PIN),record,[file])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
