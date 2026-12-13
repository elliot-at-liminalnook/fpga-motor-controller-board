"""V3/V4. SI units. Explicit counterexamples, never authorizes physical operation."""
from math import cos, pi, sqrt, exp, log, isfinite
from itertools import product
from cases import H,P,kt,check

def allocate(request,limit):
    # Water filling. Redistribute spare branch capacity to active loads.
    if not isfinite(limit) or limit<0 or any(not isfinite(x) or x<0 for x in request):raise ValueError('unsigned budget')
    grant=[0.]*len(request)
    for j,i in enumerate(sorted(range(len(request)),key=request.__getitem__)):
        grant[i]=min(request[i],limit/(len(request)-j))
        limit-=grant[i]
    return grant

def precharge(n,load,v0=0,v=50.4,r=4.7):
    # This equation models forward charging only. Return zero when already matched.
    if (type(n) is not int or n<1 or not all(isfinite(x) for x in (load,v0,v,r))
        or load<0 or v<=.5 or v0<0 or r<=0):raise ValueError('invalid precharge model')
    if v0>v:return None
    if v0>=v-.5:return 0.
    vinf=v-r*n*load
    if vinf<=v-.5:return None
    return r*n*.00173*log((vinf-v0)/(vinf-v+.5))

def stop(count=2,gravity=3,banks=1,ramp=12,dt=.00002):
    # One isolated node, no battery current permitted. No friction assumed.
    j=H['inertia']
    w=H['speed']
    initial=count*j*w*w/2
    t=angle=heat=loss=0.
    v0=50.4
    cap=.00173
    link0=link=cap*v0*v0/2
    peak=v0
    on=False
    while w>0 and t<2.:
        effort=kt(H)*H['continuous']*min(1,(1+int(t*20000+1e-8))/ramp)
        accel=(gravity-effort)/j
        h=min(dt,-w/accel) if accel<0 else dt
        advance=h*(w+.5*h*accel)
        angle+=advance
        w=max(0.,w+h*accel)
        if w<1e-10:w=0
        t+=h
        work=effort*advance*count
        loss+=work*.2
        link+=work*.8
        v=sqrt(2*link/cap)
        peak=max(peak,v)
        if v>=58:break
        on=v>52 if on else v>=54
        if on:
            dumped=link*(1-exp(-2*h*banks/(6*cap)))
            link-=dumped
            heat+=dumped
    residual=initial+gravity*angle*count-(count*j*w*w/2+loss+heat+link-link0)
    check(abs(residual)<1e-7,'conservation')
    return dict(count=count,banks=banks,ramp=ramp,load_Nm=gravity,time_s=t,travel_rad=angle,
                peak_V=peak,dump_J=heat,remaining_rad_s=w,rest=w==0,retention_proven=False)

def thermal(p,angle,other,cooling,ambient,amps):
    # Separate static junction and shared plate steady temperatures.
    def loss(a):
        phase=[(amps*cos(a+k*2*pi/3))**2 for k in range(3)]
        check(abs(sum(phase)-1.5*amps**2)<1e-8,'three-phase')
        return sum(phase)*(p['fet']+p['shunt'])+.05*amps,max(phase)*p['fet']
    watts,hot=loss(angle)
    return ambient+cooling*(watts+loss(other)[0]+2)+hot*3

def budget(p,a,b,cool,ambient,start):
    steady=thermal(p,a,b,cool,ambient,p['continuous'])
    final=thermal(p,a,b,cool,ambient,p['peak'])
    # One-pole sensitivity. 2 s trial pole and 110 C policy threshold.
    tau=2.
    end=lambda t:final+(start-final)*exp(-t/tau)
    limit=110
    duration=0 if start>=limit else (None if final<=limit else tau*log((final-start)/(final-limit)))
    return steady,duration,end(.24),end(2.)

def run():
    check(allocate([1,50],30)==[1,29] and allocate([50,50],30)==[15,15],'grant')
    check(allocate([1,50],0)==[0,0],'expired')
    check(precharge(24,0,50)==0 and precharge(24,0,51) is None,'charged or reversed')
    check(abs(precharge(24,0)-.900)<.001 and precharge(24,.075) is None,'precharge')
    scenarios=[]
    for n,g,k,r in product([1,2],[0,3],[0,1,2],[1,12]):
        x=stop(n,g,k,r)
        fine=stop(n,g,k,r,.00001)
        check(x['rest']==fine['rest'] and abs(x['peak_V']-fine['peak_V'])<.15,'timestep')
        if x['rest'] and r==1:
            check(abs(x['time_s']-2.4/(17.28-g))<1e-8,'constant braking')
        check(x['rest']==bool(k),'lost sink')
        scenarios.append(fine)
    hot={}
    for key,p in [('P',P),('H',H)]:
        for label,c in [('sink',1.),('frame',2.),('fan_loss',5.)]:
            rows=[budget(p,a*pi/12,b*pi/12,c,amb,start) for a,b,amb,start in
                  product(range(12),range(12),[25,45],[25,80,105])]
            hot[key+'_'+label]=dict(max_continuous_C=max(x[0] for x in rows),
                    min_seconds=min((x[1] for x in rows if x[1]!=None),default=None),
                    hot_240ms_C=max(x[2] for x in rows),hot_2s_C=max(x[3] for x in rows))
    return dict(thermal=hot,stops=scenarios,passive_24_nodes_s=precharge(24,0))

if __name__=='__main__':
    d=run()
    print(d['thermal'],d['stops'][-3])
