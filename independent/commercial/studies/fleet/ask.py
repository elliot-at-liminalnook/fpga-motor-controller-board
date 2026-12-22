"""Can one bus carry the safety card's question to every drive each 1 ms, which PROTECTION.md needs?

OUR SIMULATION, same event model as bus.py. The card sits on the bus itself, so its adapter delay is only
a few microseconds. Worst millisecond: the robot computer's commands to every drive go out first, then the
card's one broadcast question, then every drive's 20-byte answer.

From the repository root:  independent/commercial/bin/light python3 -B -m independent.commercial.studies.fleet.ask
"""
import json
import numpy as np
from .bus import HERE, HOSTS, Host, simulate
from .frames import payloads, time_us
CARD=Host(5,5,gap=5.)                                                           # OUR ESTIMATE: a processor with its own CAN port
SPARE=.8                                                                        # same rule as arch.py: end within 80 % of the period
def done_us(n,board,host=CARD,cycles=1500,seed=1):
    """Slowest cycle, us. Run at 200 Hz so that one slow cycle cannot push the next."""
    r=simulate(n,1,200,'sync',host,board=board,cycles=cycles,seed=seed); return float(np.nanmax(r['back']))
def wire_us(n):
    """By hand: frames only, worst stuffing, no waiting for the drive."""
    p=payloads('compact'); return n*(time_us(p['command'],extended=False)+time_us(p['reply'],extended=False))+time_us(p['query'],extended=True)
def table():
    out=[]
    for board in ('x1','n1','c1'):
        t={n:done_us(n,board) for n in range(1,9)}
        most=lambda limit: max([n for n in t if all(t[k]<=limit for k in range(1,n+1))],default=0)
        out.append(dict(board=board,slowest_us={str(n):round(v) for n,v in t.items()},most_within_800_us=most(800.),most_within_1000_us=most(1000.)))
    return dict(label='our simulation',question='commands, one broadcast question and every answer inside 1 ms',spare_rule=SPARE,rows=out,
                through_usb_us={str(n):round(done_us(n,'x1',HOSTS['mjcanfd'])) for n in (1,2)},wire_only_us={str(n):round(wire_us(n)) for n in (1,2,4,6,8)})
if __name__=='__main__':
    d=table(); (HERE/'results/ask.json').write_text(json.dumps(d,indent=1)+'\n'); print(json.dumps(d,indent=1))
