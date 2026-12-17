"""Study error cancellation and assembly fit with two CC BY measurement sets."""
import argparse, csv, hashlib
from xml.etree import ElementTree as ET
import numpy as np
from .holes import measurements, DATA, ROOT
from .study import check_or_save, pack, require, EVIDENCE

URL = 'https://mdpi-res.com/d_attachment/jmmp/jmmp-03-00006/article_deploy/jmmp-03-00006.xml'
HASH = 'a536369069e33dd018bbf418e19de2075f2dc5d5702a0527c0c9ca043f0e5fd7'
EXTERNAL = DATA/'dimensions.csv'


def extract(fetch):
    path=ROOT/'out/jmmp.xml'
    if not path.exists() and fetch:
        import requests
        with requests.get(URL,timeout=40,stream=True,allow_redirects=False) as f:
            f.raise_for_status()
            body=bytearray()
            for chunk in f.iter_content(65536):
                body.extend(chunk)
                require(len(body)<3_000_000,'unexpected paper size')
    else:
        body=path.read_bytes()
    require(hashlib.sha256(body).hexdigest()==HASH,'source changed')
    if fetch and not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(body)
    doc=ET.fromstring(body)
    require(doc.find('.//disp-formula[@id="FD2-jmmp-03-00006"]//{*}msqrt') is not None,
            'expected SE=S/sqrt(n)')
    lines=['material,orientation,angle_deg,thickness_mm,se_t_mm,length_mm,se_l_mm,width_mm,se_w_mm']
    for number,name in ((3,'PLA'),(7,'PETG')):
        table=doc.find(f'.//table-wrap[@id="jmmp-03-00006-t{number:03}"]')
        tr=table.findall('.//tr')
        require(len(tr)==24 and name in ''.join(tr[0].itertext()),'unexpected table')
        for r in tr[3:]:
            fields=[''.join(c.itertext()).strip() for c in r]
            values=fields[:1]+[fields[1].split()[0]]+[fields[i] for i in (2,4,6,8,10,12)]
            require(len(fields)==15 and len(values)==8,'row width')
            lines.append(','.join([name]+values))
    return '\n'.join(lines)+'\n'


def dimensions(material='PLA'):
    with EXTERNAL.open() as f:
        data=np.array([[float(x) for x in r[3:]] for r in csv.reader(f) if r[0]==material])
    require(data.shape==(21,6),'material data')
    return data[:,::2]-[3.25,63.5,12.7],data[:,1::2]*np.sqrt(10.)


def window(error,shift,low=.02,high=.20):
    # Observation of X and Y is necessary but never sufficient for insertion.
    return ((error.min(axis=-1)+shift>=low-1e-10)&(error.max(axis=-1)+shift<=high+1e-10))


def fit(error,low=.02,high=.20):
    grid=np.arange(0.,.801,.01)
    score=np.array([window(error,shift,low,high).sum() for shift in grid])
    best=np.where(score==score.max())[0]
    return float(grid[best[len(best)//2]])


def assess():
    xy,sites=measurements()
    require(np.allclose(xy[0].mean(axis=-1),sites[0]),'site one duplicate')
    train=xy[::2]
    other=xy[1::2]
    cases={}
    for name,lo,hi in [('register',.02,.20),('relieved',.10,.95)]:
        shift=fit(train,lo,hi)
        def counts(a):
            return window(a,shift,lo,hi).sum(1).tolist()
        cases[name]=dict(min_mm=lo,max_mm=hi,shift_mm=shift,train=counts(train),
              even=counts(other),site_mean_bound=counts(sites[1:,:,None]),
              best_each_print=[int(window(v,fit(v,lo,hi),lo,hi).sum()) for v in other],
              impossible=int((np.ptp(other,axis=2)>hi-lo+1.e-9).sum()))
    # With cooperation from the builder, two sacrificial counterbores
    # (first four dimensions) provide a same-print estimate of the bias.
    coupon=other[:,:4]
    test=other[:,4:]
    # Assume the pair of axis readings allows estimating the mean diameter
    # to 0.05 mm. The lookup uses only the first four holes.
    correction=.11-.05*np.rint(coupon.mean(axis=(1,2))/.05)
    cases['coupon']=dict(used=4,evaluation=26,
              estimated_mm=correction.tolist(),
              corrected=window(test,correction[:,None]).sum(1).tolist(),
              without=window(test,cases['register']['shift_mm']).sum(1).tolist())
    summary=dict(xy_span_mm=[float(xy.min()),float(xy.max())],
                 build_mean_span_mm=np.ptp(xy.mean(axis=(1,2))).item(),
                 site_bias_mm=sites.mean(1).tolist(),
                 anisotropy_mm=np.percentile(np.ptp(xy,axis=2),[50,95,100]).tolist(),
                 cases=cases)
    for m in ('PLA','PETG'):
        means,sdev=dimensions(m)
        summary[m]=dict(mean_min_mm=means.min(0).tolist(),mean_max_mm=means.max(0).tolist(),
                        sd_median_mm=np.median(sdev,axis=0).tolist())
    return summary


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--fetch',action='store_true')
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--source',action='store_true')
    opt=cli.parse_args()
    if opt.source or opt.fetch:
        check_or_save(EXTERNAL,extract(opt.fetch),opt.record)
    result=assess()
    check_or_save(EVIDENCE/'dimensions.json',pack(result),opt.record)
    print(result)
