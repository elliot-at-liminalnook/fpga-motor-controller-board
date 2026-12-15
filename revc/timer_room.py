"""Check the high-resolution timer count range for each simulated subdivision."""
from fractions import Fraction as F
import argparse
import json
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import save,rounded,tab

# RM0440 rev 9 pp. 889–893 and 918. For 60 kHz center-aligned
# PWM, the 16-bit register holds a half-period in up/down mode.
LIMITS=((96,65503),(48,65519),(24,65527),(12,65531),(6,65533),(3,65533))


def candidate(division,freq=60000):
    need(type(division)==int and division in (1,2,4,8,16,32) and
         type(freq)==int and freq>0,'Timer rate')
    p=5-(division.bit_length()-1)
    lo,hi=LIMITS[p]
    raw=F(168000000*division,2*freq)
    count=round(raw)
    edge=round(count*F(8,100))
    # Preserve both the text and the more restrictive hexadecimal
    # examples on p. 918. Use six clocks for the proposed check.
    bottom_margin=edge-lo
    near_crest=edge-6*division
    ok=raw.denominator==1 and lo<=count<=hi and min(bottom_margin,near_crest)>=0
    return rounded(dict(kHz=freq/1000.,division=division,prescale_code=p,limit_low=lo,limit_high=hi,
        half_count=count,integer=int(raw.denominator==1),nearest_half_pulse=edge,
        low_margin=bottom_margin,crest_margin=near_crest,range_ok=int(ok),
        resolution_ns=1.e9/168.e6/division,full_step_mV=48000./float(raw),
        magnetic_step_mA=48000./float(raw)*50./16.))


def verify(record=False):
    prior=json.loads((EVIDENCE/'subpulse.json').read_text())
    need(prior['table']==digest(EVIDENCE/'subpulse.csv'),'Check pulse scan')
    results=[candidate(d,f) for f in (20000,60000,100000) for d in (1,2,4,8,16,32)]
    need(all(x['range_ok'] for x in results if x['kHz']==60.),'Counter limits')
    info=dict(calculation=digest(HERE/'timer_room.py'),reference=digest(EVIDENCE/'subpulse.json'),
        data=data_hash(tab(results).encode()))
    save(EVIDENCE/'timer-room.csv',tab(results),record)
    save(EVIDENCE/'timer-room.json',canonical(info),record)
    print(tab(results[6:12]))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
