"""How many stock drives fit on CAN at 1 kHz, and what timing skew does to a robot.

python3 -B -m independent.commercial.studies.fleet.fleet [--record]
"""
import argparse, json, math
from pathlib import Path
from .frames import moteus_payloads, time_us, dlc
OUT=Path(__file__).with_name('fleet.json')

def cycle(axes,cmd,rep,turn_us,retries=0,overlap=True,**k):
    """Worst-case stuffed cycle on one bus, µs. turn_us: frame end to reply start.

    overlap=True: host queues all commands; replies arbitrate for the idle bus, so only
    ONE turnaround is exposed (pi3hat-style). False: strict ask-and-wait per axis.
    """
    c,r=time_us(cmd,**k),time_us(rep,**k)
    err=retries*(max(c,r)+23.)                       # 6+8 error bits, 3 gap, 6 echo at 1 Mb/s
    return axes*(c+r)+err+(turn_us if overlap else axes*turn_us)

def capacity(limit_us,**k):
    n=0
    while cycle(n+1,**k)<=limit_us: n+=1
    return n

def tip_error_mm(skew_us,speed_rad_s,reach_m): return skew_us*1e-6*speed_rad_s*reach_m*1e3

def report():
    pay=moteus_payloads(); rows=[]
    sets=[('moteus float32',pay['float32']['command'],pay['float32']['reply'],{}),
          ('moteus int16',pay['int16']['command'],pay['int16']['reply'],{}),
          ('Rev E contract 48+48 bytes',48,48,{}),
          ('VESC classic 1 Mb/s, 4-byte command + one 8-byte status',4,8,dict(fd=False)),
          ('Same at 500 kb/s',4,8,dict(fd=False,nominal=5e5))]
    for name,c,r,k in sets:
        for turn in (30.,100.):
            for retry in (0,1):
                rows.append(dict(traffic=name,command_B=c,reply_B=r,turn_us=turn,retries=retry,
                    pair_us=round(time_us(c,**k)+time_us(r,**k),2),
                    axes_per_bus_1kHz=capacity(1000.,cmd=c,rep=r,turn_us=turn,retries=retry,**k),
                    axes_per_bus_ask_and_wait=capacity(1000.,cmd=c,rep=r,turn_us=turn,retries=retry,overlap=False,**k)))
    for w in rows:
        for n in (24,48):
            a=w['axes_per_bus_1kHz']; w[f'buses_{n}']=math.ceil(n/a) if a else None
    skew=[dict(skew_us=s,tip_mm=round(tip_error_mm(s,4.,.4),4)) for s in (5,20,100,300,1000)]
    return dict(label='our calculation on vendor-encoded frames',payloads=pay,rows=rows,
        skew_example=dict(joint_rad_s=4.,reach_m=.4,rows=skew,
            compare=dict(backlash_0p33deg_mm=round(math.radians(.33)*400,3),
                         encoder_14bit_mm=round(2*math.pi/16384*400,4))))

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--record',action='store_true'); z=a.parse_args()
    d=report(); s=json.dumps(d,indent=1)
    if z.record: OUT.write_text(s+'\n')
    for w in d['rows']: print({k:v for k,v in w.items()})
    print(d['payloads'],d['skew_example'])
