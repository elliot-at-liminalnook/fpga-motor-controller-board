"""V7 bounded clock model. Synthetic time, private full duplex switched fabric."""
import numpy as np
from cases import check
from integration import ready,A,B,REST
from control import packet,valid_sample,_Schedule

def epochs(axes):
    rng=np.random.default_rng(75+axes)
    parts=[]
    for _ in range(100):
        shape=(10000,axes//2)
        # us. Residual path asymmetry, servo, epoch quantization, local aperture.
        offset=sum(rng.uniform(-b,b,shape) for b in (.5,.5,.5,.75))
        phase=np.arange(10000)[:,None]%10+1
        offset+=rng.uniform(-25,25,shape)*phase*.001
        parts.append(np.ptp(offset,axis=1))
    skew=np.concatenate(parts)
    check(len(skew)==1000000 and skew.max()<=5,'timing')
    return dict(epochs=len(skew),max_us=float(skew.max()),p99_us=float(np.percentile(skew,99)),
                p999_us=float(np.percentile(skew,99.9)),analytic_us=2*(.5+.5+.5+.75+.25))

def group(nodes,packets,receipt,confidence,t):
    # Host barrier in simulation. Losing the final message cannot be undone.
    # A failed barrier is still a timed event for every participating node.
    # Consume the timestamp before validating the other fields. Never let
    # the first invalid clock short-circuit polling the remaining members.
    if type(nodes) not in (tuple,list) or not nodes:return False
    nodes=tuple(nodes)
    members=[n for n in nodes if isinstance(n,_Schedule)]
    clocks=[n.poll(t) for n in members]
    # Own every frame before comparing execution times or dispatching any.
    if type(packets) in (tuple,list):
        packets=tuple(bytes(b) if type(b) in (bytes,bytearray) and len(b)==64 else None
                      for b in packets)
    if (len(members)!=len(nodes) or not all(clocks)
        or any(type(x) not in (tuple,list) for x in (packets,receipt,confidence))
        or not len(nodes)==len(packets)==len(receipt)==len(confidence)
        or any(type(n.node) is not int or not 1<=n.node<=254 for n in nodes)
        or len({n.node for n in nodes})!=len(nodes)
        or any(b is None or len(b)!=64 for b in packets) or len({b[8:12] for b in packets})!=1
        or not all(r is True for r in receipt)
        or not all(valid_sample(u) and 0<=u<=2.5 for u in confidence)):
        for n in members:n.trip()
        return False
    ok=[n.receive(b,t) for n,b in zip(nodes,packets,strict=True)]
    if not all(ok):
        for n in members:n.trip()
        return False
    return True

def barrier_time():
    # Reuse both the original RX buffer and its slot during the first send.
    nodes=[ready(),ready()]
    nodes[1].node=8
    frames=[bytearray(packet(1,n.node,1,9,500,[A,B])) for n in nodes]
    original=nodes[0].receive
    def reuse(b,t):
        frames[1][:]=packet(1,8,2,9,1000,[A,B])
        frames[1]=packet(1,8,3,9,1500,[A,B])
        return original(b,t)
    nodes[0].receive=reuse
    check(group(nodes,frames,[True,True],[0,0],0)
          and all(n.axes[0].queue[0].time==500 and n.seq==1 for n in nodes),'group snapshot')
    for fault in ('missing','unknown','rollback','stale'):
        nodes=[ready(),ready()]
        nodes[1].node=8
        frames=[packet(1,n.node,1,9,1500,[A,B]) for n in nodes]
        if fault=='rollback':nodes[0].poll(1001)
        if fault=='stale':frames[1]=packet(1,8,1,9,500,[A,B])
        ok=group(nodes+[None] if fault=='unknown' else nodes,frames,
                 [True,fault!='missing'],[0,0],1000)
        check(not ok and all(n.latched and n.now>=1000 for n in nodes),'barrier clocks')
        for n in nodes:
            n.stop_test(True)
            n.stop_test(False)
            n.clear(False,True)
            n.clear(True,True)
            check(not n.arm(10,1,True) and n.latched,'rearm before barrier')
    check(not group(None,[],[],[],1000),'absent group')

def run():
    barrier_time()
    for field,bad in [('receipt','missing'),('receipt',1),('confidence',False),
                      ('confidence',None),('confidence',float('nan')),('packet',None),
                      ('packet',[0]*64),('vector',None)]:
        pair=[ready(),ready()]
        pair[1].node=8
        frames=[packet(1,n.node,1,9,500,[A,B]) for n in pair]
        for n,b in zip(pair,frames):check(n.receive(b,0),'queued group')
        frames=[packet(1,n.node,2,9,1000,[A,B]) for n in pair]
        args={'packet':frames,'receipt':[True,True],'confidence':[0,0]}
        if field=='vector':args['receipt']=None
        else:args[field][1]=bad
        check(not group(pair,args['packet'],args['receipt'],args['confidence'],100)
              and all(n.latched and not any(n.tick(500,REST)) for n in pair),'invalid group')
    for duplicate in (True,False):
        pair=[ready(),ready()]
        if not duplicate:pair[1].node=8
        frames=[packet(1,n.node,1,9,500 if duplicate else 500*(i+1),[A,B])
                for i,n in enumerate(pair)]
        check(not group(pair,frames,[True]*2,[0]*2,0) and all(n.latched for n in pair),
              'duplicate node identity or execution time mismatch')
    for count in (12,24):
        for loss,uncertainty in [(False,2.5),(True,2.5),(False,2.51)]:
            nodes=[ready() for _ in range(count)]
            for i,n in enumerate(nodes):n.node=i+1
            packets=[packet(1,n.node,1,9,2000,[A,B]) for n in nodes]
            ack=[True]*count
            ack[-1]=not loss
            ok=group(nodes,packets,ack,[uncertainty]*count,0)
            check(ok==(not loss and uncertainty<=2.5),'clock or incomplete group')
            check(all(bool(n.tick(2000,REST)[0])==ok for n in nodes),'barrier')
        nodes=[ready() for _ in range(count)]
        for n in nodes[:-1]:check(n.receive(packet(1,7,1,9,2000,[A,B]),0),'partial')
        active=sum(bool(n.tick(2000,REST)[0]) for n in nodes)
        check(active==count-1,'asymmetric final delivery counterexample')
        check(all(not any(n.tick(5000,REST)) for n in nodes),'expiry')
    return {str(n):epochs(n) for n in (24,48)}
