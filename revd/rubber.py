"""Extract measured elastomer compression and force decay from CC BY data."""
from __future__ import annotations
import argparse
import hashlib
import zipfile
import time
from pathlib import Path
import numpy as np
from .study import OUT, EVIDENCE,pack,require,check_or_save
import json

PREFIX='https://zenodo.org/api/records/14983287/files/'
CACHE=Path(__file__).parent/'inputs/rubber.json'
SOURCE={
'Uniaxial compression':(73253,'1d445b2cc7a2393e62b8017f69710ca0',
                        '7acde7e17883150264a528a55bced8d1828c8f70179066df81ad4f6545c5b856'),
'Stress relaxation':(80183980,'95a66a75f896c6b6653be2299d5e47a8',
                     '79b9887b989bc8b420b53cd07b0ea9301b5f00def955febedf451932ee2fd3ed')}
TIMES=[2.,2.1,2.25,2.5,3.,4.,6.,10.,30.,60.,120.,240.,480.,600.,1800.,3600.,7200.,10800.]
STRAIN=[0.,1.,2.,5.,10.,15.,20.,24.]
NAMES=['Ecoflex 00-20','Ecoflex 00-30','Ecoflex 00-50','Dragon Skin 20','Dragon Skin 30']


def source(name,fetch):
    target=OUT/(name+'.zip')
    n,md,sha=SOURCE[name]
    if fetch and not target.exists():
        import requests
        OUT.mkdir(exist_ok=True,parents=True)
        tmp=target.with_suffix('.partial')
        step=2**21
        url=PREFIX+name+'.zip/content'
        with requests.Session() as s:
            for i in range(tmp.stat().st_size if tmp.exists() else 0,n,step):
                j=min(n,i+step)-1
                with s.get(url,headers={'Range':f'bytes={i}-{j}'},stream=True,
                           allow_redirects=False,timeout=60) as r:
                    require(r.status_code==206 and
                            r.headers.get('Content-Range')==f'bytes {i}-{j}/{n}','range response')
                    data=r.raw.read(j+1-i)
                    require(len(data)==j+1-i,'incomplete range')
                with tmp.open('ab') as f: f.write(data)
                time.sleep(.35)
        require(hashlib.sha256(tmp.read_bytes()).hexdigest()==sha,'unexpected download')
        tmp.replace(target)
    require(target.stat().st_size==n and hashlib.md5(target.read_bytes()).hexdigest()==md and
            hashlib.sha256(target.read_bytes()).hexdigest()==sha,'check external source identity')
    return zipfile.ZipFile(target)


def load(z,key,header):
    info=z.getinfo(key)
    require(info.file_size<=42_000_000,'unexpected size')
    with z.open(info) as f:
        require(f.readline().strip()==header,'source units changed')
        a=np.loadtxt(f,delimiter=',')
    require(np.isfinite(a).all(),'nonfinite values')
    return a


def extract(fetch):
    result={}
    with source('Uniaxial compression',fetch) as compress, source('Stress relaxation',fetch) as relax:
        for name in NAMES:
            trials=[]
            for key in sorted(compress.namelist()):
                if key.lower().startswith(('Uniaxial compression/'+name+' - ').lower()):
                    e,p=load(compress,key,b'Strain (%),Stress (MPa)').T
                    require((np.diff(e)>=0).all() and e[0]<=0 and e[-1]>=24.,'compression range')
                    trials.append(np.interp(STRAIN,e,p*1.e6).round(2).tolist())
            key=f'Stress relaxation/{name}-relaxation.csv'
            force,strain,pressure,t=load(relax,key,b'Force (N),Strain (%),Stress (MPa),Time (s)').T
            require(t.min()<=2. and t.max()>=max(TIMES) and (np.diff(t)>0.).all(),
                    'relaxation time series')
            require(max(abs(strain[t>=2.]-25.))<.08,'nonconstant compression')
            result[name]=dict(compression_Pa=trials,
                peak_strain_percent=round(float(strain.max()),4),
                peak_time_s=round(float(t[np.argmax(force)]),4),
                pressure_Pa=np.interp(TIMES,t,pressure*1.e6).round(3).tolist(),
                measured_N=np.interp(TIMES,t,force).round(6).tolist())
    return dict(times_s=TIMES,strain_percent=STRAIN,cases=result)


def compare():
    q=json.loads(CACHE.read_text())
    result={}
    for name,v in q['cases'].items():
        # Compression fixture without a confining rim. Nominal 100 mm² and
        # 3 mm height. Local slope from 15–24% for a second-stage backing.
        stress=np.array(v['compression_Pa'])
        k=(stress[:,-1]-stress[:,-3])/.09*1.e-4/.003
        force=np.array(v['measured_N'])
        drop=(1.-force/force[0])*100.
        result[name]=dict(n=len(k),k_N_m=[float(g(k)) for g in [np.min,np.median,np.max]],
            N_at_20pct=(stress[:,-2]*1.e-4).tolist(),decay_pct=drop.tolist(),
            apparent_gf_loss_4N=(4.*drop/100./.00980665).tolist())
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--source',action='store_true')
    p.add_argument('--fetch',action='store_true')
    args=p.parse_args()
    if args.source or args.fetch:
        check_or_save(CACHE,pack(extract(args.fetch)),args.record)
    v=compare()
    check_or_save(EVIDENCE/'rubber.json',pack(v),args.record)
    for n,x in v.items():
        print(n,x['n'],np.rint(x['k_N_m']),np.round(np.array(x['decay_pct'])[[4,10,13,-1]],3))
