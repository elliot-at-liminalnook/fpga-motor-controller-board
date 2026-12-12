"""Offline checks limited to uncompressed Rev A GW5A-25A Apicula output.

This never contacts a programmer. Reject unknown framing for manual review.
See LOADING.md for source, assumptions and limits of the comparison.
"""
import argparse
import hashlib
from pathlib import Path
import re
import struct


def require(test, reason):
    if not test:
        raise ValueError(reason)


def arc_byte(n):
    for _ in range(8):
        n=(n>>1) ^ (0xa001 if n&1 else 0)
    return n


TABLE=[arc_byte(n) for n in range(256)]


def crc(data):
    state=0
    for b in data:
        state=(state>>8)^TABLE[(state^b)&255]
    return state


def checked(b,seed,n,pad,label):
    require(len(b)==n+2+pad,label+' length')
    require(b[n+2:]==b'\xff'*pad,label+' trailer')
    require(crc(seed+b[:n+2])==0,label+' CRC')


def audit(lines):
    require(re.fullmatch('//CheckSum: 0x[0-9a-fA-F]{4}',lines[0]),'checksum label')
    code=int(lines[0].split()[-1],16)
    require(lines[1]==f'//UserCode: 0x{code:08X}','code label')
    stream=iter(enumerate(lines[2:],3))
    def read():
        index,bits=next(stream,(None,None))
        require(bits and len(bits)%8==0 and not re.search('[^01]',bits),f'invalid line {index}')
        return int(bits,2).to_bytes(len(bits)//8,'big')
    def exact(h):
        b=read()
        require(b==bytes.fromhex(h),'unexpected record '+h)
        return b
    exact('ff'*20)
    exact('ffff')
    exact('a5c3')
    header=b''.join(exact(h) for h in ('060000000001281b','1000000000ae0000','6200000000000040',
                                       '5100ffffffffffff','0b000000'))
    exact('d200ffff00000000')
    header+=exact('12000000')+exact('3b802b40')
    seed=header
    data=[]
    raw=0
    for i in range(11072):
        b=read()
        checked(b,seed,59,6,f'frame {i}')
        require(b[0]>>5==7,'padding')
        raw+=sum(b[(i&1):-8:2])*256+sum(b[1-(i&1):-8:2])
        data.append(f'{int.from_bytes(b[:-8],"big"):0472b}'[3:])
        seed=b'\xff'*6
    trailer=read()
    require(trailer[:18]==b'\xff'*18,'matrix end')
    checked(trailer,seed,18,0,'matrix end')
    joined=''.join(data)
    packed=int(joined,2).to_bytes(len(joined)//8,'big')
    total=sum(n for n, in struct.iter_unpack('>H',packed))&65535
    require(total==code,'matrix sum')
    slots=exact('6a000000000000ff')+exact('6d000000'+'ff'*16)[:4]
    address=read()
    require(address in (bytes.fromhex('6a00000000000005'),bytes.fromhex('6a00000000000006')),'slot address')
    slots+=address
    slot=read()
    require(slot[:4]==bytes.fromhex('6b800023'),'slot')
    checked(slot,slots,39,16,'slot')
    blocks=0
    used=set()
    while blocks<4:
        prefix=exact('12000000')
        offset=read()
        require(len(offset)>4 and offset[:3]==bytes.fromhex('700000') and
                offset[3:]==bytes([len(offset)-4])+bytes(len(offset)-4),'RAM address')
        count=read()
        require(count[:2]==bytes.fromhex('4e80') and len(count)==4,'RAM count')
        n=int.from_bytes(count[2:],'little')
        require(0<n<=4-blocks,'unexpected RAM population')
        cols=set(range(offset[3],offset[3]+n))
        require(not used.intersection(cols),'overlapping RAM')
        used.update(cols)
        seed=(bytes([255,255]) if blocks==0 else bytes())+prefix+offset+count
        for i in range(256*n):
            checked(read(),seed,18,6,f'RAM {blocks} row {i}')
            seed=b'\xff'*6
        tail=read()
        require(tail[:18]==b'\xff'*18,'RAM end')
        checked(tail,seed,18,0,'RAM end')
        blocks+=n
    for h in ('6800000000000000',f'0a0000000000{code:04x}','ff'*8,'08000000','ff'*8,'ffff'):
        exact(h)
    require(next(stream,None) is None,'extra record')
    return code,raw&65535,address[-1],sorted(used)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('image',type=Path,nargs='?',default=Path(__file__).parent/'build/tang25k.fs')
    cli.add_argument('--inject',action=argparse.BooleanOptionalAction,default=True)
    args=cli.parse_args()
    require(crc(b'123456789')==0xbb3d,'CRC-16/ARC reference')
    data=args.image.read_bytes()
    lines=data.decode('ascii').splitlines()
    code,raw,slot,cols=audit(lines)
    print('SHA256',hashlib.sha256(data).hexdigest())
    print(f'PASS GW5A-25A ID 0001281b, 11072 frames, slot {slot}, 1024 RAM rows at',cols)
    print(f'PASS CRC and matrix checksum {code:04X}, raw padded sum {raw:04X}')
    if args.inject:
        for name,index,bit in [('device',5,63),('payload',514,87),('CRC',141,478),
                              ('slot',11089,58),('memory',11093,32),('footer',-5,61)]:
            test=lines.copy()
            v=test[index]
            test[index]=v[:bit]+str(1-int(v[bit]))+v[bit+1:]
            try:
                audit(test)
            except ValueError as e:
                print('PASS detected',name,e)
            else:
                raise ValueError('missed '+name)
    print('HOLD offline checks only. No loader, cable or hardware verification.')


if __name__=='__main__':
    main()
