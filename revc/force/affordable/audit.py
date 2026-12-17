"""Recalculate the archived and integrated matched-task comparisons independently."""
import csv,gzip,hashlib,json,argparse
import numpy as np
from .integrate import ROOT,check,J,N,SEED,save
from . import HERE


def binary(x):
    f=float(x)
    check(f in (0.,1.),"invalid bit")
    return int(f)


def summarize(rows,families,n=N):
    cells={}
    for x in rows:
        k=x["job"]
        if k not in families: continue
        check(not x.get("exception"),"exception in evaluation")
        pair=x["pair"]
        idx=x.get("device",pair)
        check(pair== (idx//2 if k in (*J.PRESS,8) else idx),"pair id mismatch")
        key=(k,idx,x["design"])
        check(key not in cells,"duplicate row")
        success,trip=binary(x["success"]),binary(x["trip"])
        check(not (trip and success),"credit after trip")
        check(0<=idx<n*(2 if k in (*J.PRESS,8) else 1) and
              x["design"] in ("reference","guarded"),"unexpected row")
        cells[key]=(success,trip)
    # Retain joint pair membership even for the two single-device trials.
    totals=[]; tasks=[]
    for k in families:
        count=2 if k in (*J.PRESS,8) else 1
        a,b=[np.asarray([cells[k,i,d] for i in range(n*count)]) for d in ("reference","guarded")]
        hits=a[:,0]*b[:,0]
        denom=int(a[:,0].sum())
        common=int(hits.sum())
        totals.append(np.stack((a[:,0],hits),axis=1).reshape(n,count,2).sum(1))
        tasks.append(dict(job=k,n=len(a),reference=denom,alternative=int(b[:,0].sum()),
              matched=common,lost=denom-common,gained=int(b[:,0].sum())-common,
              retained=common/denom if denom else None,trips=[int(a[:,1].sum()),int(b[:,1].sum())]))
    if min(d["reference"] for d in tasks)<24:
        return dict(tasks=tasks,status="unresolved")
    weights=np.random.default_rng(587617).multinomial(n,np.full(n,1/n),size=10000)
    v=np.array(totals)
    r=weights@v[:,:,0].T
    check((r>0).all(),"unsupported resample")
    scores=(weights@v[:,:,1].T)/r
    lo,hi=np.percentile(scores.mean(1),[2.5,97.5])
    mean=float(np.mean([d["retained"] for d in tasks]))
    bottom=min(d["retained"] for d in tasks)
    status="fails" if bottom<.75 or mean<.9 else "inconclusive" if lo<.9 else "numeric screens only"
    return dict(tasks=tasks,mean=mean,ci=[float(lo),float(hi)],status=status,
                pooled=sum(x["matched"] for x in tasks)/sum(x["reference"] for x in tasks))


def archive():
    folder=HERE/"team/final2/evidence"
    for line in (folder/"SHA256SUMS").read_text().splitlines():
        expected,name=line.split()
        body=gzip.decompress((folder/"rows.csv.gz").read_bytes()) if name=="rows.csv" else (folder/name).read_bytes()
        check(hashlib.sha256(body).hexdigest()==expected,"checksum "+name)
    rows=[]
    with gzip.open(folder/"rows.csv.gz","rt") as f:
        for r in csv.DictReader(f):
            if r["condition"]!="bench" or r["design"] not in ("reference","V2_priced"): continue
            i=int(r["device"])
            rows.append(dict(job=int(r["family"]),pair=i//2,device=i,
                  design="reference" if r["design"]=="reference" else "guarded",
                  success=r["success"],trip=r["trip"],exception=r["exception"]))
    result=summarize(rows,J.PRESS)
    check(abs(result["mean"]-json.loads((folder/"report.json").read_text())["results"][0]["mean"])<1.e-12,
          "archive mean changed")
    return result


def read(name):
    return [json.loads(s) for s in (ROOT/(name+".jsonl")).read_text().splitlines()]


def comparison(rows,seed):
    check(len(rows)==36*N,"wrong integrated trial count")
    data=dict(seed=seed,bench=summarize(rows,J.PRESS),
              survival=summarize(rows,range(1,11)),stress=summarize(rows,[71]))
    for d in ("reference","guarded"):
        data[d]={}
        for k in (7,71):
            q=[r for r in rows if r["design"]==d and r["job"]==k]
            data[d][k]={s:sum(r[s] for r in q) for s in ("moved","detected","false","kinetic","feasible")}
            data[d][k]["real_saves"]=sum(r["success"]*r["moved"] for r in q)
            data[d][k]["static_saves"]=sum(r["success"]*r["feasible"] for r in q)
    # Give no credit for an unchanged hold without detection. An alarm
    # immediately before motion can count as impending slip.
    strict=[dict(r,success=r["success"]*r["detected"]) if r["job"]==7 else r for r in rows]
    data["protocol"]=summarize(strict,range(1,11))
    return data


def contrasts(name,base,scenario=None):
    rows=[x for x in read(name) if x.get("scenario")==scenario]
    result={}
    for arm,k in sorted({(x["arm"],x["job"]) for x in rows}):
        def group(a):
            q=sorted((x for x in rows if x["arm"]==a and x["job"]==k),key=lambda x:x["device"])
            check([x["device"] for x in q]==list(range(96)),"incomplete comparison")
            return np.array([binary(x["success"]) for x in q]),sum(x["trip"] for x in q)
        a,trips=group(arm)
        b,_=group(base)
        delta=a-b
        ci=np.percentile(np.random.default_rng(871).choice(delta,(10000,96)).mean(1),[2.5,97.5])
        result.setdefault(arm,{})[k]=dict(success=int(a.sum()),trips=trips,
                  wins=int((delta>0).sum()),losses=int((delta<0).sum()),change_ci=ci.tolist())
    return result


def report():
    from . import challenge as H, installed
    data=dict(archive=archive(),dynamic=comparison(read("bench")+read("pairs"),SEED),
              early=comparison(read("challenger"),H.FRESH),late=comparison(read("late"),H.LATE),
              prices=installed.prices(),training=contrasts("learning","personal"),
              earlyStress=contrasts("tests","static"),lateStress=contrasts("delayed_tests","static"))
    data["span"]={k:contrasts("span","personal",k) for k in ("tight","mounted","wide")}
    data["inputs"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(ROOT.glob("*.json*")) if p.name!="audit.json"}
    return data


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    save(ROOT/"audit.json", [report()],p.parse_args().record)
