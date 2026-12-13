"""Independent offline decoder. No dependency on target structs or CRC library."""
def decode(frame):
    if type(frame) not in (bytes,bytearray) or len(frame)!=64:raise ValueError('frame')
    frame=bytes(frame)
    def read(off,n,signed=False):
        return int.from_bytes(frame[off:off+n],'little',signed=signed)
    if len(frame)!=64 or frame[0]!=1 or frame[1] not in (1,2) or not 0<frame[2]<255:
        raise ValueError('header')
    if not 0<frame[3]<4 or read(6,2)==0:raise ValueError('session')
    crc=0xffffffff
    for byte in frame[:12]+frame[16:]:
        crc^=byte
        for _ in range(8):
            crc=(crc>>1)^(0xedb88320 if crc&1 else 0)
    if (crc^0xffffffff)!=read(12,4):raise ValueError('CRC')
    result=[]
    for i,o in enumerate((16,40)):
        if not frame[3]&(1<<i):
            if any(frame[o:o+24]): raise ValueError('inactive slot')
            result.append(None)
            continue
        xyz=[read(o+j,4,True) for j in (0,4,8)]
        if frame[1]==1:
            result.append(tuple(xyz+[read(o+12,4),read(o+16,4),read(o+20,2),read(o+22,2)]))
        else:
            flags=read(o+20,4)
            if flags>255: raise ValueError('reserved state')
            result.append(tuple(xyz+[read(o+12,4,True),read(o+16,2),read(o+18,2),flags]))
    return frame[1],frame[2],read(4,2),read(6,2),read(8,4),result
