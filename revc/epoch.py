"""Test the timing contract independently of progress on either control CPU."""
from dataclasses import dataclass
import argparse
from .alignment import MINIMUM,MAXIMUM,EARLIEST,THRESHOLD,Sync
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import tab,rounded,save


@dataclass
class Window:
    # Time is absolute outside the timer. Capture sees a 16-bit counter.
    # An autonomous compare event has to expire before a counter wraps.
    mark:int
    seq:int
    clock_ok:bool=True
    pending:bool=True
    valid:int=0
    on:bool=False
    reason:str=''
    stopped:int=-1

    def __post_init__(self):
        if not self.clock_ok:self.veto(self.mark,'clock')

    def veto(self,t,why):
        if not self.reason:
            self.reason=why
            self.stopped=t
            self.on=False
        return False

    def advance(self,t):
        need(t>=self.mark,'Backward hardware time')
        if self.reason:return False
        if not self.clock_ok:return self.veto(t,'clock')
        limit=THRESHOLD if self.pending else MAXIMUM
        if t>self.mark+limit:
            return self.veto(self.mark+limit+1,'no report' if self.pending else 'no marker')
        return True

    def next_mark(self,t):
        if not self.advance(t):return
        if self.pending:return self.veto(t,'overlap')
        if ((t-self.mark)&65535)<MINIMUM:return self.veto(t,'early marker')
        self.mark=t
        self.seq=(self.seq+1)&0xffffffff
        self.pending=True

    def complete(self,t,seq,valid=True):
        if not self.advance(t):return
        if not self.pending:return self.veto(t,'duplicate')
        if ((t-self.mark)&65535)<EARLIEST:return self.veto(t,'early report')
        if seq!=self.seq or not valid:return self.veto(t,'wrong data')
        self.pending=False
        self.valid+=1

    def restart(self,t,fresh,proof):
        if self.advance(t) and fresh and proof and self.valid>=2 and not self.pending:
            self.on=True


def exercise(base,interval,fault):
    q=Window(base,0xfffffffe,clock_ok=fault!='bad clock')
    q.complete(base+EARLIEST,0xfffffffe)
    q.restart(base+THRESHOLD,True,True)
    need(not q.on,'Unqualified start')
    q.next_mark(base+interval)
    q.complete(base+interval+THRESHOLD,0xffffffff)
    q.restart(base+interval+THRESHOLD,False,True)
    q.restart(base+interval+THRESHOLD,True,False)
    need(not q.on,'Bad startup proof')
    q.restart(base+interval+THRESHOLD,True,True)
    need(q.on==(fault!='bad clock'),'Qualification')
    end=base+interval
    t=end+interval
    if fault=='missing':q.advance(end+MAXIMUM+1)
    elif fault=='early':q.next_mark(end+MINIMUM-1)
    elif fault=='late':q.next_mark(end+MAXIMUM+1)
    elif fault=='wrapped stall':q.next_mark(t+65536)
    else:
        q.next_mark(t)
        if fault=='marker twice':q.next_mark(t+1)
        elif fault=='no data':q.advance(t+THRESHOLD+1)
        else:
            delay={'premature':EARLIEST-1,'delayed':THRESHOLD+1}.get(fault,548)
            q.complete(t+delay,0xffffffff if fault=='stale' else 0,fault!='invalid')
            if fault=='report twice':q.complete(t+delay+1,0)
            if fault=='clock lost':
                q.clock_ok=False
                q.advance(t+delay+1)
    if fault!='ok':
        need(q.reason and not q.on,'Fault missed')
        original=q.stopped
        q.clock_ok=True
        # A later good report and another restart cannot clear a fault.
        q.next_mark(t+131072)
        q.complete(t+131072+540,1)
        q.restart(t+131072+550,True,True)
        need(not q.on and q.stopped==original,'Silent restart')
    else:need(q.on and q.seq==0 and not q.reason,'Incorrect wrap diagnosis')
    return q


def evidence():
    labels=('ok','bad clock','early','late','missing','wrapped stall','marker twice','no data',
            'premature','delayed','stale','invalid','report twice','clock lost')
    for label in labels:
        for interval in (MINIMUM,3867,MAXIMUM):
            results=[exercise(start,interval,label) for start in (0,65535,65535-interval,65536*41-3)]
            need(len({t.reason for t in results})==1,'Wrap')
            q=results[0]
            yield dict(case=label,period=interval,tests=len(results),reason=q.reason or 'normal',
                       stop_from_first=q.stopped,authorized=int(q.on))


def verify(record=False):
    rows=list(evidence())
    # Both clocks could agree on the wrong absolute speed. A 3% change
    # of the motor interval alone can also survive the broad acceptance.
    windows=[]
    for d in (-.03,0.,.03):
        s=Sync(d,0.,74,'select')
        windows.append(rounded(dict(error=d,lower_us=MINIMUM/s.hz,
            upper_us=MAXIMUM/s.hz,if_no_marker_us=(MAXIMUM+1)/s.hz,
            if_no_report_us=(THRESHOLD+1)/s.hz,
            earliest_accepted_us=EARLIEST/s.hz,
            advance_3pct=int(MINIMUM<=round(48.5*s.hz)<=MAXIMUM))))
    need(windows[1]['advance_3pct']==1,'Lost blind spot')
    for interval in range(MINIMUM,MAXIMUM+1):
        exercise(65500,interval,'ok')
    info=dict(inputs={k:digest(HERE/k) for k in ('alignment.py','epoch.py')},
              cases=sum(r['tests'] for r in rows),extra_intervals=MAXIMUM-MINIMUM+1,
              windows=windows,results=data_hash(tab(rows).encode()))
    save(EVIDENCE/'epoch.csv',tab(rows),record)
    save(EVIDENCE/'epoch.json',canonical(info),record)
    print(info)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
