#!/usr/bin/env python3
"""Analytical tests of finite volume, plated holes, offsets and disconnected metal."""
import math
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
