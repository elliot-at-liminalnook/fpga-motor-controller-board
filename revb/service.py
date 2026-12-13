"""Read-only diagnostic exchange. Never shares lease or command state."""
import hashlib,json,struct
from zlib import crc32
from cases import ROOT,P,H,check
from control import Store
from host import decode
from integration import ready,A,B,reject
from control import packet

SPEC=json.loads((ROOT/'protocol.json').read_text())
HEADER=struct.Struct('<BBHHBBB')

def describe(board,boot,profiles,stores):
    axes=[]
    for ident,p,st in zip(board['motors'],profiles,stores,strict=True):
        cal=st.read()
        if not cal or st.identity!=[board['serial'],ident,p['id']]:raise ValueError('identity')
        axes.append(dict(motor=ident,profile=p['id'],origin_urad=0,current_limit_A=p['continuous'],
                         expiry=p['policy'],calibration=hashlib.sha256(json.dumps(cal,sort_keys=True).encode()).hexdigest()))
    return json.dumps(dict(board=board['serial'],boot=boot,axes=axes,version=1,tick_us=500,
                           dictionary=hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest(),
                           capabilities=['scheduled','trace200','estimated current'],simulation=True),sort_keys=True).encode()

def fragments(op,session,request,content):
    count=(len(content)+50)//51
    if op not in (1,2) or not session or not request or not 0<count<=160:raise ValueError('exchange')
    for i in range(count):
        piece=content[51*i:51*i+51]
        b=HEADER.pack(1,op,session,request,i,count,len(piece))+piece.ljust(51,b'\0')
        yield b+struct.pack('<I',crc32(b))

class Read:
    def __init__(self,op,session,request,t):
        if not session or not request or op not in (1,2):raise ValueError('identity')
        self.id=(1,op,session,request)
        self.parts=[]
        self.count=None
        self.start=t
        self.retries=0

    def accept(self,b,t):
        if (not self.start<=t<self.start+20000 or len(b)!=64 or crc32(b[:60])!=int.from_bytes(b[60:],'little')):
            raise ValueError('transport')
        *key,i,n,size=HEADER.unpack_from(b)
        if (tuple(key)!=self.id or not i<n<=160 or not 0<size<=51 or
            (i+1<n and size!=51) or any(b[9+size:60]) or self.count not in (None,n)):
            raise ValueError('identity or bounds')
        if i!=len(self.parts):
            self.retries+=1
            if self.retries>2:raise ValueError('excess retries')
            return None
        if self.retries>2:raise ValueError('aborted')
        self.count=n
        self.parts.append(b[9:9+size])
        if len(self.parts)==n:return b''.join(self.parts)
        return None

def run():
    board=dict(serial='fixture-A',motors=['finger','wheel'])
    stores=[Store(['fixture-A',m,p['id']]) for m,p in zip(board['motors'],(P,H))]
    for st in stores:st.save(0,1)
    payload=describe(board,1,[P,H],stores)
    reject(lambda:describe(board,1,[P,H],stores[::-1]))
    stream=list(fragments(1,9,5,payload))
    request=Read(1,9,5,0)
    reject(lambda:request.accept(stream[0],20000))
    reject(lambda:Read(1,10,5,0).accept(stream[0],1))
    request.accept(stream[1],1)
    for b in stream:result=request.accept(b,2)
    check(result==payload,'reassembly')
    stream=list(fragments(2,9,6,bytes(6400)))
    check(len(stream)==126,'trace size')
    r=Read(2,9,6,0)
    for _ in range(2):r.accept(stream[3],0)
    reject(lambda:r.accept(stream[3],0))
    reject(lambda:r.accept(stream[0],0))
    n=ready()
    check(not any(n.receive(x,0) for x in stream),'service renewed motion')
    return dict(describe_fragments=len(list(fragments(1,9,5,payload))),trace_fragments=len(stream))
