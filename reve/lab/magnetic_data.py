"""Verify upstream blob identities without executing source or device actions.

The public fixtures can be obtained from the pinned source register. Keep
the tests usable offline with derived within-level sufficient statistics.
"""
import argparse
import json
from hashlib import sha1
from math import fsum
from pathlib import Path
import re
from urllib.parse import urlsplit

from revc.tools import reference
from . import sources
from .records import ROOT, EVIDENCE, check, digest, receipt

LICENSE='revc/reference/mjbots/LICENSE'
ELECTRICAL='magnetics'
FILE=EVIDENCE/'motor-levels.json'
MPAT=reference.LOC/'mj-mpat.html'
TREE=reference.LOC/'moteus-tree.json'
KEYS=('mj5208','mad8318','be8108','hoverboard','spindle','custom','flipsky6374')
MODEL_NAMES={'mj5208':'MJ5208','mad8318':'MAD8318','be8108':'BE8108',
             'hoverboard':'Hoverboard350','spindle':'DCWS500Spindle','gbm':'GBM5208',
             'ht':'HT1105'}
HELD=sources.CACHED
INPUTS=[__file__,sources.REFERENCE/'magnetics.tsv',EVIDENCE/'magnetics-sources.json',
        LICENSE,'revc/tools/reference.py','reve/lab/sources.py']


def level(xs,ys,d):
    """Fit voltage increments. The nuisance offset never enters the controller."""
    n=len(xs)
    check(n==len(ys)>=2 and min(xs)>0 and all(abs(y)<200 for y in ys), 'sample units')
    mx=fsum(xs)/n
    my=fsum(ys)/n
    xx=fsum((x-mx)**2 for x in xs)
    yy=fsum((y-my)**2 for y in ys)
    xy=fsum((x-mx)*(y-my) for x,y in zip(xs,ys,strict=True))
    check(xx>1e-4 and yy>0, 'insufficient speed range')
    slope=xy/xx
    # Used to test the assumption that all voltage offsets are zero.
    origin=fsum(x*y for x,y in zip(xs,ys,strict=True))/fsum(x*x for x in xs)
    return dict(id_A=d,n=n,spread=xx,square=fsum(x*x for x in xs),
                flux_Wb=slope,origin_Wb=origin,
                offset_V=my-slope*mx,omega_span=max(xs)-min(xs),
                delta_V=ys[xs.index(max(xs))]-ys[xs.index(min(xs))],
                r2=xy**2/(xx*yy),max_error_V=max(abs(y-my-slope*(x-mx))
                            for x,y in zip(xs,ys,strict=True)))


def fixtures(data):
    parts={}
    for key in KEYS:
        upstream=data['ld_'+key]
        check(upstream['params']['poles']%2==0,'pole count')
        levels=[]
        for number,pts in sorted(upstream['raw'].items(),key=lambda it:-float(it[0])):
            levels.append(level([p['omega'] for p in pts],[p['y'] for p in pts],float(number)))
        check(len(levels)==7 and levels[0]['id_A']==0 and levels[-1]['id_A']<0,key)
        parts[key]=dict(pairs=upstream['params']['poles']//2,levels=levels,
                        published_fit=upstream['fit'],
                        setup_Ld_H=upstream['params'].get('cal_inductance_d_H'),
                        setup_R_ohm=upstream['params']['R'])
    return parts


def param(section, name):
    values=re.findall(r'^\s+'+re.escape(name)+r':\s*([.0-9eE+-]+),',section,re.M)
    check(len(values)==1,name)
    return float(values[0])


def definitions(mpat):
    # Explicit, anchored field extraction. Read data only.
    out={}
    for key,name in MODEL_NAMES.items():
        sec=mpat.split('class '+name+' extends Motor {')[1].split('\nclass ')[0]
        read=lambda k:param(sec,k)
        pairs=read('poles')/2
        check(pairs.is_integer(),'fractional pairs')
        datum=dict(pairs=int(pairs),Kv=read('Kv'),R_ohm=read('R'),Ld_H=read('L_d'),
                 Lq_H=read('L_q'),max_model_C=read('maxTemp'),J_kgm2=read('inertia'),
                 D_Nm=read('d0'),viscous=read('d1'),mass_kg=read('mass' if key=='be8108' else 'mass_kg'))
        datum['scale_H_A']=read('ld_scale_pp')/2 if 'ld_scale_pp:' in sec else read('ld_scale')
        if 'rotationCurrentCutoff:' in sec:
            datum.update(knee_A=read('rotationCurrentCutoff'),rate_per_A=read('rotationCurrentScale'),
                         sat_Nm=read('rotationTorqueScale'))
        for mode,R,C in re.findall(r"'(none|max)'\s*:\s*\{R:\s*([.0-9]+),\s*C:\s*([.0-9]+)\}",sec):
            datum[mode]={'K_W':float(R),'J_K':float(C)}
        check('none' in datum,'missing heating data')
        out[key]=datum
    return out


def verify(record=False,local=False):
    log=sources.verify(ELECTRICAL,local or record)
    if local or record:
        check(reference.data()==reference.OUT.read_text(),'pinned inputs changed')
        blobs={r['path']:r for r in json.loads(TREE.read_text())['tree']}
        raw={}
        for key,src in log['sources'].items():
            uri=urlsplit(src['url'])
            name=uri.path.removeprefix('/mjbots/moteus/'+reference.REV+'/')
            check(name in blobs and uri.netloc=='raw.githubusercontent.com',name)
            body=(HELD/(key+'.data')).read_bytes()
            check(blobs[name]['size']==len(body) and
                  sha1(f'blob {len(body)}\0'.encode()+body).hexdigest()==blobs[name]['sha'],
                  'public blob mismatch')
            if name.endswith('.json'):
                raw[key]=json.loads(body)
        result=dict(fixtures=fixtures(raw),model=definitions(MPAT.read_text()),
                    provenance=dict(authors='mjbots Robotic Systems, LLC and contributors',
                         source='https://github.com/mjbots/moteus', revision=reference.REV,
                         register_sha256=reference.TREE,model_sha256=reference.PIN,
                         license='Apache-2.0',notice=LICENSE,
                         transformation='Independent per-level regressions and model numerical inputs'))
    else:
        result=json.loads(FILE.read_text())['results']
    receipt('motor-levels',INPUTS,result,record)
    check(sum(l['n'] for d in result['fixtures'].values() for l in d['levels'])==260,
          'test coverage changed')
    print('Seven upstream motor tests, 49 steady groups, 260 processed points.',
          'Original identities checked.' if local or record else 'Derived data only.')
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    a=ap.parse_args()
    verify(a.record,a.local)
