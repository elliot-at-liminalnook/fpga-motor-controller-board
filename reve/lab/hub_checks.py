"""Check the shared-source extension before comparing architectures."""
from itertools import product
from . import hub as h
from .hub import check,np,r,d,p,f,tr,DT,receipt,replace,Source,astuple,EVIDENCE

INPUTS=[*h.INPUTS,__file__]


def exact():
    rows=[]
    # No change of topology during the test. The last case has a permanently
    # conducting brake and a blocking diode. The source contributes zero.
    for R,C,demand in product((.005,.015,.030),(.0008,.0032),
                                (80.,-45.,-35.,-20.)):
        accept=int(demand==-45.)
        dump=demand==-35.
        src=Source(resistance=R,capacity=C,accept=accept,brake=2. if dump else 0.,
                   on=0. if dump else 2.35,off=-.5 if dump else .75,delay=0.)
        settings=np.array(astuple(src),dtype='f8')
        for us in (1.,.5,.25):
            dt=us*1.e-6
            n=round(.23e-3/dt)
            t=np.arange(1,n+1)*dt
            current=np.full(n,demand)
            traces=np.zeros((n,5))
            check(h.OPEN(n,dt,settings.ctypes.data,len(settings),current.ctypes.data,
                         traces.ctypes.data)==0,'supply calculation')
            v=src.voc
            initial=.5*C*v*v
            if accept or demand>0.:
                tau=R*C
                end=v-demand*R
                # Branch current is imposed. The integral of common voltage
                # gives branch work and first and second moments of battery current.
                integral=t*end+demand*R*tau*(-np.expm1(-t/tau))
                volts=end+demand*R*np.exp(-t/tau)
                supply=demand*v*(t+tau*np.expm1(-t/tau))
                loss=supply-demand*integral+initial-.5*C*volts**2
                sink=np.zeros(n)
            else:
                supply=loss=np.zeros(n)
                if dump:
                    z=src.brake
                    tau=z*C
                    end=-demand*z
                    volts=end+(v-end)*np.exp(-t/tau)
                    integral=end*t-(v-end)*tau*np.expm1(-t/tau)
                    sink=initial-.5*C*volts**2-demand*integral
                else:
                    volts=v-demand*t/C
                    sink=np.zeros(n)
            diff=traces-np.column_stack((volts,np.maximum(supply,0.),np.maximum(-supply,0.),
                                         sink,loss))
            err=np.max(abs(diff),axis=0)
            within=err[0]<.0013 and max(err[1:])<.00002
            if us<=.5:check(within,'passive mismatch')
            rows.append(dict(R=R,C=C,I=demand,step_us=us,dump=int(dump),accept=accept,
                 V=err[0],source=err[1],return_J=err[2],sink=err[3],wire=err[4],ok=int(within)))
    return rows


def baseline():
    rows=[]
    for motor,gear,blend in (('H',8,-1.),('M83',12,-1.),('M83',8,.25)):
        port,parts=h.port('development',10102,motor,gear,blend=blend,
                     amps=49.9 if blend>0. else 60.)
        fixed=Source(resistance=0.,brake=0.,accept=1)
        x,z,v,w,m=port
        tr.ENTER(blend)
        status,old,trace,summary,_=f.evaluate(w,x,z,v)
        for copies in [1,3]:
            code,g,log,a,b,c=h.evaluate(fixed,[port]*copies,1)
            check(status==code==0,'unavailable baseline')
            for i in range(copies):
                check(all(np.array_equal(a[k][i],t)for k,t in trace.items()),'feeder drift')
                for k,L in [('net','net_W'),('q','q'),('u','u'),('peak','peak'),
                               ('torque','torque'),('clips','clip')]:
                    check(np.array_equal(b[k][i],old[L]),('control drift',k))
                check(all(t==c[k][i]for k,t in summary.items()),'summary drift')
            rows.append(dict(motor=motor,gear=gear,blend=blend,identical=copies,ticks=len(log['end']),
                             peak=max(c['peak']),input=g['branches'],nominal=summary['input']))
    return rows


def symmetry():
    a=h.port('development',10102)[0]
    b=h.port('development',10103,'M83',8,amps=49.9,blend=.25)[0]
    x=h.evaluate(Source(),[a,b],100)
    y=h.evaluate(Source(),[b,a],100)
    check(x[0]==y[0]==0 and x[1]==y[1] and all(np.array_equal(x[2][k],y[2][k])
          for k in x[2]),'supply permutation')
    for k in range(3,6):
        for name,v in x[k].items():
            check(np.array_equal(v,y[k][name][::-1]),('device order',name))
    two=replace(Source(),resistance=.0075,capacity=.0016,brake=1.)
    single=h.evaluate(Source(),[a],100)
    double=h.evaluate(two,[a,a],100)
    check(all(np.array_equal(single[3][k][0],double[3][k][0])for k in single[3]),
          'parallel scaling')
    check(abs(single[1]['dump']*2.-double[1]['dump'])<1.e-9,'parallel energy')
    return dict(ticks=len(x[2]['end']),symmetry=double[1]['dump'],
                common=x[1]['dump'],mirror=y[1]['dump'])


def verify():
    a=exact()
    print('passive',len(a),max(t['V']for t in a))
    b=baseline()
    print('clones',b)
    return a,b,symmetry()


if __name__=='__main__':
    h.connect()
    with p.j.extended():print(verify()[-1])
