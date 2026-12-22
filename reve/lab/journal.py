"""Pass the serial recorder through a two-response budget while motion is active."""
import argparse
from collections import Counter
from dataclasses import replace
import json
import tempfile
import zlib
from . import recorder as r,standing as s,regions as g
from .records import OUT,EVIDENCE,digest,receipt,check
from ..controller import journal as j

INPUTS=[*r.INPUTS,r.__file__,s.__file__,s.HEADER,s.SOURCE,g.__file__,__file__,j.__file__,
        EVIDENCE/'regions.json',EVIDENCE/'scope.json',EVIDENCE/'standing.json']
FIRST=152
TAG=0xa110fd00d1309f11
N=326
LOST=FIRST+30


def script(stride,fault):
    event=int(fault)
    ask=j.ask
    program={0:ask(j.RUN,1),20:ask(j.PAUSE),30:ask(j.RUN,2),
        60:ask(j.RUN,1),100:ask(j.MARK),145:ask(j.STATUS),
        148:ask(j.STATUS,1,1,1,event),149:ask(j.READ,0,1,0,0),
        294:ask(j.STATUS),297:ask(j.STATUS,1,1,1,event),
        301:ask(j.PAUSE,0,1,1,event)}
    if fault:program[140]=ask(j.FIRST,0,1,1,event)
    for k in range(100):program[k+FIRST]=ask(j.READ,2*k,2,1,event)
    program[258]=program[LOST]
    steps=[]
    for tick in range(60*N):
        epoch,slot=divmod(tick,60)
        pair=j.serial(program[epoch],r.SESSION) if epoch in program else ()
        bad=fault and tick==111*60+17
        busy=74<=epoch<90
        req=pair[slot-39]if 39<=slot<39+len(pair) else bytes(12)
        # Reserve command slots first. Keep at most two future responses in this epoch.
        willing=slot in ([0,30][:2-len(pair)]) or any(req)
        steps.append(r.Period(tick,r.test_frame(tick,bad),req,offer=int(willing and not busy)))
    return steps,program


def project(trial,lines):
    stride,fault=trial
    steps,requests=script(stride,fault)
    label=f'capture_{stride}_{fault}'
    saved=[next(lines)for p in steps]
    report,_=r.audit(label,steps,iter(saved),stride)
    check(report['events']==int(fault) and report['snapshot']==1,report)
    if fault:check(report['first_alarm']==111*60+17,report)
    else:check(all(int(x.split()[1])for x in saved[50:]),report)
    epochs=[]
    for n in range(N):
        raw=[line.split()[-1]for line in saved[n*60:n*60+60]]
        pair=[bytes.fromhex(x)for x in raw if x!='-']
        check(len(pair)<=2 and all(v[0]==j.LIVE for v in pair if n not in requests),'budget')
        frame=j.frame(TAG,n+1,pair)
        check(len(frame)==88,'budget mismatch')
        epochs.append(frame)
    return epochs,report,requests


def failed(fn,*args):
    try:fn(*args)
    except ValueError:return True
    return False


def review(epochs,report,requests,mode,fault):
    received={}
    for n,packet in enumerate(epochs):
        if n==LOST and mode!='clean':
            if mode=='lost':continue
            if mode=='replayed':packet=epochs[n-1]
            if mode=='damage':packet=packet[:65]+bytes([packet[65]^1])+packet[66:]
            if mode=='swap':packet=j.frame(TAG+1,n+1,[packet[12:48],packet[48:84]])
            check(failed(j.unpack,packet,TAG,n+1),'accepted damaged delivery')
            continue
        received[n]=j.unpack(packet,TAG,n+1)
    def answer(n,kind):
        p,=[v for v in received[n]if v[0]!=j.LIVE]
        check(p[0]==kind,'request rejected')
        return p
    def open_pair(a,b):
        y=answer(a,j.STATUS);z=answer(b,j.STATUS)
        return j.Incident.begin(y,z,r.SESSION,a*60)
    incident=open_pair(145,148)
    closing=open_pair(294,297)
    check(incident==closing and incident.stride==report['stride'] and not incident.early,
          'stale or incomplete')
    check(incident.total==200 and incident.trigger==6039,'missing mark')
    check(answer(149,j.NO)[1]==0,'old context')
    for k,q in enumerate(incident.requests()):
        check(requests[k+FIRST]==q,'read range')
    if fault:
        first=answer(140,j.FIRST)
        check(int.from_bytes(first[2][:4],'big')==111*60+17,'first cause')
    pages=[record for n in range(FIRST,FIRST+100)for record in received.get(n,())]
    if mode!='clean':
        check(failed(incident.assemble,pages,closing),'loss hidden')
        pages[60:60]=received[258]
    else:check(tuple(pages[60:62])==received[258],'retry differed')
    contents=incident.assemble(pages,closing)
    check(failed(incident.assemble,pages[::-1],closing)and
          failed(incident.assemble,pages,replace(closing,generation=2)),'scrambled')
    for t,mask,bits,data in contents:
        check(data==r.test_frame(t,fault and t==111*60+17),'recorded feedback different')
    hits=Counter(v[0] for result in received.values()for v in result)
    return dict(stride=incident.stride,fault=fault,mode=mode,epochs=len(epochs),packets=len(received),
      high=max(len(v)for v in received.values()),received=hits[j.LIVE],skipped=report['lost'],
      rejections=hits[j.NO],length=len(contents),first_tick=contents[0][0],last_tick=contents[-1][0],
      alarm=report['first_alarm'],incomplete=incident.partial,complete_epoch=251 if mode=='clean' else 258,
      verified=297),contents


def motion(fn):
    results=[]
    p=s.Role(axis=4,duration=2000,session=TAG)
    for route,setting in [('star1000',g.TIMES[-2]),('pipe1',g.BASE)]:
        for mode in ('off','raw','flood'):
            row,ports=g.arrangement(route,48,4,mode,setting)
            check(row['fits'],'route infeasible')
            latency=(ports[3]['finish_ns']+999)//1000
            for effect in ('healthy','one','two','old','stop'):
                events=[s.exchange(p,k,delay=latency)for k in range(2*N)]
                if effect in ('one','two','old'):
                    for e in range(2 if effect!='one' else 1):
                        u=2*(LOST+e)
                        events[u]=replace(events[u],raw=s.message(p,u-2)if effect=='old' else b'')
                if effect=='stop':events[2*LOST]=replace(events[2*LOST],qualified=0)
                got=s.verify(fn,p,events)
                active=got[:,0]
                first=next((i for i,q in enumerate(active) if not q),-1)
                check(first==dict(healthy=-1,one=2*(1+LOST),two=2*(1+LOST),
                                old=2*(1+LOST),stop=2*LOST)[effect],('loss behavior',first,effect))
                results.append(dict(route=route,service=mode,action=effect,delivery_us=latency,
                    forwarded=row['requested']-row['discarded'],discarded=row['discarded'],
                    applications=len(got),first_stop=first,permitted=int(active.sum()),
                    decisions=zlib.crc32(got.tobytes())))
    check(all(len({z['decisions']for z in results if z['action']==q})==1
            for q in ('healthy','one','two','old','stop')),'log-dependent authority')
    return results


def run(record=False):
    readings=[];evidence=[];builds={}
    for stride in (30,1):
        exe=r.compile_model(stride)
        trials=[(stride,x) for x in (0,1)]
        with tempfile.TemporaryDirectory(dir=OUT) as td:
            a,b=r.f.Path(td)/'test.in',r.f.Path(td)/'test.out'
            with a.open('w')as out:
                for t in trials:out.writelines(p.line()for p in script(*t)[0])
            edges=int(r.f.simulate(exe,a,b,timeout=480).split()[-1])
            check(edges==2*(N*60*800+8),'clock coverage')
            builds[str(stride)]=dict(edges=edges,inputs=digest(a),outputs=digest(b),
               build=json.loads((exe.parent/'inputs.json').read_text()))
            with b.open() as f:
                for trial in trials:
                    epochs,stats,requests=project(trial,f)
                    for mode in ('clean','lost','replayed','swap','damage'):
                        y,trace=review(epochs,stats,requests,mode,trial[1])
                        readings.append(y)
                        if mode=='clean':
                            print(y,flush=True)
                            for i,packet in enumerate(epochs):
                                evidence.append(dict(stride=stride,fault=trial[1],epoch=i+1,
                                   query=requests.get(i,b'').hex(),answer=packet.hex()))
                check(next(f,None)is None,'extra responses')
    lib,tool=s.library()
    gate=motion(s.connect(lib))
    files=r.cc.write('journal',[('runs',readings,False),('frames',evidence,True),
                               ('permission',gate,False)],record)
    receipt('journal',INPUTS,dict(designs=builds,compiler=tool),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
