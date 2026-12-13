"""Independent numerical acceptance and explicit modeling sensitivities."""
import numpy as np
from loops import ROOT,ALL,read_result,Cache,table
from division import point


def compare(a,b):
    assert a['PCB']==b['PCB'] and a['names']==b['names']
    result=[]
    for key in ('R_mOhm','L_nH'):
        x,y=a[key],b[key]
        err=abs(y-x)
        result.extend([err.max(),100*np.max(err/np.sqrt(np.outer(y.diagonal(),y.diagonal())))])
    return [*result,*abs(point(b)-point(a))[:3]]


def check():
    sha=Cache().header['sha256']
    rows=[]
    for tag,ref,legs,limits in [
        ('coarse','nominal',ALL,None),
        ('nominal','fine',ALL,(2.,1.5)),
        ('fine','finest',['AU','D1'],(2.,1.5)),
        ('g_nominal','g_fine',['AU','D1'],(2.,2.)),
        ('compact','nominal',['AU','D1'],None),
        ('nominal','wide',['AU','D1'],None),
        ('border18','distant',['AU','D1'],None),
        ('distant','border42',['AU','D1'],None),
        ('g_shift','g_nominal',['AU','D1'],None),
        ('g_tight','g_tall',['AU','D1'],None)]:
        cases=[]
        for leg in legs:
            x,y=[read_result(ROOT/k,leg,sha) for k in (tag,ref)]
            values=compare(x,y)
            rows.append([sha,leg,tag,ref,*values])
            cases.append(values)
            if limits:
                assert x['bound_mm']==y['bound_mm']
                assert values[1]<limits[0] and values[3]<limits[1],(leg,tag,ref,values,limits)
            for d in (x,y):
                assert d['maxResidual_A']<2.e-6 and d['maxResidual_Amm']<1.e-5 and d['maxResidual_W']<1.e-8
        print(tag,ref,'max |ΔR| mΩ and %, |ΔL| nH and %, at 10 MHz mΩ nH A/A',
              np.round(np.max(cases,axis=0),6))
    table(ROOT/'convergence.csv','PCB Leg Study Comparison R_mOhm R_pct L_nH L_pct '
          'Real10MHz_mOhm Imag10MHz_nH First10MHz_AperA',rows)


if __name__=='__main__':
    check()
