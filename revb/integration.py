"""Communication, recording, and feedback injected failures."""
from cases import P,H,check,ROOT
from control import Node,packet,Store,_Schedule,SupportSample,TransferTrial
from host import decode
from trace import Recorder,recover,snapshot
import subprocess,sys
from math import isclose

A=(100000,-200000,5000,200000,3000,1,50)
B=(0,0,576000,0,0,2,50)
REST=[(0.,0.)]*2

def ready(now=0,controller=_Schedule):
    # Historical command, contact and communications fixtures exercise the
    # scheduler by itself. Loaded transfer regressions use the complete Node.
    n=controller((P,H))
    check(not n.arm(9,now,True),'startup')
    n.stop_test(True)
    n.clear(False,True)
    n.clear(True,True)
    check(n.latched,'stop still asserted')
    n.stop_test(False)
    n.clear(True,True)
    check(n.latched,'held clear')
    n.clear(False,True)
    check(n.latched,'manual')
    n.clear(True,True)
    check(n.arm(9,now,True),'arm')
    return n

def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('invalid accepted')

def invalid_inputs():
    class Reused(bytearray):
        def __getitem__(self,key):
            value=super().__getitem__(key)
            if key==slice(12,16):self[24:28]=bytes(4)
            return value
    for t in (-1,True,1<<64):
        reject(lambda:packet(1,7,1,9,t,[A,B]))
    n=ready()
    raw=bytearray(packet(1,7,1,9,500,[A,B]))
    check(not n.receive(Reused(raw),0) and not n.axes[0].queue,'mutable subclass')
    reject(lambda:decode(Reused(raw)))
    check(n.receive(raw,1) and decode(raw)[-1]==[A,B],'ordinary receive buffer')
    raw[:]=bytes(64)
    check(n.axes[0].queue[0].values==A,'slot ownership')
    cmd=packet(1,7,1,9,500,[A,B])
    for bad in (float('nan'),float('inf'),False,-1,1<<64,0.5,None):
        n=ready()
        check(n.receive(cmd,0) and all(n.tick(500,REST)),'active fixture')
        check(not any(n.tick(bad,REST)) and n.latched,'invalid motion clock')
        n=ready()
        check(not n.receive(cmd,bad) and n.latched,'invalid arrival clock')
    for bad in (None,(0,),(True,0),(1e308,-1e308),(10**500,0)):
        n=ready()
        check(n.receive(cmd,0),'command')
        result=n.tick(500,[bad,REST[1]])
        check(result[0]==0 and result[1]>0 and n.axes[0].faulted,'isolate bad sample')
        slots=decode(snapshot(n,500,1,[bad,REST[1]],result))[-1]
        check(slots[0][-1]==82 and slots[1][-1]==17,'isolated diagnostic')
    for value,valid in ((2147.483647,True),(-2147.483648,True),
                        (2147.483648,False),(-2147.483649,False)):
        for sample in ((value,0),(0,value)):
            n=ready()
            check(n.receive(cmd,0),'range fixture')
            sensors=[sample,REST[1]]
            result=n.tick(500,sensors)
            flags=decode(snapshot(n,500,1,sensors,result))[-1][0][-1]
            check(n.axes[0].enabled==valid and flags==(17 if valid else 82)
                  and result[1]>0 and (valid or not result[0]),'control and state range agree')
    n=Node((P,H))
    n.stop_test(True)
    n.stop_test(None)
    n.clear(False,True)
    n.clear(True,True)
    check(not n.arm(9,0,True),'missing stop state')
    n=ready()
    check(not any(n.tick(1,REST,'false')) and n.latched,'invalid shared health')

def transfer_tests():
    def held(t):return SupportSample(t,False,True,False,True)
    def released(t):return SupportSample(t,True,False,True,True)
    def transition(n):
        n.tick(0,REST,support=(None,held(0)))
        n.tick(100,REST,support=(None,SupportSample(100,True,True,False,True)))
        check(not n.axes[1].support and not n.guards[1].opened,'release pending')
        check(not n.receive(packet(1,7,0,9,500,[A,B]),150) and
              not n.axes[0].queue,'reject partial transfer')
        n.tick(200,REST,support=(None,released(200)))
        check(n.guards[1].opened,'release feedback')
        old=packet(1,7,1,9,500,[A,B])
        check(not n.receive(old,200),'release must not validate buffered packets')
        check(not n.confirm_transfer(9,200) and n.confirm_transfer(10,200),'rotate handle')
        check(not n.receive(old,225) and not n.confirm_transfer(11,225),'delayed old packet')
        check(n.receive(packet(1,7,1,10,500,[A,B]),250),'fresh command')
        check(all(n.tick(500,REST,support=(None,released(500)))),'both moving')
        check(n.receive(packet(1,7,2,10,1500,[A,B]),550),'queued movement')
    n=ready(controller=Node)
    check(not n.receive(packet(1,7,1,9,500,[None,B]),0),'movement before proof')
    check(n.receive(packet(1,7,1,9,500,[A,None]),0),'unloaded access')
    result=n.tick(500,REST)
    check(result[0]>0 and result[1]==0 and n.axes[1].support,'missing support')
    n=ready(500,Node)
    n.tick(500,REST,support=(None,held(499)))
    check(not n.axes[1].enabled,'pre-arm proof')
    for bad in (SupportSample(0,False,True,True,True),released(0),
                SupportSample(0,False,True,False,None),SupportSample(0,False,True,False,False)):
        n=ready(controller=Node)
        for obs in (bad,held(100),SupportSample(200,True,True,False,True),released(300)):
            n.tick(obs.stamp,REST,support=(None,obs))
        check(not n.confirm_transfer(10,300) and n.axes[1].support and not n.axes[1].enabled
              and n.axes[0].enabled,'fault before initial support proof')
    for bad in (None,held(1000),released(500),SupportSample(1000,True,True,True,True),
                SupportSample(1000,True,False,True,False)):
        n=ready(controller=Node)
        transition(n)
        result=n.tick(1000,REST,support=(None,bad))
        axis=n.axes[1]
        check(result[0]>0 and result[1]==0 and axis.support and not axis.enabled
              and not axis.queue and not n.guards[1].opened,'isolate transfer failure')
        check(not n.tick(1500,REST,support=(None,released(1500)))[1],'no resumption')
    for shared in (True,False):
        n=ready(controller=Node)
        transition(n)
        for t in range(1000,5501,500):
            n.tick(t,REST,support=(None,released(t)))
        check(n.axes[1].enabled,'last valid instant')
        t=5501 if shared else 5550
        check(not any(n.tick(t,REST,not shared,support=(None,released(t))))
              and n.axes[1].support and not n.guards[1].opened,'trip or expiry')
    for mask in (1,2,3):
        n=ready(controller=Node)
        transition(n)
        feedback=list(REST)
        for i in range(2):
            if mask&(1<<i):feedback[i]=(float('nan'),0)
        result=n.tick(1000,feedback,support=(None,released(1000)))
        check([bool(x) for x in result]==[not mask&1,not mask&2] and
              n.axes[1].support==bool(mask&2),'per-axis sensor drop')

def supervised_tests():
    def sample(t,release):
        return SupportSample(t,t>=500,t<=500,t>=release,True)
    for controller,period,release,expected in (
        (Node,0,15500,False),(TransferTrial,0,15500,False),
        (TransferTrial,1000,15500,True),(TransferTrial,4500,20000,True),
        (TransferTrial,5000,15500,False),(TransferTrial,1000,20500,False)):
        n=ready(controller=controller)
        for t in range(0,release+1,500):
            check(not any(n.tick(t,REST,support=(None,sample(t,release)))),'stationary transfer')
            if t<release:
                check(not n.confirm_transfer(10,t),'no early confirmation')
                if period and t and t%period==0:
                    accepted=n.supervise(1,9,t,t)
                    check(accepted==n.axes[1].enabled,'supervision expiry')
                    check(not n.supervise(1,9,t,t),'duplicate supervision')
        check(not n.axes[0].enabled,'peer cannot inherit transfer lease')
        check(n.confirm_transfer(10,release)==expected,'bounded transfer')
        if expected:
            check(n.receive(packet(1,7,1,10,release+500,[None,B]),release),'new handle')
            deadline=n.axes[1].deadline
            for t in range(release+500,deadline+1,500):
                check(not n.supervise(1,10,t,t) and n.axes[1].deadline==deadline,'motion lease isolation')
                q=n.tick(t,REST,support=(None,sample(t,release)))
                check(bool(q[1])==(t<deadline),'command expiry after transfer')
            check(n.axes[1].support and not n.confirmed[1],'support after expiry')
        else:
            check(n.axes[1].support and not n.axes[1].enabled,'unsupported transfer')
    n=ready(controller=TransferTrial)
    for t in (0,500,1000,1500):
        n.tick(t,REST,support=(None,sample(t,10000)))
    for args in ((True,9,1500),(1,8,1500),(1,9,499),(1,9,500),(1,9,1501),
                 (0,9,1500),(1,9,None),(1,True,1500)):
        check(not n.supervise(*args,1500) and n.axes[1].deadline==5000,'bad authorization')
    check(not n.supervise(1,9,2500,2500),'stale local proof')
    n.tick(2500,REST,support=(None,sample(2500,10000)))
    check(not n.axes[1].enabled and n.axes[1].support,'lost proof while pending')
    # Two independent releases, one command stream. Preserve accepted peer work.
    n=ready(controller=lambda profiles:TransferTrial((H,H)))
    for t in (0,500,1000):
        n.tick(t,REST,support=(sample(t,1000),sample(t,1500)))
    check(n.confirm_transfer(10,1000) and n.confirmed==[True,False],'first transfer')
    check(n.receive(packet(1,7,1,10,2000,[B,None]),1000),'peer queue')
    check(not n.receive(packet(1,7,2,10,2000,[None,B]),1000),'pending peer')
    n.tick(1500,REST,support=(sample(1500,1000),sample(1500,1500)))
    check(n.confirm_transfer(11,1500) and n.confirmed==[True,True],'second transfer')
    for seq,session in ((2,10),(1,11)):
        check(not n.receive(packet(1,7,seq,session,2000,[None,B]),1500),'old handle or sequence')
    check(n.receive(packet(1,7,2,11,2000,[None,B]),1500),'second axis command')
    check(all(n.tick(2000,REST,support=(sample(2000,1000),sample(2000,1500)))),'peer preserved')
    n.trip()
    check(not any(n.confirmed) and not n.confirm_transfer(12,2000),'trip invalidates both')

def late_knot_tests():
    # A held target must not accumulate unused slope credit. Exercise each
    # rate independently, including a legal update arriving between ticks.
    for i,rate in enumerate((P['speed'],P['accel'])):
        for sign in (-1,1):
            n=ready()
            def cmd(seq,when,value):
                slot=[0,0,0,0,0,1,50]
                slot[i]=sign*value
                slot[3+i]=1000000
                return packet(1,7,seq,9,when,[slot,B])
            check(n.receive(cmd(1,500,0),0),'start hold')
            for t in range(500,4000,500):
                check(n.tick(t,REST)[0]==0,'held target')
            for value in (4000*rate,750*rate+1):
                check(not n.receive(cmd(2,4500,value),3750) and n.seq==1
                      and all(a.deadline==5000 and not a.queue for a in n.axes),
                      'late packet slope and atomic rejection')
            check(n.receive(cmd(2,4500,750*rate),3750),'exact slope')
            for t in (3750,4000,4500):
                check(isclose(n.tick(t,REST)[0],sign*(t-3750)*rate*1e-6/.14),
                      'no retroactive interpolation')
            check(not n.receive(cmd(3,5000,1250*rate),4999),'one microsecond left')

def profile_tests():
    p,h=P.copy(),H.copy()
    n=ready(controller=lambda _:Node((p,h)))
    cmd=(6300000,0,0,20000000,0,1,50)
    check(n.receive(packet(1,7,1,9,500,[cmd,None]),0),'commissioned command')
    p['continuous']=60
    h['policy']='coast'
    check(n.tick(500,REST)==[2.,0.] and n.axes[1].support,
          'external edit changed queued command or fallback')
    check(decode(snapshot(n,500,1,REST,[2.,0.]))[-1][0][4]==1000,'reported current cap')
    for changes in (dict(id=True),dict(id=0),dict(id=65536),dict(kt=0),dict(gear=-1),
                    dict(kt=1e308),dict(eff=1.1),dict(continuous=.0001),dict(speed=True),
                    dict(accel=float('nan')),dict(continuous=6),dict(peak=9),
                    dict(span=None),dict(continuous=140,peak=150,span=160)):
        reject(lambda:Node((dict(P,**changes),H)))
    for address in (True,0,255,None):
        reject(lambda:Node((P,H),address))
    for absent in (None,{},dict(id=1)):
        reject(lambda:Node((absent,H)))

def watchdog_tests():
    for edge in ('timer','bad_frame','peer','confirmation','supervision','arm','proof'):
        n=ready(controller=TransferTrial)
        def flags():
            return decode(snapshot(n,n.now,1,REST,[0,0]))[-1][1][-1]
        for t,request,opened in ((0,False,False),(100,True,False),(200,True,True)):
            n.tick(t,REST,support=(None,SupportSample(t,request,not opened,opened,True)))
            check(flags()==16,'loaded axis cannot advertise permission while waiting')
        check(n.confirm_transfer(10,200) and flags()==17,'release confirmation')
        cmd=B if edge=='proof' else (*B[:-1],4)
        check(n.receive(packet(1,7,1,10,500,[None,cmd]),250),'timed lease')
        q=n.tick(500,REST,support=(None,SupportSample(500,True,False,True,True)))
        check(q[1]>0 and not n.axes[1].support,'live loaded axis')
        due=1500 if edge=='proof' else 650
        check(n.poll(due-1) and flags()==17,'last valid instant')
        reject(lambda:snapshot(n,due,1,REST,[0,0]))
        check(n.now==due-1 and n.axes[1].enabled,'read only snapshot')
        if edge=='timer':check(n.poll(due),'timer')
        elif edge=='bad_frame':check(not n.receive(b'',due),'broken data')
        elif edge=='confirmation':check(not n.confirm_transfer(11,due),'late confirmation')
        elif edge=='supervision':check(not n.supervise(1,10,due,due),'late supervision')
        elif edge=='arm':check(not n.arm(11,due,True),'arm during session')
        else:check(n.receive(packet(1,7,2,10,2000,[A,None]),due),'peer command')
        check(flags()==18 and n.axes[1].support and not n.guards[1].opened
              and not n.confirmed[1] and not n.axes[1].last and n.axes[0].enabled,
              'event did not expire loaded axis')
        check(not n.receive(packet(1,7,3,10,2500,[None,B]),due),'no lease revival')
        check(not n.poll(due-1) and n.latched,'watchdog rollback')
    n=ready()
    check(n.receive(packet(1,7,1,9,500,[A,None]),0),'early command')
    check(n.poll(500) and n.axes[0].enabled,'execution still possible at equality')
    check(not n.receive(packet(1,7,2,9,1500,[A,None]),501)
          and not n.axes[0].enabled and n.axes[1].enabled,'missed execution')
    n=ready((1<<64)-5100)
    check(not n.receive(packet(1,7,1,9,((n.now+1000)//500)*500,[A,B]),n.now+200),
          'unrepresentable end time')

def run():
    watchdog_tests()
    profile_tests()
    late_knot_tests()
    supervised_tests()
    transfer_tests()
    invalid_inputs()
    n=ready()
    n.stop_test(True)
    n.stop_test(False)
    n.clear(False,True)
    n.clear(True,True)
    check(not n.arm(10,1,False) and not n.arm(10,2,True),'lost verification must cancel clear')
    n=ready()
    b=packet(1,7,65535,9,1000,[A,None])
    check(b.hex()==subprocess.check_output([sys.executable,'-B',str(ROOT.parent/'docs/rev-b/wire.py')],text=True).strip(),'golden')
    check(decode(b)[-1]==[A,None],'decoder')
    for bit in range(512):
        bad=bytearray(b)
        bad[bit//8]^=1<<(bit%8)
        reject(lambda:decode(bad))
        check(not n.receive(bad,0),'corrupt')
    for s in [8,10]:
        check(not n.receive(packet(1,7,1,s,1000,[A,B]),0),'session')
    check(not n.receive(packet(1,7,1,9,1000,[A,A]),0) and not n.axes[0].queue,'partial')
    check(n.receive(b,0) and not n.receive(b,1),'duplicate')
    check(n.receive(packet(1,7,0,9,2000,[A,B]),500),'wrap')
    check(not n.receive(packet(1,7,32768,9,3000,[A,B]),500),'ambiguous')
    for bad in [(999999,)+A[1:],(100000,1500000)+A[2:]]:
        check(not n.receive(packet(1,7,1,9,3000,[bad,B]),500),'knot bounds')
    check(isclose(n.tick(1000,REST)[0],.0244/.14),'spring')
    check(isclose(n.tick(2000,REST)[1],1),'torque')
    check(decode(snapshot(n,2000,2,REST,[0,1]))[-1][1][3]==1000000,'state')
    check(n.receive(packet(1,7,1,9,5000,[A,None]),4500),'one')
    n.tick(5000,REST)
    check(n.tick(5500,REST)[1]==0 and n.axes[1].support and n.axes[0].enabled,'independent expiry')
    n.tick(6000,REST,False)
    check(n.latched and not n.arm(10,6000,True),'no restart')
    n.stop_test(True)
    n.clear(False,True)
    n.clear(True,True)
    check(n.latched,'stop still asserted')
    n.stop_test(False)
    n.clear(True,True)
    check(n.latched,'held clear')
    n.clear(False,True)
    n.clear(True,True)
    check(not n.arm(9,6000,True),'replay')
    n=ready(4294967000)
    check(n.receive(packet(1,7,2,9,4294968000,[A,B]),4294967000),'time wrap')
    check(isclose(n.tick(4294968000,REST)[1],1),'time execute')
    n.tick(4294968001,[(float('nan'),0),REST[1]])
    check(not n.axes[0].enabled,'invalid sensor')
    for corrupt in (float('nan'),float('inf'),-float('inf'),2147.483648,-2147.483649):
        slots=decode(snapshot(n,n.now,3,[(corrupt,0),REST[1]],[1,1]))[-1]
        check(slots[0][:4]==(0,0,0,0) and slots[0][-1]==82 and slots[1][-1]==17,'sensor fault telemetry')
    check(decode(snapshot(n,n.now,4,REST,[0,0]))[-1][0][-1]==18,'fault persists on recovery')
    reject(lambda:snapshot(n,n.now,4,REST,[0]))
    st=Store('board/axis/motor')
    st.save(0,1)
    st.save(.001,1.01,True)
    check(st.read()['version']==1,'torn')
    st.save(.001,1.01)
    st.pages[0][0]['offset']=0
    check(st.read()['version']==1,'fallback')
    st.pages[1][1]^=1
    check(st.read() is None,'invalid both')
    reject(lambda:st.save(0,1.1))
    st=Store('axis')
    st.save(0,1)
    st.read()['gain']=0
    check(st.read()['gain']==1,'immutable read')
    st.save(.001,1)
    st.pages[0][0]['gain']=float('nan')
    check(st.read()['version']==1,'nonfinite calibration fallback')
    st.pages[0]=[{}]
    check(st.read()['version']==1,'malformed calibration fallback')
    reject(lambda:st.save(0,True))
    st=Store(['fixture','axis',1])
    st.identity[-1]=2
    st.save(0,1)
    st.pages.reverse()
    st.save(.001,1,True)
    check(st.read()['version']==1 and st.identity[-1]==1,'swapped slot torn write')
    reject(lambda:st.save(.001,1,None))
    other=Store(['fixture','axis',True])
    other.pages=st.pages.copy()
    check(other.read() is None,'typed calibration identity')
    alternate=Store(st.identity)
    alternate.save(.019,1)
    st.pages[1]=alternate.pages[1]
    check(st.read() is None,'ambiguous generation')
    reject(lambda:st.save(.001,1))
    st.pages[1]=st.pages[0]
    st.save(.002,1)
    check(st.read()['version']==2,'identical replicas')
    edge=Recorder()
    z=(0,0)
    edge.push(0,z,z,z)
    read=edge.chunks()
    edge.push(500,z,z,z)
    check(len(recover(read,1))==1,'freeze at request')
    edge.push(1000,(1<<31,0),z,z,True)
    check(edge.first==(1000,1) and edge.gaps==1,'capture despite payload overflow')
    for when,bad in [(1000,z),(500,z),(1500,None),(2000,(True,0)),(2500,z+z)]:
        edge.push(when,z,z,bad,2)
    for j in range(51):edge.push(3000+j*500,z,z,z,3)
    records=recover(edge.chunks(),52)
    check(edge.first==(1000,1) and edge.gaps==7 and records[-1][0]==27500,
          'invalid history isolated')
    reject(lambda:recover(edge.chunks(),201))
    reject(lambda:recover(edge.chunks(),51))
    reject(lambda:recover([(0,None,0)],1))
    duplicate=list(edge.chunks())[0][1][:32]*2
    from zlib import crc32
    reject(lambda:recover([(0,duplicate,crc32(duplicate))],2))
    r=Recorder()
    def simulate(trace):
        n=ready()
        result=[]
        for j in range(600):
            t=j*500
            if j%2==0 and j<200:check(n.receive(packet(1,7,j,9,t+2000,[A,B]),t),'queue')
            a=n.tick(t,REST,j<200)
            result.append(tuple(round(x*1e6) for x in a))
            if trace:trace.push(t,[0,0],[0,0],result[-1],j if n.latched else 0)
        return result
    results=simulate(r)
    check(results==simulate(None),'backpressure')
    chunks=list(r.chunks())
    records=recover(chunks,200)
    check(r.first==(100000,200) and r.gaps==350 and [x[-2:] for x in records]==results[50:250],'pinned history')
    reject(lambda:recover(chunks[1:],200))
    reject(lambda:recover(chunks[:-1],200))
    reject(lambda:recover([(0,b'x',0)],1))
    return dict(corrupt_rejected=512,record_bytes=len(records)*32,unrecorded=r.gaps,
                first_fault_us=r.first[0],ticks=len(results))

if __name__=='__main__':print(run())
