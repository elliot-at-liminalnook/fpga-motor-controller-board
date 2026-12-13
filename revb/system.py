"""Scheduled motion through contact and serialized motor model. No device drivers."""
from math import pi,exp,sin,cos,atan2,sqrt
from cases import check,P,H,kt
from control import packet
from integration import ready
from trace import Recorder

def plant(stiff,loss=None,record=True):
    profiles=(P,H)
    n=ready()
    r=Recorder()
    x=[0.,0.]
    v=[0.,0.]
    current=[0.,0.]
    q=[0.,0.]
    out=[]
    peak=[0.,0.]
    dt=1/20000
    for j in range(8000):
        t=50*j
        if j%20==0 and (loss is None or t<loss):
            a=(30000,0,0,400000,20000,1,50)
            b=(50000,0,0,15000000,2000000,2,50)
            check(n.receive(packet(1,7,j//20,9,t+2000,[a,b]),t),'command')
        if j%10==0:
            q=n.tick(t,list(zip(x,v)))
            if record:r.push(t,*[[round(z*1e6) for z in values] for values in (x,v,current)],int(not n.axes[0].enabled))
        for i,p in enumerate(profiles):
            current[i]+=(1-exp(-2*pi*1000*dt))*(q[i]-current[i])
            # Contact spring at 0.02 rad, unilateral. H is an unloaded inertial reference.
            force=stiff*max(x[i]-.02,0) if i==0 else 0
            torque=current[i]*kt(p)-force-(.002 if i==0 else .4)*v[i]
            v[i]+=dt*torque/p['inertia']
            x[i]+=dt*v[i]
            peak[i]=max(peak[i],abs(x[i]))
        if j%10==0:out.append((t,*x,*q))
    if loss:
        check(not any(q) and n.axes[1].support and r.first==(loss+4000,1),'timeout')
    return out,peak

def network(axes,burst=1):
    # Store and forward. Worst admitted edge queue is one full diagnostic frame.
    nodes=axes//2
    deliveries=[]
    for i in range(nodes):
        arrive=(i+1)*134*8/1000+burst*1542*8/100+134*8/100+15
        offset=(-1 if i%2 else 1)*(.25+.5+.5+.5+.75)
        deliveries.append((arrive,2000+offset))
    return dict(nodes=nodes,mbps=nodes*134*8/1000,latest_us=deliveries[-1][0],
                skew_bound_us=max(t for _,t in deliveries)-min(t for _,t in deliveries),
                deadline_met=all(a<t for a,t in deliveries))

def response(p,f):
    # Local pure torque command. One interaction tick latency, 1 kHz first-order current plant.
    coeff=1-exp(-2*pi*1000/20000)
    current=q=0.
    s=c=0.
    for j in range(8000):
        theta=2*pi*f*j/20000
        if j%10==0:q=sin(2*pi*f*(j-10)/20000)
        current+=coeff*(q-current)
        if j>=4000:
            s+=current*sin(theta)*kt(p)
            c+=current*cos(theta)*kt(p)
    return sqrt(s*s+c*c)/2000/kt(p),atan2(c,s)*180/pi

def run():
    net=[network(n,b) for n in (24,48) for b in (1,17)]
    check([x['deadline_met'] for x in net]==[True,False,True,False],'network load')
    check(abs(net[2]['mbps']-25.728)<1e-7,'rate')
    contact=[]
    for stiff in (.1,20,200):
        trace,peak=plant(stiff)
        check(trace==plant(stiff,record=False)[0],'trace changes dynamics')
        check(max(abs(x[3]) for x in trace)<=2 and max(abs(x[4]) for x in trace)<=30,'limits')
        check(trace[3][3]==0 and abs(trace[4][3]-.012/.14)<1e-10,'epoch')
        contact.append(dict(spring_Nm_rad=stiff,peak=peak,final=trace[-1][1:3],
                            last50ms_span=max(x[1] for x in trace[-100:])-min(x[1] for x in trace[-100:])))
    plant(20,100000)
    response50=response(P,50)
    check(.98<response50[0]<1,'torque response')
    return dict(contact=contact,network=net,ideal_torque_at_50Hz=response50)
if __name__=='__main__':print(run())
