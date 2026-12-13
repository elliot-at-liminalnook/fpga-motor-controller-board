"""Offline loss of power. Downward angular velocity and gravity torque are positive."""
from math import isclose, degrees, radians, sqrt, isfinite
from itertools import product
from cases import H,check
from control import valid_time

def descent(speed,load,delay,brake,holding,capacity,inertia=H['inertia']):
    """All torques and inertia referred to the joint. No credit for powered torque."""
    if not all(isfinite(x) and x>=0 for x in (speed,load,delay,brake,holding,capacity,inertia)) or not inertia:
        raise ValueError('invalid falling load')
    v=speed+load*delay/inertia
    free=delay*(speed+v)/2
    result=dict(speed=speed,load_Nm=load,delay_ms=1000*delay,brake_Nm=brake,
                v_at_contact=v,free_deg=degrees(free),static_margin_Nm=holding-load,
                travel_deg=None,work_J=None,stop_ms=None)
    if v>0 and brake<=load:return dict(result,status='runaway')
    t=inertia*v/(brake-load) if v else 0
    slip=v*t/2
    work=brake*slip
    check(isclose(work,.5*inertia*speed**2+load*(free+slip),abs_tol=1e-9),'work balance')
    if work>capacity:status='work_exceeded'
    elif holding<=load:status='no_static_margin'
    else:status='bounded_model'
    return dict(result,travel_deg=degrees(free+slip),work_J=work,
                stop_ms=1000*(delay+t),status=status)

def delay_limit(travel,speed,load,brake,inertia):
    # From B*(w*d + a*d^2/2) + J*w^2/2 <= (B-load)*travel
    if brake<=load or load<=0:raise ValueError('requires positive gravity and deceleration')
    distance=((brake-load)*travel-.5*inertia*speed**2)/brake
    if distance<0:return None
    if distance==0:return 0.
    return 2*distance/(speed+sqrt(speed**2+2*load*distance/inertia))

class Support:
    """Fail-closed simulation of a spring brake release request, never a force sensor."""
    def __init__(self,fresh_us=1000,release_us=20000):
        if any(type(x) is not int or x<=0 for x in (fresh_us,release_us)):
            raise ValueError('invalid support timing')
        self.fresh_us,self.release_us=fresh_us,release_us
        self.reset()

    def reset(self):
        self.now=self.sample=-1
        self.started=None
        self.engaged_proof=self.opened=False
        self.previous=True
        self.failed=False

    def update(self,request,permitted,rail,torque_proven,applied,released,expired=False,
               *,now_us,sample_us):
        # Sample stamp covers a coherent acquisition including independent torque proof.
        # Receipt time alone cannot renew proof. All time values are local microseconds.
        valid=(valid_time(now_us) and valid_time(sample_us)
               and now_us>=self.now and 0<=sample_us<=now_us and self.sample<sample_us
               and now_us-sample_us<self.fresh_us)
        if type(now_us) is int:self.now=max(self.now,now_us)
        gap=self.sample>=0 and valid and now_us-self.sample>=self.fresh_us
        if valid:self.sample=sample_us
        timeout=(self.started is not None and not self.opened and valid
                 and now_us-self.started>=self.release_us)
        edge=request is True and self.previous is False
        self.previous=request
        self.failed=(not valid or gap or timeout or not all(type(x) is bool for x in
            (request,permitted,rail,torque_proven,applied,released,expired))
            or not permitted or not rail or not torque_proven or expired or (applied and released)
            or (self.started is None and released) or (self.opened and not released)
            or (self.started is not None and (not request or (released and sample_us<=self.started))))
        if self.failed:
            self.started=None
            self.engaged_proof=False
        elif not request:
            self.started=None
            self.engaged_proof=applied and not released
        elif edge and self.engaged_proof and applied:
            self.started=now_us
            self.engaged_proof=False
        self.opened=self.started is not None and released and not applied
        return self.started is not None,self.opened

def timing_checks():
    for fault in ('stale','duplicate','future','rollback','gap','late','precommand','invalid'):
        s=Support(fresh_us=1000,release_us=2000)
        def step(t,sample,request,opened,torque=True):
            return s.update(request,True,True,torque,not opened,opened,
                            now_us=t,sample_us=sample)
        step(0,0,False,False)
        check(step(500,250,True,False)==(True,False),'begin')
        if fault=='late':
            for t in (750,1250,1750,2250):
                check(s.update(True,True,True,True,False,False,now_us=t,sample_us=t)
                      ==(True,False),'transition')
        now,sample={'stale':(2000,1000),'duplicate':(600,250),'future':(600,700),
                    'rollback':(450,400),'gap':(1250,1250),'late':(2500,2500),
                    'precommand':(600,450),'invalid':(600,600)}[fault]
        check(step(now,sample,True,True,None if fault=='invalid' else True)==(False,False),fault)
        check(step(3000,3000,True,True)==(False,False),'held after '+fault)
        step(3200,3200,False,False)
        check(step(3300,3300,True,False)==(True,False),'fresh transfer')
        for t in range(3400,6000,100):
            check(step(t,t,True,True)==(True,True),'confirmed release persists')

def fixture():
    s=Support()
    ticks=iter(range(0,5000,100))
    def update(*args,**kwargs):
        t=next(ticks)
        return s.update(*args,**kwargs,now_us=t,sample_us=t)
    return s,update

def run():
    timing_checks()
    cases=[descent(v,g,d,b,b,40) for v,g,d,b in
           product((0,1,12),(3,9),(.005,.020,.050),(0,6,18,36))]
    check(descent(0,3,.02,18,18,40)['status']=='bounded_model','standstill')
    check(descent(1,3,.02,18,2,40)['status']=='no_static_margin','holding failure')
    check(descent(12,3,.02,18,18,1)['status']=='work_exceeded','work')
    check(descent(1,3,.02,3,18,40)['status']=='runaway','insufficient deceleration')
    check(abs(descent(0,3,.02,18,18,40)['work_J']-.0108)<1e-10,'hand example')
    limits=[]
    for load,speed in product((3,9),(0,1,12)):
        t=delay_limit(radians(1),speed,load,18,.2)
        if t is not None:
            check(abs(descent(speed,load,t,18,18,40)['travel_deg']-1)<1e-9,'delay inversion')
        limits.append(dict(speed=speed,load_Nm=load,max_delay_ms=None if t is None else 1000*t))
    for fault in ['rail','permitted','torque_proven','expired','contradiction','released']:
        s,update=fixture()
        data=dict(rail=True,permitted=True,torque_proven=True,applied=True,released=False)
        check(update(True,**data)==(False,False),'held release request')
        update(False,**data)
        check(update(True,**data)==(True,False),'wait for release')
        data.update(applied=False,released=True)
        check(update(True,**data)==(True,True),'released')
        bad=data.copy()
        if fault=='contradiction':bad['applied']=True
        else:bad[fault]=fault=='expired'
        check(update(True,**bad)==(False,False),'drop release on fault')
        check(update(True,**data)==(False,False),'no automatic restart')
    # Exercise real protocol expiry and shared veto with the H profile.
    from integration import ready, REST
    for reason in ('timeout','shared'):
        node=ready()
        axis=node.axes[1]
        s,update=fixture()
        update(False,axis.enabled,True,True,True,False)
        update(True,axis.enabled,True,True,True,False)
        check(update(True,axis.enabled,True,True,False,True)[1],'motion')
        now=5000 if reason=='timeout' else 300
        node.tick(now,REST,healthy=reason!='shared')
        check(axis.support and not axis.enabled,'passive support requested')
        check(s.update(True,axis.enabled,True,True,False,True,now_us=now,sample_us=now)==(False,False),'withdraw release')
    # Contrast a brake alone with an always-present counterbalance at one posture.
    alternatives=[]
    for speed,offset in product((0,1,12),(0,6,9)):
        trial=descent(speed,9-offset,.020,18,18,40)
        alternatives.append(dict(counterbalance_Nm=offset,**trial))
        if not speed and offset==9:check(trial['travel_deg']==0,'balanced rest')
        if speed==12:check(trial['travel_deg']>1,'momentum remains')
    return dict(trials=cases,one_degree_example=limits,counterbalance=alternatives)
if __name__=='__main__':print(run()['one_degree_example'])
