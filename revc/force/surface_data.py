"""Friction uncertainty for a finger, based on Delhaye et al. 2021.

High-resolution imaging of skin deformation shows that afferents from
human fingertips signal slip onset. CC BY 4.0, doi:10.5281/zenodo.4818439.
We extract aggregate mechanical variables only. See SOURCES.md for credits,
the measurement protocol, source pins and limits of transfer to a robot.
"""
import argparse
import hashlib
import io
import subprocess
import numpy as np
from scipy.io import loadmat

from . import EVIDENCE,ROOT
from .reference import rounded
from ..baseline import tab, save
from ..held import digest, need

LOCATION=ROOT/"docs/datasheets/revc/force"
SURFACE=(4818439,"data_summary.mat",243307,"fe24578ed500432c903a980f3a82d60f",
    "cdebecfaf58a92e99907bbb17acbeba07c35c2dd025544e00998d66d837b74b7")
MATERIALS=("glass","rainoff","silk","sandpaper")


def local_data(entry,fetch=False,folder=LOCATION):
    identifier,name,n,md5,sha=entry
    dst=folder/name
    need(dst.parent==folder and not dst.is_symlink() and 0<n<100_000_000,"bad input")
    def check(path):
        need(path.is_file() and path.stat().st_size==n and digest(path)==sha,
             f"missing or changed {name}. Use --fetch once")
        with path.open("rb") as f:
            code=hashlib.file_digest(f,lambda: hashlib.md5(usedforsecurity=False))
        need(code.hexdigest()==md5,"Zenodo checksum")
    if not dst.exists() and fetch:
        from tempfile import TemporaryDirectory
        folder.mkdir(exist_ok=True,parents=True)
        with TemporaryDirectory(dir=folder) as tmp:
            staged=type(dst)(tmp)/name
            url=f"https://zenodo.org/api/records/{identifier}/files/{name}/content"
            subprocess.run(["curl","-q","--proto","=https","--proto-redir","=https",
                            "-fsSL","--max-redirs","4","--connect-timeout","15",
                            "--max-time","520","--max-filesize",str(n),"--retry","2",
                            "--retry-all-errors",url,"-o",str(staged)],check=True)
            check(staged)
            dst.hardlink_to(staged)
    check(dst)
    return dst


def properties(data):
    # MATLAB level 5 table. Extract the first complete numeric substream
    # inside the workspace. Treat it strictly as data, never as code.
    root=loadmat(io.BytesIO(data),simplify_cells=True)
    raw=memoryview(root["__function_workspace__"].ravel())
    need(raw[:4]==b"\x00\x01IM" and raw[8:12]==b"\x0e\0\0\0","wrong MATLAB encoding")
    end=16+int.from_bytes(raw[12:16],"little")
    need(16<end<=len(raw),"short table")
    stream=io.BytesIO()
    stream.write(data[:128])
    stream.write(raw[8:end])
    stream.seek(0)
    content=loadmat(stream,simplify_cells=True)
    wrapper=content["__function_workspace__"][0,0].MCOS
    return wrapper[wrapper.dtype.names[-1]][0]


def table(data):
    fields=properties(data)
    need(fields[4]==91 and fields[6]==39,"metadata dimensions")
    q=dict(zip(fields[7],fields[2],strict=True))
    valid=q["isInvalid"]==0
    need(valid.shape==(91,40) and np.all(np.sum(valid,axis=1)==q["NbTrials"])
         and np.all((q["isVoid"]==0)==valid.any(axis=1)),"trial mask")
    return {k:q[k] for k in ("isInvalid","TargetNF","Material_num","Material_str",
            "uStatFwd","uDynFwd","uStatBwd","uDynBwd","fwdIdx","uStatFwdIdx","Direction_str",
            "FileNameUCL","ProtocolType","NbTrials")}


def trials(q,material):
    mask=(q["Material_num"]==MATERIALS.index(material)+1)&(q["isInvalid"]==0)
    need(np.all(q["Material_str"][mask]==material),"material code")
    # Only transparent conditions have a common controlled 4 N load.
    first=np.nonzero(mask)[0]
    force=np.array([np.atleast_1d(q["TargetNF"][j])[-1 if material=="silk" else 0]
                    for j in first])
    start,stop=np.stack(q["fwdIdx"][mask]).T
    slip=q["uStatFwdIdx"][mask]
    mu,kinetic,reverse,back=[q[k][mask] for k in
                               ("uStatFwd","uDynFwd","uStatBwd","uDynBwd")]
    need(all(np.isfinite(v).all() and (v>0.).all() for v in
             (mu,kinetic,reverse,back,slip-start,stop-start,force)),"invalid friction")
    return dict(row=first,normal_N=force,mu=mu,sliding=kinetic,reverse=reverse,
                back=back,full_ms=slip-start,duration_ms=stop-start,
                dir=q["Direction_str"][mask])


def summary(q):
    rows=[]
    for material in MATERIALS:
        a=trials(q,material)
        mu=a["mu"]
        duration=a["full_ms"]
        # The data table has full-slip indices beyond the travel window.
        # Retain all reported coefficients. Only approximate displacement
        # for glass, with documented speed, within measured forward travel.
        inside=duration<a["duration_ms"]
        est=material in ("glass","rainoff")
        if est:
            need(np.all(a["normal_N"]==4.),"transparent conditions")
            distance=duration[inside]*.0055
            secant=4.*mu[inside]*1000./distance
        ratio=a["sliding"]/mu
        row=dict(material=material,runs=len(set(a["row"])),trials=len(mu),
                 min_N=min(a["normal_N"]),max_N=max(a["normal_N"]),
                 limit_index=int(sum(~inside)),at_or_near_end=int(sum(duration>=a["duration_ms"]-10)),
                 rising=int(sum(ratio>1.)))
        columns=dict(static_mu=mu,dynamic_mu=a["sliding"],dynamic_ratio=ratio,
                     reversal_factor=a["reverse"]/mu,slip_index_ms=duration,
                     approach_mm=distance if est else None,
                     secant_N_m=secant if est else None)
        for k,z in columns.items():
            for p in (5,50,95):
                row[k+str(p)]=float(np.percentile(z,p)) if z is not None else None
        rows.append(rounded(row,7))
    return rows


def main(record=False,fetch=False):
    result=summary(table(local_data(SURFACE,fetch).read_bytes()))
    save(EVIDENCE/"surfaces.csv",tab(result),record)
    print(tab(result))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--fetch",action="store_true")
    main(**vars(ap.parse_args()))
