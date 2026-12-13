"""Offline release handoff. No physical holding or brake authority."""
from cases import check
from control import Node,TransferTrial,SupportSample,packet
from integration import ready,B,REST

def attempt(period,delay,host):
    n=ready(controller=TransferTrial if period else Node)
    opened=500+delay
    arrive=opened+host
    due=arrive+2000
    cmd=lambda handle:packet(1,7,1,handle,due,[None,B])
    accepted=False
    for t in range(0,due+500,500):
        observed=SupportSample(t,t>=500,t<=500,t>=opened,True)
        q=n.tick(t,REST,support=(None,observed))
        check(not q[0] and (not q[1] if t<due else bool(q[1])==accepted),'movement timing')
        if not n.axes[1].enabled:
            check(not accepted and n.axes[1].support,'unprotected expiry')
            if t<20500 and t<=opened:return 'transfer_lease'
            if t==20500 and opened==20500:return 'transfer_timeout'
            return 'host_lease'
        if period and t and t<opened and t%period==0:
            check(n.supervise(1,9,t,t),'fresh transfer')
        if t==opened:
            check(n.confirm_transfer(10,t),'fresh session')
        if t<=arrive:
            check(not n.receive(cmd(9),t),'old handle')
        if t==arrive:
            accepted=n.receive(cmd(10),t)
            check(accepted,'issued command')
    check(accepted,'complete')
    return 'command'

def sweep():
    print('supervisor_us,host_us,command,transfer_lease,transfer_timeout,host_lease')
    for period in (0,1000,2000,4000,5000):
        for host in (0,1000,2000,4000):
            counts=dict(command=0,transfer_lease=0,transfer_timeout=0,host_lease=0)
            for delay in range(500,20001,500):
                result=attempt(period,delay,host)
                # Independent strict time inequalities, with no renewal on the
                # release sample and no extension on a late heartbeat.
                end=500+delay
                last=(end-1)//period*period if 0<period<5000 else 0
                if end>=last+5000:expected='transfer_lease'
                elif delay>=20000:expected='transfer_timeout'
                elif end+host>=last+5000:expected='host_lease'
                else:expected='command'
                check(result==expected,(period,delay,host,result,expected))
                counts[result]+=1
            print(period,host,*counts.values(),sep=',')

if __name__=='__main__':sweep()
