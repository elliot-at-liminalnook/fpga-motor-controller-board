"""Load an untrusted numpy-only pickle: any global other than numpy array rebuilders is refused."""
import pickle, numpy as np
from numpy._core.multiarray import _reconstruct
OK={('numpy.core.multiarray','_reconstruct'):_reconstruct,('numpy._core.multiarray','_reconstruct'):_reconstruct,
    ('numpy','ndarray'):np.ndarray,('numpy','dtype'):np.dtype}
class U(pickle.Unpickler):
    def find_class(self,m,n):
        if (m,n) in OK: return OK[(m,n)]
        raise pickle.UnpicklingError(f'refused {m}.{n}')
def load(p):
    with open(p,'rb') as f: return U(f).load()
