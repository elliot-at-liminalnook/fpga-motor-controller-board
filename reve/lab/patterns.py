"""Measure timer choice and actual 2 kHz balance law on the same emulators."""
import argparse
import ctypes as c
import struct
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
from . import endpoint as e,compile as native,height_control as h
from .endpoint import thumb,cc,receipt,OUT,check,EVIDENCE

SUBJECT='reve/lab/patterns.c'
HEADERS=[*e.HEADERS,'reve/controller/patterns.h','reve/controller/balance.h']
INPUTS=[*e.INPUTS,e.__file__,native.__file__,SUBJECT,*HEADERS,h.__file__,h.b.__file__,
           h.h.choose.__file__,EVIDENCE/'height.json',EVIDENCE/'endpoint.json',__file__]


def implementation():
    path,compiler=native.build('patterns',[SUBJECT],shared=True,c=True)
    lib=c.CDLL(str(path))
    lib.inspect_pages.argtypes=[c.c_void_p]*2
    lib.loop_case.argtypes=[c.c_void_p]*4
    lib.loop_case.restype=None
    return lib,compiler


def templates(lib):
    store=np.zeros((17,60),'<u4')
    checks=np.zeros(17,'<u4')
    check(not lib.inspect_pages(store.ctypes.data,checks.ctypes.data),'invalid template check')
    check(np.all(checks==1920),'checked bits')
    return store,checks


def workload(lib,store):
    for kind,name,input_,begin,end,output in e.packets():
        if kind!=3:continue
        page=int(name)+8
        check(output[8:248]==store[page].tobytes(),'active words mismatch')
        yield 'page',name,0,store.tobytes(),input_,begin,end,struct.pack('<QII',28,page,0)
        bad=store.copy()
        bad[page,page*3]^=8
        yield 'corrupt',name,0,bad.tobytes(),input_,begin,end[:-4]+struct.pack('<I',2),struct.pack('<QII',0,17,2)
    for i,program in enumerate(h.h.choose.finalists()):
        settings=program.pack()
        if i==3:settings[4]=.6;settings[7]=.34
        profile=struct.pack('<11fI',*settings[:-1],int(settings[-1]))
        for case in ('level','pitch','stop','stale','timestamp','tilt','configuration'):
            state=c.create_string_buffer(struct.pack('<III8f',0,0,0,.05,0,0,0,0,0,0,0),44)
            for j in range(10):
                stamp=(j*500-1000)%2**32
                current=struct.pack('<5Ii2f',j,stamp-(4000 if case=='stale'and j==1 else 0),
                    (j*500-80-2000*(case=='timestamp' and j==2))%2**32,
                    1-int(case=='configuration' and not j),int(not(case=='stop' and j==1)),
                    (j if case=='pitch' else 0),.11 if case=='pitch'else .02,-.49)
                if case=='tilt' and j==3:struct.pack_into('<f',state,16,.34)
                before=state.raw
                output=c.create_string_buffer(12)
                lib.loop_case(profile,current,state,output)
                yield 'balance',f'{i}_{case}_{j}',1,profile,current,before,state.raw,output.raw
                if any(output.raw[8:]):break


def run(record=False):
    lib,compiler=implementation()
    store,checked=templates(lib)
    batches=list(workload(lib,store))
    data=[thumb.HEADER.pack(0x414d3445,len(batches),4084,32,44,16)]
    for label,test,flag,profile,source,old,new,result in batches:
        data.extend((struct.pack('<I',flag),profile.ljust(4080,b'\0'),source,old.ljust(44,b'\0'),
                            bytes(16),new.ljust(44,b'\0'),result.ljust(16,b'\0')))
    results=[]
    with tempfile.TemporaryDirectory(dir=OUT)as t:
        path=Path(t)/'patterns.dat'
        path.write_bytes(b''.join(data))
        with patch.object(thumb,'decode',e.extended):
            times,tools=thumb.execute(path,SUBJECT,HEADERS,cpu='m7',save='patterns.asm')
        for row,cost in zip(batches,times,strict=True):
            results.append(dict(task=row[0],event=row[1],**cost))
    pages=[dict(n=k-8,bits=bits,total=int(store[k].sum()))for k,bits in enumerate(checked)]
    files=cc.write('patterns',[('calls',results,False),('bits',pages,False)],record)
    receipt('patterns',INPUTS,dict(arm=tools,host=compiler),record,files)
    for k,group in cc.group(results,['task']):
        print(k,len(group),max(r['table']for r in group))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
