"""Propose a commutation calibration from passive records on the service host.

No excitation routine. This module cannot establish the positive direction,
wiring identity or absolute voltage scale. Those need independent evidence.
All angles are radians, SI time, open-circuit line voltages and phase-peak K.
"""
from dataclasses import dataclass
import numpy as np

from .identify import require

TAU=2.*np.pi
MODES={'offset':(0,False),'repeat':(2,False),'lag':(2,True),'detail':(4,True)}
ORDERS=(-1,-5,7,-11,13)


@dataclass(frozen=True)
class Context:
    label:str
    max_voltage:float
    max_speed:float
    max_clock_error_s:float
    motor_isolated:bool
    movement_reviewed:bool
    reference_direction:bool
    sense_verified:bool

    def check(self):
        cap=(self.max_voltage,self.max_speed,self.max_clock_error_s)
        require(bool(self.label) and all(x is True for x in (self.motor_isolated,
                self.movement_reviewed,self.reference_direction,self.sense_verified)),
                'Keep drive off. Confirm free travel, generator isolation, direction and voltage wiring.')
        require(np.isfinite(cap).all() and min(cap)>0 and self.max_voltage<=100.
                and self.max_speed<=200. and self.max_clock_error_s<=.002,
                'Check the approved speed, voltage and timing profile.')


@dataclass(frozen=True)
class Turn:
    label:str
    sign:int                 # mark-to-mark motion, independently witnessed
    Ts:float
    code:np.ndarray          # aligned rows, 65536 units/turn
    line:np.ndarray          # U-V, V-W, W-U
    quiet:np.ndarray         # offset reference acquired at rest
    valid:bool
    sequence:int


@dataclass(frozen=True)
class Trace:
    width:int
    direction:int
    x:np.ndarray             # unwrapped encoder coordinate
    dx:np.ndarray            # measured change rate, only used to fit time
    flow:np.ndarray          # complex voltage weighted by signed time
    noise:float
    balance:float
    travel:float
    rotary:int


def observe(turn,ctx):
    ctx.check()
    d,period=turn.sign,turn.Ts
    require(turn.valid is True and turn.label==ctx.label and type(d) is int and abs(d)==1 and
            np.isfinite(period) and 1.e-6<=period<=.001,
            'Check the recording, time alignment and the independent direction mark.')
    code=turn.code
    n=len(code)
    require(256<=n<=200000 and code.shape==(n,) and code.dtype.kind in 'ui'
            and code.min()>=0 and code.max()<65536 and
            turn.line.shape==(n,3) and np.isfinite(turn.line).all() and
            turn.quiet.ndim==2 and turn.quiet.shape[1]==3 and len(turn.quiet)>=32 and
            np.isfinite(turn.quiet).all(),
            'Record a complete turn and all three line measurements including a quiet interval.')
    require(max(float(np.abs(j).max()) for j in (turn.line,turn.quiet))<ctx.max_voltage,
            'The voltage exceeded the measurement range. Check instrument and motor limits.')
    offset=turn.quiet.mean(axis=0)
    sigma=float(np.std(turn.quiet-offset))
    raw=turn.line-offset
    # Equal-weight least squares line-to-balanced-phase projection. The
    # third observation is redundant and provides a necessary closure test.
    u,v,w=raw.T
    z=(u-w)*.5+1j*(2*v-u-w)*(np.sqrt(3)/6)
    energy=np.sqrt(np.mean(np.abs(z)**2))
    closure=np.sqrt(np.mean((u+v+w)**2))
    require(energy>max(.001,6*sigma),
            'Signal too faint. Check continuity and use a suitable sensing range.')
    require(closure<3*sigma+.022*energy,'Line voltages disagree. Inspect phase leads and references.')
    x=np.unwrap(code.astype(float)*(TAU/65536.))
    travel=(x[-1]-x[0])/TAU
    require(abs(abs(travel)-1.)<.035,
            'Turn length does not match one revolution. Verify the shaft mark, ratio and count setting.')
    sense=d*(1 if travel>0 else -1)
    require(np.max(abs(np.diff(x)))<=ctx.max_speed*period+.025,
            'Angle jumped. Check transport, counts and magnet.')
    window=max(1,min(n//30,round(.004/period)))
    half=np.arange(n)
    right=np.minimum(n-1,half+window)
    left=np.maximum(0,half-window)
    speed=(x[right]-x[left])/((right-left)*period)
    require(np.max(abs(speed))<=ctx.max_speed and np.min(d*sense*speed)>-1.,
            'Motion reversed or exceeded the declared profile. Inspect the timebase and shaft.')
    flow=z*(period*d/TAU)
    flow[[0,-1]]*=.5
    return Trace(n,d,x,speed,flow,sigma/energy,closure/energy,travel,sense)


def spectrum(row):
    # Estimate *signed* spatial frequency. Histogram only to choose the
    # integer. All actual coefficient estimates use unrounded sample angles.
    grid=8192
    indexes=np.rint(row.x*(grid/TAU)).astype(int)%grid
    y=np.bincount(indexes,row.flow.real,minlength=grid)
    z=np.bincount(indexes,row.flow.imag,minlength=grid)
    return np.fft.fft(y+1j*z)


def simple(row,m):
    return np.dot(row.flow,np.exp(-1j*m*row.x))


def modes(x,order):
    return [f(k*x) for k in range(1,order+1) for f in (np.cos,np.sin)]


@dataclass(frozen=True)
class Map:
    m:int                    # signed electrical cycles per encoder turn
    encoder_sign:int         # encoder counts vs independent positive motion
    phi:float
    corrections:tuple        # electrical radians
    skew_s:float
    K:float
    terms:tuple              # relative voltage harmonics, ORDERS
    mode:str

    @property
    def pairs(self):
        return abs(self.m)

    @property
    def phase_sign(self):
        return self.encoder_sign*(1 if self.m>0 else -1)

    def axis(self,x,dx=0.):
        terms=modes(x,len(self.corrections)//2)
        return (self.m*(x+self.skew_s*dx)+self.phi+
                sum(b*v for b,v in zip(self.corrections,terms,strict=True)))

    def waveform(self,alpha,orders=4):
        require(orders in (0,2,4),'Unsupported harmonic order.')
        # Keep the counter-rotating fundamental separate. Terminal gain
        # and true magnetic asymmetry can both look like this term.
        return 1.+sum(a*np.exp(1j*(k-1)*alpha) for k,a in
                      zip(ORDERS[1:orders+1],self.terms[1:orders+1],strict=True))

    def currents(self,alpha,orders=4,strategy='vector'):
        """Normalized current relative to a unit-amplitude sinusoidal request."""
        require(strategy in ('vector','magnitude'),'Unsupported waveform.')
        a=self.waveform(alpha,orders)
        if strategy=='vector':
            direction=a/np.maximum(np.abs(a),.01)
            ratio=np.abs(a)
        else:
            direction=1.
            ratio=np.real(a)
        return np.exp(1j*alpha)*direction*np.clip(1./np.maximum(.1,ratio),.8,1.20)


def features(x,dx,m,order,include_lag):
    return np.stack([np.ones_like(x),*modes(x,order),
                      *([m*dx*.001] if include_lag else [])],axis=1)


def expand(rotation,order,lag):
    return tuple(rotation[1:1+order*2]),float(rotation[-1]*.001 if lag else 0.)


def phasor(projection,frame):
    alpha=projection.axis(frame.x,frame.dx)
    y=frame.flow*np.exp(-1j*alpha)
    return np.array([y.sum(),*(np.dot(y,np.exp(-1j*(k-1)*alpha)) for k in ORDERS)])


def fit(rows,mode):
    require(mode in MODES and len(rows)>=4 and
            all(sum(a.direction==d for a in rows)>=2 for d in (-1,1)),
            'Collect forward and reverse turns at two distinct speed ranges.')
    require(len({a.rotary for a in rows})==1,
            'Encoder direction changed. Verify that the same motor and sensor moved together.')
    choices=np.r_[-64:0,1:65]
    bins=np.array([spectrum(a)[choices] for a in rows])
    strongest=np.argmax(abs(bins),axis=1)
    require(min(strongest)==max(strongest),'Pole count or phase order changed. Check lead identity.')
    m=int(choices[strongest[0]])
    require(abs(m)>=3 and abs(m)<64,
            'Pole count outside the calibration study. Use an independent pole count and phase reference.')
    for row,index in zip(bins,strongest):
        others=np.delete(abs(row),index)
        require(abs(row[index])>2.0*max(others),
                'Multiple magnetic patterns disagree. Review encoder and line polarity.')
    order,lag=MODES[mode]
    phase=np.angle(sum(simple(row,m) for row in rows))
    x=np.concatenate([r.x for r in rows])
    dx=np.concatenate([r.dx for r in rows])
    flow=np.concatenate([r.flow for r in rows])
    base=flow*np.exp(-1j*m*x)
    A=features(x,dx,m,order,lag)
    b=np.zeros(A.shape[1])
    b[0]=phase
    for _ in range(5):
        # Estimate phase distortions by making quadrature-voltage moments
        # vanish. No arctangent on individual low-amplitude observations.
        f=base*np.exp(-1j*(A@b))
        covariance=A.T@(A*f.real[:,None])
        require(np.linalg.cond(covariance)<1.e6 and np.min(np.linalg.eigvalsh(covariance))>0.,
                'The turn patterns cannot separate position from timing. Check speed diversity.')
        change=np.linalg.solve(covariance,A.T@f.imag)
        b+=change
    require(max(abs(change))<1.e-5,'Inconsistent angular pattern. Check the shaft and position sensor.')
    terms,skew=expand(b,order,lag)
    q=Map(m,rows[0].rotary,float(b[0]),terms,skew,1.,(),mode)
    C=np.mean([phasor(q,r) for r in rows],axis=0)
    require(C[0].real>1.e-4 and abs(C[0].imag)<.01*C[0].real,'Insufficient measured flux.')
    return Map(m,q.encoder_sign,q.phi,terms,skew,float(C[0].real),tuple(C[1:]/C[0].real),mode)


@dataclass(frozen=True)
class Review:
    model:Map
    peak_shift:float
    peak_gain:float
    check_pattern:float
    changing:float

    def warning(self,ctx):
        m=self.model
        if abs(m.skew_s)>ctx.max_clock_error_s:
            return 'Apparent sensor lag exceeds its profile. Check sample times and encoder mode.'
        if self.peak_shift>.04 or self.check_pattern>.060:
            return 'Angle pattern did not repeat. Check magnet, pole count and shaft slip.'
        if self.peak_gain>.04:
            return 'Generated voltage changed. Check scale, connections, temperature and speed marks.'
        if self.changing>.04 or max(abs(z) for z in m.terms)>.19:
            return 'Unstable or excessive waveform distortion. Verify the voltage reference and winding.'
        return ''


def review(training,withheld,ctx,mode='lag'):
    ctx.check()
    require(len(training)>=4 and len(withheld)>=2 and
            len({t.sequence for t in (*training,*withheld)})==len(training)+len(withheld),
            'Reserve separate, unseen turns for validation.')
    train=[observe(x,ctx) for x in training]
    model=fit(train,mode)
    valid=[observe(x,ctx) for x in withheld]
    require({a.direction for a in valid}=={-1,1} and
            all(a.rotary==model.encoder_sign for a in valid),
            'Check the independent direction through both verification turns.')
    peak=error=pattern=spread=0.
    for r in train+valid:
        z=phasor(model,r)/model.K
        peak=max(peak,abs(np.angle(z[0])))
        error=max(error,abs(abs(z[0])-1.))
        spread=max(spread,max(abs(z[1:]-model.terms)))
    for r in valid:
        y=r.flow*np.exp(-1j*model.axis(r.x,r.dx))/model.K
        # Test slow angular error left on turns with different speed profiles.
        factors=np.stack(modes(r.x,4),axis=1)
        residual=2*factors.T@y.imag
        pattern=max(pattern,np.linalg.norm(residual))
    return Review(model,float(peak),float(error),float(pattern),float(spread))
