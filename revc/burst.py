"""Bound a short sampled-current report against transmit and receive queues."""
import argparse
import math
from dataclasses import dataclass
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import rounded,save,tab

# Time unit 1/(1.68 GHz) so every nominal processor or serial clock step
# has an integer length. The actual clocks need not share an oscillator.
MHZ=1680
TX=10       # 168 MHz
RX=21       #  80 MHz
BIT=160     # 10.5 MHz
LEAD=TRAIL=16*TX
DEADLINE=640*RX
SETUPS=((64,8),(64,16),(72,8),(72,12))
DEPTH=4


@dataclass(frozen=True)
class Timing:
    bits:int
    unit:int

    @property
    def count(self):return self.bits//self.unit

    @property
    def preload(self):return 3 if self.unit==8 else 2

    def service(self,tx,rx):
        """Queue entries are released on shift start or completed DMA read.

        Input durations are transfer execution plus waits, provided for
        each word. Preloaded words need no service after the start.
        """
        n=self.count
        depth=self.preload
        need((self.bits,self.unit) in SETUPS and len(tx)==n-depth and len(rx)==n
            and all(isinstance(t,int) and t>0 for t in (*tx,*rx)),'Serial service input')
        launch=[]
        writer=[0]*depth
        arrived=[]
        consumed=[]
        gaps=[]
        overflow=0
        fill=0
        for j in range(n):
            if j>=depth:
                writer.append(max(writer[j-1],launch[j-depth])+tx[j-depth])
            promised=arrived[-1] if j else LEAD
            start=max(promised,writer[j])
            launch.append(start)
            gaps.append(start-promised)
            word=start+self.unit*BIT
            arrived.append(word)
            # At a simultaneous read completion and write, assume the
            # incoming word requires free space before the read retires.
            occupied=1+sum(end>=word for end in consumed)
            fill=max(fill,occupied)
            if occupied>DEPTH and not overflow:overflow=j+1
            consumed.append(max(word,consumed[-1] if consumed else 0)+rx[j])
        deadline=max(consumed[-1],arrived[-1]+TRAIL)
        # Once a word is lost there is no valid completion. Keep the
        # infinite-buffer times for diagnosis only.
        return dict(gap=sum(gaps),overflow=overflow,fill=fill,last=deadline,
                    spare=DEADLINE-deadline,usable=int(not overflow and deadline<=DEADLINE))

    def steady(self,side,duration):
        return self.service([duration if side=='tx' else 8*TX]*(self.count-self.preload),
                            [duration if side=='rx' else 8*RX]*self.count)

    def once(self,side,k,additional):
        tx=[8*TX]*(self.count-self.preload)
        rx=[8*RX]*self.count
        line=tx if side=='tx' else rx
        line[k]+=additional
        return self.service(tx,rx)


def boundary(predicate,high=32*MHZ):
    # Find the final tick that meets a monotone deadline. Verify the
    # immediate failing neighbor instead of rounding the pass upward.
    lo,hi=0,high
    need(predicate(0),'No feasible base')
    if predicate(high):return None
    while hi-lo>1:
        middle=(lo+hi)//2
        if predicate(middle):lo=middle
        else:hi=middle
    need(predicate(lo) and not predicate(hi),'Boundary')
    return lo


def table():
    for bits,unit in SETUPS:
        job=Timing(bits,unit)
        normal=job.steady('rx',8*RX)
        tx_max=boundary(lambda t:job.steady('tx',t+1)['usable'])+1
        rx_max=boundary(lambda t:job.steady('rx',t+1)['usable'])+1
        tx_no_gap=boundary(lambda t:job.steady('tx',t+1)['gap']==0)+1
        first=boundary(lambda t:job.once('rx',0,t)['usable'])
        receive=boundary(lambda t:job.once('rx',0,t)['overflow']==0)
        tx_stall=boundary(lambda t:job.once('tx',0,t)['usable'])
        omit=job.service([TX*8]*(job.count-job.preload),[DEADLINE]*job.count)
        need(normal['usable'] and all(x is not None for x in (tx_max,rx_max,tx_no_gap,first,tx_stall)),
             'Invalid margin')
        yield rounded(dict(bits=bits,unit=unit,frames=job.count,initial=job.preload,
           total_us=normal['last']/MHZ,spare_us=normal['spare']/MHZ,
           TX_no_gap_cycles=tx_no_gap//TX,TX_each_cycles=tx_max//TX,RX_each_cycles=rx_max//RX,
           TX_first_extra_us=tx_stall/MHZ,RX_first_extra_us=first/MHZ,
           RX_first_before_loss_us=receive/MHZ if receive is not None else '',
           first_lost_if_wait=omit['overflow'],buffered=int(omit['overflow']==0)))


def sweeps():
    for bits,unit in SETUPS:
        job=Timing(bits,unit)
        for name in ('rx','tx'):
            n=job.count if name=='rx' else job.count-job.preload
            for k in range(n):
                for delay in (0.,.5,.75,1.,1.5,2.,3.,4.,5.,6.):
                    y=job.once(name,k,round(MHZ*delay))
                    yield rounded(dict(bits=bits,unit=unit,side=name,operation=k+1,
                          delay_us=delay,usable=y['usable'],lost_at=y['overflow'],
                          max_occupancy=y['fill'],pause_us=y['gap']/MHZ,
                          spare_us=y['spare']/MHZ))


def verify(record=False):
    rows=list(table())
    print(tab(rows))
    runs=list(sweeps())
    summary={(r['bits'],r['unit']):r for r in rows}
    need(summary[64,16]['buffered'] and sum(r['buffered'] for r in rows)==1,
         'Receiver capacity')
    for i in (8,12):
        need(summary[72,i]['first_lost_if_wait']==5,'Fifth word')
    need(summary[72,8]['RX_first_extra_us']<summary[72,12]['RX_first_extra_us'],
         'Service delay effect')
    reports={'burst':rows,'burst-delay':runs}
    info=dict(program=digest(HERE/'burst.py'),tick_MHz=MHZ,tx=TX,rx=RX,serial=BIT,
              lead=LEAD,trail=TRAIL,deadline=DEADLINE,
              files={k:data_hash(tab(z).encode()) for k,z in reports.items()})
    for key,z in reports.items():save(EVIDENCE/(key+'.csv'),tab(z),record)
    save(EVIDENCE/'burst.json',canonical(info),record)


if __name__=='__main__':
    options=argparse.ArgumentParser(description=__doc__)
    options.add_argument('--record',action='store_true')
    verify(options.parse_args().record)
