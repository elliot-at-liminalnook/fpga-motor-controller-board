"""Spend torque instead of silently moving a trip level."""
from . import area_drive as a
from .area_drive import f,s,c,p,patch,check,np,product,receipt,argparse,EVIDENCE
INPUTS=[*a.INPUTS,a.__file__,__file__,EVIDENCE/'area_drive.json',EVIDENCE/'area_drive-cases.csv.gz',
          'docs/rev-e/REQUEST-TEST.md']
LEVELS=(36.,40.,42.,44.,45.,46.,47.,48.,49.,49.9)
PAST=(*range(11540,11548),*a.FRESH)
NEW=range(12640,12656)


def job(case):
    i,sign,L,call=case
    original=s.f.prepare
    def lower(*args,**kw):
        check(kw['call']==49.9,'expected original demand')
        kw['call']=call
        return original(*args,**kw)
    with patch.object(s.f,'prepare',lower):
        row,*_=a.drive(('small',i,sign,L,1))
    check(abs(row['mean_request']-call)<1.e-8,'current request')
    row.update(call=call,unseen=int(i in NEW))
    return [row],[]


def aggregate(rows):
    out=[]
    for pass_id in sorted(set(t['unseen']for t in rows)):
        for L in (.55,1.,0.):
            design=[r for r in rows if r['unseen']==pass_id and (L==0. or r['fraction']==L)]
            qualified=1
            base=[t for t in design if t['call']==49.9]
            for current in sorted(set(t['call']for t in design)):
                seen=[t for t in design if t['call']==current]
                check(len(base)==len(seen)==(32 if L else 64),'incomplete challenge')
                same=sorted(base,key=lambda x:(x['device'],x['speed'],x['fraction']))
                compare=sorted(seen,key=lambda x:(x['device'],x['speed'],x['fraction']))
                ratios=[]
                for old,new in zip(same,compare,strict=True):
                    check(all(old[k]==new[k]for k in ('device','speed','fraction')),'paired drive')
                    ratios.append(new['torque']/old['torque'])
                ok=sum(t['stable']and not t['early']for t in seen)
                qualified=int(qualified and ok==len(seen))
                out.append(dict(unseen=pass_id,L=L,A=current,n=len(seen),ok=ok,
                     early=sum(t['early']for t in seen),meets=qualified,
                     peak=max(t['peak']for t in seen),lowest=min(t['minimum']for t in seen),
                     max_inlet=max(max(t['draw'],-t['reverse'])for t in seen),
                     max_W=max(t['toggle_W']for t in seen),
                     mean_Nm=np.mean([t['torque']for t in seen]),retention=np.mean(ratios),worst=min(ratios)))
    return out


def run(record=False,workers=1):
    path,meta=a.compile_sim()
    a.connect(path)
    past=[x for x in c.tables('area_drive-cases')if x['mode']=='small'and x['mesh']=='1']
    data,_=s.a.collect(list(product(PAST,(-24.,24.),(1.,.55),LEVELS)),job,workers)
    for y in data:
        if y['call']!=49.9:continue
        x,=[t for t in past if all(float(t[j])==y[j]for j in ('device','speed','fraction'))]
        check(y['peak']==float(x['peak'])and y['toggle_W']==float(x['toggle_W']),'base changed')
    first=aggregate(data)
    decision={str(L):max((t['A']for t in first if t['L']==L and t['meets']),default=None)
              for L in (0.,.55,1.)}
    print(decision,flush=True)
    levels=sorted({49.9,*[q for q in decision.values()if q]})
    extra,_=s.a.collect(list(product(NEW,(-24.,24.),(1.,.55),levels)),job,workers)
    data+=extra
    out=p.cc.write('area_trim',[('trials',data,True),('limits',aggregate(data),False)],record)
    receipt('area_trim',INPUTS,dict(tool=meta,frozen=decision,trials=len(data)),record,out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
