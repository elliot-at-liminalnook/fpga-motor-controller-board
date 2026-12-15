"""Data-only reader for Wang's PapillArray experiments, Zenodo 13228084.

Raw records remain in the ignored local input cache. Original work and
the transformations are credited in docs/rev-c/force/SOURCES.md. Do not
unpickle the upstream pandas or NumPy objects. Read only the published
numeric buffers with the known column layout.
"""
import argparse
import hashlib
import pickletools
import subprocess as sp
from tempfile import TemporaryDirectory
import zipfile
import zlib

import numpy as np

from ..held import need,digest
from ..baseline import tab,save
from . import EVIDENCE,OUT
from .surface_data import LOCATION
from .reference import rounded

SITE="https://zenodo.org/api/records/13228084/files/data.zip/content"
SIZE=1522444690
PIN="905a2382b9a92758b0533ed4b43622c8ee8d70e8be9cbc7737e3e94072f1137b"
MD5="34e9d2c2d350a4ab657b75b6058f699c"
PATH=LOCATION/"papill.zip"
PILLARS="hexapod_data/pillar_data/pillar_data_"
N=228
NS=198
T=4000
START=1500


def validate(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size==SIZE and
         digest(p)==PIN,"missing or altered PapillArray data, use --fetch")
    with p.open("rb") as f:
        checksum=hashlib.file_digest(f,lambda:hashlib.md5(usedforsecurity=False)).hexdigest()
    need(checksum==MD5,"Zenodo data checksum")


def archive(fetch=False):
    need(not PATH.is_symlink(),"input path")
    if not PATH.exists() and fetch:
        LOCATION.mkdir(exist_ok=True,parents=True)
        with TemporaryDirectory(dir=LOCATION) as temp:
            path=type(PATH)(temp)/"data.zip"
            sp.run(["curl","-q","--proto","=https","--proto-redir","=https","-fsSL",
                    "--max-filesize",str(SIZE+1),"--max-redirs","4","--max-time","3600",
                    "--connect-timeout","15",SITE,"-o",str(path)],check=True)
            validate(path)
            PATH.hardlink_to(path)
    validate(PATH)
    return PATH


def buffers(path,m):
    # ZIP method 9 is Deflate64. Use existing Info-ZIP in stream mode
    # with a literal member name, no extraction, no environment options.
    need(m.compress_type==9 and 0<m.file_size<=200000000 and
         not set(m.filename)&set("?*[]") and
         m.filename.startswith(("hexapod_data/","gripping_data/")),"unexpected archive type")
    b=sp.check_output(["unzip","-p",str(path),m.filename],
                      env={"LC_ALL":"C","PATH":"/usr/bin:/bin"})
    need(len(b)==m.file_size and zlib.crc32(b)==m.CRC,"member checksum")
    need(b[:10]==b"\x93NUMPY\x01\x00v\x00" and
         b[10:128].strip()==b"{'descr': '|O', 'fortran_order': False, 'shape': (), }" and
         b[128:130]==b"\x80\x03","upstream object storage changed")
    # pickletools inspects literal fields. It never instantiates classes,
    # looks up a named global or runs a reduction.
    return pickletools.genops(b[128:])


def decode(entries):
    sources={}
    count=0
    values=[]
    for op,v,pos in entries:
        if op.name=="BINUNICODE" and v not in sources:
            sources[v]=count
        if op.name=="BINBYTES":
            need(len(v)==8*T,"unexpected numerical buffer")
            labels=count%3==2
            a=np.frombuffer(v,"<i8" if labels else "<f8")
            if labels:
                need(np.all((a==0)|(a==1)),"invalid camera label")
            else:
                need(np.all(np.isfinite(a)),"invalid shear reading")
            values.append(a)
            count+=1
    if not count:
        need(set(("slip_data","stop_data_2100","stop_data_2050"))<=sources.keys(),"test fields")
        return None
    need([sources[x] for x in ("slip_data","stop_data_2100","stop_data_2050")]==[0,27*NS,27*(NS+15)]
         and count==27*N,"changed grouping")
    for i in range(9):
        for j,key in enumerate(("FX","FY","slip")):
            need(sources[f"S0_P{i}_{key}"]==i*3+j+1,"changed sequence order")
    d=np.stack(values).reshape(N,9,3,T)
    x=np.ascontiguousarray(d[:,:,:2])
    label=d[:,:,2].astype(bool)
    need(not np.any(label[NS:]) and np.all(label[:NS].any(axis=(1,2))),"stop controls")
    # Each returned row bundles the original nine pillar columns before
    # any augmentation. A repeated trajectory is one observation.
    need(len({hashlib.sha256(a.tobytes()).digest() for a in x})==N,"duplicated trial")
    return x,label


def markers(label):
    first=np.where(label.any(2),np.argmax(label,axis=2),T)
    last=np.max(np.where(first<T,first,-1),1)
    return first,first.min(1),last


def read(fetch=False):
    p=archive(fetch)
    with zipfile.ZipFile(p) as z:
        need(len(z.namelist())==497 and len(set(z.namelist()))==497,"unexpected archive")
        train,test=[z.getinfo(PILLARS+suffix+".npy") for suffix in ("train","test")]
        need(test.file_size==349 and decode(buffers(p,test)) is None,"a test fold is present")
        return decode(buffers(p,train))


def variability(x,begin,end):
    y=x[:,:,:,begin:end]
    level=np.std(y,axis=-1)*1.e3
    noise=np.std(np.diff(y,axis=-1),axis=-1)*1.e3/np.sqrt(2.)
    def stats(v,prefix):
        return {prefix+k:t for k,t in zip(("p05","median","p95","max"),
                                    np.quantile(v,[.05,.5,.95,1.]),strict=True)}
    return rounded(dict(start_ms=begin,end_ms=end,n=len(level),channels=level.size,
                  **stats(level,"axis_mN_"),**stats(noise,"differenced_mN_")),7)


def details(x,y):
    times,start,end=markers(y)
    norm=np.linalg.norm(x,axis=2)
    for i in range(N):
        k,j=map(int,np.unravel_index(np.argmax(norm[i]),norm[i].shape))
        slip=i<NS
        yield rounded(dict(index=i,task="slip" if slip else ("2100" if i<213 else "2050"),
             n_events=int(sum(times[i]<T)),first_ms=start[i] if slip else None,
             last_ms=end[i] if slip else None,span_ms=end[i]-start[i] if slip else None,
             highest_N=norm[i,k,j],max_time_ms=j,max_column=k,
             **{"point"+str(a):int(t) if t<T else None for a,t in enumerate(times[i])}),8)


def main(record=False,fetch=False):
    x,y=read(fetch)
    summary=[variability(x,a,b) for a,b in ((0,400),(1300,1530),(1500,1600))]
    save(EVIDENCE/"pillars.csv",tab(list(details(x,y))),record)
    save(EVIDENCE/"pillar_noise.csv",tab(summary),record)
    print(tab(summary))
    OUT.mkdir(exist_ok=True,parents=True)
    # Numeric arrays only. Subsequent scratch studies can use these
    # without repeatedly reading the large original input.
    np.savez(OUT/"pillars.npz",forces=x,labels=y)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--fetch",action="store_true")
    main(**vars(ap.parse_args()))
