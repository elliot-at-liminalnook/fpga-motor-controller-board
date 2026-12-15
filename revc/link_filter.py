"""Bound capacitor and source pulse heating with finite line impedance."""
import argparse
from dataclasses import dataclass, asdict
from itertools import product
import math
import numpy as np
import scipy
from scipy.linalg import expm

from . import bus_pulses as bp, reservoir, gate_result
from .held import HERE, EVIDENCE, digest, data_hash, canonical, need
from .baseline import rounded, tab, save


@dataclass(frozen=True)
class Network:
    feed_nH:float
    feed_mohm:float
    bank_uF:float
    bank_mohm:float
    bank_nH:float

    def __post_init__(self):
        need(min(asdict(self).values())>0.,'Passive two-branch example')

    def paths(self, frequency):
        w = 2j*np.pi*frequency
        line = self.feed_mohm*.001+w*self.feed_nH*1.e-9
        can = self.bank_mohm*.001+w*self.bank_nH*1.e-9+1./(w*self.bank_uF*1.e-6)
        return line, can

    def share(self, frequency):
        line, can = self.paths(frequency)
        return line/(line+can), can/(line+can)

    @property
    def resonance(self):
        return 1./(math.tau*math.sqrt(self.bank_uF*1.e-6*(self.feed_nH+self.bank_nH)*1.e-9))


class Spectrum:
    """Double-sided mean square of a centered pulse at each harmonic."""
    def __init__(self, point, n=720, last=256):
        self.p = point
        i, d = bp.command(point,n)
        self.count = n
        self.current, self.widths = i,d
        avg, variance, _ = bp.constant(i,d)
        self.dc = float(avg.mean())
        self.energy = float(variance.mean())
        index = np.arange(1,last+1)
        self.f = point.hz*index
        a = math.pi*index
        # The pulse is centered on time zero. A common shift of half a
        # period changes the sign on odd harmonics but never their energy.
        self.coef = sum(i[:,j,None]*np.sin(d[:,j,None]*a) for j in range(3))/a
        self.density = 2.*np.mean(self.coef**2,axis=0)
        self.tail = self.energy-float(self.density.sum())
        need(self.tail>=-1.e-9, 'Harmonics exceed pulse energy')

    def evaluate(self, circuit):
        # Once both branches have positive reactance, each transfer
        # magnitude is below one. The entire unresolved tail bounds either.
        line,can = circuit.paths(self.f)
        need(can[-1].imag>=0. and line[-1].imag>=0.,'Tail starts below resonance')
        a,b = circuit.share(self.f)
        need(float(np.max(abs(a+b-1.)))<1.e-10,'Phasor sum')
        cap = float(np.dot(abs(a)**2, self.density))
        src = float(np.dot(abs(b)**2, self.density))
        # Average resistor loss provides an independent power check per bin.
        equiv = line*can/(line+can)
        observed = float(np.dot(equiv.real,self.density))
        need(abs(cap*circuit.bank_mohm*.001+src*circuit.feed_mohm*.001-observed)<1.e-10,
             'Network power imbalance')
        return dict(base_A=math.sqrt(self.energy),tail_A2=self.tail,
            bank_A=math.sqrt(cap),bank_upper_A=math.sqrt(cap+self.tail),
            feed_ac_A=math.sqrt(src),feed_ac_upper_A=math.sqrt(src+self.tail),
            total_feed_upper_A=math.sqrt(self.dc**2+src+self.tail),
            rms_factor=math.sqrt(1.+(src+self.tail)/self.dc**2) if self.dc!=0. else '',
            ac_loss_W=observed,resonance_kHz=circuit.resonance/1000.,
            transfer_60k=float(abs(a[0])),transfer_120k=float(abs(a[1])))


def transient(point, network, n=36):
    """Solve the switched linear circuit in time, independent of the harmonic sums."""
    d = network
    c, r, z = d.bank_uF*1.e-6, d.feed_mohm*.001, d.bank_mohm*.001
    ell = (d.feed_nH+d.bank_nH)*1.e-9
    h = d.bank_nH/(d.feed_nH+d.bank_nH)
    # x[0] = feed current minus h times load current and x[1] is the
    # dielectric voltage relative to the source. Both states are continuous.
    A = np.array([[-(r+z)/ell,-1./ell],[1./c,0.]])
    period = 1./point.hz
    repeat = np.eye(2)-expm(A*period)
    amps,duties=bp.command(point,n)
    results=[]
    # Evolve each interval by the matrix exponential. A quadratic
    # form captures the exact integral of squared state for the period.
    e = np.array([1.,0.])
    p = np.outer(e,e)
    for current,width in zip(amps,duties):
        # Build switch states independently using transitions on the time line.
        times=sorted({0.,1.,*(.5*(1.-width)),*(.5*(1.+width))})
        shift=np.zeros(2)
        states=[]
        for a,b in zip(times,times[1:]):
            dt=period*(b-a)
            if dt<1.e-18:continue
            drive=float(current[abs(a+b-1.)<width].sum())
            target=drive*np.array([1.-h,-r])
            mat=expm(A*dt)
            shift=target+mat@(shift-target)
            states.append((drive,target,mat,dt))
        x0=np.linalg.solve(repeat,shift)
        x=x0
        line,cap,dc=0.,0.,0.
        for load,target,mat,dt in states:
            # feed = load + e.T exp(A t) (x-target)
            # cap  =        e.T exp(A t) (x-target)
            initial=x-target
            integ=float(e@np.linalg.solve(A,(mat-np.eye(2))@initial))
            # A^T Q + Q A = Phi^T e e^T Phi - e e^T.
            # Solve for Q directly to avoid growing exponentials.
            K=np.kron(np.eye(2),A.T)+np.kron(A.T,np.eye(2))
            right=mat.T@p@mat-p
            gram=np.linalg.solve(K,right.ravel()).reshape(2,2)
            energy=float(initial@gram@initial)
            line+=load**2*dt+2*load*integ+energy
            cap+=energy
            dc+=load*dt+integ
            x=target+mat@initial
        need(float(np.max(abs(x-x0)))<1.e-8,'Initial condition')
        results.append((line/period,cap/period,dc/period))
    line,cap,dc=np.mean(results,axis=0)
    return math.sqrt(float(cap)),math.sqrt(max(0.,float(line-dc**2)))


def exercise():
    # Same installed bank count as the initial eight-cell comparison.
    # The measured impedance of each layout remains an unknown.
    banks=gate_result.read('reservoir')
    for motor,gear in bp.PROFILES:
        for voltage in (23.2,33.6):
            point=bp.job(motor,gear,voltage,'continuous',1)
            pulse=Spectrum(point)
            for key in ('FS','ZS','ZL'):
                part=reservoir.CANS[key]
                target,=[x for x in banks if (x['motor'],x['gear'],x['cells'],x['family'],x['condition'])==
                         (motor,gear,8.,key,'initial')]
                count=int(target['installed'])
                for feed,r,unit_esl,factor in product((2.,5.,10.,20.,50.,100.,250.,500.,1000.,2000.),
                                                       (1.,5.,20.),(5.,20.),(.5,1.)):
                    network=Network(feed,r,part.uF*count*part.factor,
                                    part.mohms*factor/count,unit_esl/count)
                    data=pulse.evaluate(network)
                    yield rounded(dict(motor=motor,ratio=gear,voltage=voltage,family=key,count=count,
                        **asdict(network),proxy_scale=factor,**data,
                        rating_A=part.current*count,over=int(data['bank_upper_A']>part.current*count)))


def cross(rows):
    tests=set()
    for k,gear in bp.PROFILES:
        same=[j for j,r in enumerate(rows) if r['motor']==k and r['ratio']==gear]
        for key in ('bank_upper_A','feed_ac_upper_A','rms_factor','transfer_60k'):
            tests.add(max(same,key=lambda j:rows[j][key]))
        for family in ('FS','ZS','ZL'):
            tests.add(next(j for j in same if rows[j]['family']==family and rows[j]['feed_nH']==500.
                      and rows[j]['feed_mohm']==5. and rows[j]['proxy_scale']==1.))
    for j in sorted(tests):
        r=rows[j]
        p=bp.job(r['motor'],r['ratio'],r['voltage'],'continuous',1)
        network=Network(**{k:r[k] for k in Network.__annotations__})
        cap,source=transient(p,network)
        a=Spectrum(p,n=36,last=128).evaluate(network)
        b=Spectrum(p,n=36,last=512).evaluate(network)
        for f in (a,b):
            need(f['bank_A']-1.e-7<=cap<=f['bank_upper_A']+1.e-7 and
                 f['feed_ac_A']-1.e-7<=source<=f['feed_ac_upper_A']+1.e-7,
                 'Time integration outside spectral bound')
        need(b['bank_A']>=a['bank_A']-1.e-8 and b['bank_upper_A']<=a['bank_upper_A']+1.e-8,
             'Refining the spectrum widened its bound')
        yield rounded(dict(index=j,bank_time_A=cap,feed_time_A=source,
            lower_128_A=a['bank_A'],upper_128_A=a['bank_upper_A'],
            lower_512_A=b['bank_A'],upper_512_A=b['bank_upper_A'],
            feed_low_A=b['feed_ac_A'],feed_high_A=b['feed_ac_upper_A']))


def verify(record=False):
    rows=list(exercise())
    tests=list(cross(rows))
    need(len(rows)==2880 and len(tests)>=16,'Network cases')
    doc=dict(sources={x:digest(HERE/x) for x in ('link_filter.py','bus_pulses.py','reservoir.py',
                        'evidence/reservoir.csv','reference/capacitors.csv')},
             numpy=np.__version__,scipy=scipy.__version__,tables=[data_hash(tab(t).encode()) for t in (rows,tests)])
    save(EVIDENCE/'link-filter.csv',tab(rows),record)
    save(EVIDENCE/'link-exact.csv',tab(tests),record)
    save(EVIDENCE/'link-filter.json',canonical(doc),record)
    print(len(rows),'impedance points',sum(x['over'] for x in rows),'over budget',len(tests),'cross-checks')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
