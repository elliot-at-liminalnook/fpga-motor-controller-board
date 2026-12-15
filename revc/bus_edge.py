"""Sensitivity of CAN FD edge sampling to transceiver timing, at 5 Mbps only."""
import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil
from . import network_clock as clock
from .held import HERE,EVIDENCE,canonical,data_hash,digest,need
from .baseline import rounded,save,tab


@dataclass(frozen=True)
class Phy:
    code:str
    v_abs:int
    loop_falling:int
    loop_rising:int
    rx_low:int
    rx_high:int
    bus_low:int
    bus_high:int
    symmetry_min:int
    symmetry_max:int
    pdf:str


# VIO 3.3 V. Times in ns. TI SLLSFJ3D pp 8-9 and SLLSES9D p 12.
SAMPLES=(
    Phy('TCAN1044AVDRQ1',58,210,210,130,210,160,205,-40,10,
        '772463ba2db13b7d56722516300abe846c982aeb315b8e3726e60df13de306e1'),
    Phy('TCAN1042HGVDRQ1',70,160,175,120,220,155,210,-45,15,
        '594092614f8a40eeb6db6eb965c2d02549d55746a491ec6e9ba462d0ef8da463')
)


def model(device,frequency,tap,offset):
    """Relative to a dominant edge, shorten/lengthen one recessive bit.

    The secondary (transmitter) counter rounds the fall delay down. The
    remote device can have a different delay, so there use bus width +
    a different receiver's symmetry, plus one clock in either direction.
    This is only a screen for the vendor's isolated bit test pattern.
    """
    q=F(1000,frequency)
    period=200
    ticks=frequency//5
    need(frequency in (30,40) and 0<tap<ticks and 0<offset<ticks,'Clock selection')
    sampling=tap*q
    observed=offset*q
    # A short recessive bit implies that its start is late.
    left=observed-q-(period-device.rx_low)
    right=period-observed-(device.rx_high-period)
    # One mtq at either edge plus relative drift over 10 data bits.
    drift=F(200,1000000)*period*10
    remote_low=device.bus_low+device.symmetry_min
    remote_high=device.bus_high+device.symmetry_max
    before=sampling-q-drift-(period-remote_low)
    after=period-sampling-q-drift-(remote_high-period)
    largest=ceil(device.loop_falling/q)+offset
    need(largest<6*ticks and largest<=127,'Delay counter overflow')
    return rounded(dict(part=device.code,MHz=frequency,sample=str(F(tap,ticks)),tdco=offset,
       tick_ns=float(q),sample_ns=float(sampling),offset_ns=float(observed),
       raw_echo_ns=float(sampling-max(device.loop_falling,device.loop_rising)),
       sum_ticks=largest,local_early_ns=float(left),local_late_ns=float(right),
       echo_margin_ns=float(min(left,right)),remote_min_ns=remote_low,remote_max_ns=remote_high,
       remote_early_ns=float(before),remote_late_ns=float(after),
       remote_margin_ns=float(min(before,after)),static60V_headroom_V=device.v_abs-60))


def scan():
    for p in SAMPLES:
        for clock_mhz in (30,40):
            taps=sorted({1+before for div,before,after,sample in clock.points(clock_mhz,5)
                         if div==1 and any(x[-1]==sample for x in clock.points(clock_mhz,1))})
            for sample in taps:
                for offset in range(1,clock_mhz//5):
                    yield model(p,clock_mhz,sample,offset)


def recommended(rows,p,hz):
    allowed=[x for x in rows if x['part']==p.code and x['MHz']==hz and
             x['sample']==clock.same_point(hz,5)['sample']]
    return max(allowed,key=lambda r:r['echo_margin_ns'])


def verify(record=False):
    rows=list(scan())
    best=[recommended(rows,p,hz) for p in SAMPLES for hz in (30,40)]
    need(len(rows)==38,'Candidate count')
    need(all(r['echo_margin_ns']>0>r['raw_echo_ns'] and r['remote_margin_ns']>0 for r in best),
         'Sampling conditions')
    report=dict(chosen_for_study=best,table=data_hash(tab(rows).encode()),
                sources={f:digest(HERE/f) for f in ('bus_edge.py','network_clock.py')},
                documents={p.code:p.pdf for p in SAMPLES})
    save(EVIDENCE/'bus-edge.csv',tab(rows),record)
    save(EVIDENCE/'bus-edge.json',canonical(report),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
