"""Check contact coverage with a known opening, two nets and an offset origin."""
import numpy as np
from contact import clear,copper,rect

def outline(x1,y1,x2,y2):
    return [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]

tiles=np.array([rect(16.125,26.75,12,13.5)])
nets={'A':{'polys':[(3,[outline(9,19,16.125,34),outline(12.125,21,14.125,24)])]},
      'B':{'polys':[(3,[outline(16.125,20,22.125,33.5)])]}}
for pitch in (.1,.05):
    (total,drain,parts),=copper(nets,pitch,tiles,{'Q':'A'})
    assert total==156 and drain==75 and parts['B']==81
a=rect(0,0,12,13.5)
assert clear(a,rect(10,11.75,2,2))==5
assert clear(a,rect(7,0,2,2))==0
assert clear(a,rect(0,0,2,2))==0
print('PASS land coverage including void, net boundary, offset, tangent and diagonal gap')

from spatial import Grid
from contact import relieved
grid=Grid(.5,30,40)
# 5.5 x 12.5 right half, subtract an interior 5 x 5 opening with relief.
m=relieved(grid,nets,tiles,{'Q':'B'},[('terminal',rect(18.875,26,1,1))])
assert np.isclose(m.sum(),5.5*12.5-25)
