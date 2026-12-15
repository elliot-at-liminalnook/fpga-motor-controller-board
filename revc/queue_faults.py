"""Compile deliberate command-queue defects away from the reviewed source."""
import argparse
from . import route
from .held import HERE,WORK,EVIDENCE,need,Mismatch,canonical,digest,data_hash
from .native import compile_native
from .baseline import tab,save
from .variants import unique


def mutations():
    yield 'ignore_stop','stop_3000',' || h.hard',''
    yield 'reuse_epoch','restart_old','h.session>highest','h.session>=highest'
    yield 'wrong_joint','shared_1',' || m.axis!=limit.axis',''
    yield 'late_boundary','edge_window','m.when-now<minimum_lead','m.when-now<=minimum_lead'
    yield 'no_curve_limit','bound_acceleration','return Segment(a,b).good(limit);','return true;'
    yield 'forget_gap','drop_3_0','&& a.rate) {loss(Cause::gap','&& false) {loss(Cause::gap'
    yield 'late_expiry','skip_2','local>=timeout || now>=robot_timeout) {loss','local>timeout || now>robot_timeout) {loss'
    yield 'skip_interpolation','stationary_gap','queued[0].msg.when-now<=interval','queued[0].msg.when==a.when+interval'
    old='        if(m.kind!=1'
    yield 'state_renews','shared_1',old,'''        if(m.kind==2){timeout=local+lease;robot_timeout=now+lease;}
'''+old


def variant(name,old,new):
    program=HERE/'test/route.cpp'
    header=HERE/'network/route.hpp'
    decoder=HERE/'network/message.hpp'
    updates={'test/route.cpp':program.read_text(),'network/message.hpp':decoder.read_text(),
             'network/route.hpp':unique(header.read_text(),old,new)}
    h=data_hash(canonical(updates).encode())
    folder=WORK/'link-mutations'/h[:16]
    for path,text in updates.items():
        f=folder/path
        f.parent.mkdir(parents=True,exist_ok=True)
        if not f.exists():f.write_text(text)
        need(digest(f)==data_hash(text.encode()),'Check sandbox variant')
    return compile_native('change-'+name,folder/'test/route.cpp',
                           [folder/'network/message.hpp',folder/'network/route.hpp'])


def verify(record=False):
    tests=list(route.jobs())
    reference,control=route.run(tests)
    route.check(reference)
    obs=[]
    metadata={}
    for name,target,old,new in mutations():
        traces,meta=route.run(tests,variant(name,old,new))
        need(meta['inputs']==control['inputs'],'Mutated inputs')
        reason=''
        try:route.check(traces)
        except Mismatch as err:reason=str(err)
        need(reason,'Test did not detect '+name)
        changed=[t for t,v in reference[target].items() if v!=traces[target][t]]
        need(changed,'Target unaffected by '+name)
        movement=[t for t in changed if reference[target][t].enabled!=traces[target][t].enabled]
        obs.append(dict(mutation=name,case=target,diagnostic=reason,first_difference_us=changed[0],
                   changed_samples=len(changed),changed_enable=len(movement),
                   first_enable_difference_us=movement[0] if movement else ''))
        metadata[name]=meta
    info=dict(reference=control,changes=metadata,program=digest(HERE/'queue_faults.py'),
              table=data_hash(tab(obs).encode()))
    save(EVIDENCE/'queue-faults.csv',tab(obs),record)
    save(EVIDENCE/'queue-faults.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
