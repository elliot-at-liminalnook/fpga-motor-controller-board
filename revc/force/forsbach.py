"""Compare our ring solution with a separately published FFT solution.

Fabian Forsbach, Machines 11(4), 474 (2023), CC BY 4.0. This is a
selection and reanalysis of reported numerical results. The archive
is not redistributed. Only the comparison reads the source data.
"""
import argparse
import io
import subprocess
from tempfile import TemporaryDirectory
import zipfile

import numpy as np
from scipy.io import loadmat

from . import EVIDENCE
from .layer import flat,parabola
from .reference import rounded
from .surface_data import LOCATION
from ..baseline import save,tab
from ..held import need,digest

URL="https://mdpi-res.com/d_attachment/machines/machines-11-00474/article_deploy/machines-11-00474-s001.zip"
SHA="49d830cb191bf2d7082800eb939869bd7535c6930112e03d0abd97b9228f8e04"


def source(fetch):
    path=LOCATION/"bondsrc.zip"
    def verify(q):
        need(q.is_file() and not q.is_symlink() and q.stat().st_size==8577397
             and digest(q)==SHA,"missing or changed layer archive, use --fetch for initial setup")
    if not path.exists() and fetch:
        LOCATION.mkdir(exist_ok=True,parents=True)
        with TemporaryDirectory(dir=LOCATION) as temp:
            f=type(path)(temp)/"table"
            subprocess.run(["curl","-q","--proto","=https","--proto-redir","=https",
                   "-fsSL","--max-redirs","4","--max-time","180","--max-filesize","8577398",
                   URL,"-o",str(f)],check=True)
            verify(f)
            path.hardlink_to(f)
    verify(path)
    return path


def external(z,nu):
    key="unbonded_layer" if nu is None else f"bonded_layer_nu_{nu}"
    m=z.getinfo(key+".mat")
    need(m.file_size in (542352,1723216),"layer size")
    d=loadmat(io.BytesIO(z.read(m)),variable_names=("a_h","kN_norm","nu"),
              verify_compressed_data_integrity=True)
    ratio,normalized=d["a_h"].ravel(),d["kN_norm"].ravel()
    need(len(ratio)==len(normalized)==(200 if nu is None else 400)
         and (nu is None or d["nu"].item()==nu)
         and np.all(np.diff(ratio)>0) and np.all(normalized>0),"flat punch data")
    return ratio,normalized


def stiffness(p):
    with zipfile.ZipFile(p) as z:
        for nu in (.5,.49,.45,.4,.3,.0,None):
            q,k=external(z,nu)
            for ratio in (.001,.01,.1,.3,1.,2.,4.,8.,16.):
                i=np.argmin(abs(q-ratio))
                for n in (64,192,384):
                    s=flat(float(q[i]),nu,n)
                    yield rounded(dict(backing="sliding" if nu is None else "fixed",
                         poisson=nu,ratio=q[i],rings=n,published=k[i],model=s,
                         percent=100.*(s/k[i]-1.)),8)


def convergence():
    for nu in (.5,.49,None):
        for ratio in (0.,.1,.35,1.,2.,4.,8.,12.):
            a=[parabola(ratio,nu,n) for n in (64,128,256,512)]
            # Double the correction quadrature on top of the radial refinement.
            c=parabola(ratio,nu,512,order=2*(64+int(np.ceil(18.*ratio*2.3))))
            for count,(value,radius,p) in zip((64,128,256,512),a,strict=True):
                yield rounded(dict(backing="sliding" if nu is None else "fixed",poisson=nu,
                    ratio=ratio,rings=count,load_ratio=value,radius=radius,centre=p,
                    force_error_ppm=round(1.e6*(value/c[0]-1.),3),
                    pressure_error_pct=round(100.*(p/c[2]-1.),5)),8)


def main(record=False,fetch=False):
    s=list(stiffness(source(fetch)))
    t=list(convergence())
    d=max(abs(r["percent"]) for r in s if r["rings"]==384)
    v=max(abs(r["force_error_ppm"]) for r in t if r["rings"]==256)
    print("flat stiffness difference (%)",d,"parabola load difference (ppm)",v)
    need(d<.5 and v<1000.,"reference or convergence")
    save(EVIDENCE/"flat_punch.csv",tab(s),record)
    save(EVIDENCE/"radial_convergence.csv",tab(t),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--fetch",action="store_true")
    main(**vars(p.parse_args()))
