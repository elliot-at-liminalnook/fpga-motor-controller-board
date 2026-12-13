"""Communication, recording, and feedback injected failures."""
from cases import P,H,check,ROOT
from control import Node,packet,Store,_Schedule,SupportSample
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
        check(n.receive(packet(1,7,1,9,500,[A,B]),250),'fresh command')
        check(all(n.tick(500,REST,support=(None,released(500)))),'both moving')
        check(n.receive(packet(1,7,2,9,1500,[A,B]),550),'queued movement')
    n=ready(controller=Node)
    check(not n.receive(packet(1,7,1,9,500,[None,B]),0),'movement before proof')
    check(n.receive(packet(1,7,1,9,500,[A,None]),0),'unloaded access')
    result=n.tick(500,REST)
    check(result[0]>0 and result[1]==0 and n.axes[1].support,'missing support')
    n=ready(500,Node)
    n.tick(500,REST,support=(None,held(499)))
    check(not n.axes[1].enabled,'pre-arm proof')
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

def run():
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
