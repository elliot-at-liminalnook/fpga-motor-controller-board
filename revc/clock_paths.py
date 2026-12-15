"""Account for clock messages and the effect of directional delay before accepting a marker."""
import argparse
from itertools import product
from . import transport as t
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import save,tab

LENGTH=96
MARK=1200


def network(axes,stress,trunk=1000,reserve=True):
    # Append a separate exchange AFTER all previously admitted traffic,
    # including its original multicast. Store-and-forward. One multicast,
    # simultaneous requests and one unicast reply per gateway. A guard
    # reserves all involved links or every passage can encounter a blocker.
    state=t.cover(axes,4,1,trunk,'serial',stress)
    previous=max(state.command,state.state,state.diag,state.next_free)
    groups=axes//4
    wire=t.udp(LENGTH)
    root=t.wire(wire,trunk)
    edge=t.wire(wire,100)
    delay=0 if reserve else t.blocking(100,stress)+t.blocking(trunk,stress)
    multicast=delay+root+stress.switch+edge
    upstream=stress.gateway+delay+edge+stress.switch+groups*root
    reply=stress.finish+delay+groups*root+stress.switch+edge+stress.gateway
    # This is a reserved phase in a repeating cycle. A lower-priority
    # frame may not begin unless its entire transmission fits before it.
    end=previous+multicast+upstream+reply
    ok=int(end<=t.MS and state.command<=t.READY)
    return dict(axes=axes,stress=stress.name,port=trunk,guard=int(reserve),
                traffic_ns=previous,down_ns=multicast,up_ns=upstream,response_ns=reply,
                total_ns=end,spare_ns=t.MS-end,fits=ok)


def stamp(trunk=1000,forward=0,reverse=0,subtract=False):
    # Example timestamp at the start of the destination field. Store to
    # FCS before switching. Include egress preamble through this timestamp.
    # The 12-byte gap cannot separate two endpoints of this same packet.
    body=t.udp(LENGTH)-20
    service=4000
    fixed1=t.wire(body,trunk)+service+t.wire(8,100)
    fixed2=t.wire(body,100)+service+t.wire(8,trunk)
    a=fixed1+forward
    b=fixed2+reverse
    # A genuine offset is deliberately present in the four time tags.
    actual=5_000_000
    t1=10_000_000_000
    t2=t1+a+actual
    t3=t2+12_000
    t4=t3-actual+b
    estimate=((t2-t1)-(t4-t3))/2
    if subtract:estimate-=(fixed1-fixed2)/2
    error=estimate-actual
    need(error==(forward-reverse+(0 if subtract else fixed1-fixed2))/2,'Offset')
    return dict(port=trunk,down_wait=forward,up_wait=reverse,calibrated=int(subtract),
           down_ns=a,up_ns=b,error_ns=error,within_marker=int(abs(error)<=MARK))


def verify(record=False):
    budgets=[network(axes,s,trunk,guard) for axes,s,trunk,guard in
           product((24,48),t.STRESS[:2],(100,1000),(True,False))]
    offsets=[]
    for trunk in (100,1000):
        for down,up,cal in product((0,2000,2400,2600,t.wire(1542,100)),
                                 (0,t.wire(1542,trunk)),(True,False)):
            offsets.append(stamp(trunk,down,up,cal))
    need(not stamp()['within_marker'] and stamp(subtract=True)['within_marker'] and
         not stamp(forward=2600,subtract=True)['within_marker'],'Incorrect compensation')
    need(network(48,t.STRESS[1])['fits'] and not network(48,t.STRESS[1],reserve=False)['fits'],
         'Overstated clock capacity')
    info=dict(cases=len(budgets)+len(offsets),payload=LENGTH,max_ns=MARK,
         setup={p:digest(HERE/p) for p in ('clock_paths.py','transport.py','evidence/synchrony.json',
                                          'evidence/fleet-motion.csv')},
         hashes=[data_hash(tab(rows).encode()) for rows in (budgets,offsets)])
    save(EVIDENCE/'clock-traffic.csv',tab(budgets),record)
    save(EVIDENCE/'clock-offsets.csv',tab(offsets),record)
    save(EVIDENCE/'clock-paths.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
