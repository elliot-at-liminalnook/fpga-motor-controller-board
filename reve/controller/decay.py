"""Fit a stationary three-wire equivalent circuit from approved recordings.

The interface accepts current and timing observations only. A returned model
is a diagnostic, never an operating limit, identity check or restart permit.
"""
from dataclasses import dataclass
import numpy as np

from .identify import require

CLARKE=np.array([[2.,0.],[-1.,np.sqrt(3.)],[-1.,-np.sqrt(3.)]])/3
EXCITE=np.r_[np.eye(3),1.-np.eye(3)]
MODES=('single','gap','difference','timed')


@dataclass(frozen=True)
class Envelope:
    """Prior service case. The numerical bounds must come from a separate review."""
    case:str
    bus_ceiling:float
    current_ceiling:float
    reaction_Nm:float
    energy_J:float
    duration_s:float
    travel_rad:float
    verified_support:bool
    separate_veto:bool
    independently_stopped:bool

    def check(self):
        require(type(self.case) is str and self.case.strip() and
                all(x is True for x in (self.verified_support,self.separate_veto,
                                        self.independently_stopped)),
                'Keep the motor disabled. Verify identity, support, standstill and independent cutoff.')
        bounds=(self.bus_ceiling,self.current_ceiling,self.reaction_Nm,
                self.energy_J,self.duration_s,self.travel_rad)
        require(all(np.isfinite(x) and x>0 for x in bounds),
                'A separate test profile must supply all six positive bounds.')


@dataclass(frozen=True)
class Record:
    # Directions U, V, W, VW, UW, UV. Within each, three widths in increasing
    # order, then repetitions, then bins containing simultaneous phase averages.
    case:str
    width_s:np.ndarray
    group_s:np.ndarray
    amp:np.ndarray
    bus:np.ndarray
    gap_s:float
    falling_s:np.ndarray | None
    movement_rad:float
    energy_J:float
    reaction_Nm:float
    duration_s:float
    independent_peak_A:float
    complete:bool

    def validate(self,e:Envelope):
        e.check()
        require(self.complete is True and self.case==e.case,
                'Use only a complete record from this approved test.')
        values=np.array([self.movement_rad,self.energy_J,self.reaction_Nm,
                         self.duration_s,self.independent_peak_A])
        ceilings=np.array([e.travel_rad,e.energy_J,e.reaction_Nm,e.duration_s,e.current_ceiling])
        require(np.isfinite(values).all() and (values>=0).all() and (values<=ceilings).all(),
                'The shaft moved or an independent limit was reached. Keep the drive disabled.')
        w,t=self.width_s,self.group_s
        require(w.shape==(3,) and np.isfinite(w).all() and w[0]>0 and w[2]<.02 and
                np.min(np.diff(w))>0 and 0.<=self.gap_s<w[0] and t.ndim==1 and
                32<=len(t)<=512 and np.isfinite(t).all() and t[0]>w[-1] and
                t[-1]<.2 and np.min(np.diff(t))>0. and
                np.ptp(np.diff(t))<1e-7*(t[1]-t[0]),
                'Pulse or sample timing is inconsistent. Check sequence and clock.')
        require(self.bus.ndim==3 and self.bus.shape[:2]==(6,3) and
                1<=self.bus.shape[2]<=64 and np.isfinite(self.bus).all() and
                np.max(self.bus)<=e.bus_ceiling and np.min(self.bus)>1. and
                np.ptp(self.bus)<.04*np.mean(self.bus),
                'The supply record is unstable, incomplete or exceeds the test range.')
        require(self.amp.shape==(*self.bus.shape,len(t),3) and np.isfinite(self.amp).all()
                and np.max(abs(self.amp))<=e.current_ceiling,
                'Check the phase currents, simultaneous sampling and range.')
        if self.falling_s is not None:
            f=self.falling_s
            require(f.shape==(*self.bus.shape,3) and np.isfinite(f).all() and
                    (f>=0.).all() and np.max(f)<t[0] and
                    np.max(abs(f-w[None,:,None,None]*EXCITE[:,None,None,:]))<1.5e-6 and
                    np.all((np.diff(f,axis=1)>0.)==(EXCITE[:,None,None,:]>0)) and
                    np.all((f>0.)==(EXCITE[:,None,None,:]>0)),
                    'Missing or conflicting voltage transition times. Inspect the phase monitor.')


@dataclass(frozen=True)
class Model:
    R:np.ndarray
    L:np.ndarray
    validation:float
    holdback:float
    skew:float
    decay_fit:float
    signal:float
    kcl:float
    gain_spread:float

    def diagnostic(self):
        if self.kcl>.03:
            return 'Current channels disagree. Inspect shunts, returns and sample alignment.'
        if self.skew>.04 or self.gain_spread>.04:
            return 'Inconsistent phase order or timing. Inspect channel assignments.'
        if self.decay_fit>.035 or self.holdback>.04 or self.validation>.04:
            return 'The pulses do not fit one stationary model. Check restraint and nonlinearity.'
        return ''


def matrix_log(x):
    """Real principal log for a two-axis contracting positive exponential."""
    center=np.trace(x)/2
    diff=x-np.eye(2)*center
    sq=diff[0,0]**2+diff[0,1]*diff[1,0]
    require(.08<center<1. and sq<center*center and
            0.<np.linalg.det(x)<1. and np.max(abs(diff))<.95,
            'Decay cannot be resolved. Check sample rate and winding continuity.')
    if sq>1e-12:
        d=np.sqrt(sq)
        require(center+d<1.,'One measured direction does not decay.')
        scale=np.arctanh(d/center)/d
    elif sq< -1e-12:
        d=np.sqrt(-sq)
        scale=np.arctan(d/center)/d
    else:
        scale=1./center
    return .5*np.log(center*center-sq)*np.eye(2)+scale*diff


def decay(g,t):
    """Vectorized exp(-g*t), including repeated eigenvalues."""
    t=np.asarray(t)
    center=np.trace(g)*.5
    diff=g-center*np.eye(2)
    sq=diff[0,0]**2+diff[0,1]*diff[1,0]
    d=np.sqrt(abs(sq))
    require(np.isfinite(g).all() and center>0 and
            center*center>sq and d*np.max(abs(t))<500,
            'Unstable electrical estimate. Check rotor motion and current quality.')
    if sq>0:
        c,s=np.cosh(t*d),np.sinh(t*d)/d
    elif sq<0:
        c,s=np.cos(t*d),np.sin(t*d)/d
    else:
        c,s=np.ones_like(t),t
    a=np.exp(-center*t)
    return (a*c)[...,None,None]*np.eye(2)-(a*s)[...,None,None]*diff


def infer(record:Record,approved:Envelope,mode='difference',block=1):
    """Fit one pair per positive phase. Hold out intermediate and reversed tests."""
    record.validate(approved)
    require(mode in MODES,'Select a supported comparison.')
    t=record.group_s
    w=record.width_s
    if mode=='timed':
        require(record.falling_s is not None,'The selected test requires independent transition times.')
        falls=record.falling_s
    else:
        falls=np.broadcast_to(EXCITE[:,None,None,:]*w[None,:,None,None],(*record.bus.shape,3))
    relative=record.amp/record.bus[...,None,None]
    require(type(block) is int and block in (1,2,4,8) and len(t)%block==0 and
            len(t)//block>=8,'Check the number of complete decay windows.')
    # Averaging over identically spaced windows preserves a linear
    # propagation matrix exactly. Recompute the forward prediction over
    # every original time. Do not replace a wide group by its midpoint.
    bins=len(t)//block
    x=relative.mean(axis=2).reshape(6,3,bins,block,3).mean(axis=3)
    y=x@CLARKE
    # Use the same decay estimate for all methods. Absolute-scaling
    # baselines deliberately use only the long pulse to recover inductance.
    train=y[:3,2]-y[:3,0]
    raw=x[:3,2]-x[:3,0]
    signal=float(np.sqrt(np.mean(train**2))*np.mean(record.bus))
    require(signal>.001*approved.current_ceiling,
            'The pulse signal is too small. Check motor type and measurement range.')
    kcl=np.linalg.norm(raw.sum(axis=2))/np.linalg.norm(train)
    shift=bins//5
    # y(t+h) = F y(t). The shift is large enough to separate decay from noise.
    left=train[:,:-shift].reshape(-1,2)
    right=train[:,shift:].reshape(-1,2)
    f,_,rank,s=np.linalg.lstsq(left,right,rcond=None)
    require(rank==2 and s[0]<12*s[-1],'Missing current direction. Inspect phase wiring.')
    g=-matrix_log(f.T)/(t[shift*block]-t[0])
    require(np.linalg.cond(g)<24.,'One axis has inadequate decay information.')
    down=decay(g,t-t[0]).reshape(bins,block,2,2).mean(axis=1)
    # Response at the first observed bin to the difference of two pulses.
    # Actual variations in turn-on time and waveform are unknown here.
    def integrals(first,second):
        hi=falls[:,second]
        if first is None:
            lo=EXCITE[:,None,:]*(record.gap_s if mode=='gap' else 0.)
        else:
            lo=falls[:,first]
        part=decay(g,t[0]-hi)-decay(g,t[0]-lo)
        return np.linalg.inv(g)@part.mean(axis=1)
    single=mode in ('single','gap')
    A=integrals(None if single else 0,2)
    value=y[:3,2] if single else train
    fit,_,rank,_=np.linalg.lstsq(down.reshape(-1,2),value.reshape(3,-1).T,rcond=None)
    require(rank==2,'Insufficient sample coverage.')
    z=np.linalg.solve(A[np.arange(3),np.arange(3)],fit.T[...,None])[...,0]
    inverse=(z.T@CLARKE)*1.5
    require(np.linalg.cond(inverse)<12.,'Check pulse timing, missing sensor or open winding.')
    L=np.linalg.inv(inverse)
    R=L@g
    spread=np.linalg.norm(z.sum(axis=0))/np.linalg.norm(z)
    skew=max(np.linalg.norm(v-v.T)/np.linalg.norm(v) for v in (R,L))
    R,L=[.5*(a+a.T) for a in (R,L)]
    require(np.linalg.eigvalsh(R)[0]>0 and np.linalg.eigvalsh(L)[0]>0,
            'A fitted winding has negative storage or loss. Check direction and clock.')
    # Test the model excluding training directions or pulse durations.
    decay_error=np.linalg.norm(left@f-right)/np.linalg.norm(right)
    def mismatch(a,b,region):
        obs=y[region,b]-y[region,a]
        shape=integrals(a,b)[region]
        initial=np.einsum('wkab,kb->wa',shape,CLARKE@np.linalg.inv(L).T)
        prediction=np.einsum('tab,wb->wta',down,initial)
        return float(np.linalg.norm(obs-prediction)/max(1.e-10,np.linalg.norm(obs)))
    return Model(R,L,mismatch(0,2,slice(3,None)),mismatch(0,1,slice(None,3)),
                 float(skew),float(decay_error),signal,float(kcl),float(spread))
