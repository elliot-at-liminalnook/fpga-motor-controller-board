"""Planning-only fixture for v1. Never transmits or enables a device."""
import struct, zlib
HEADER = struct.Struct('<BBBBHHI')
COMMAND = struct.Struct('<iiiIIHH')
STATE = struct.Struct('<iiiiHHI')

def valid(data):
    if len(data) != 64:
        return False
    version, kind, node, axes, _, session, _ = HEADER.unpack_from(data)
    return (version == 1 and kind in (1, 2) and 1 <= node <= 254 and
            1 <= axes <= 3 and session != 0 and
            all(axes & (1 << j) or not any(data[16+24*j:40+24*j]) for j in range(2)) and
            int.from_bytes(data[12:16], 'little') == zlib.crc32(data[:12]+data[16:]))

def delta(x, y, bits):
    half = 1 << (bits - 1)
    return (x-y+half) % (2*half)-half

if __name__ == '__main__':
    assert zlib.crc32(b'123456789') == 0xcbf43926
    assert HEADER.size == 12 and COMMAND.size == STATE.size == 24
    h = HEADER.pack(1,1,7,1,65535,9,1000)
    body = COMMAND.pack(100000,-200000,5000,200000,3000,1,50)+bytes(24)
    frame = h+struct.pack('<I', zlib.crc32(h+body))+body
    assert valid(frame) and COMMAND.unpack_from(frame,16)[1] == -200000
    for i in range(512):
        corrupt=bytearray(frame)
        corrupt[i//8] ^= 1 << (i%8)
        assert not valid(corrupt)
    assert delta(0,65535,16)==1 and delta(65535,0,16)==-1
    assert delta(0x10,0xfffffff0,32)==32 and delta(32768,0,16)<0
    print(frame.hex())
