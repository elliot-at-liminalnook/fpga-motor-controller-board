"""Read the gripper tests from Wang's public data without loading objects."""
from collections import Counter
import argparse
import zipfile

import numpy as np

from ..held import need
from ..baseline import save,tab
from . import OUT,EVIDENCE
from .pillars import archive,buffers

RAW=OUT/"gripping"


def metadata(z):
    entries=[]
    for f in z.infolist():
        if not f.filename.startswith("gripping_data/") or not f.filename.endswith("sensor_data.npy"):
            continue
        root,obj,task,test,settings,suffix=f.filename.split("/")
        overrides=dict(x.split("=") for x in settings.split("-")[:4])
        need(test==overrides.get("state",test) and task in ("rot","trans","trans+rot")
             and test in ("stop","slip"),"movement labels")
        row=dict(index=len(entries),object=obj,direction=task,event=test,
                 f=float(overrides["f"]),v=float(overrides["v"]),a=float(overrides["a"]))
        entries.append((row,f))
    need(len(entries)==216 and Counter(a["event"] for a,b in entries)==
         dict(stop=54,slip=162),"record count")
    return entries


def packet(ops,scalar=False):
    values=[]
    force=[]
    robot=[]
    pose=[]
    last=0
    saved={}
    section=""
    # Only memo entries holding previously decoded six-value poses are
    # valid. The logger reuses a reading between robot reports. Other
    # formats use tuples, memoized *after* their data, or single z values.
    memo_before=False
    name=""
    for item,arg,pos in ops:
        prev=name
        name=item.name
        if name=="BINUNICODE" and len(arg)>2:
            section=arg
        if section=="raw_t" and name=="BINFLOAT":
            values.append(arg)
        elif section=="raw_data_8" and name=="SHORT_BINBYTES":
            need(len(arg)==128,"pillar width")
            force.append(arg)
        elif section=="robot_data":
            if name in ("BINPUT","LONG_BINPUT"):
                if prev=="EMPTY_LIST": memo_before=True
                if prev=="TUPLE" and robot:
                    saved[arg]=robot[-1]
                last=arg
            elif name in ("BINGET","LONG_BINGET"):
                need(arg in saved and not pose,"invalid pose index")
                robot.append(saved[arg])
            elif name=="BINFLOAT":
                pose.append(arg)
                if scalar:
                    robot.append(tuple(pose))
                    pose=[]
                elif len(pose)==6:
                    robot.append(tuple(pose))
                    if memo_before:
                        saved[last]=robot[-1]
                        memo_before=False
                    pose=[]
            elif name=="EMPTY_LIST" and robot:
                need(not pose,"partial pose")
    need(not pose,"partial last pose")
    t=np.asarray(values)
    x=np.frombuffer(b"".join(force),dtype="<f8").reshape(-1,8,2)
    r=np.asarray(robot)
    need(len(t)==len(x)==len(r) and 500<len(t)<20000 and
         r.shape[1] in (1,6) and np.isfinite(t).all() and np.isfinite(x).all() and
         np.isfinite(r).all(),"bad sensor alignment")
    return t,x,r


def rows(archive_path):
    with zipfile.ZipFile(archive_path) as z:
        for row,f in metadata(z):
            yield row,buffers(archive_path,f)


def samples(root,row):
    return root/("%03d.npz" % row["index"])


def fingerprint(t,x,r):
    import hashlib
    h=hashlib.sha256()
    for v in (t,x,r):
        h.update(v.astype("<f8",copy=False).tobytes())
    return h.hexdigest()


def decode(row,ops,root=RAW):
    t,x,r=packet(ops,row["object"]=="COFFEE" and row["direction"]=="trans")
    need((r.shape[1]==1)==(row["object"]=="COFFEE" and row["direction"]=="trans"),
         "robot pose width")
    np.savez(samples(root,row),time=t,forces=x,poses=r)
    return dict(**row,n=len(t),axes=r.shape[1],start_s=round(t[0],6),end_s=round(t[-1],6),
                min_dt_ms=round(1.e3*np.min(np.diff(t)),6),
                max_dt_ms=round(1.e3*np.max(np.diff(t)),6),
                repeated=int(np.sum(np.diff(t)<=0)),input_sha256=fingerprint(t,x,r))


def check(index=None):
    import csv
    with (EVIDENCE/"gripping_data.csv").open() as f:
        source=list(csv.DictReader(f))
    need(len(source)==216,"gripper trials")
    for i,row in enumerate(source):
        key=dict(index=int(row["index"]),object=row["object"],direction=row["direction"],
                 event=row["event"],f=float(row["f"]),v=float(row["v"]),a=float(row["a"]))
        need(key["index"]==i,"gripping order")
        if index is not None and i!=index:
            continue
        with np.load(samples(RAW,key),allow_pickle=False) as f:
            t,x,r=f["time"],f["forces"],f["poses"]
        need(len(t)==len(r)==len(x)==int(row["n"]) and t.shape==(len(x),) and
             r.shape==(len(t),int(row["axes"])) and x.shape==(len(t),8,2) and
             fingerprint(t,x,r)==row["input_sha256"],"run gripping_data to refresh local cache")
        yield key,t,x,r


def main(fetch=False,record=False):
    RAW.mkdir(parents=True,exist_ok=True)
    data=[]
    for row,ops in rows(archive(fetch)):
        try:
            data.append(decode(row,ops))
        except Exception:
            print(row,flush=True)
            raise
        if len(data)%12==0:
            print(len(data),row["object"],flush=True)
    save(EVIDENCE/"gripping_data.csv",tab(data),record)
    need(sum(1 for _ in check())==216,"checked cache")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
