"""Bound a full serial clock round trip including source access and release."""
import argparse
import csv
import json
from . import monitor_route as r
from .records import EVIDENCE,OUT,digest,compare,check,csv_text,receipt

f=r.f
INPUTS=[*r.INPUTS,r.__file__,EVIDENCE/'monitor-fit.csv',EVIDENCE/'monitor_fit.json',
        EVIDENCE/'readout-sources.json',EVIDENCE/'processors-sources.json',__file__]
# Name, supply, output from select, output clock delay, hold, receiver
# select setup and hold, ns at the stated peripheral clocks.
SLAVES=[
    ('G474',34.,12.,6.,4*1000/168,2*1000/168),
    ('H743V',27.,16.,10.,2*1000/120,1*1000/120)]
FULL=1000/24
ROUND=4.  # total provision for two board paths and uncertainty, no isolator


def acquisition(quote,first,next_,edges):
    tag,access,data,hold,nss,release=quote
    # Bound *all* returns by the worst input pin path. Never count a
    # typical number as a minimum trace delay. Do not imply that placement
    # alone established the actual pin electrical corner or min hold.
    start,edge=first
    estimates=[edges*FULL-start-access-next_-ROUND,
               edges*FULL-edge-data-next_-ROUND,
               FULL-start-nss-ROUND,FULL-edge-release-ROUND]
    return dict(source=tag,first_ns=round(estimates[0],3),bit_ns=round(estimates[1],3),
        select_ns=round(estimates[2],3),release_ns=round(estimates[3],3),
        external_hold_ns=hold,setup=int(min(estimates)>0),verified_hold=0)


def reroute(where,ro,seed,reference):
    # Keep map bytes and seed fixed. Recheck the original clock result.
    report='detail-'+str(seed)+'.json'
    (where/report).unlink(missing_ok=True)
    cmd=[f.pn.TOOL,'--json','map.json',*f.VARIANTS['up5k'][1],
         '--freq','29','--threads','1','--seed',str(seed),'--timing-allow-fail',
         '--detailed-timing-report','--report',report]
    log=f.up.isolate(cmd,where,ro,timeout=420)
    raw=json.loads((where/report).read_text())
    check('Program finished normally' in log.stderr,'placement failed')
    check(all(raw[k]==reference[k] for k in ('critical_paths','fmax','utilization')),
          'different placement for detail')
    return raw


def details(raw,fit):
    data=raw['detailed_net_timings']
    async_='<async>'
    paths={}
    for target in ('ss_n','sclk','eligible','permit'):
        values=[q['delay'][-1] for n in data if n['event'].startswith('posedge clk')
            for q in n['endpoints'] if q['cell']==target+'$sb_io' and q['event']==async_]
        check(values and min(values)>0.,'missing path to '+target)
        paths[target+'_ns']=round(max(values),4)
    for src in ('driving','watching'):
        check(any(n['driver']==src+'$sb_io' and n['event']==async_ for n in data),
              'unseen return path')
    # Keep the larger of the reported global asynchronous input maximum
    # and the maximum detailed asynchronous path to any clocked endpoint.
    delays=[ep['delay'][-1] for v in data if v['event']==async_
                    for ep in v['endpoints'] if ep['event'].startswith('posedge clk')]
    paths['input_ns']=max(float(fit['pin_reg_ns']),round(max(delays),4))
    paths['input_reported']=float(fit['pin_reg_ns'])
    for p in raw['critical_paths']:
        if p['from']==async_ and p['to']!=async_:paths['slow_in']=p['path'][0]['from']['cell']
        if p['from']!=async_ and p['to']==async_:paths['slow_out']=p['path'][-1]['to']['cell']
    return paths


def run(record=False):
    base=json.loads((EVIDENCE/'monitor_fit.json').read_text())['results']['options']
    with (EVIDENCE/'monitor-fit.csv').open() as fp:
        rows=[row for row in csv.DictReader(fp) if row['chip']=='up5k']
    ro=f.pn.packages()
    outputs=[]
    with f.patch.object(f.up,'WORK',OUT):
        for row in rows:
            name=row['edge'];seed=int(row['seed'])
            where=OUT/'route'/('period_'+name)/'ice40'
            check(digest(where/'map.json')==base[name]['builds']['ice40']['mapped'],'map identity')
            reference=json.loads((where/f'report-up5k-{seed}.json').read_text())
            check(abs(next(iter(reference['fmax'].values()))['achieved']-float(row['achieved_MHz']))<.0001,
                  'stale timing data')
            edges=2 if name=='full' else 1
            paths=details(reroute(where,ro,seed,reference),row)
            for quote in SLAVES:
                v=acquisition(quote,(paths['ss_n_ns'],paths['sclk_ns']),paths['input_ns'],edges)
                outputs.append(dict(edge=name,seed=seed,**v,**paths))
                print(name,seed,v,flush=True)
    check(len(outputs)==12,'missing rows')
    path=EVIDENCE/'wiretime.csv'
    compare(path,csv_text(outputs),record)
    receipt('wiretime',INPUTS,dict(slaves=SLAVES,round_trip_allowance_ns=ROUND,
                                  clock_MHz=24,pnr=f.pn.PIN),record,[path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
