"""Offline branch arbitration. Trusted manager clock in us, signed integer mA.
Positive is draw. Negative is return. No authority to connect a battery.
"""
from dataclasses import dataclass,replace
from itertools import product
import csv,sys
from cases import check
from control import valid_time
from protection import grant

LEASE=5000
SKEW=5

def milli(x):
    return type(x) is int and -(1<<31)<x<(1<<31)

def split(request,budget):
    """Integer water filling, never round above the available grant."""
    out=[0]*len(request)
    for j,i in enumerate(sorted(range(len(request)),key=request.__getitem__)):
        out[i]=min(request[i],budget//(len(request)-j))
        budget-=out[i]
    return out

@dataclass(frozen=True)
class Offer:
    session:int
    branch:int
    serial:int
    issued:int
    expires:int
    value:int

    def valid(self,session):
        return (valid_time(self.session) and self.session==session
                and type(self.branch) is int and self.branch>=0
                and valid_time(self.serial) and self.serial>0
                and valid_time(self.issued) and valid_time(self.expires)
                and 0<self.expires-self.issued<=LEASE and milli(self.value))

class Branch:
    """Authenticated offers only. Clock health must cover the entire active lease."""
    def __init__(self,session,branch,*,response_us):
        if not valid_time(session) or not session or type(branch) is not int or branch<0:
            raise ValueError('identity')
        # Include the worst polling interval plus sensing, actuation and
        # current settling. Zero is only for the instantaneous reference.
        if not valid_time(response_us) or response_us+SKEW>=LEASE:
            raise ValueError('response budget')
        self.lead=response_us+SKEW
        self.session,self.branch=session,branch
        self.now=-1
        self.serial=0
        self.offer=None
        self.locked=False

    def current(self,now,synchronized=True):
        if not valid_time(now) or now<self.now or synchronized is not True:
            self.locked=True
        if self.locked:
            self.offer=None
            return 0
        self.now=now
        if self.offer and now+self.lead>=self.offer.expires:self.offer=None
        return self.offer.value if self.offer else 0

    def apply(self,offer,now,synchronized=True):
        self.current(now,synchronized)
        if (self.locked or type(offer) is not Offer or not offer.valid(self.session)
            or offer.branch!=self.branch or offer.serial<=self.serial
            or offer.issued>now+SKEW or offer.expires<=now+self.lead):return False
        self.serial=offer.serial
        self.offer=offer
        return True

class Manager:
    """Fixed net limits after reserves. Reboot requires isolation or a drained epoch."""
    def __init__(self,count,session,draw,charge):
        if (type(count) is not int or not 1<=count<=254 or not valid_time(session)
            or not session or not all(milli(x) and x>=0 for x in (draw,charge))):
            raise ValueError('branch configuration')
        self.session=session
        self.budgets=(draw,charge)
        self.pending=[[] for _ in range(count)]
        self.serial=0
        self.last_stamp=self.last_offer=self.now=-1
        self.locked=False

    def advance(self,now):
        if not valid_time(now) or now<self.now:self.locked=True
        if self.locked:return False
        self.now=now
        for i,queue in enumerate(self.pending):
            self.pending[i]=[p for p in queue if p.expires>now]
        return True

    def acknowledge(self,offer,now):
        # Only after local enforcement of this exact reduction and rejection
        # of all earlier serials. Never release later, unacknowledged offers.
        if (not self.advance(now) or type(offer) is not Offer or not offer.valid(self.session)
            or offer.branch>=len(self.pending)):return False
        q=self.pending[offer.branch]
        if offer not in q:return False
        self.pending[offer.branch]=[p for p in q if p.serial>=offer.serial]
        return True

    def reserved(self,sign):
        return [max([0]+[sign*p.value for p in q]) for q in self.pending]

    def issue(self,request,stamp,now):
        if (not self.advance(now) or now<=self.last_offer or not valid_time(stamp)
            or stamp<=self.last_stamp or not 0<=now-stamp<LEASE or not valid_time(stamp+LEASE)
            or type(request) not in (tuple,list) or len(request)!=len(self.pending)
            or not all(map(milli,request)) or not valid_time(self.serial+1)):return ()
        values=[0]*len(request)
        for sign,budget in zip((1,-1),self.budgets):
            used=self.reserved(sign)
            goal=split([max(0,sign*x) for x in request],budget)
            # A branch may reuse its own reservation, never another branch's.
            extra=split([max(0,g-u) for g,u in zip(goal,used)],budget-sum(used))
            for i,g in enumerate(goal):values[i]+=sign*min(g,used[i]+extra[i])
        self.serial+=1
        self.last_offer,self.last_stamp=now,stamp
        out=tuple(Offer(self.session,i,self.serial,now,stamp+LEASE,v) for i,v in enumerate(values))
        for q,p in zip(self.pending,out):q.append(p)
        for s,b in zip((1,-1),self.budgets):check(sum(self.reserved(s))<=b,'overcommit')
        return out

def regression():
    for full in (60000,-15000):
        # Stateless allocation alone double-spends if the reduction is lost.
        first=grant(60000,15000,0,0,[full,0])
        second=grant(60000,15000,1000,1000,[0,full])
        check(first[0]+second[1]==2*full,'delayed release counterexample')
        m=Manager(2,77,60000,15000)
        old=m.issue([full,0],100,100)
        zero=m.issue([0,full],1100,1100)
        check(all(x.value==0 for x in zero),'outstanding grant')
        for bad in (None,replace(zero[0],session=76),replace(zero[0],branch=-1),
                    replace(zero[0],value=False),replace(zero[0],expires=7000)):
            check(not m.acknowledge(bad,1100),'bad confirmation')
        check(m.issue([0,full],5099,5099)[1].value==0,'last outstanding microsecond')
        check(m.issue([0,full],5100,5100)[1].value==full,'expiry')
        for offset in (-5,0,5):
            b=Branch(77,0,response_us=0)
            check(b.apply(old[0],100+offset) and b.current(1100+offset)==full,'issue')
            check(b.current(5100+offset)==0,'skewed expiry')
            check(not b.apply(old[0],5101+offset),'expired replay')
        m=Manager(2,77,60000,15000)
        b=Branch(77,0,response_us=0)
        x=m.issue([full,0],0,0)
        z=m.issue([0,full],100,100)
        check(b.apply(z[0],100) and not b.apply(x[0],100),'reordered offer')
        check(m.acknowledge(z[0],110) and m.issue([0,full],111,111)[1].value==full,'ack')
        check(not m.acknowledge(x[0],120),'old ack')
        check(not b.apply(z[0],121,False) and b.locked,'lost local clock')
    # A late acknowledgment of zero cannot discard a later grant in transit.
    m=Manager(2,77,60,15)
    z=m.issue([0,0],0,0)
    m.issue([60,0],1,1)
    check(m.acknowledge(z[0],2) and m.issue([0,60],3,3)[1].value==0,'late ack')
    check(not m.issue([0,1],3,4) and not m.issue([0,1],2,4),'stale demand')
    for bad in ([False,1],[1,None],None,[1],[2**31,1]):
        check(not m.issue(bad,4,4),'malformed demand')
    check(not m.issue([0,1],5,4) and not m.issue([0,1],0,5000),'bad timestamp')
    check(not m.issue([1,1],1,1) and not m.issue([1,1],5001,5001),'clock latch')

def interleavings():
    # Exhaustive bounded delivery histories. Each offer is dropped, installed,
    # or installed and acknowledged. Probe delayed copies after each update.
    for actions in product(range(3),repeat=6):
        m=Manager(2,11,60,15)
        clients=[Branch(11,i,response_us=0) for i in range(2)]
        buffered=[]
        for k,demand in enumerate(([60,-15],[-15,60],[60,-15])):
            now=100+1000*k
            offers=m.issue(demand,now,now)
            for j,offer in enumerate(offers):
                action=actions[2*k+j]
                if action:
                    check(clients[j].apply(offer,now),'delivery')
                    if action==2:check(m.acknowledge(offer,now),'receipt')
                else:buffered.append(offer)
            for offer in reversed(buffered):
                if offer.issued<now:clients[offer.branch].apply(offer,now)
            for sign,limit in zip((1,-1),m.budgets):
                actual=[max(0,sign*b.current(now)) for b in clients]
                check(sum(actual)<=limit and all(x<=r for x,r in zip(actual,m.reserved(sign))),
                      'mixed delivery history')

def exercise(count,period,delivery):
    # Hot set moves through quarters of the robot. The next quarter brakes.
    # Synthetic workload is the same for each delivery model.
    m=Manager(count,42,60000,15000)
    clients=[Branch(42,i,response_us=0) for i in range(count)]
    offsets=[(-5,5,0)[j%3] for j in range(count)]
    delivered=returned=fixed=static_return=0
    flight=[]
    peak_in=peak_out=0
    for k in range(240):
        now=10000+1000*k
        shift=(k//period)%4
        requests=[(12000,-4000,0,0)[(j-shift)%4] for j in range(count)]
        tx=m.issue(requests,now,now)
        check(len(tx)==count,'incomplete batch')
        for j,offer in enumerate(tx):
            # Correlated loss of reductions, delays beyond expiry and duplicates.
            if delivery=='drop' and not offer.value and k%5:continue
            late=delivery=='reorder' and (j+3*k)%7==0
            flight.append((k+(6 if j%3 else 2) if late else k,offer))
            if late:flight.append((k+7,offer))
        for due,offer in reversed(flight):
            if due!=k:continue
            j=offer.branch
            if clients[j].apply(offer,now+offsets[j]) and delivery!='no_ack':
                # Zero plant settling time in this allocation-only experiment.
                check(m.acknowledge(offer,now),'authenticated receipt')
        flight=[p for p in flight if p[0]>k]
        actual=[b.current(now+offsets[i]) for i,b in enumerate(clients)]
        for sign,budget in zip((1,-1),m.budgets):
            reserved=m.reserved(sign)
            check(all(sign*x<=u for x,u in zip(actual,reserved)) and sum(reserved)<=budget,'active cap')
        peak_in=max(peak_in,sum(max(0,v) for v in actual))
        peak_out=max(peak_out,sum(max(0,-v) for v in actual))
        for x,v in zip(requests,actual):
            delivered+=max(0,min(x,v))
            returned+=max(0,min(-x,-v))
            fixed+=max(0,min(x,60000//count))
            static_return+=max(0,min(-x,15000//count))
    return [round(x/240000,6) for x in (delivered,returned,fixed,static_return)]+[peak_in/1000,peak_out/1000]

def run():
    regression()
    interleavings()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('nodes phase_ms delivery mean_draw_A mean_return_A fixed_draw_A fixed_return_A peak_draw_A peak_return_A'.split())
    for count,period,delivery in product((12,24),(1,4,20),('clean','no_ack','drop','reorder')):
        w.writerow([count,period,delivery,*exercise(count,period,delivery)])
if __name__=='__main__':run()
