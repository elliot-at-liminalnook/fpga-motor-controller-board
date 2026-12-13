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

    def edge(self,a,b,z):
        if self.error:return
        try:
            i=GRAY.index(2*receive(a)+receive(b))
            d=delta(i,self.prev,2)
            if d==-2:raise ValueError('transition')
            self.count+=d
            self.prev=i
            if receive(z):
                if self.count%self.cpr:raise ValueError('index position')
                self.index=self.count
            if abs(self.count-(self.index or 0))>=self.cpr:raise ValueError('index missing')
        except ValueError as e:self.error=str(e)

    def verify(self,frame,now,velocity):
        if self.error:return False
        if not valid_time(now) or not valid_sample(velocity):
            self.error="invalid reference input"
            return False
        if not isinstance(frame,(bytes,bytearray)) or len(frame)!=10 or crc32(frame[:6])!=int.from_bytes(frame[6:],'little'):
            self.error='CRC'
            return False
        stamp,code=unpack('<IH',frame[:6])
        age=delta(now,stamp)
        if not 0<=age<=100:
            self.error='stamp'
            return False
        estimate=code+velocity*age*1e-6*65536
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
            check(enc.count==count and enc.verify(absolute(-50,16*(count-sign)),0,sign*20000/4096),'rollover')
    tests=[]
    for bad in ('crc','frozen','stale','reverse','index','illegal','line','slip'):
        e=Encoder(4096)
        for j in range(4100):
            step(e,-j if bad=='reverse' else j,bad!='index')
            if bad=='illegal':step(e,j+2)
            if bad=='line':e.edge((1,1),(1,-1),(1,-1))
            code=0 if bad=='frozen' else j*16
            frame=absolute(0 if bad=='stale' else j,code+(300 if bad=='slip' else 0))
            if bad=='crc':frame=bytes([frame[0]^1])+frame[1:]
            if not e.verify(frame,j,0):break
        check(e.error,bad)
        tests.append((bad,j,e.error))
    check(Encoder(4096).verify(absolute(0,0),0,0),'stationary')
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
