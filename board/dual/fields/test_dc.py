#!/usr/bin/env python3
"""Analytical tests of finite volume, plated holes, offsets and disconnected metal."""
import math
import numpy as np
from dc import Mesh, RHO, FOIL, Z, ring_area


def rect(x,y,w,h):
    return [[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]


def expect(actual,hand,relative=1e-8):
    assert math.isclose(actual,hand,rel_tol=relative,abs_tol=1e-10),(actual,hand)
    print(f'PASS {actual:.9g} vs {hand:.9g}')


def checks():
    # 20 mm from center of first electrode to center of last contact.
    for h in [.4,.2,.1,.05]:
        width=4.
        spans=[rect(0,0,20+h,width),rect(0,0,h,width),rect(20,0,h,width)]
        gap=rect(3,7,5,5)+rect(4,8,3,3)
        data=dict(polys=[(0,p) for p in spans+[gap]],pads={'in':[(0,1)],'out':[(0,2)]},barrels=[])
        m=Mesh(data,h,['in','out'])
        v,w=m.solve(dict(out=-10.,**{'in':10.}))
        expected=.1*20*RHO/(width*FOIL[0])
        expect(w,expected)
        q=m.quantities(v)
        expect(w,q['loss_W'])
        expect(q['max_face'][0],10/(width*FOIL[0]))
        other=Mesh(data,h,["in","out"],offset=(.21,.32))
        _,shifted=other.solve({"in":10.,"out":-10.})
        expect(shifted,expected)
        if h==.1:
            assert m.solve_info['unused']==1600
    # Clip a strip at 5 and 15 mm, return 10 A to two edges at
    # 7 mV. The pad occupies one column in the middle. A current source
    # has to pick its own voltage. Each edge must carry exactly 5 A.
    for h in (.2,.1,.05):
        pad=rect(10,0,h,4)
        data=dict(polys=[(0,rect(-10,-3,40,10)),(0,pad)],pads={'in':[(0,1)]},barrels=[])
        m=Mesh(data,h,['in'],bounds=(5,0,15+h,4))
        edge=np.full(m.n,np.nan)
        edge[m.label[0,:,0]]=edge[m.label[0,:,-1]]=7.
        m.graph(edge)
        v,w=m.solve({'in':10.})
        expect(v[0],7+5*5*RHO/(4*FOIL[0]))
        expect(w,.001*10*(v[0]-7))
        expect(m.quantities(v)['loss_W'],w)
        assert abs(m.solve_info['imbalance_A'])<1e-7
        fx,_=m.flow(v,0)
        assert np.allclose(fx.sum(axis=0),np.repeat([-5.,5.],round(5/h)))
    # Two dissimilar barrels joining ideal top and bottom lands. Current
    # division proportional to the conducting annuli, not the hole count.
    land=rect(0,0,8,5)
    data=dict(polys=[(0,land),(3,land)],pads={'T':[(0,0)],'B':[(3,1)]},
              barrels=[(2,2,.3,''),(5,2,.5,'')])
    m=Mesh(data,.1,['T','B'])
    v,w=m.solve({'T':8,'B':-8})
    a,b=ring_area(.3),ring_area(.5)
    expect(w,64*RHO*(Z[-1]-Z[0])/(a+b)/1000)
    expect(m.barrel_flow(v)[0,1],8*a/(a+b))
    expect(m.barrel_flow(v)[1,1],8*b/(a+b))
    # Deliberate break. Never assign a floating terminal to a zero-voltage path.
    data['barrels']=[]
    try:
        Mesh(data,.1,['T','B']).solve({'T':8,'B':-8})
    except ValueError as e:
        assert 'split' in str(e)
        print('PASS detects removed barrels')
    else:
        raise AssertionError('open circuit silently accepted')


if __name__=='__main__':
    checks()
