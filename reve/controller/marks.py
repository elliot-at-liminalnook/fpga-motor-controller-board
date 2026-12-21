"""Service-only self-calibration using two unknown fixed reading positions."""
from dataclasses import dataclass
import numpy as np

from .identify import require
from .coast import TAU,modes


def wrap(x):
    return (x+np.pi)%TAU-np.pi


def basis(angle,n):
    return np.stack(modes(angle,n),axis=-1)


def quality(gap,order):
    # Each sine/cosine pair in the difference measurement is amplified
    # in modulus by |exp(j*k*gap)-1|. Zero means invisible.
    return np.min(2*np.abs(np.sin(.5*np.arange(1,order+1)*np.asarray(gap)[...,None])),axis=-1)


@dataclass(frozen=True)
class Procedure:
    nominal:int
    order:int
    period:float
    lead:float                 # host time in excess of observation time
    nominal_gap:float
    max_speed:float
    checked:bool

    def check(self):
        require(self.checked is True and type(self.nominal) is int and
               20<=self.nominal<=160 and type(self.order) is int and
               1<=self.order<=10 and 2*self.order+4<self.nominal and
               np.isfinite([self.period,self.lead,self.nominal_gap,self.max_speed]).all() and
               20.e-6<=self.period<=.5e-3 and abs(self.lead)<=.001 and
               .15<=self.nominal_gap<=3.16 and 1.<=self.max_speed<=50.,
               'Verify the wheel design, supported motion, input clocks and sensor timing.')


@dataclass(frozen=True)
class Capture:
    code:np.ndarray
    first:np.ndarray
    second:np.ndarray
    serial:int
    valid:bool


@dataclass(frozen=True)
class Paired:
    a:np.ndarray
    b:np.ndarray
    ideal:np.ndarray
    first:np.ndarray
    second:np.ndarray
    sign:int


def at_edges(case,encoder,times):
    # Symmetric local quadratic in the offline fit. No use in a live loop.
    require(times.ndim==1 and case.nominal<len(times)<=5*case.nominal and
            np.isfinite(times).all() and np.min(np.diff(times))>0 and
            min(times)>=0 and max(times)<=len(encoder)*case.period,
            'Position marks missing, out of order or duplicated. Inspect the optical path.')
    pos=(times+case.lead)/case.period
    nearest=np.rint(pos).astype(np.int32)
    window=int(round(.00175/case.period))
    allowed=(nearest>=window)&(nearest+window<len(encoder))
    center=nearest[allowed]
    delta=pos[allowed]-center
    v=np.arange(-window,window+1)
    readings=encoder[center[:,None]+v]
    odd=v/(v@v)
    square=v**2
    even=square-square.mean()
    # Orthogonal bases (1,k,k²-mean(k²)).
    return np.flatnonzero(allowed),(np.mean(readings,axis=1)+(readings@odd)*delta+
            (readings@even)*(delta*delta-square.mean())/(even@even))


def locate(procedure,record,single=False):
    p=procedure
    p.check()
    c=record.code
    require(record.valid is True and c.ndim==1 and 256<len(c)<1_000_000 and
            c.dtype.kind in 'ui' and c.min()>=0 and c.max()<65536,
            'Use a complete encoder recording with both index channels.')
    x=np.unwrap(c*(TAU/65536.))
    s=1 if x[-1]>x[0] else -1
    require(2.*TAU<s*(x[-1]-x[0])<4.6*TAU and
          np.max(abs(np.diff(x)))<=p.period*p.max_speed+.025,
          'Check encoder continuity and complete two indexed turns without reversal.')

    def complete(times):
        numbers,angles=at_edges(p,x,times)
        positions=s*angles
        gaps=np.diff(positions)*p.nominal/TAU
        # Two omitted consecutive marks provide one gap of three pitches.
        wide=np.where((gaps>2.2)&(gaps<3.8))[0]+1
        require(len(wide)>=2 and np.all(np.diff(wide)==p.nominal-2),
                'Index gap missing or an edge count changed. Inspect the disk and receivers.')
        ordinary=np.delete(gaps,wide-1)
        require(min(ordinary)>.42 and max(ordinary)<1.58,
                'An edge is outside its expected slot. Check for wobble or double counts.')
        start=wide[0]
        stop=wide[1]
        # First *observed* full turn after the gap. Use the order in this
        # sweep, not a cross-sweep starting phase or a hidden mark number.
        return angles[start:stop],numbers[start:stop]

    u,idx=complete(record.first)
    v,other=complete(record.second) if not single else (u,idx)
    ideal=s*TAU*np.arange(len(u))/p.nominal
    if not single:
        gap=np.angle(np.mean(np.exp(1j*(v-u))))
        require(abs(abs(gap)-p.nominal_gap)<.07 and
                max(abs(wrap(v-u-gap)))<.10,
                'Pickup spacing or mark identity is inconsistent. Check both mounting points.')
    return Paired(u,v,ideal,idx,other,s)


def system(pairs,order,method):
    single=method=='pitch'
    X=basis(pairs.a,order)
    if single:
        y=pairs.ideal-pairs.a
    else:
        X=X-basis(pairs.b,order)
        y=pairs.b-pairs.a
    # The unknown separation is constant through a measured turn. One
    # nuisance intercept per sweep also absorbs constant threshold offsets.
    return X-X.mean(axis=0),y-y.mean()


@dataclass(frozen=True)
class Scale:
    coeff:tuple
    method:str
    singular:float
    rms:float
    held:float
    maximum:float
    disagreement:float
    peak_map:float
    slope:float
    quality:float

    def correct(self,x):
        return x+basis(x,len(self.coeff)//2)@self.coeff

    def warning(self):
        if self.singular<.24 or self.quality<.35:
            return 'Gate spacing hides a repeating error. Change the angle between the two gates.'
        if self.peak_map>.065 or self.slope>.20:
            return 'Position correction too large. Inspect the magnet and the shaft coupling.'
        if self.disagreement>.0016 or self.held>.0025 or self.maximum>.009:
            return 'The readings did not repeat. Check wheel slip, gate radius, edge shape and timing.'
        return ''


def solve(windows,p,method='pair'):
    p.check()
    require(method in ('pitch','pair') and len(windows)>=4 and
            min(sum(w.sign==s for w in windows) for s in (-1,1))>=2,
            'Collect two turns in each direction for fitting plus a separate pair for checking.')
    windows=list(windows)
    training=windows[:-2]
    require(len(training)>=2 and {w.sign for w in training}=={-1,1} and
            {w.sign for w in windows[-2:]}=={-1,1},
            'Both fitting and validation require both directions.')
    data=[system(w,p.order,method) for w in windows]
    x,y=map(np.concatenate,zip(*data[:-2]))
    sol,_,rank,v=np.linalg.lstsq(x,y,rcond=None)
    require(rank==2*p.order and np.isfinite(sol).all(),
          'Gate placement hides an angular component. Change the spacing.')
    grid=np.arange(512)*TAU/512
    g=basis(grid,p.order)
    predictions=g@sol
    disagree=0.
    for sign in (-1,1):
        z,f=map(np.concatenate,zip(*(d for d,w in zip(data[:-2],training) if w.sign==sign)))
        alternative=np.linalg.lstsq(z,f,rcond=None)[0]
        disagree=max(disagree,np.max(abs(g@alternative-predictions)))
    held=np.concatenate([z@sol-f for z,f in data[-2:]])
    qual=1.
    if method=='pair':
        def gap(w):
            residual=w.b-w.a+(basis(w.b,p.order)-basis(w.a,p.order))@sol
            return np.angle(np.mean(np.exp(1j*residual)))
        qual=min(quality(gap(w),p.order) for w in windows)
    return Scale(tuple(sol),method,float(v[-1]*np.sqrt(2./len(x))),
                 float(np.sqrt(np.mean((x@sol-y)**2))),float(np.sqrt(np.mean(held**2))),
                 float(np.max(abs(held))),float(disagree),float(np.max(abs(predictions))),
                 float(np.max(abs(np.diff(np.r_[predictions,predictions[0]])))*512/TAU),float(qual))


def estimate(records,procedure,method='pair'):
    require(len({r.serial for r in records})==len(records) and len(records)>=4,
            'Require separate training and verification passes.')
    return solve([locate(procedure,r,method=='pitch') for r in records],procedure,method)
