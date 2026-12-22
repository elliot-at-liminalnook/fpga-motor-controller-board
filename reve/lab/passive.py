"""Isolated normal shutdown and braking-short counterexample. All inputs in SI."""
import csv
import ctypes as ct
from dataclasses import dataclass
import gzip
from math import cos,sin,sqrt,pi
import numpy as np
from .records import EVIDENCE,OUT,check
from .compile import build

CPP='reve/lab/passive.cpp'
CORE=[CPP,__file__,'reve/lab/switched.hpp']
SAMPLES=EVIDENCE/'intervene-states.csv.gz'
INPUTS=[*CORE,SAMPLES,EVIDENCE/'intervene.json']
STATS='''cap_V terminal_V phase_A dc_A max_Nm min_Nm tail_s active_s rectified_Nms
 negative_Nms shaft_Nms shaft_J path_J rectifier_J esr_J field_J cap_J numerical_J
 residual_J last_A absorbed_W downhill_J kinetic_J rotation_error_J end_speed travel_rad
 initial_J torque_Nm'''.split()
TRACE='t axis speed angle U V W terminal cap charge torque field path stored losses'.split()
SIGNATURE='R Lq Lu pole K h5 p5 h7 p7 h11 p11 h13 p13'.split()


def library():
    return build('passive',[CPP],shared=True)


def connect(binary=None):
    fn=ct.CDLL(str(binary or OUT/'bin/passive.so')).disconnect
    vector=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    fn.restype=ct.c_int
    fn.argtypes=[vector,ct.c_double,ct.c_uint,vector,vector,ct.c_uint]
    return fn


def snapshots():
    def convert(v):
        try:return float(v)
        except ValueError:return v
    with gzip.open(SAMPLES,'rt') as fp:
        return [{k:convert(v) for k,v in row.items()} for row in csv.DictReader(fp)]


@dataclass(frozen=True)
class Circuit:
    Cdc:float=.00047
    esr:float=.01
    slope:float=.005
    inertia:float=0.      # zero selects externally maintained speed
    short:bool=False


def args(x,path):
    missing=[k for k in SIGNATURE[:5] if k not in x]
    check(not missing,missing)
    p=np.array([*[float(x.get(k,0.)) for k in SIGNATURE],path.Cdc,path.esr,
        x['diode'],path.slope,path.inertia,float(path.short),
        x['angle'],x['omega'],x['bus'],x['q'],x['u']],dtype=float)
    check(p.shape==(24,) and np.isfinite(p).all() and p[0]>=0. and
          min(p[1],p[2],p[4],p[13],p[21])>0. and p[3]!=0. and p[3]==int(p[3]) and
          min(p[14:18])>=0 and min(p[5:13:2])>=0. and isinstance(path.short,bool),
          'invalid electrical model')
    return p


def study(fn,x,dt=50.e-9,horizon=.002,path=Circuit(),every=0):
    check(0.<dt<=horizon<=2. and type(every) is int and 0<=every<=1000000,'resolution')
    n=round(horizon/dt)
    check(1<=n<=20000000,'stencil')
    params=args(x,path)
    trace=np.zeros((n//every+2 if every else 1,len(TRACE)))
    result=np.zeros(len(STATS))
    count=fn(params,horizon/n,n,result,trace,every)
    check(0<=count<=len(trace) and bool(count)==bool(every),'passive integration')
    summary=dict(zip(STATS,map(float,result),strict=True))
    check(summary['residual_J']<=2.e-9*(1.+summary['cap_J']+summary['path_J']),
          'energy remainder')
    if path.inertia:
        check(abs(summary['kinetic_J']-summary['shaft_J']-summary['rotation_error_J'])<
              2.e-8*(1+abs(summary['shaft_J'])),'mechanical work')
    return summary,dict(zip(TRACE,trace[:count].T,strict=True))


def compare_c(spec):
    """Translate C's three actual lead states. Its quadrature zero is +pi/2 here."""
    v=list(map(float,spec.row(100,0).split()[1:]))
    (_,_,_,gear,k,p,r,L,cable,slope,drop,speed,rot,u,y,z,C,esr,vdc,_)=v
    angle=rot+pi/2
    current=complex(u,(y-z)/sqrt(3.))*complex(cos(angle),-sin(angle))
    return dict(R=r+cable,Lq=L,Lu=L,pole=p,K=k,diode=drop,angle=angle,
            omega=speed*gear,bus=vdc,q=current.real,u=current.imag),Circuit(C,esr,slope)
