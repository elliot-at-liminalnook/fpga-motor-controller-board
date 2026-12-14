"""V5. Simulated differential encoder and independent absolute reference."""
from math import isfinite
from zlib import crc32
from struct import pack,unpack
from cases import check
from control import delta,valid_sample,valid_time

def differential(bit):
    return (1,-1) if bit else (-1,1)

def receive(pair):
    if not isinstance(pair,(tuple,list)) or len(pair)!=2 or not all(map(valid_sample,pair)):raise ValueError('line')
    diff=pair[0]-pair[1]
    if not isfinite(diff) or abs(diff)<.2:raise ValueError('line')
    return int(diff>0)

GRAY=(0,1,3,2)
class Encoder:
    def __init__(self,cpr):
        if type(cpr) is not int or cpr<=0:raise ValueError("counts per revolution")
        self.count=0
        self.prev=0
        self.index=None
        self.cpr=cpr
        self.error=None
        self.last_sample=self.last_receipt=self.last_poll=None

    def edge(self,a,b,z):
        """Ideal differential instrument. The Rev B FPGA cannot see these voltages."""
        if self.error:return
        try:
            self.pins(receive(a),receive(b),receive(z))
        except ValueError as e:self.error=str(e)

    def pins(self,a,b,z):
        """One binary output from each enabled AM26LV32E receiver."""
        if self.error:return
        try:
            if any(type(bit) is not int or bit not in (0,1) for bit in (a,b,z)):
                raise ValueError('pin')
            i=GRAY.index(2*a+b)
            d=delta(i,self.prev,2)
            if d==-2:raise ValueError('transition')
            self.count+=d
            self.prev=i
            if z:
                if self.count%self.cpr:raise ValueError('index position')
                self.index=self.count
            # This fixture assumes a one-count Z pulse at the known zero.
            # Net displacement cannot detect a lost pulse on a return visit.
            elif d and self.count%self.cpr==0:
                raise ValueError('index missing')
        except ValueError as e:self.error=str(e)

    def reference_ready(self,now):
        """Poll every control interval, even when the absolute cable is quiet."""
        if self.error or self.last_sample is None:return False
        if (not valid_time(now) or now<self.last_receipt or now-self.last_sample>100
                or (self.last_poll is not None and now<self.last_poll)):
            self.error='reference expired'
            return False
        self.last_poll=now
        return True

    def verify(self,frame,now,velocity):
        if self.error:return False
        if (not valid_time(now) or not valid_sample(velocity)
                or (self.last_poll is not None and now<self.last_poll)):
            self.error="invalid reference input"
            return False
        if not isinstance(frame,(bytes,bytearray)) or len(frame)!=10 or crc32(frame[:6])!=int.from_bytes(frame[6:],'little'):
            self.error='CRC'
            return False
        stamp,code=unpack('<IH',frame[:6])
        age=delta(now,stamp)
        acquired=now-age
        if not 0<=age<=100 or acquired<0:
            self.error='stamp'
            return False
        if self.last_sample is not None and (now<self.last_receipt or
            not 0<acquired-self.last_sample<1<<31):
            self.error='reference sequence'
            return False
        # A modulo angle alone cannot disambiguate a half turn or more.
        turns=velocity*age*1e-6
        if not abs(turns)<.5:
            self.error='ambiguous advance'
            return False
        self.last_sample,self.last_receipt=acquired,now
        estimate=code+turns*65536
        if not isfinite(estimate) or abs(delta(estimate,self.count/self.cpr*65536,16))>65536*5/(360*7):
            self.error='angle mismatch'
        return not self.error

def absolute(time,count):
    data=pack('<IH',time&0xffffffff,count&0xffff)
    return data+pack('<I',crc32(data))

def step(e,i,index=True):
    x=GRAY[i%4]
    e.edge(differential(x&2),differential(x&1),differential(index and i%e.cpr==0))

def run():
    for sign in (1,-1):
        enc=Encoder(4096)
        for n in range(9000):
            count=sign*n
            step(enc,count)
            now=(1<<32)-100+50*n
            check(enc.count==count and enc.verify(absolute(now-50,16*(count-sign)),now,sign*20000/4096),'rollover')
    for direction in (-1,1):
        for index in (False,True):
            enc=Encoder(4096)
            for n in (0,direction,2*direction,direction):
                step(enc,n)
            step(enc,0,index)
            check(enc.verify(absolute(100,0),100,0)==index,'index on reversal')
            step(enc,0,True)
            check((enc.error is None)==index,'late index cannot revive channel')
    tests=[]
    for bad in ('crc','frozen','stale','reverse','index','illegal','line','slip'):
        e=Encoder(4096)
        for j in range(4100):
            step(e,-j if bad=='reverse' else j,bad!='index')
            if bad=='illegal':step(e,j+2)
            if bad=='line':e.edge((1,1),(1,-1),(1,-1))
            code=0 if bad=='frozen' else j*16
            frame=absolute(0 if bad=='stale' and j>=101 else j,code+(300 if bad=='slip' else 0))
            if bad=='crc':frame=bytes([frame[0]^1])+frame[1:]
            if not e.verify(frame,j,0):break
        check(e.error,bad)
        tests.append((bad,j,e.error))
    check(Encoder(4096).verify(absolute(0,0),0,0),'stationary')
    for stamp,receipt in ((51,52),(50+(1<<32),51+(1<<32))):
        e=Encoder(4096)
        check(e.verify(absolute(50,0),55,0),'reference origin')
        check(not e.verify(absolute(stamp,0),receipt,0),'reference ordering')
    frozen=Encoder(4096)
    check(frozen.verify(absolute(0,0),0,0) and not frozen.verify(absolute(0,16),1,0)
          and frozen.error=='reference sequence','frozen timestamp with changing code')
    for stamp in (49,50):
        e=Encoder(4096)
        check(e.verify(absolute(50,0),50,0) and not e.verify(absolute(stamp,0),51,0),'replay')
    check(not Encoder(4096).verify(absolute(-1,0),0,0),'pre-epoch sample')
    for rate,code in ((5000,32768),(-5000,32768),(10000,0),(-10000,0)):
        check(not Encoder(4096).verify(absolute(0,code),100,rate),'wrapped prediction')
    for invalid in (None,True,10**500,float('nan'),float('inf'),-float('inf'),1e308):
        e=Encoder(4096)
        check(not e.verify(absolute(0,32768),100,invalid),'nonfinite estimate')
        check(not e.verify(absolute(1,0),1,0),'fault latches')
    for line in ((),(1,),(None,1),(True,1), (float('nan'),1),(1,float('inf')),(-1e308,1e308)):
        e=Encoder(4096)
        e.edge(line,differential(0),differential(0))
        check(e.error=='line','invalid line')
    return tests

if __name__=='__main__':print(run())
