"""Analytic common series path followed by three separate series branches."""
import numpy as np
from sharing import DRIVES, reconstruct, divide
from loops import paths, choices

common=4+9j
branch=np.array([.1+3j,.1+11j,3+2j])
caps=np.array([.2-4j,.1-10j,.1-1j])
z=np.full((3,3),common)+np.diag(branch)
values=[a@z@a for a in DRIVES]
matrix,error=reconstruct(values)
assert np.allclose(z,matrix) and error<1e-12
a,copper,port=divide(matrix,caps)
parallel=1/sum(1/(branch+caps))
assert np.allclose(a,parallel/(branch+caps))
assert abs(port-common-parallel)<1e-12
assert abs(copper-common-sum(abs(a)**2*branch))<1e-12
assert abs(a[0])>1
for weights in DRIVES:
    circuits,leads=paths(next(choices()),True,weights)
    assert all(abs(sum(c.values()))<1e-12 for _,c in circuits)
    assert np.allclose([i for _,_,i in leads[2:]],weights)
for index in (0,3,6):
    altered=values.copy()
    altered[index]+=1j
    try:
        reconstruct(altered)
    except ArithmeticError:
        continue
    raise AssertionError("mismatched excitation accepted")
print("Three-port reconstruction, circulating currents, complex power and bad inputs passed")
