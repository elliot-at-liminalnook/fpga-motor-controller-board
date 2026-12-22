"""Review already captured offline records. No hardware interface or enable action.

Everything supplied here must be bound to an externally reviewed assembly.
A string label checks routing. It is not an authenticated identity.
"""
from dataclasses import dataclass
from math import pi,isfinite
import numpy as np
from . import coast,staged,service,decay
from .identify import Refusal,require


@dataclass(frozen=True)
class Request:
    revision:str
    topology:str
    context:coast.Context
    authority:service.Limits
    nominal_pairs:int|None
    primary:str
    other:str
    critical:bool=True

    def windows(self):
        require(self.topology=='three-pm',
            'This review needs three motor terminals and a permanent magnet rotor. Check the motor type.')
        require(type(self.revision) is str and bool(self.revision.strip()) and
                self.revision==self.context.label==self.authority.approved.case,
                'Check the motor, reader, power stage, wiring and calibration revision together.')
        require(all(type(x)is str and x.strip() for x in (self.primary,self.other)) and
                self.primary.strip()!=self.other.strip(),
                'Use a separate signal path for the independent check.')
        require(self.nominal_pairs is None or
                (type(self.nominal_pairs)is int and 1<=self.nominal_pairs<=64),
                'Check the number of magnet pairs. Leave it unknown if the motor label omits it.')
        require(self.critical is True,
            'This review requires an independent stop and reference. Changing a flag cannot waive them.')
        self.context.check()
        return staged.allocate(self.authority,.65)


@dataclass(frozen=True)
class Anchor:
    revision:str
    source:str
    direction:int
    sequence:int
    dt:float
    code:np.ndarray          # raw shaft counts normalized to 65536 per revolution
    lines:np.ndarray         # independently recorded U−V and V−W, V
    zero:np.ndarray
    valid:bool


def projection(req,m,r):
    """Estimate K and orientation separately on both signed terminal pairs."""
    require(r.valid is True and r.revision==req.revision and r.source==req.other and
            type(r.direction)is int and r.direction in (-1,1) and type(r.sequence)is int and
            0<=r.sequence<2**32 and isfinite(r.dt) and 0.<r.dt<=.002,
            'Use new marked turns on a separately checked terminal connection.')
    n=len(r.code)
    require(256<=n<=100000 and r.code.shape==(n,) and r.code.dtype.kind in 'iu' and
            r.code.min()>=0 and r.code.max()<65536 and r.lines.shape==(n,2) and
            r.zero.ndim==2 and r.zero.shape[1]==2 and len(r.zero)>=32 and
            all(np.isfinite(a).all() and np.abs(a).max()<req.context.max_voltage
                for a in (r.lines,r.zero)),
            'Independent voltage or angle data are missing, out of range or clipped.')
    theta=np.unwrap(r.code.astype(float)*(2*pi/65536.))
    travel=(theta[-1]-theta[0])/(2*pi)
    # The admission check is independent of an arctangent voltage fit and
    # explicitly rejects pulse trains aliased by the witness sampling rate.
    require(abs(travel-m.encoder_sign*r.direction)<=.005 and
            np.max(abs(np.diff(theta)))<=req.context.max_speed*r.dt+.025 and
            req.context.max_speed*r.dt*m.pairs<pi/2,
            'Check the full revolution, reading rate, direction mark and shaft mount.')
    baseline=r.zero.mean(axis=0)
    volt=r.lines-baseline
    noise=np.std(r.zero,axis=0)
    require(np.all(np.std(volt,axis=0)>np.maximum(.001,8*noise)),
            'The independent pickup saw too little voltage. Check range, gain and terminal continuity.')
    step=min(n//20,max(1,round(.005/r.dt)))
    ix=np.arange(n)
    left=np.maximum(0,ix-step)
    right=np.minimum(n-1,ix+step)
    speed=(theta[right]-theta[left])/((right-left)*r.dt)
    require(np.max(abs(speed))<=req.context.max_speed and
            (speed*r.direction*m.encoder_sign).min()>-1.,
            'The reference turn reversed or moved outside its approved speed range.')
    angle=m.axis(theta,speed)
    # e_UV=(2/sqrt(3))*K*w*cos(a+pi/6), e_VW=(2/sqrt(3))*K*w*sin(a).
    # Integrate over signed time in a single revolution, reject the DC term.
    z=np.trapezoid(volt*np.exp(-1j*angle)[:,None],dx=r.dt,axis=0)
    return z*r.direction*np.sqrt(3.)/(2*pi)*np.array([np.exp(-1j*pi/6),1j])


def orient(req,turns):
    req.windows()
    require(len(turns)==6 and all(type(t.sequence)is int and 0<=t.sequence<2**32 for t in turns)
            and sorted(t.sign for t in turns[4:])==[-1,1],
            'Reserve two separate signed turns after four identification turns.')
    fit=coast.review(turns[:4],turns[4:],req.context,'detail')
    why=fit.warning(req.context)
    require(not why,why)
    m=fit.model
    require(req.nominal_pairs is None or req.nominal_pairs==m.pairs,
            'The observed pole count disagrees with the selected motor. Check label, mark and gear ratio.')
    return m


def anchors(req,m,records):
    require(len(records)==2 and {a.direction for a in records}=={-1,1} and
            records[0].sequence!=records[1].sequence,
            'Supply two fresh reference turns, one in each direction.')
    return np.array([projection(req,m,r) for r in records])/m.K


def confirm(values):
    require(values.shape==(2,2) and np.isfinite(values).all() and
            np.max(abs(np.angle(values)))<np.deg2rad(4.),
            'The generated voltage points the wrong way. Check U, V, W, terminal order and polarity.')
    require(np.max(abs(abs(values)-1.))<.04,
            'The independent voltage scale disagrees. Check reference, range and calibration.')


@dataclass(frozen=True)
class First:
    revision:str
    sequence:int
    width:float
    current:np.ndarray
    code:float
    stopped:bool


def early(req,index,r):
    _,probe=req.windows()
    require(r.stopped is False,'Independent stop observed. Keep power inhibited and inspect the winding.')
    require(type(index)is int and type(r.sequence)is int and 0<=index<len(probe.widths)
            and index==r.sequence and r.revision==req.revision and
            abs(r.width-probe.widths[index])<.01e-9,
            'A pulse record is missing or out of order. Check the test clock and assembly identity.')
    why=staged.review(req.authority,r.width,r.current,r.code)
    require(not why,why)


@dataclass(frozen=True)
class Reference:
    revision:str
    source:str
    current:np.ndarray       # independent, signed phase samples in the decay record
    bus:np.ndarray           # independent bus level at each retained reading
    good:bool


def compare(req,record,ref,group=8):
    require(type(group)is int and group in (1,8),'Unknown current comparison method.')
    y=record.amp[:,:,:,:4,:].mean(axis=3)
    require(ref.revision==req.revision and ref.source==req.other and ref.good is True and
            ref.current.shape==y.shape and ref.bus.shape==record.bus.shape and
            np.isfinite(ref.current).all() and np.isfinite(ref.bus).all() and
            np.all(ref.bus>1.) and np.max(ref.bus)<=req.authority.approved.bus_ceiling,
            'An independent current or voltage reading is incomplete. Check the station and motor identity.')
    require(np.max(abs(record.bus/ref.bus-1.))<.03,
            'The independent supply reading disagrees. Check voltage scaling and reference return.')
    # One zero average cannot prove the scale at load. Compare amplitudes,
    # signs and direction across all six winding combinations per channel.
    for i in range(3):
        a=ref.current[...,i]
        b=y[...,i]
        signal=np.sqrt(np.mean(a*a))
        # A coherent error must persist across the repeated-pulse average.
        # Retain a separate check on the worst individual residual.
        width=min(group,a.shape[-1])
        d=(a-b).reshape(-1,width)
        require(signal>req.authority.approved.current_ceiling*.025 and
                np.sqrt(np.mean(d.mean(axis=1)**2))<signal*.04 and np.max(abs(d))<signal*.32,
                'A current channel failed the independent scale check. Inspect its polarity and calibration.')


def estimate(req,prefix,record):
    plan,probe=req.windows()
    for k,r in enumerate(prefix):early(req,k,r)
    require(len(prefix)==len(probe.widths),'The initial current checks are incomplete.')
    require(record is not None,'The independent stop interrupted the winding test. Inspect wiring and limits.')
    a=req.authority
    e=a.approved
    record.validate(e)
    require(np.array_equal(plan.lengths,record.width_s) and
            np.array_equal(plan.samples.mean(axis=1),record.group_s) and
            record.bus.shape[2]==plan.repeats and record.gap_s==a.gap_s and
            record.energy_J>=plan.energy+probe.extra_energy-1.e-12 and
            record.duration_s>=plan.duration+probe.extra_time-1.e-12 and record.falling_s is not None,
            'The winding record is from a different test. Check pulse timing, repetition and full budget.')
    z=decay.infer(record,e,'timed',block=8)
    why=z.diagnostic()
    require(not why,why)
    require(np.linalg.eigvalsh(z.L)[0]>=a.min_L,
            'The winding disagrees with the minimum inductance used for protection. Review the motor model.')
    return z


@dataclass(frozen=True)
class Session:
    turns:tuple
    anchor:tuple
    first:tuple
    bank:decay.Record|None
    witness:Reference|None


@dataclass(frozen=True)
class Draft:
    revision:str
    winding:decay.Model
    rotor:coast.Map
    kp:float                  # V/A candidate
    ki:float                  # V/(A s) candidate
    bandwidth:float
    @property
    def can_enable(self):return False


def gains(req,rotor,model,hz=1100.):
    require(type(hz)in (int,float) and 100<=hz<=3150.,
            'Review the requested current response against the sensor and update delay.')
    L=float(np.linalg.eigvalsh(model.L).min())
    R=float(np.trace(model.R)/2.)
    return Draft(req.revision,model,rotor,2*pi*hz*L,2*pi*hz*R,hz)


def review(req,session,hz=1100.):
    """The only full admission path. Return an offline draft or a reason."""
    try:
        m=orient(req,session.turns)
        confirm(anchors(req,m,session.anchor))
        z=estimate(req,session.first,session.bank)
        require(session.witness is not None,'Missing independent voltage and phase-current records.')
        compare(req,session.bank,session.witness)
        return gains(req,m,z,hz)
    except Refusal:raise
    except (ValueError,TypeError,AttributeError,OverflowError,IndexError,ArithmeticError)as err:
        raise Refusal('Invalid profile or recording. Check units, finite values, channel shapes and sequence.')from err
