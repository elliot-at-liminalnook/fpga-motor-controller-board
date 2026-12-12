#!/usr/bin/env python3
"""Test the torque envelope for every representable Rev A winding limit.

The largest permitted torque magnitude is the worst case at each field
current. Sign cannot change the sum of squares. The RTL harness separately
compares signed words and every intermediate request against limit_model.
"""
import numpy as np
from test_channel_core_props import limit_model

if __name__=="__main__":
    d=np.arange(11917,dtype=np.int64)
    total=0
    for maximum in [11916,*range(11916)]:
        field=d[:maximum+1]
        q,_,_=limit_model(field,maximum,32767,0,0)
        norm2=field**2+q**2
        i=int(np.argmax(norm2))
        if norm2[i]>maximum**2:
            raise AssertionError(f"limit {maximum}: field {i}, torque {q[i]}, vector {np.sqrt(norm2[i]):.3f}")
        assert q[0]==maximum and q[-1]==0 and np.all(q>=0)
        assert np.min(norm2) >= max(.90*maximum-3,0)**2
        total+=field.size
    print(f"PASS {total} pairs of winding limit and field magnitude, both signs by symmetry")
