"""Offline controller planning. Standard library only. No driver, transport or enable.

A Model describes external claims. A Request describes a job and the proposed
installation. Nothing returned by review() constitutes permission to operate.
"""
from dataclasses import asdict, dataclass
import json
import math

HOLD='Research only. No power, setup pulses, programming, build or purchase approval.'
PORTS={'three':'three half bridges','stepper':'two full bridges',
       'brushed':'one full bridge','network':'data link only'}
PORT_TEXT={
    'three':'Three motor terminals. Match the bridge, phase convention and angle reader.',
    'stepper':'Four winding leads. A second full bridge and two regulated coil currents are essential.',
    'brushed':'Two motor leads. Match armature sensing and interruption to the low-voltage bridge.',
    'network':'Use the enclosed drive through its supported data link. Keep raw switching outputs disconnected.'}
SENSORS={
    'shaft':'Motor angle and speed at the shaft',
    'witness':'Independent motion check on another signal path',
    'output':'Position at the moving joint, beyond play and compliance',
    'moment':'Calibrated output torque transducer after the transmission',
    'normal':'Calibrated force perpendicular to the pad',
    'shear':'Calibrated force along the pad',
    'relative':'Motion of the object relative to the pad',
    'inertial':'Timed rotation rate and acceleration of the body',
    'stroke':'Independent load travel or compression measurement',
}
COMMON=('Record installation, limits and startup checks separately. Require manual restart.',
    'Check current, voltage, temperature, available energy and an independent electrical stop.',
    'Time every reading. A missing clock, missed deadline or veto cannot be repaired by the next packet.',
    'Keep the local event record through a fault. Limit its data rate separately.')
LOSSES={
    'release':'End local authority by the deadline. Control stored energy and residual motion.',
    'transfer':'Request independent support immediately. Any powered hold is bounded by the existing grant.',
    'balance':'Only the preinstalled balance law may continue until expiry. Provide separate fall protection.',
    'reject':'Refuse motion control over an unverified link. Verify the vendor timeout and energy path.'}


@dataclass(frozen=True)
class Behavior:
    name:str
    physical:str
    extra:tuple[str,...]
    local:str
    host:str
    evidence:str
    supported_load:bool=False


TASKS={
 'effort':Behavior('Estimate motor torque','Motor current and angle',(),
           'Regulate winding current. Estimate electromagnetic torque only with a checked scale.',
           'Supply signed requests and current, work and time limits.','FIELD'),
 'speed':Behavior('Spin at a commanded speed','Shaft speed',(),
           'Apply a bounded speed correction and stop on disagreement.',
           'Plan speed, braking energy and the allowed stopping distance.','OVERRUN'),
 'track':Behavior('Follow a joint path','Output angle',('output',),
           'Track a short timed segment. Bound acceleration and damping.',
           'Prepare a feasible path and report if meeting its deadline requires clipping.','RETIME'),
 'spring':Behavior('Yield like a spring','Angle and rate at the output',('output',),
           'Turn displacement into a bounded torque request. Retain a damping term.',
           'Choose stiffness, reference position, approach speed and positive work budget.','CONTACT'),
 'moment':Behavior('Control measured joint torque','Measured output torque',('output','moment'),
           'Close the outer loop on the transducer. Bound the inner current request.',
           'Specify desired effort, range, bandwidth and calibration.','DELIVERED'),
 'touch':Behavior('Press gently','Measured pad force',('output','normal'),
           'Limit approach, regulate pressure and withdraw on unexpected contact.',
           'Set the force and travel envelope. Require an independent empty reference.','PORT-HAND'),
 'carry':Behavior('Carry and detect slip','Normal force, shear and relative movement',
           ('output','normal','shear','relative'),
           'Check traction locally. Limit extra grip and stop attempts when the budget expires.',
           'Allocate grip across fingers and define a way to contain a dropped object.','GRIP',True),
 'balance':Behavior('Balance a wheel','Wheel motion, body angle and angular rate',('inertial',),
           'Keep a fixed local balance law. Detect inconsistent motion and time.',
           'Plan motion, renew the bounded law and provide an independent catch.','OBSERVER',True),
 'land':Behavior('Absorb a landing','Body motion and load travel',('inertial','stroke'),
           'Limit compression and compare the load sensor with raw shaft progress.',
           'Share power grants, plan contact and ensure support through loss of power.','ARREST',True),
}


def check(ok,message):
    if not ok:raise ValueError(message)


def label(x):
    return type(x)is str and 0<len(x)<=120 and x.isprintable() and x==x.strip()


def positive(v):
    return type(v) in (int,float) and 0<v<=1e12 and math.isfinite(v)


@dataclass(frozen=True)
class Model:
    name:str
    drive:str
    # Use only positively identified three-phase sinusoidal peak conventions.
    # Catalog data describe one scenario and never populate safe operating limits.
    phase:bool=False
    pairs:int|None=None
    Nm_A:float|None=None
    R_mohm:float|None=None
    L_uH:float|None=None
    peak_3s_A:float|None=None
    rated_rpm:float|None=None
    note:str=''

    def validate(self):
        check(label(self.name) and type(self.drive)is str and self.drive in PORTS,
              'Provide an exact model and supported motor type.')
        check(type(self.phase)is bool and (self.drive=='three' or not self.phase),
              'Only use the phase conversion on a three-terminal synchronous motor.')
        check(self.pairs is None or type(self.pairs)is int and 1<=self.pairs<=1000,
              'Count magnet pairs rather than individual poles.')
        fields=(self.Nm_A,self.R_mohm,self.L_uH,self.peak_3s_A)
        check(all(x is None or self.phase and positive(x) and x>=1e-12 for x in fields),
              'Supply positive, per-phase values in the declared peak convention or omit them.')
        check(self.rated_rpm is None or positive(self.rated_rpm),'Check the rated shaft speed in rpm.')
        check(self.note=='' or label(self.note),'Check the catalog note.')


@dataclass(frozen=True)
class Duty:
    Nm:float             # nonnegative joint demand in the motoring quadrant
    rad_s:float          # nonnegative joint speed
    ratio:float          # motor turns per output turn
    efficiency:float     # shaft to output
    bus_V:float          # assumed available DC voltage, not a supply setting
    def validate(self):
        check(positive(self.Nm) and (positive(self.rad_s) or
                type(self.rad_s)in (float,int) and self.rad_s==0),
              'Use positive output torque and a nonnegative motoring speed in radians per second.')
        check(positive(self.ratio) and .01<=self.ratio<=1.e4 and
             positive(self.efficiency) and .001<=self.efficiency<=1 and
             positive(self.bus_V) and self.bus_V<=1e4,
             'Check reduction, efficiency as a fraction and available voltage.')


def demand(model,duty):
    """Optimistic steady motoring calculation, no flux weakening or reluctance torque."""
    model.validate()
    duty.validate()
    if not model.phase or not model.Nm_A:return {}
    omega=duty.rad_s*duty.ratio
    amps=duty.Nm/(model.Nm_A*duty.ratio*duty.efficiency)
    check(math.isfinite(amps) and amps>0,'Unrepresentable current. Check the torque units.')
    out=dict(peak_phase_A=amps,shaft_rpm=omega*30/math.pi,
             joint_W=duty.Nm*duty.rad_s,shaft_W=omega*model.Nm_A*amps)
    if model.pairs is not None:out.update(electrical_Hz=model.pairs*omega/(2*math.pi))
    if model.R_mohm is not None:
        resistance=model.R_mohm/1000
        out.update(winding_W=1.5*resistance*amps*amps)
        if model.pairs is not None and model.L_uH is not None:
            vq=resistance*amps+2*omega*model.Nm_A/3
            vd=-model.L_uH*1.e-6*model.pairs*omega*amps
            out.update(ideal_dc_V=math.sqrt(3)*math.hypot(vq,vd))
    check(all(math.isfinite(x)for x in out.values()),'Unrepresentable power. Check the units.')
    return out


@dataclass(frozen=True)
class Request:
    task:str
    sensors:tuple[str,...]=()
    support:bool=False
    carries_load:bool=False
    unloaded_reference:bool=False
    veto:bool=False
    clock:bool=False
    loss:str='auto'
    port:str='auto'
    duty:Duty|None=None
    readers:tuple[str,str]|None=None


def review(model,request):
    """Return ordered gaps, independent of example mechanics or a specific test rig."""
    model.validate()
    r=request
    check(type(r.task)is str and r.task in TASKS and r.loss in ('auto',*LOSSES) and r.port in ('auto',*PORTS),
          'Unknown job, response or output type. Review the current interface options.')
    check(all(type(v)is bool for v in (r.support,r.carries_load,r.unloaded_reference,r.veto,r.clock)),
          'Each declared assumption must be explicitly true or false.')
    check(isinstance(r.sensors,tuple) and all(type(s)is str and s in SENSORS for s in r.sensors)
          and len(set(r.sensors))==len(r.sensors),'Choose known, distinct measurement roles.')
    if r.duty is not None:
        check(type(r.duty)is Duty,'Provide all five demand fields together.')
        r.duty.validate()
    job=TASKS[r.task]
    needed=('shaft','witness',*job.extra)
    problems={}
    def issue(code,message):problems.setdefault(code,message)
    if r.port not in ('auto',model.drive):
        issue('port','The proposed output does not match this motor. '+PORT_TEXT[model.drive])
    loaded=job.supported_load or r.carries_load
    network=model.drive=='network'
    chosen='reject' if network else 'balance' if r.task=='balance' else 'transfer' if loaded else 'release'
    loss=chosen if r.loss=='auto' else r.loss
    if loss!=chosen:issue('loss','This response lacks evidence for the selected job. '+LOSSES[chosen])
    if r.readers is not None:
        check(type(r.readers)is tuple and len(r.readers)==2 and all(label(s)for s in r.readers),
              'Name the shaft reader and the independent witness.')
        if r.readers[0].casefold()==r.readers[1].casefold():
            issue('shared','Two names for the same reading cannot reveal a common failure.')
    elif 'witness'in r.sensors:
        issue('paths','Identify each motion reader separately. Verify mechanical and electrical independence.')
    if network:
        issue('sealed','Verify the external command and telemetry interface. Internal winding control is unavailable.')
    elif model.drive=='stepper':
        issue('stepper','Two regulated windings need separate feedback, pullout and missed-step tests.')
    elif model.drive=='brushed':
        issue('brush','Obtain running resistance, minimum inductance, heating and a separate current trip. Stall is not a rating.')
    else:
        if not model.phase or not all((model.Nm_A,model.R_mohm,model.L_uH,model.pairs)):
            issue('winding','Verify the current convention, phase constants, pole count and loaded inductance.')
        if not model.peak_3s_A:
            issue('rating','A three-second peak comparison needs a documented phase peak, duration and cooling.')
    for role in needed:
        if role not in r.sensors:issue(role,SENSORS[role]+'.')
    if 'normal'in needed and not r.unloaded_reference:
        issue('zero','Establish the empty state independently. A quiet loaded pad can look empty.')
    if not r.veto:issue('veto','Provide an independent electrical stop and manual restart check.')
    if not r.clock:issue('clock','Verify the capture clock independently before using timed observations.')
    if loaded and not r.support:
        issue('support','Identify a separate way to support the load through a power failure and until rest.')
    values=demand(model,r.duty)if r.duty else {}
    if r.duty:
        if not values:issue('no_scale','No defensible conversion from this output request to peak phase amperes.')
        elif 'ideal_dc_V'not in values:issue('no_voltage','Check the missing phase or speed data before estimating voltage.')
        if values and model.peak_3s_A and values['peak_phase_A']>model.peak_3s_A:
            issue('current','Even the idealized demand exceeds the listed three-second phase peak.')
        if values.get('ideal_dc_V',0)>r.duty.bus_V:
            issue('voltage','The modeled sinusoidal motion exceeds the available voltage, even with ideal switching.')
        if model.rated_rpm and values.get('shaft_rpm',0)>model.rated_rpm:
            issue('speed','The requested speed exceeds the catalog rated point. Confirm the separate speed limit.')
    return dict(model=model.name,job=r.task,quantity=job.physical,port=PORTS[model.drive],
        interface=PORT_TEXT[model.drive],required=needed,proposed=asdict(r),loss=chosen if loss==chosen else None,
        response=LOSSES[chosen] if loss==chosen else 'Refuse this combination. No response selected.',
        work=job.local if not network else 'Only the enclosed drive may switch this motor.',
        host=job.host,issues=problems,comparison=values,evidence=job.evidence,
        state='unresolved' if problems else 'ready for offline comparison only',
        holds=COMMON,permission=None,scope=HOLD,detail=model.note)


def read_custom(source):
    """Read a strict UTF-8 JSON object. Never silently absorb a conflicting property."""
    def pairs(items):
        out={}
        for key,value in items:
            check(key not in out,'Duplicate motor field. Resolve both versions first.')
            out[key]=value
        return out
    check(0<len(source)<=4096,'Supply one small motor description.')
    try:
        data=json.loads(source,object_pairs_hook=pairs)
        check(isinstance(data,dict) and all(type(v) in (str,bool,int,float,type(None))
               for v in data.values()),'Use a flat motor description.')
        result=Model(**data)
        result.validate()
        return result
    except (TypeError,RecursionError)as exc:
        raise ValueError('Check motor names, units and supported fields.')from exc
