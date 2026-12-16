"""Use the four reflection classes of a square to bound solver memory.

Only use this reduction on symmetric geometry and stiffness. Applied
loads may be asymmetric. Reconstruct the full solution before checking
all original nodal equations. The asymmetric stiffness study uses the
unreduced matrix.
"""
from itertools import product
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

from ..held import need


def factor(k,b):
    solver=splu(k,permc_spec="MMD_AT_PLUS_A",diag_pivot_thresh=0.,
                options={"SymmetricMode":True})
    return solver.solve(b)


def reflect(xyz,post,x,y):
    # Under a reflection, displacement is a vector, while rotation is an
    # axial vector. Select the even or odd part for each of the two planes.
    sign=np.array([[-1,1],[1,-1],[1,1]])
    want=np.array([x,y])
    sense=sign*want
    q=xyz[:,:2]
    sign_map=np.where(q[:,None,:]<0.,sense,1)
    sign_map=np.where((q[:,None,:]==0.)&(sense<0),0,sign_map)
    weight=np.prod(sign_map,axis=2).ravel()
    coord=np.column_stack((abs(q),xyz[:,2]))
    _,num=np.unique(np.round(coord,10),axis=0,return_inverse=True)
    code=(3*num.reshape(-1,1)+np.arange(3)).ravel()
    if post:
        modes=np.vstack((sign,-sign))
        weight=np.r_[weight,np.all(modes==want,axis=1)]
        code=np.r_[code,code.max()+1+np.arange(6)]
    rows=np.flatnonzero(weight)
    _,col=np.unique(code[rows],return_inverse=True)
    return coo_matrix((weight[rows].astype(float),(rows,col)),
                      shape=(len(weight),int(col.max()+1))).tocsc()


def symmetry(k,b,xyz,post):
    result=np.zeros_like(b)
    dimensions=0
    for i,j in product((-1,1),repeat=2):
        Q=reflect(xyz,post,i,j)
        u=(Q.T@k@Q).tocsc()
        result+=Q@factor(u,Q.T@b)
        dimensions+=Q.shape[1]
    need(dimensions==len(b),"reflection basis incomplete")
    return result
