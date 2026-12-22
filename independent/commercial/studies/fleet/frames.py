"""Real moteus frames from the vendor's own encoder, and CAN bit timing.

VENDOR CODE EXECUTED: vendor/moteus/lib/python/moteus (pinned). The serial-port
and plugin packages it imports are replaced by inert stand-ins; no port is ever opened.
"""
import importlib, sys, types
from pathlib import Path
from unittest import mock
HERE=Path(__file__).resolve().parents[2]
SIZES=(0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64)

def library():
    if 'moteus.moteus' in sys.modules: return sys.modules['moteus.moteus']
    pkg=types.ModuleType('moteus'); pkg.__path__=[str(HERE/'vendor/moteus/lib/python/moteus')]
    sys.modules['moteus']=pkg
    for n in ('serial','serial.tools','serial.tools.list_ports','importlib_metadata','can'):
        sys.modules.setdefault(n,mock.MagicMock(name=n))
    return importlib.import_module('moteus.moteus')

def dlc(n):
    return next(s for s in SIZES if s>=n)

def moteus_payloads():
    """Bytes for one impedance command (with reply request) and its reply."""
    m=library(); mp=sys.modules['moteus.multiplex']
    pr=m.PositionResolution(); q=m.QueryResolution(); out={}
    for name,res in (('float32',mp.F32),('int16',mp.INT16)):
        p=m.PositionResolution(); r=m.QueryResolution()
        for k in ('position','velocity','feedforward_torque','kp_scale','kd_scale','maximum_torque'):
            setattr(p,k,res)
        for k in ('mode','fault'): setattr(r,k,mp.INT8)
        for k in ('position','velocity','torque','q_current'): setattr(r,k,res)
        for k in ('voltage','temperature'): setattr(r,k,mp.INT8)
        c=m.Controller(id=1,transport=mock.MagicMock(),query_resolution=r,position_resolution=p)
        f=c.make_position(position=.1,velocity=.2,feedforward_torque=.3,kp_scale=.5,
                          kd_scale=.5,maximum_torque=1.,query=True)
        out[name]=dict(command=len(f.data),reply=f.expected_reply_size)
    return out

def bits(n,extended=True,fd=True,stuff='max'):
    """(nominal-rate bits, data-rate bits) of one frame plus 3-bit gap.

    Field widths follow the CAN FD frame format (Bosch CAN FD 1.0 / ISO 11898-1).
    Dynamic stuffing adds at most one bit per four after the first; 'min' adds none.
    """
    s=(lambda k:(k-1)//4) if stuff=='max' else (lambda k:0)
    if not fd:
        assert n<=8
        head=(1+11+1+1+18+1+2 if extended else 1+11+1+1+1)+4+8*n+15
        return head+s(head)+1+2+7+3,0
    n=dlc(n)
    arb=(1+11+1+1+18+1 if extended else 1+11+1+1)+1+1+1   # .. FDF, res, BRS
    body=1+4+8*n; crc,fixed=(17,6) if n<=16 else (21,7)
    dyn=s(arb+body); early=min(dyn,s(arb))
    return arb+early+1+1+7+3, body+(dyn-early)+4+crc+fixed+1

def time_us(n,nominal=1e6,data=5e6,**k):
    a,b=bits(n,**k)
    return 1e6*(a/nominal+(b/data if b else 0))

def payloads(kind='compact'):
    """Bytes of (command with query, command alone, query alone, reply), before padding.

    full    six F32 command values, as moteus_payloads()['float32']
    maker   what the maker's published rate table used: position and velocity F32, default query
    compact position F32, velocity and torque int16; stiffness and damping stay in the drive's settings.
            Reply: mode, fault, voltage, temperature int8; position F32; velocity and torque int16
    """
    m=library(); mp=sys.modules['moteus.multiplex']; p=m.PositionResolution(); r=m.QueryResolution()
    v=dict(position=.1,velocity=.2)
    for k in ('mode','fault','voltage','temperature'): setattr(r,k,mp.INT8)
    r.q_current=mp.IGNORE
    if kind=='full': v.update(feedforward_torque=.3,kp_scale=.5,kd_scale=.5,maximum_torque=1.); r.q_current=mp.F32
    if kind=='compact': v.update(feedforward_torque=.3); p.velocity=p.feedforward_torque=mp.INT16; r.velocity=r.torque=mp.INT16
    c=m.Controller(id=1,transport=mock.MagicMock(),query_resolution=r,position_resolution=p)
    a=c.make_position(query=True,**v); b=c.make_position(query=False,**v); q=c.make_query()
    return dict(command_query=len(a.data),command=len(b.data),query=len(q.data),reply=a.expected_reply_size)

def arbitration_key(can_id):
    """Smaller wins. A standard frame beats an extended one only when the first 11 bits tie."""
    return ((can_id<<18),0) if can_id<=0x7ff else (can_id>>18<<18,1+(can_id&0x3ffff))
