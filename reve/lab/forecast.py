"""Command-line free adapter for matched prediction experiments."""
import ctypes as ct
from dataclasses import dataclass,replace

import numpy as np

from . import inverse as fi,return_path as rp,emf as e,motion_search as m
from .compile import build
from .records import OUT,EVIDENCE

CPP='reve/lab/forecast.cpp'
INPUTS=[*m.INPUTS,CPP,m.__file__,fi.__file__,rp.__file__,__file__,
         'reve/controller/forecast.h',EVIDENCE/'motion_holdout.json']


@dataclass(frozen=True)
class Forecast(e.Detector):
    taps:tuple=()

    def packet(self,b):
        return np.r_[super().packet(b),np.asarray(self.taps,dtype=float)]


def design(which='variable',spec=None,**changes):
    taps=() if spec is None else fi.fit(spec)
    return replace(Forecast(**vars(m.CH[which]),taps=taps),**changes)


def library():
    return build('forecast',[CPP],shared=True)


def connect(lib=None):
    path=lib or OUT/'bin/forecast.so'
    f=ct.CDLL(str(path)).project
    f.argtypes=e.connect(path).argtypes
    f.restype=ct.c_int
    return f
