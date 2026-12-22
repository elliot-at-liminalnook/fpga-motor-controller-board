"""State a compatible request range before starting a mode. No authorization."""
import struct


def binary32(number):
    return struct.unpack('f',struct.pack('f',number))[0]


def room_mA(ceiling_mA,field):
    """Whole milliampere commands under BOTH the integer grant and C's float check.

    The caller must supply an already authorized ceiling. Changing the field
    mode requires a new plan. Do not clamp or retry rejected live commands.
    """
    if type(ceiling_mA)!=int or not 1<=ceiling_mA<=500000 or type(field)!=int or field not in (1,7):
        raise ValueError('Check the authorized current and magnetic correction mode.')
    a=binary32(ceiling_mA/1000.)
    b=binary32(a/binary32(1.2)) if field==7 else a
    count=ceiling_mA*5//6 if field==7 else ceiling_mA
    if binary32(count/1000.)>b:count-=1
    if not count or binary32(count/1000.)>b:
        raise ValueError('The requested unit is too coarse for the permitted range.')
    return count
