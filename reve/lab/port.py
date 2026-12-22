"""Acquisition, contact latency, assembly observations and sensor processing budget."""
import argparse
from functools import lru_cache
from itertools import product
import csv
import gzip
import json
import math
from pathlib import Path
import numpy as np
from revc.force.affordable import bridge as b
from revd.market import refresh
from . import sources as s,coast_compare as cc,merchants
from .records import check,receipt,EVIDENCE
REF=s.REFERENCE
INPUTS=[__file__,b.__file__,s.__file__,cc.__file__,refresh.__file__,merchants.__file__,
        EVIDENCE/'observations.json',EVIDENCE/'observations-costs.csv.gz',
        REF/'assembly.psv','docs/rev-e/PORT-TEST.md',*(
        n for key in ('port','assembly','processors','position')for n in
        (REF/(key+'.tsv'),EVIDENCE/(key+'-sources.json')))]
CLOCK=4096000.
TABLE={2000:(4.25,1.),4000:(5.35,1.2),8000:(7.56,1.69),16000:(10.68,2.40)}
GF=.00980665
SIZE=2.e-6
PARTS={'ejlc2922448':7023,'ejlc529355':403,'ejlc1517414':9231,'ejlc2862610':7319,'ejlc57928':18954}


def offers():
    items={}
    for group in ('port','assembly'):
        source=s.verify(group)
        for key,entry in source['sources'].items():
            if key not in PARTS:continue
            blob=s.CACHED/(key+'.html')
            name,mpn,_=entry['locator'].split(' | ')
            code='C'+key[4:]
            data=refresh.parse(blob.read_bytes(),dict(maker=name,mpn=mpn,code=code))
            check(data['sha256']==entry['sha256'] and data['overseasStockCount']==PARTS[key],'JLC counts')
            items[key]=dict(id=key,mpn=mpn,company=name,code=code,
                     package=data['componentSpecificationEn'],stock=PARTS[key],
                     category=data['componentLibraryType'],quantity=merchants.prices(data['tiers']))
    return list(items.values())


@lru_cache(None)
def average(rate):
    """Table 8-3. Above OSR 1024 the extra stage combines 1024x results."""
    check(rate in TABLE,'conversion rate')
    n=int(CLOCK/rate)
    m=min(n,1024)
    kernel=np.ones(m)/m
    w=np.convolve(np.convolve(kernel,kernel),kernel)
    if n>m:
        w=np.pad(w,(0,m))*.5+np.pad(w,(m,0))*.5
    check(abs(w.sum()-1.)<1.e-12,'unity gain')
    w.setflags(write=False)
    return w


def times(rate,amp):
    # Linear-phase approximation for the amplifier at low frequencies.
    return np.arange(len(average(rate)))*(1.e6/CLOCK)+(301./(20.*np.pi) if amp else 0.)


def weights(rate,amp):
    out=[]
    for late in (0,25):
        p=(times(rate,amp)+late)/50.
        src=average(rate)
        k=p.astype(int)
        v=np.bincount(k,src*(1.-(p-k)),minlength=36)+np.bincount(k+1,src*(p-k),minlength=36)
        check(len(v)==36 and abs(np.dot(v,np.arange(36)*50.)-late-np.dot(src,times(rate,amp)))<1.e-6,
               'causal force filter')
        out.append(v)
    return np.ascontiguousarray(out)


def statistics(rate,amp):
    ref=average(rate)
    stage=301. if amp else 1.
    gain=1 if amp else 128
    excitation=3.3 if amp else 2.5
    scale=.8*1000*excitation/780.
    limit=b.check_range(3.3,excitation,gain,stage)
    enbw=.5*CLOCK*(ref@ref)
    adc=TABLE[rate][0 if amp else 1]/stage
    outside=b.noise_level(amp)*math.sqrt(enbw)/1000.
    sigma=math.hypot(adc,outside)/scale
    period=int(CLOCK/rate)
    rho=[ref[i:]@ref[:-i]/(ref@ref) for i in range(period,len(ref),period)]
    def deviation(n):
        return sigma*math.sqrt((n+2.*sum(max(0,n-i)*r for i,r in enumerate(rho,1)))/n**2)
    required=next(n for n in range(1,3000)if deviation(n)<.05)
    t=times(rate,amp)
    return dict(hz=rate,amplified=int(amp),excite=excitation,stage=stage,gain=gain,overload_V=limit,
               offset_margin_V=3.3-(1.8 if gain>=8 else 0.)-excitation/2.-limit/2.,
               half_range_V=1.2/gain,bandwidth_Hz=enbw,sigma_gf=sigma,
               lag_us=ref@t,median_us=t[np.searchsorted(np.cumsum(ref),.5)],
               ninety_us=t[np.searchsorted(np.cumsum(ref),.9)],mean2ms_gf=deviation(rate//500),
               wait_ms=required*1000./rate,noise_100ms=deviation(rate//10))


def timing(spec,path):
    """Independent 1 us sweep over every onset of a 500 us decision interval."""
    rate=spec['hz']
    step=int(1.e6/rate)
    check(step*rate==1000000,'one microsecond grid')
    cost={'local':25,'remote':75,'behind':425}[path]
    # The last trigger the drive can read before a decision is offset by
    # transport time and a 5 us timing allowance.
    trigger=-(cost+5)%step
    rows=[]
    for phase,label in [(0,'free'),(trigger,'aligned')]:
        for q in ('median_us','ninety_us'):
            start=np.arange(500)
            centered=np.ceil((start+spec[q]-phase)/step)*step+phase
            arrival=centered+cost
            act=np.ceil(arrival/500.)*500.+50.
            rows.append(dict(hz=rate,amplified=spec['amplified'],path=path,
                     offset=phase,timing=label,threshold=q.replace('_us',''),cost=cost,
                     worst=max(act-start),best=min(act-start),median=np.median(act-start),
                     late=int(sum(act-start>1000))))
    return rows


def link_budget():
    with gzip.open(EVIDENCE/'observations-costs.csv.gz','rt')as f:costs=list(csv.DictReader(f))
    out=[]
    for channels,rate,where in product((2,8),TABLE,('local','remote')):
        cpu='m7' if where=='local'else 'm4'
        device=480. if cpu=='m7'else 160.
        n=max(int(i['busy'])for i in costs if i['cpu']==cpu)
        bus=(channels+2)*24
        read=bus/20.
        remote=where=='remote'
        wire=32. if remote else 0.
        # Model a receiver, preparation no cheaper than its cost on the
        # sending core, one 6 us budget for conversion CRC and queuing.
        final=max(int(i['busy'])for i in costs if i['cpu']=='m7')/480.
        total=read+wire+final+6.+(n/device+.1 if remote else 0.)
        budget=75. if remote else 25.
        time=1.e6/rate
        out.append(dict(channels=channels,hz=rate,source=where,serial_bits=bus,
              spi_us=read,wire_us=wire,final_check_us=final,busy_clocks=n,
              estimate=total,reserve=budget-total,slot=budget,channel_occupancy=max(wire,read)/time,
              covered=int(total<=budget and budget<time)))
    return out


def run(record=False,local=False):
    if local:parts=offers()
    else:
        with (EVIDENCE/'port-parts.csv').open()as f:parts=list(csv.DictReader(f))
    data=[statistics(hz,amp) for hz,amp in product(TABLE,(False,True))]
    clocks=[q for row in data if row['hz']<=8000 for path in ('local','remote','behind')
            for q in timing(row,path)]
    budgets=link_budget()
    products=cc.write('port',[('parts',parts,False),('ranges',data,False),
             ('links',budgets,False),('phases',clocks,False)],record)
    receipt('port',INPUTS,dict(noise=len(data),clocks=len(clocks),links=len(budgets)),record,products)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',action='store_true')
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
