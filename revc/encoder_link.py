"""Compare wire time, receiver margin, sensor accuracy and angle freshness."""
import argparse
import math
import json
from dataclasses import dataclass
from fractions import Fraction as F
from . import readhead,gate_result as gr,guarded as g
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,tab,save

CLOCKS=((168,128),(168,64),(168,32),(160,64),(160,32))
LENGTHS=(.2,1.,2.,5.,10.)


@dataclass(frozen=True)
class Path:
    peripheral:int
    division:int
    cable:float

    def properties(self):
        need((self.peripheral,self.division) in CLOCKS and 0<=self.cable<=20,'Outside clock study')
        frequency=F(self.peripheral,self.division)
        period=1000/frequency
        transfer=48/frequency
        # Assume the clock-to-data delay given by the head and the typical
        # wire round trip. Only the line interface and SPI setup use limits.
        line=170.+14.*self.cable
        late=line+20.+40.
        margin=float(period)-late-4.
        # Nominal hold screen even with no interface delay. Neither a
        # minimum readhead delay nor cable tolerances are supplied.
        hold=line-4.
        cycle=50.-float(transfer)-13.5
        within=F(2,5)<=frequency<=5
        compensate=self.cable>1. and frequency>F(5,2)
        if not within:status='clock out of range'
        elif cycle<0:status='not ready by next command'
        elif margin<0:status='late signal'
        elif compensate:status='delay compensation required'
        else:status='timing candidate'
        return rounded(dict(bus_MHz=self.peripheral,divide=self.division,rate_MHz=float(frequency),
          metres=self.cable,clock_ns=float(period),after_sensor_ns=line,interface_limit_ns=60.,
          arrival_ns=late,next_rise_setup_ns=margin,next_rise_hold_est_ns=hold,
          next_fall_setup_ns=.5*float(period)-late-4.,transfer_us=float(transfer),ready_slack_us=cycle,
          special_clock=int(self.peripheral!=168),compensate=int(compensate),status=status))


def deadline(signals,groups,division):
    stimuli=[z for z in signals if z['samples']==groups]
    need(stimuli and groups in (6,7) and division in (32,64,128),'Timing case')
    # Reserve both maximum observed costs even if they did not occur
    # together. Keep the paired minima for comparison.
    check=max(z['max_checked'] for z in stimuli)
    control=max(z['max_current'] for z in stimuli)
    t=g.Trial('timing',n=groups).run
    frame=dict(g_busy=check,c_busy=control)
    transfer=48*division
    paired=min(z['margin_'+str(division)] for z in stimuli)
    reserve=g.deadline(t,frame,F(transfer,168))
    need(reserve<=paired,'Worst-case comparison')
    sample=4200-t.shift-round(t.lag*.168)
    # The receiver can run alongside current acquisition. Moving the
    # angle request later reduces the gap before the output deadline.
    available=8400-g.service.RESERVED-control-check-g.service.COST_START-sample-transfer
    return rounded(dict(samples=groups,divide=division,frame_clocks=8400,
        readout_at_clocks=sample,transfer_clocks=transfer,decoder_clocks=check,control_clocks=control,
        paired_clocks=paired,conservative_clocks=reserve,extra_wait_clocks=available,
        wait_us=available/168.,data_us=transfer/168.,clock_range=int(division!=32)))


HEADS=(('RLS calibrated typical',18,.023,10000.),
       ('RLS uncalibrated typical',18,.070,10000.),
       ('MT6835 serial calibrated typical',21,.070,None),
       ('MT6835 serial factory maximum',21,1.,None),
       ('MT6835 incremental calibrated typical',16,.070,7500.))


def accuracy(name,bits,installed,max_rpm,velocity,age):
    need(bits in (16,18,21) and velocity>=0 and age>=0 and installed>=0,'Angle assumption')
    rotor=velocity*8.
    rpm=rotor*60./math.tau
    count=7.*65536./360.
    lag=math.degrees(rotor*age*1.e-6)
    quant=180./(2**bits)
    # Compare the sensor with a raw 12-bit reference. This assumes an
    # otherwise perfect second reading and conservatively adds half a
    # primary code even if it contributed to installed accuracy.
    reference=180./4096.
    error_counts=count*(installed+quant+lag+reference)+.5
    return rounded(dict(source=name,bits=bits,velocity=velocity,rpm=rpm,lag_us=age,
        installed_deg=installed,lag_deg=lag,half_step_deg=quant,
        reference_half_step_deg=reference,coarse_delta=error_counts,room_at_256=256.-error_counts,
        specified_rpm=max_rpm or '',within_rate=int(rpm<=max_rpm) if max_rpm else '',
        incremental_MHz=rpm/60.*16384./1.e6 if bits==16 else ''))


def verify(record=False):
    base=json.loads((EVIDENCE/'readhead.json').read_text())
    need(base['samples']==digest(EVIDENCE/'readhead.csv'),'Mismatched receiver')
    trials=gr.read('readhead')
    links=[Path(bus,d,l).properties() for bus,d in CLOCKS for l in LENGTHS]
    targets=[deadline(trials,n,d) for n in (6,7) for d in (32,64,128)]
    speeds=[accuracy(*x,v,a) for x in HEADS for v in (0.,.4,6.,12.,24.,50.,100.,150.) for a in (0.,5.,10.)]
    reports={'encoder-link':links,'encoder-timing':targets,'angle-rates':speeds}
    need(len(trials)==105 and len(links)==25 and len(speeds)==120,'Scope')
    info=dict(calculation=digest(HERE/'encoder_link.py'),controller=digest(EVIDENCE/'readhead.json'),
        clock=digest(HERE/'guarded.py'),reservation=digest(HERE/'service.py'),
        tables={file:data_hash(tab(data).encode()) for file,data in reports.items()})
    for key,rows in reports.items():save(EVIDENCE/(key+'.csv'),tab(rows),record)
    save(EVIDENCE/'encoder-link.json',canonical(info),record)
    for z in targets:print(z)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
