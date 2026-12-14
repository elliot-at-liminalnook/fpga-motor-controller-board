"""Screen 3.3 V changes without modifying the populated board.

Use fixed load distributions. RT varies independently per part, including
a 100 K change. A positive result omits ripple, delay and component ageing.
"""
import json
from alarm_gap import pairs,OUT,BOARD,states,actual,RT,threshold,limits,table,write,digest


def balance(cuts,edge):
    (a,_),(b,_)=limits(cuts,edge)
    # max(min(margin)) for a continuous selection, not a stock value.
    def margin(r):
        return (min(t.bmin+t.smin*r-(t.target if edge=='L' else t.normal) for t in cuts),
                min((t.normal if edge=='L' else t.target)-t.bmax-t.smax*r for t in cuts))
    lo,hi=sorted((a,b))
    for _ in range(22):
        r=.5*(lo+hi)
        lower,upper=margin(r)
        if lower<upper:
            lo=r
        else:
            hi=r
    # Check discrete values including the existing 2.32 and 3.83 parts.
    values={'L':[2.32,2.61,2.67,2.70,2.74,2.77,2.80,2.87],
            'H':[3.40,3.48,3.52,3.57,3.60,3.65,3.74,3.83]}[edge]
    best,choice=max((min(margin(value)),value) for value in values)
    return dict(min_kohm=a,max_kohm=b,optimum_kohm=r,best_mV=min(margin(r)),
                test_kohm=choice,test_mV=best)


def options():
    # Tighter feedback and threshold resistors require exact order and
    # availability checks. Include the installed grade for comparison.
    for mode in ('auto','forced'):
        for top,bottom in [(56.2,10.2),(55.6,10.),(56.,10.),(56.2,10.)]:
            for spread in (RT,.002,.0015,.0006):
                yield top,bottom,spread,mode


def run(folder):
    report=json.loads((folder/'local-rails.json').read_text())
    sha=digest(BOARD)
    assert sha==report['sha256']
    cfg=actual()
    items=list(pairs(json.loads((folder/'board.json').read_text())))
    h=report['settings'][-1]['h_mm']
    solved={kind:list(states(OUT/kind/'dc'/f'{h:g}'/'rails',sha,True)) for kind in ('sample','probe')}
    result=[]
    for setting in options():
        rt,rb,band,mode=setting
        test=dict(mode=mode,upper_kohm=rt,lower_kohm=rb,nominal_mV=500.*(1+rt/rb),tolerance_pct=100.*band)
        for edge in 'LH':
            cuts=[c for label,db in solved.items()
                  for c in threshold(db,label,cfg,items,'3V3',edge,tol=band,setting=setting)]
            assert len(cuts)==3952
            if setting==(56.2,10.2,RT,'auto'):
                base=[c for label,db in solved.items() for c in threshold(db,label,cfg,items,'3V3',edge)]
                assert max(abs(t.normal-b.normal) for t,b in zip(cuts,base,strict=True))<1.e-7
            test[edge+'_V']=.001*(min if edge=='L' else max)(c.normal for c in cuts)
            for k,v in balance(cuts,edge).items():
                test[edge+'_'+k]=v
        for style in ('test','best'):
            test[style+'_mV']=min(test[edge+'_'+style+'_mV'] for edge in 'LH')
        result.append(test)
    table(folder/'alarm-options.csv',result)
    write(folder/'alarm-options.json',dict(sha256=sha,local_rails_sha256=digest(folder/'local-rails.json'),
          combinations=len(result),options=result))
    for mode in ('auto','forced'):
        for grade in [RT,.002,.0015,.0006]:
            group=[r for r in result if r['mode']==mode and r['tolerance_pct']==100.*grade]
            row=max(group,key=lambda r:r['test_mV'])
            print(mode,grade,'optimal continuous',round(max(r['best_mV'] for r in group),3),
                  'tested choice and margin mV',*[round(row[k],3) for k in (
                      'upper_kohm','lower_kohm','L_test_kohm','H_test_kohm','test_mV')])
    return result


if __name__=='__main__':
    run(OUT/'live')
