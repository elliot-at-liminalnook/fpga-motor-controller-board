"""Test timer events independently of firmware queueing and winding integration."""
import argparse
import ctypes as ct
from . import compile as build,coast_compare as cc,clock_manual as rm
from .records import EVIDENCE,check,receipt

INPUTS=[__file__,build.__file__,cc.__file__,rm.__file__,'reve/lab/pace_table.c',
    'reve/controller/rhythm.h','reve/controller/pace_table.h',EVIDENCE/'tempo.json',
    EVIDENCE/'region-sources.json',EVIDENCE/'processors-sources.json','docs/rev-e/PACING-TEST.md']


class Page(ct.Structure):
    _fields_=[('epoch',ct.c_uint64),('counts',ct.c_uint32*60)]


def executable():
    key,built=build.build('timer_page',['reve/lab/pace_table.c'],c=True,shared=True)
    lib=ct.CDLL(str(key))
    lib.make_page.argtypes=[ct.c_int,ct.POINTER(Page)]
    lib.verify_page.argtypes=[ct.POINTER(Page),ct.c_uint64,ct.c_int]
    return lib,built


def cycle(page,width=0,grid=320,reset=True,offset=110):
    # Event window in clocks. Test first compare, repetition, master
    # reset and every subsequent compare separately from the C pattern.
    drift=0
    number=0
    total=[]
    first_error=99
    elapsed=0
    previous=None
    shortest=9999
    for j,value in enumerate(page):
        pulse=int(value)+width
        compare=offset if reset else offset-drift
        while compare<0:compare+=grid
        arrivals=list(range(compare,pulse,grid))
        total.append(len(arrivals))
        for at in arrivals:
            when=elapsed+at
            if previous is not None:shortest=min(shortest,when-previous)
            previous=when
        if arrivals!=[offset+q*320 for q in range(25)]:
            number+=1
            first_error=min(j,first_error)
        drift=(drift+pulse)%grid
        elapsed+=pulse
    return dict(total=elapsed,counts=sum(total),shortest=shortest,min=min(total),
           max=max(total),wrong=number,first=first_error if number else -1)


def run(record=False):
    rm.verify(rm.CACHED/rm.NAME)
    lib,info=executable()
    rows=[];deltas=[]
    for n in range(-8,9):
        q=Page()
        check(lib.make_page(n,q)==lib.verify_page(q,8,n)==0,'bad page')
        page=list(q.counts)
        check(sum(page)==480000+n*16,'length')
        for name,extra in [('nominal',{}),('master_plus',dict(width=1)),
              ('adc_plus',dict(grid=321)),('free',dict(reset=False)),
              ('early',dict(offset=16)),('late',dict(offset=305))]:
            r=cycle(page,**extra)
            rows.append(dict(plan=n,case=name,**r))
            if name=='nominal':check(not r['wrong'] and r['shortest']>=304,'trigger')
        for pos in range(60):
            normal=q.counts[pos]
            k=0
            for bit in range(32):
                q.counts[pos]=normal^(1<<bit)
                k+=bool(lib.verify_page(q,8,n))
            check(k==32,'uncaught table bit')
            for v in (7984,8000,8016):
                q.counts[pos]=v
                check(bool(lib.verify_page(q,8,n))==(v!=normal),'compatible edit')
            q.counts[pos]=normal
            deltas.append(dict(plan=n,position=pos,value=normal,refused=k))
    files=cc.write('timer_table',[('events',rows,False),('bits',deltas,False)],record)
    receipt('timer_table',INPUTS,dict(compiler=info,lengths=len(deltas),bit_flips=sum(
           x['refused']for x in deltas),manual=rm.SHA),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
