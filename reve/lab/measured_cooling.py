"""Can a bridge loss estimate carry two published 50 kHz calibrations to other frequencies?"""
from functools import lru_cache
import argparse
import csv
import json
import itertools
import numpy as np
from scipy.optimize import nnls
from revc import heat_map as h,stage

from . import surface_data as b,coast_compare as cc
from .records import check,digest,receipt,EVIDENCE

CASE=EVIDENCE/'benchmarks-case.csv'
INDEX=EVIDENCE/'benchmarks.json'
INPUTS=[*b.INPUTS,b.__file__,CASE,INDEX,__file__,h.__file__,stage.__file__,h.edge_final.__file__,
        h.EVIDENCE/'edge-settle.json','revc/reference/stage-switches.csv','revc/reference/stage-prices.csv']
BOARDS=('epc91124','epc91202')
TABLES=('eight','warm','room')
METHODS=('resistor','bridge','series','charge')


def observations():
    check(digest(CASE)==json.loads(INDEX.read_text())['outputs']['reve/evidence/'+CASE.name],
          'source table')
    with CASE.open() as g:
        return [dict(a,board=a['board'],sink=int(a['sink']),kHz=int(a['kHz']),
                     abscissa=float(a['abscissa']),rise_K=float(a['rise_K'])) for a in csv.DictReader(g)]


@lru_cache(maxsize=1)
def tables():
    return {a.profile:a for a in h.profiles(h.read_checked())}


@lru_cache(maxsize=None)
def heat(profile,rms,kHz):
    peak=rms*np.sqrt(2.)
    check(peak<=80.,'public switching study ends at 80 A')
    value=h.losses(tables()[profile],1000.*kHz,peak,speed=None,points=720)
    fast=stage.losses(stage.CHOICES['gan36'],48.,1000.*kHz,peak)
    return value['bridge_W'],fast['bridge_W']


def features(profile,examples):
    amps=np.array([q['abscissa']for q in examples])
    results=np.array([heat(profile,q['abscissa'],q['kHz']) for q in examples])
    # Scale 1 mOhm per phase. The multiplier represents an effective
    # additional current-squared heat term, not a resistance measurement.
    conductor=.003*amps**2
    return dict(resistor=np.column_stack((0.*conductor,conductor)),
        bridge=np.column_stack((results[:,0],0.*conductor)),
        series=np.column_stack((results[:,0],conductor)),
        charge=np.column_stack((results[:,1],0.*conductor)))


def prediction(y):
    configs=[]
    out=[]
    for profile,board,sink in itertools.product(TABLES,BOARDS,(0,1)):
        source=[r for r in y if r['board']==board and r['sink']==sink and r['kHz']==50]
        target=[r for r in y if r['sink']==sink]
        labels=np.array([d['rise_K']for d in source])
        models=features(profile,source)
        challenge=features(profile,target)
        for kind,model in models.items():
            weights,res=nnls(model,labels)
            if kind=='series':
                check(np.linalg.matrix_rank(model)==2,'lack of variation')
            fit=model@weights
            check(abs(np.linalg.norm(labels-fit)-res)<1.e-8,'fit consistency')
            tag=dict(profile=profile,from_board=board,sink=sink,method=kind)
            configs.append(dict(**tag,samples=len(fit),base_K_W=weights[0],extra_K_per_W_mOhm=weights[1],
                 equivalent_mOhm=weights[1]/weights[0] if weights[0]>0 else '',
                 train_rms_K=res/np.sqrt(len(fit))))
            predicted=challenge[kind]@weights
            for q,p in zip(target,predicted,strict=True):
                error=p-q['rise_K']
                out.append(dict(**tag,to_board=q['board'],kHz=q['kHz'],RMS=q['abscissa'],
                    phase='other' if q['board']!=board else ('fit' if q['kHz']==50 else 'frequency'),
                    observed_K=q['rise_K'],predicted_K=p,error_K=error,absolute_K=abs(error),
                    passes=int(abs(error)<=5.),bridge_W=heat(profile,q['abscissa'],q['kHz'])[0]))
    return configs,out


def stats(v):
    for key,g in cc.group(v,['profile','method','phase','kHz']):
        e=np.array([u['error_K']for u in g])
        yield dict(**key,count=len(e),mean_abs_K=np.mean(abs(e)),worst_K=max(abs(e)),
            under_K=min(e),over_K=max(e),tests_inside=sum(u['passes'] for u in g))


def pulse():
    # Resolve what can be learned from three annotations with a common
    # current during brake release. Use independent quantization intervals.
    duty=np.array([.15,.20,.30])
    rms=np.array([18.,21.,26.])
    for name,level in [('caption',45./np.sqrt(2.)),('text',45.5),
                       ('equivalent',65./np.sqrt(2.))]:
        resting=np.sqrt(np.maximum(0.,(rms**2-duty*level**2)/(1.-duty)))
        common=np.sqrt(max(0.,np.mean((rms**2-duty*level**2)/(1.-duty))))
        for width in (.5,1.):
            low=np.max(((rms-width)**2-duty*level**2)/(1.-duty))
            high=np.min(((rms+width)**2-duty*level**2)/(1.-duty))
            for d,read,rest in zip(duty,rms,resting,strict=True):
                yield dict(label=name,uncertainty=width,duty=d,on_A=level,full_A=read,off_A=rest,
                           minimum_A=np.sqrt(max(0.,low)),maximum_A=np.sqrt(max(0.,high)),
                           consistent=int(high>=max(0.,low)),
                           shared_A=common,estimate_A=np.sqrt(d*level**2+(1.-d)*common**2),
                           no_current_A=level*np.sqrt(d))


def ten(data):
    for row in data:
        if row['experiment']!='ten':continue
        # Figure 10 starts at 40 C while ambient is 26 C. The plotted
        # 10 s temperature increase starts from that warmer device.
        amps=row['abscissa']
        watts=heat('eight',amps,row['kHz'])[0] if amps*np.sqrt(2.)<=80. else ''
        yield dict(sink=row['sink'],kHz=row['kHz'],rms_A=amps,rise_K=row['rise_K'],
            peak_A=amps*np.sqrt(2.),model='inside' if watts else 'outside',
            bridge_W=watts,apparent_K_W=row['rise_K']/watts if watts else '')


def run(record=False):
    raw=observations()
    fits,values=prediction([s for s in raw if s['experiment']=='steady'])
    groups=list(stats(values))
    loop=list(pulse())
    bursts=list(ten(raw))
    check(len(fits)==48 and len(values)==1296 and len(loop)==18 and len(bursts)==18,'coverage')
    made=cc.write('cooling',[('models',fits,False),('values',values,True),
            ('groups',groups,False),('units',loop,False),('ten',bursts,False)],record)
    receipt('cooling',INPUTS,dict(fits=len(fits),predictions=len(values),
            withheld=sum(a['phase']=='frequency' for a in values),
            cross=sum(a['phase']=='other' for a in values)),record,made)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
