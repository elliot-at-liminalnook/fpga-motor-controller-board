"""Raw shear prefixes and published friction labels for a slow human test.

Delhaye et al. 2021, CC BY 4.0. See surface_data.py and SOURCES.md.
Select the first valid transparent run with at least 32 usable trials
for each filename prefix. Fit force shape on calibration runs only.
"""
import csv

import numpy as np

from ..held import need
from . import EVIDENCE
from .surface_data import local_data,properties,table,SURFACE

SELECT=(1,5,14,20,29,36,45,59,62,69,73,77,85)
DEV=5
DIST=np.arange(.05,6.001,.05)  # mm
SHAPE=np.linspace(0.,1.,101)


def choose(q):
    by_unit={}
    for row,label in enumerate(q["FileNameUCL"]):
        if q["ProtocolType"][row]=="trans" and q["NbTrials"][row]>=32:
            by_unit.setdefault(str(label).split("-")[0],row)
    need(tuple(by_unit.values())==SELECT,"changed prefix selection")
    return SELECT


def dataset(data):
    props=properties(data)
    need(props[2]==6901. and props[3]==38.,"record size")
    contents=dict(zip(props[4],props[5],strict=True))
    signals={k:contents[k] for k in
             ("pt","fdRaw","fzRaw","fxRaw","fyRaw","ft","fx","fy","fd","fz")}
    need(all(a.shape==(6901,40) for a in signals.values()),"wrong series shape")
    return signals


def prefix(pt,direct,x,y,z,grid=DIST):
    """Read only samples up to crossing each displacement, positive or negative.

    The recorded robot supplies plate position and stimulus axis. No
    variable here specifies the friction, movement end, direction sign,
    slip time, subject identifier, or material. Values are in N and mm.
    """
    need(len(pt)>=1700 and len(pt)==len(direct)==len(x)==len(y)==len(z),"short prefix")
    ref=slice(1550,1650)
    offset=np.mean(pt[ref])
    d=pt[1650:]-offset
    idx=np.searchsorted(np.maximum.accumulate(np.abs(d)),grid)
    need(idx[-1]<len(d),"incomplete travel")
    at=idx+1650
    sense=-np.sign(d[idx])
    width=21
    z0=np.mean(z[ref])
    z1=np.mean(z[at[:,None]-np.arange(width)],1)
    need(z0>1. and min(z1)>1.,"no preload")
    def ratio(v):
        return np.mean(v[at[:,None]-np.arange(width)],1)/z1
    forward=sense*ratio(direct)
    bias=sense*np.mean(direct[ref])/z0
    total=np.hypot(ratio(x),ratio(y))
    perpendicular=np.sqrt(np.maximum(0.,total**2-forward**2))
    return at,forward-bias,forward,total,perpendicular


def record(q,i,d):
    need(q["TargetNF"][i]==4.,"changed normal load")
    out=[]
    for k in np.flatnonzero(q["isInvalid"][i]==0):
        v={key:a[:,k] for key,a in d.items()}
        a,b=q["fwdIdx"][i,k].astype(int)-1
        end=int(q["uStatFwdIdx"][i,k])-1
        need(1650<a<end<3350 and np.all(np.isfinite(v["pt"][1550:end+1])),"clock")
        # The published coefficient uses the reported vector norm on
        # the sample at the one-based full-slip index.
        mu=q["uStatFwd"][i,k]
        norm=np.hypot(v["fx"][end],v["fy"][end])
        need(abs(norm/v["fz"][end]-mu)<1.e-8,"index or load alignment")
        at,net,axis,ratio,perp=prefix(*(v[n] for n in ("pt","fdRaw","fxRaw","fyRaw","fzRaw")))
        need(np.all(np.isfinite([net,axis,ratio,perp])) and at[-1]<b,"prefix values")
        # Only the model comparison uses the complete, author-filtered
        # record and the time of the peak. Avoid the inverse crime of
        # giving these quantities to the prediction algorithms.
        rest=slice(1550,1650)
        z=v["fd"]/np.maximum(1.,v["fz"])
        x=np.abs(v["pt"][a:end+1]-np.mean(v["pt"][rest]))
        dx=x[-1]
        y=z[a:end+1]-np.mean(z[rest])
        need(dx>0. and abs(y[-1])>.03,"no lateral response")
        xn=np.maximum.accumulate(x)
        curve=np.interp(SHAPE*dx,xn,y/y[-1])
        mat=q["Material_str"][i,k]
        need(mat in ("glass","rainoff"),"transparent surface required")
        # A deliberately suspect baseline measurement. Plate identity,
        # order and passive skin bias may be confounded before any pull.
        zero=np.array([v[key][rest].mean() for key in ("fxRaw","fyRaw","fzRaw")])
        out.append(dict(run=i,case=int(k),material=mat,mu=mu,ratio=ratio,net=net,
                        zero=np.r_[zero,np.linalg.norm(zero[:2])],
                        direction=q["Direction_str"][i,k],
                        along=axis,other=perp,slip_index=end,lead=end-at,
                        displacement=dx,shape=curve,censored=end>=b-10,
                        drop=q["uDynFwd"][i,k]/mu))
    return out


def load(fetch=False,how_many=13):
    q=table(local_data(SURFACE,fetch).read_bytes())
    ids=choose(q)
    entries=list(csv.DictReader((EVIDENCE/"skin_inputs.csv").read_text().splitlines()))
    need(how_many<=len(entries) and 0<how_many<=len(ids),"trace coverage")
    all_rows=[]
    for i,e in zip(ids[:how_many],entries[:how_many],strict=True):
        need(int(e["row"])==i and e["name"]==q["FileNameUCL"][i]+".mat","wrong recording")
        entry=(4818439,e["name"],int(e["bytes"]),e["md5"],e["sha256"])
        d=dataset(local_data(entry,fetch).read_bytes())
        rows=record(q,i,d)
        need(len(rows)==int(q["NbTrials"][i]),"lost a movement")
        all_rows.extend(rows)
        del d
    return all_rows
