"""Host-side identification of friction memory on a restrained, engaged joint.

A fit is a proposal for this mounted condition. The calibrated force scale,
verified restraint, authorized test profile and external veto are prerequisites.
Only readings or accepted commands in the controller's clock domain enter here.
"""
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import nnls

from .identify import require

# Travel in units of nominal elastic deflection at the bias.
TRAVEL=np.array([.001,.003,.010,.030,.100,.300,1.,3.,10.])
PERIOD=.00005
FREQ=175.                 # nominal two-inertia free resonance
DAMP=.12
RC=2.*DAMP/(2.*np.pi*FREQ)
RATIO=1./(.9*(2.*np.pi*FREQ)**2)


@dataclass(frozen=True)
class Sweep:
    clock:np.ndarray
    command:np.ndarray
    indicated:np.ndarray
    feedback:np.ndarray
    age:np.ndarray
    movement:np.ndarray
    clear:bool
    restrained:bool
    scale_checked:bool


@dataclass(frozen=True)
class Correction:
    bias:float
    ratio:float
    weights:tuple
    training:float
    validation:float
    cross:float
    command_gap:float
    residual:float
    zero:float
    stroke:float

    def parameters(self):
        return (self.bias,self.ratio,*self.weights)

    def warning(self):
        if self.zero>.012:
            return 'The unloaded bridge has shifted. Verify the zero and clamp independently.'
        if self.command_gap>.035:
            return 'Measured and requested motor effort disagree. Verify the current path and motor calibration.'
        if self.stroke<.25 or self.stroke>1.1:
            return 'Pressure changed too little or too far. Check mounting and signal scaling.'
        if self.validation>.030 or self.residual>.090:
            return 'A second motion disagrees with the fit. Check preload, temperature and sensor alignment.'
        if sum(self.weights)>.72:
            return 'Friction exceeds the fitted range. Check alignment, preload and cable routing.'
        return ''


def columns(elastic,effort):
    """Unit spring stops with constant and pressure-dependent bounds."""
    n=len(elastic)
    terms=np.empty((n,2*len(TRAVEL)))
    value=np.zeros(terms.shape[1])
    h=np.tile(1./TRAVEL,2)
    for i,step in enumerate(np.diff(elastic,prepend=0.)):
        cap=effort[i]
        value+=step*h
        value[:len(TRAVEL)].clip(-1.,1.,out=value[:len(TRAVEL)])
        value[len(TRAVEL):].clip(-cap,cap,out=value[len(TRAVEL):])
        terms[i]=value
    return terms


def transform(x: Sweep,bias):
    require(x.restrained is True and x.scale_checked is True,
            'Verify the independent fixture, torque reference and restraint before fitting.')
    require(x.clear is True,'Motion was interrupted. Review the recorded stop before any retry.')
    data=[np.asarray(a,dtype=float) for a in (x.clock,x.command,x.indicated,x.feedback,x.age,x.movement)]
    n=len(data[0])
    require(.001<=bias<=100. and 4400<=n<=40000 and all(a.shape==(n,) and np.all(np.isfinite(a))
            for a in data),'Incomplete joint measurement. Check the calibration file.')
    t,command,measured,link,lag,out=data
    require(np.max(abs(np.diff(t)-PERIOD))<1.e-9 and np.min(lag[20:])>=0.
             and np.max(lag[20:])<.00046,'Lost torque sample or clock error. Check sensor timing.')
    require(np.max(abs(out-out[0]))<.001,'The output moved. Verify the fixture before estimating friction.')
    require(max(np.max(abs(a)) for a in (command,measured,link))<1.6*bias,
            'Effort exceeded the calibration profile. Check range and limits.')
    # Work in units of bias. Symmetric smoothing is an offline operation.
    # The causal real-time controller never gets a future sample.
    m,y=measured/bias,link/bias
    motor=gaussian_filter1d(m,12.)
    bridge=gaussian_filter1d(y,12.)
    time=t-t[0]
    dt=np.arange(0,n,10)
    zero=max(abs(float(np.mean(a[20:80]))) for a in (m,y))
    elastic=bridge-RC*np.gradient(bridge,PERIOD)
    acceleration=gaussian_filter1d(np.gradient(np.gradient(elastic,PERIOD),PERIOD),20.)
    gap=gaussian_filter1d(command/bias-m,24.)
    confidence=time[dt]>.012
    split=n*2//3
    # Include the support of both Gaussian filters and derivatives
    # inside each section (48 + 80 + 3 < 150).
    retained=confidence&(dt<split-150)
    test=(dt>=split+150)&(dt<n-150)
    require(np.any(retained) and np.any(test),'Provide the full repeat and reversal records.')
    q=.5*(abs(motor[dt])+abs(bridge[dt]))
    X=columns(elastic[dt],q)
    ydiff=(motor-bridge-RATIO*acceleration)[dt]
    return dict(features=X,friction=ydiff,observed=bridge[dt],train=retained,test=test,
                zero=zero,command_gap=float(np.quantile(abs(gap),.995)),
                stroke=float(np.ptp(bridge)),activity=float(np.ptp(command/bias)))


def learn(x: Sweep,bias,regularization=.001):
    require(1.e-8<=regularization<=.1,'Invalid identification setting.')
    a=transform(x,bias)
    X,truth=a['features'],a['friction']
    train,test=a['train'],a['test']
    require(.5<a['activity']<1.5 and np.max(np.abs(a['observed'][train]))>.12 and
            np.ptp(a['observed'][test])>.08,'Provide the full restrained calibration stroke.')
    order=X.shape[1]
    ridge=np.eye(order)*np.sqrt(sum(train)*regularization)
    try:
        fit,_=nnls(np.vstack((X[train],ridge)),np.r_[truth[train],np.zeros(order)],maxiter=250)
    except RuntimeError:
        require(False,'Friction fit is ambiguous. Inspect the pressure and current recordings.')
    error=truth-X@fit
    def rms(x):return float(np.linalg.norm(x)/np.sqrt(len(x)))
    return Correction(float(bias),RATIO,tuple(map(float,fit)),rms(error[train]),rms(error[test]),
               rms(truth[test]),a['command_gap'],float(max(abs(error[test]))),a['zero'],a['stroke'])


@dataclass(frozen=True)
class Branch:
    beta:float
    center:float
    train:float
    rms:float
    maximum:float

    def efficiency(self):
        return (1.-self.beta)/(1.+self.beta)


def branch(x,bias):
    """Cross-check a dry fit in the forward direction.

    During sticking an entire *interval* of drive torques can hold the same
    pressure. Fitting a unique required current at rest penalizes good fits.
    Estimate both moving boundaries and then predict pressure through holds.
    """
    a=transform(x,bias)
    y=a['observed']
    u=y+a['friction']
    norm=abs(u)+abs(y)
    valid=a['train']&(norm>.5)
    require(np.count_nonzero(valid)>=60,'Not enough loaded samples to identify the moving limits.')
    tails=np.quantile(((u[valid]-y[valid])/norm[valid]),[.05,.95])
    beta=float(.5*(tails[1]-tails[0]))
    center=float(.5*sum(tails))
    require(0.<=beta<.5,'Drive direction or calibration disagrees with the reaction.')
    eta=(1.-beta)/(1.+beta)
    low,high=np.minimum(u*eta,u/eta),np.maximum(u*eta,u/eta)
    projected=np.zeros_like(y)
    hold=0.
    for i,(lo,hi) in enumerate(zip(low,high,strict=True)):
        hold=max(lo,min(hold,hi))
        projected[i]=hold
    error=projected-y
    def rms(mask):return float(np.mean(error[mask]**2)**.5)
    return Branch(beta,center,rms(a['train']),rms(a['test']),float(max(abs(error[a['test']]))))


def gate(pressure,limits):
    """Choose a provisional method or return a reason to leave it unconfigured."""
    if pressure.zero>.012 or pressure.command_gap>.035 or not .25<=pressure.stroke<=1.1:
        return '',pressure.warning()
    if pressure.cross<.006:
        return 'preview',''
    if (abs(limits.center)<=.008 and limits.train<=.018 and limits.rms<=.015 and
            limits.maximum<=.030 and limits.beta<=.21):
        return 'interval',''
    if pressure.warning():return '',pressure.warning()
    return 'memory',''
