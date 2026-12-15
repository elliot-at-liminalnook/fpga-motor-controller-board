"""Independent small signal check of transfer inductance and a buffered RC."""
import argparse
import math
from . import spice
from .baseline import save,rounded,tab
from .held import HERE,WORK,EVIDENCE,digest,canonical,data_hash,need

# Triangle, from zero to +2 A, -2 A and then zero. Time in microseconds.
RAMPS=((1.,1.),(3.,-2.),(7.,2.),(9.,-1.))
TAU=1./(2.*math.pi*1.1)
# The drive resistor makes dI/dt continuous at a change in slope.
# With an ideal source directly in series, Xyce failed at 1 us.
DRIVER=.5
OUTPUT=['I(Lsense)','V(input)','V(clean)','V(observed)']


def ramp(dt,lag):
    # Unit A/us ramp through a low pass. For zero lag it is the input.
    if dt<=0.:return 0.
    return dt+lag*math.expm1(-dt/lag) if lag>0. else dt


def cascade(t,a,b):
    # Partial fractions for two distinct unity-DC-gain first-order poles.
    if a==0.:return ramp(t,b)
    if b==0.:return ramp(t,a)
    need(abs(a-b)>1.e-9,'Equal source pole')
    return (a*ramp(t,a)-b*ramp(t,b))/(a-b)


def receiver(t,zero,pole,source=0.):
    # Laplace expansion of (1+s L/R)/((1+s RC)(1+s amplifier_tau)).
    # This only covers isolated linear tests. Native tests also cover equal poles.
    need(zero>0. and pole>=0. and abs(pole-TAU)>1.e-6,'Pole separation')
    a=(zero-pole)/(TAU-pole)
    return sum(s*(a*cascade(t-d,pole,source)+(1.-a)*cascade(t-d,TAU,source)) for d,s in RAMPS)


def circuit(mohm,nH,pole):
    body=f"""Idrive 0 input PWL(0 0 1u 0 3u 2 7u -2 9u 0 30u 0)
Rdrive input 0 {DRIVER:.14g}
Lsense input pad {nH:.14g}n
Rsense pad 0 {mohm:.14g}m
Eprobe unit 0 input 0 {1000./mohm:.14g}
Rfilter unit clean 1k"""
    if pole:body+=f'\nCfilter clean 0 {pole:.14g}n'
    return body+f"""
Ebuffer ready 0 clean 0 1
Rlag ready observed 1k
Clag observed 0 {TAU:.14g}n"""


def case(mohm,nH,correction,ns,solver):
    zero=nH/mohm
    pole=zero*correction
    source=nH*1.e-3/(DRIVER+.001*mohm)
    fraction=DRIVER/(DRIVER+.001*mohm)
    deck=circuit(mohm,nH,pole)
    if not solver:deck+='\n.options trtol=1 chgtol=1e-18'
    raw,audit=spice.solve('kelvin',deck,OUTPUT,30.e-6,ns*1.e-9,solver,
                          initial=False,method='gear',reltol=4.e-10)
    largest=tracking=0.
    model=0.
    delta=0.
    peak=0.
    observed=0.
    for t,current,v,clean,y in raw:
        us=t*1.e6
        intended=sum(s*max(0.,us-d) for d,s in RAMPS)
        x=fraction*sum(s*ramp(us-d,source) for d,s in RAMPS)
        tracking=max(tracking,abs(current-intended))
        smooth=fraction*sum(s*cascade(us-d,TAU,source) for d,s in RAMPS)
        reference=fraction*receiver(us,zero,pole,source)
        largest=max(largest,abs(x-current))
        model=max(model,abs(y-reference))
        delta=max(delta,abs(y-smooth))
        peak=max(peak,abs(y))
        observed=max(observed,abs(v*1000./mohm))
    return rounded(dict(shunt_mohm=mohm,transfer_nH=nH,compensation=correction,
             pole_us=pole,driver_ohm=DRIVER,driver_ns=source*1e3,tracking_A=tracking,solver=audit['solver'],step_ns=ns,source_error_A=largest,
             solver_error_mA=model*1000.,extra_A=delta,peak_A=peak,
             raw_peak_A=observed)),audit


def cases():
    for m,l in ((.5,.1),(.5,.5),(.5,2.9),(1.,1.),(3.,4.9)):
        for ratio in (0.,.8,1.,1.2):
            for step in (10.,2.5):
                for xy in (False,True):
                    yield m,l,ratio,step,xy


def verify(record=False):
    rows=[]
    traces=[]
    for item in cases():
        r,proof=case(*item)
        traces.append(proof)
        rows.append(r)
    (WORK/'kelvin.csv').write_text(tab(rows))
    current=max(r['source_error_A'] for r in rows)
    worst=max(r['solver_error_mA'] for r in rows)
    residual=max(r['extra_A'] for r in rows if r['compensation']==1.)
    print('Buffered shunt',len(rows),'traces. Max source (A)',current,'vs solution (mA)',worst,
          'residual (A)',residual,flush=True)
    need(len(rows)==80 and current<1.e-6 and worst<.5 and residual<.0005,'Check shunt model accuracy')
    info=dict(decks=traces,tools=spice.validate()[0],recipe=digest(HERE/'kelvin.py'),
              driver=digest(HERE/'spice.py'),output=data_hash(tab(rows).encode()))
    save(EVIDENCE/'kelvin.csv',tab(rows),record)
    save(EVIDENCE/'kelvin.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
