"""Use the weakest branch's signed impulse as the comparison at a missing sink."""
from . import shed as s
from .shed import h,p,q,check,np,Group,Policy,replace,receipt,SCENES,EVIDENCE,get_context,product,argparse

INPUTS=[*s.INPUTS,s.__file__,__file__]
PICKS=[(0,0,0)]+[(1,j,0)for j in (44900,45300,45600)]+[
          (rule,knee,width)for rule,knee,width in product((2,3),(44700,45000,45300),
                                                     (400,800,1400))]
SOURCE=EVIDENCE/'shed.json'


def setting(i,sign,scene):
    return Group(i,'selection',s.PLAN,scene,SCENES[scene],lead='base')


def cases():
    for i,sign in [(10220,1),(10224,-1)]:
        for scene,(rule,knee,width) in product(SCENES,PICKS):
            group=setting(i,sign,scene)
            yield group,Policy(rule,knee,width,sign),False


def rank(rows):
    scores=[]
    for rule,knee,span in PICKS:
        items=[v for v in rows if (v['rule'],v['knee'],v['width'])==(rule,knee,span)]
        check(len(items)==2*len(SCENES),'subset')
        valid=sum(v['electrical']for v in items)
        errors=sum(v['changed']for v in items if v['event']=='intact')
        power=[v for v in items if v['event']=='missing']
        def weakest(event):
            amounts=[y['retained']or 0. for y in items if y['event']==event]
            return min(amounts)
        scores.append(dict(rule=rule,knee=knee,width=span,controlled=int(bool(rule)),
             comparisons=len(items),intact_change=errors,electrical=valid,lost=len(items)-valid,
             good=int(not errors and valid==len(items)),one_min=weakest('missing'),
             intact=weakest('intact'),failed=weakest('total'),partial=weakest('hot'),
             peak=max(t['maximum']for t in items),variation=max(t['total_motion']or 0. for t in power)))
    def order(r):
        return (-r['good'],r['lost'],r['intact_change'],-r['one_min'],r['peak'],r['rule'])
    best=min([r for r in scores if r['controlled']],key=order)
    return scores,dict(**best,diagnostic=int(not best['good']))


def trial(pair):
    index,(group,mode,trace)=pair
    return s.assess(index,group,mode,trace)


def batch(workers,jobs):
    data=[];signals=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for obj,t in pool.imap(trial,enumerate(jobs)):
            data.append(obj);signals+=t
            if len(data)%16==0:print(len(data),obj['code'],obj['maximum'],obj['retained'],flush=True)
    return data,signals


def run(workers=1,record=False):
    check(1<=workers<=4,'processes')
    compiler=s.library()
    s.connect()
    with p.j.extended():
        compared={key:s.same(setting(10220,1,key))for key in SCENES}
    data,_=batch(workers,cases())
    scores,test=rank(data)
    print(test)
    files=p.cc.write('shed',[('cases',data,False),('plans',scores,False)],record)
    receipt('shed',INPUTS,dict(compiler=compiler,comparisons=compared,choice=test),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
