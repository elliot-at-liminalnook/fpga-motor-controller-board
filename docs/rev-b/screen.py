"""Rev B trade study. Standard library only. No device access.
Run from any directory. Tables are hypotheses for a review, never ratings.
"""
from math import exp, pi, sqrt, log, ceil, isclose, sin
from statistics import mean, pstdev
import cmath
from pathlib import Path
import sys

def check(test, msg):
    if not test:
        raise ValueError(msg)

def table(title, columns, rows):
    print('\n## ' + title + '\n')
    print('| ' + ' | '.join(columns) + ' |')
    print('|' + '---|' * len(columns))
    for row in rows:
        check(len(row)==len(columns),title)
        print('| ' + ' | '.join(map(str,row)) + ' |')

def sensing():
    # 5 V front end, midpoint 2.5 V. +/-2 V shunt signal after gain.
    # Matched differential driver gain 1.5, or divide by 1/0.6 into a 3.3 V SAR.
    rows=[]
    for name,r,g in [('P',.005,50),('G',.001,50),('H',.0005,50),('H fine',.0005,200)]:
        full=2/(r*g)
        amp=(39 if g==50 else 28)*1e-9/r
        for bits,span,scale,snr in [(14,3.3,.60,74.9),(16,6.6,1.5,92)]:
            span_i=span/(scale*r*g)
            code=span_i/2**bits
            adc=span_i/(2*sqrt(2))*10**(-snr/20)
            # Ideal low pass from 1 MS/s to 10 kHz. Also show one wider,
            # single observation and slow 100 Hz estimate. No 1/f or EMI.
            def rms(bw):
                return 1e3*sqrt(amp**2*bw+adc**2*min(1,2*bw/1e6))
            rows.append([name,int(full),bits,round(code*1e3,4),round(adc*1e3,3),
                         round(rms(100),3),round(rms(1e4),3),round(rms(2e5),3),
                         round(.010/r,2),round(.006/r,2)])
    table('Current, mA except range and bits',
          ['Path','± linear A','Bits','Code','ADC rms raw','100 Hz','10 kHz','200 kHz','Offset','60 K drift'],rows)
    check(isclose(6.6/(1.5*.005*50*65536),.0002685546875),'P code')
    check(isclose(.0005*60**2,1.8),'H shunt')
    for a in [5,30,100,200]:
        check(isclose(2*a/65536,a/32768),'bipolar span')
    table('Static phase and heat screens',['Example','A','Shunt W','Bridge W','Motor W','Total W'],
          [[name,i,*[round(x,3) for x in [sh,bridge,motor,sh*1.5+bridge+motor]]]
           for name,rs,rf,rm,levels in [('P',.005,.010,.350,(2,5)),('G',.001,.006,.100,(10,30)),('H',.0005,.004,.039,(30,60,80,100))]
           for i in levels for sh,bridge,motor in [(i*i*rs,1.5*i*i*rf,1.5*i*i*rm)]])
    check(isclose(1.5*(.0005+.004+.039)*3600,234.9),'I squared heat')

def motor(R,L,volts,fs,clock,request,dither,n=6000):
    """Scalar standstill winding with exact zero-order-hold solution.
    Nearest width at two counter ticks, optional duty-error carry.
    Signed differential command about 50% duty. No minimum-pulse clipping.
    """
    a=exp(-R/(fs*L))
    dv=2*volts*fs/clock
    target=R*request/dv
    carry=0
    i=0
    out=[]
    steps=0
    for k in range(n):
        code=round(target+carry)
        carry=carry+target-code if dither else 0
        steps+=code
        i=a*i+(1-a)*code*dv/R
        if k>=n//2: out.append(i)
    if not dither:
        check(abs(i-code*dv/R*(1-a**n))<1e-9,'exact winding step')
    else:
        check(abs(steps-target*n)<=.500001,'pulse conservation')
    return dv*1000,1000*dv/R,1000*(1-a)*dv/R,1000*mean(out),1000*pstdev(out),1000*(max(out)-min(out))

def loops():
    rows=[]
    for name,R,L,V,req in [('P',.350,.0009,24,.002),('H',.039,.000016,48,.020)]:
        for mhz in (36,144):
            for dither in (False,True):
                values=motor(R,L,V,20000,mhz*1e6,req,dither)
                rows.append([name,mhz,int(req*1000),dither,*[round(x,4) for x in values]])
    table('Standstill winding, 20 kHz',['Axis','MHz','Goal mA','Carry','mV/count','DC mA/count','First mA/count','Mean mA','SD mA','p-p mA'],rows)
    # Pole matching PI: C(z)=K*(1-a/z)/(1-1/z), G(z)=b/(z-a).
    # Extra d whole-period transport delay. y[n+1] = y[n]+K*b*e[n-d].
    rows=[]
    for d in [0,1,2,3]:
        fs=20000
        fc=1200
        k=2*sin(pi*fc/fs)
        pm=90-360*fc/fs*(.5+d)
        for name,R,L in [('P',.350,.0009),('H',.039,.000016)]:
            a=exp(-R/L/fs)
            b=(1-a)/R
            K=k/b
            y=u=e0=0
            hist=[0.]*d
            trace=[]
            for t in range(500):
                e=1-y
                u+=K*(e-a*e0)
                hist.append(u)
                y=a*y+b*hist.pop(0)
                e0=e
                trace.append(y)
            check(abs(trace[d]-k)<1e-10 and abs(y-1)<1e-6,'PI first sample or DC')
            z=cmath.exp(2j*pi*fc/fs)
            ol=K*(1-a/z)/(1-1/z)*b/(z-a)*z**(-d)
            check(abs(abs(ol)-1)<1e-10 and abs(180+cmath.phase(ol)*180/pi-pm)<1e-9,'phase')
            t90=next(i+1 for i,x in enumerate(trace) if x>=.9)*50
            rows.append([name,d,round(K,3),round(pm,2),t90,round(100*max(0,max(trace)-1),2)])
    table('Ideal 1 A step, 1.2 kHz crossover',['Model','Extra samples','K V/A','Phase margin °','First 90% µs','Overshoot %'],rows)

def network():
    rows=[]
    for axes in (24,48):
        n=axes//2
        for rate in [250,500,1000]:
            # 40 arbitration-rate bit times, stuffed data and allowance for CRC etc.
            frame_us=40+ceil(1.25*(64*8+40))/5
            sync_us=40+ceil(1.25*(16*8+40))/5
            nodes=int((.60*1e6-100*sync_us)/(2*rate*frame_us))
            load=(nodes*2*rate*frame_us+100*sync_us)/1e4
            ethernet=(8+14+4+20+8+64+4+12)*8*n*rate/1e6
            # one EtherCAT datagram per frame, 10 byte header + 2 WKC.
            frames=ceil(n/11)
            ec=(128*n+frames*(8+14+2+12+4+12))*8*rate/1e6
            rows.append([axes,rate,nodes,ceil(n/nodes),round(load,2),round(ethernet,3),round(ec,3)])
    check(frame_us==178 and sync_us==82,'CAN estimate')
    table('Scheduled service',['Axes','Hz','Dual nodes/CAN','CAN segments','Busiest limit %','UDP each way Mb/s','EtherCAT Mb/s'],rows)
    table('Recording per two axes',['Bytes/tick','kHz','MB/s','100 ms KiB','2 s MiB','2 s readout at 5 Mb/s, s'],
          [[stride,f,round(b/1e6,3),round(b*.1/1024,2),round(2*b/2**20,3),round(16*b/5e6,3)]
           for stride,f in [(32,2),(64,20),(96,40)] for b in [stride*f*1000]])
    check(64*20000*2==2560000,'recorder')
    rows=[]
    for n in (1,6,12,24):
        c=.00173*n
        v=50.4
        rows.append([n,round(c*1e3,2),round(c*v**2/2,2),round(.075*n*4.7,4),
                     round(1e3*4.7*c*log(v/.5),1),round(.5*c*(58**2-v*v),3)])
    table('Shared precharge thought experiment',['Nodes','mF','J at 50.4 V','Gap V','Unloaded ms to 0.5 V','J before 58 V'],rows)

if __name__=='__main__':
    print('# Revision B analytical screens\n\nGenerated by [screen.py](screen.py). See [assumptions](TORQUE.md), [power](POWER.md) and [transport](NETWORK.md). All rows are estimates.')
    sensing()
    loops()
    network()
