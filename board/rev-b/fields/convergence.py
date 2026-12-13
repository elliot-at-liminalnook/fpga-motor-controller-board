"""Require agreement for integrated quantities. Identify singular point peaks."""
import argparse
import csv
from pathlib import Path
import json

from metal import BOARD,FOLDER,table,digest
from loads import power_nets,loads


def read(path):
    with path.open() as f:
        rows=list(csv.DictReader(f))
    items={(a['Net'],a['Case']):a for a in rows}
    assert len(items)==len(rows)
    return items


def review(folder,board):
    result=[]
    rev=digest(board)
    sets=[]
    want={(net,k) for net in power_nets() for k in loads(net)}
    for h in (.28,.14,.07):
        at=folder/f'{h:g}'
        d=json.loads((at/'parameters.json').read_text())
        assert d['pcb']==rev and d['spacing_mm']==h
        assert d['process']==dict(celsius=100.,foil=.035,wall=.025)
        loss=read(at/'loss.csv')
        assert set(loss)==want
        assert all(float(v['W'])>0 and abs(float(v['Mismatch_W']))<1.e-5 and
                   float(v['Residual_A'])<.0001 for v in loss.values())
        s=read(at/'slice.csv')
        assert all(.8<float(v['Ratio']) and float(v['Simple_mOhm'])>0. for v in s.values())
        assert len(s)==31
        disagreement=[]
        for key,v in s.items():
            mean=float(v['MeanFlow_A'])
            total=float(loss[key]['A'])
            assert abs(mean-sum(float(v[k]) for k in ('Foil_A','Ring_A','Floating_A')))<1.e-7
            assert abs(mean+float(v['EdgeCorrection_A'])-total)<max(2.e-5,total*2.e-7)
            disagreement.append((abs(mean/total-1),key))
        print(h,'largest geometric flow disagreement',max(disagreement))
        assert max(disagreement)[0]<.03
        mesh=read(at/'mesh.csv')
        gap=max(float(i['SimplificationError_mm2'])/float(i['Area_mm2']) for i in mesh.values())
        print(h,'worst relative area discrepancy',gap)
        assert gap<.012 and (h>.07 or gap<.001)
        w=read(at/'windows.csv') if h!=.28 else None
        sets.append((h,loss,w))
    errors=[]
    for (h1,loss1,w1),(h2,loss2,w2) in zip(sets,sets[1:]):
        def test(metric,a,b,goal):
            assert set(a)==set(b)
            delta=[]
            for key in a:
                x=float(a[key][metric])
                y=float(b[key][metric])
                gap=abs(x/y-1.) if y else abs(x-y)
                delta.append((gap,key,x,y))
            gap,key,before,after=max(delta)
            limit=goal if h2==.07 else None
            print(metric,'max relative change',round(gap*100,4),'%',*key)
            result.append([h1,h2,metric,*key,before,after,gap,limit if limit else ''])
            if limit and gap>limit:
                errors.append((h1,h2,metric,gap,key,limit))
        for metric,goal in [('W',.03),('MaxVia_A',.05),('MaxSwitchPin_A',.05),('MaxTriangle_Amm2',None)]:
            test(metric,loss1,loss2,goal)
        if w1:
            test('Heat_mW',w1,w2,.10)
    table(folder/'refinement.csv','Initial_mm Final_mm Metric Net Case Initial Final RelativeChange Limit',result)
    assert not errors,errors
    print(rev,'PASS',len(want),'current cases',len(w2),'fixed-area cases')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--board',type=Path,default=BOARD)
    p.add_argument('--folder',type=Path,default=FOLDER)
    a=p.parse_args()
    review(a.folder/'dc',a.board)
