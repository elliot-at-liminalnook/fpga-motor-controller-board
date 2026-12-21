"""Confirm single precision arithmetic, the cost decoder and a planted mismatch."""
import struct
import tempfile

from . import thumb as t
from .records import OUT,check


def trial(fault=False):
    with tempfile.TemporaryDirectory(dir=OUT) as place:
        path=t.Path(place)/'word.dat'
        data=t.HEADER.pack(0x414d3445,2,4,4,4,4)
        data+=struct.pack('<fffIfI',.125,4.,3.,0,3.5,112)
        data+=struct.pack('<fffIfI',.125,-4.,3.5,0,3.,96+int(fault))
        path.write_bytes(data)
        return t.execute(path,'reve/lab/word_call.c',[],save='word.asm')


def check_run():
    notes,info=trial()
    print(notes,info['code_size'])
    check(len(notes)==2 and notes[0]==notes[1],'bad arithmetic')
    try:trial(True)
    except RuntimeError as error:
        check('call 1 block 3 offset 0 result 96 expected 97\nThumb and native arithmetic disagree'
              in str(error),'wrong rejection reason '+str(error))
        print('expected independent mismatch rejected')
        return
    raise ValueError('unexpected acceptance')


if __name__=='__main__':check_run()
