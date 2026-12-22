"""Which actual output pins must return their data before the receiver samples?"""
import argparse
import json
from unittest.mock import patch
from . import link_pins as p,narrow
from .rating import rows
from .link_pins import EVIDENCE,OUT,digest,check,compare,csv_text,receipt,f

INPUTS=[*p.INPUTS,*narrow.INPUTS,narrow.__file__,EVIDENCE/'narrow_fit.json',__file__]


def endpoints(raw,fit):
    data=raw['detailed_net_timings']
    async_='<async>'
    answer={}
    for pad in ('ss_n','sclk','permit','eligible'):
        points=[(n['event'],x['delay'][-1]) for n in data for x in n['endpoints']
              if x['event']==async_ and x['cell']==pad+'$sb_io']
        times=[v for kind,v in points if kind.startswith('posedge clk')]
        combinational=[v for kind,v in points if kind==async_]
        check(points and all(v>0 for _,v in points) and
              len(points)==len(times)+len(combinational),'unreported output '+pad)
        if pad in ('ss_n','sclk'):check(times and not combinational,'ambiguous SPI output')
        answer[pad+'_ns']=round(max(times),4) if times else ''
        answer[pad+'_async_ns']=round(max(combinational),4) if combinational else ''
    for src in ('driving','watching'):
        check(any(n['driver']==src+'$sb_io' and n['event']==async_ for n in data),
              'unseen return path')
    delays=[ep['delay'][-1] for v in data if v['event']==async_
            for ep in v['endpoints'] if ep['event'].startswith('posedge clk')]
    answer['input_ns']=max(float(fit['pin_reg_ns']),round(max(delays),4))
    answer['input_reported']=float(fit['pin_reg_ns'])
    for path in raw['critical_paths']:
        if path['from']==async_ and path['to']!=async_:
            answer['slow_in']=path['path'][0]['from']['cell']
        if path['from']!=async_ and path['to']==async_:
            answer['slow_out']=path['path'][-1]['to']['cell']
    check('slow_in' in answer and 'slow_out' in answer,'missing worst path')
    return answer


def run(record=False,reuse=False):
    results=[]
    hashes={}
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
                report=root/f'detail-{seed}.json'
                if reuse and report.exists():
                    detailed=json.loads(report.read_text())
                    check(all(detailed[k]==ref[k] for k in ('critical_paths','fmax','utilization')),
                          'different cached placement')
                else:detailed=p.reroute(root,sources,seed,ref)
                hashes[name+str(seed)]=digest(report)
                paths=endpoints(detailed,r)
                for quote in p.SLAVES:
                    margins=p.acquisition(quote,(paths['ss_n_ns'],paths['sclk_ns']),paths['input_ns'],2)
                    print(name,seed,paths['slow_in'],paths['slow_out'],margins,flush=True)
                    results.append(dict(name=name,seed=seed,**margins,**paths))
    check(len(results)==12,'missing timing')
    file=EVIDENCE/'listener-edges.csv'
    compare(file,csv_text(results),record)
    receipt('listener_edges',INPUTS,dict(sources=p.SLAVES,ns=p.ROUND,version=f.pn.PIN,
            detailed=hashes),record,[file])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--reuse',action='store_true')
    run(**vars(parser.parse_args()))
