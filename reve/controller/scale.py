"""Monitor an additional reference and accumulated current disagreement."""
import numpy as np

N=12


def block(x):
    s=np.cumsum(x.astype(np.int64),axis=0)
    if len(s)>N:s[N:]=s[N:]-s[:-N]
    return s


def drift(primary,secondary):
    """Each lead is the sum of 12 conversions. Digital rule uses integer counts."""
    if primary.ndim!=2 or primary.shape[1]!=2 or primary.shape!=secondary.shape:
        raise ValueError('two-channel differential')
    x=block(primary)
    y=block(secondary)
    absolute=block(np.abs(secondary))
    crossed=(50*np.abs(x-y)>50*N*12*5+absolute).any(axis=1)
    crossed[:N]=False
    return crossed


def known(samples):
    """Unipolar 12-bit channel. A bad count must not pass through wraparound."""
    return (samples<2048+1055-48)|(samples>2048+1055+48)
