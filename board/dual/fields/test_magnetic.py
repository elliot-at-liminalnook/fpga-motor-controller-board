"""Independent analytical loop and numerical integration cross-checks."""
import math
import numpy as np
from magnetic import Current


def parallel(length,distance):
    return 2*(length*math.asinh(length/distance)-math.hypot(length,distance)+distance)


def rectangle(x,y,r):
    return .2*(parallel(x,r)-parallel(x,math.hypot(y,r))+
               parallel(y,r)-parallel(y,math.hypot(x,r)))


def test():
    x,y,r=23.,9.,.4
    hand=rectangle(x,y,r)
    for vertical in (False,True):
        errors=[]
        for h in (.4,.2,.1,.05):
            f=Current(h,(int(14/h),int(27/h)),(-1.11,-2.22))
            a,b=(0.,0.),(x,0.)
            f.segment(a,b,1.,0.,r)
            if vertical:
                f.post(b,0.,y,1.,r)
                f.segment(b,a,1.,y,r)
                f.post(a,y,0.,1.,r)
            else:
                c,d=(x,y),(0.,y)
                for p,q in ((b,c),(c,d),(d,a)):
                    f.segment(p,q,1.,0.,r)
            xy,z=f.inductance()
            err=abs((xy+z)/hand-1)
            errors.append(err)
            print('vertical' if vertical else 'flat',h,round(xy+z,5),'nH vs',round(hand,5),'error',err)
        assert errors[-1]<.002 and errors[-1]<errors[0]
    f=Current(.1,(128,128),(-1.,-1.))
    f.segment((0,0),(10,10),1.,0.,r)
    try:
        f.inductance()
    except ArithmeticError:
        print('PASS omitted return is rejected')
    else:
        raise AssertionError('missed open path')
    f.segment((0,0),(10,10),-1.,0.,r)
    assert np.isclose(sum(f.inductance()),0.)
    print('PASS coincident opposite paths cancel')


if __name__=='__main__':
    test()
