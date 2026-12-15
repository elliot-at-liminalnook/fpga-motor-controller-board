"""Replay paired timer reads and cost the executed Cortex-M4 arithmetic paths."""
from dataclasses import dataclass
import argparse
import math
import re
from . import m4run,acquired,m4drive
from .held import HERE,EVIDENCE,WORK,canonical,digest,data_hash,need
from .baseline import tab,rounded,save

EXTRA=('test/pairing.cpp','m4/pairing.h','m4/edges.h','m4/collector.hpp','m4/assemble.c')
TIMESTAMP=205
LAST=6120
OFFER=8400-LAST
RESERVED=300
# The upper end of each synthetic read occurs at t+205. Allow 51 more
# ticks to sample the ring heads and settle before running the service.
COST_START=256
AVAILABLE=OFFER-COST_START-RESERVED
INTEGER=set(('mov movs movt movw mvn mvns add adds addw sub subs subw '
             'adc adcs sbc sbcs rsb rsbs cmp cmn tst teq uxtb uxth sxtb sxth '
             'ubfx sbfx bfc bfi mul muls mla mls smull umull '
             'eor eors orr orrs orn orns and ands bic bics lsl lsls lsr lsrs asr asrs '
             'ror rors adr neg negs clz rev rev16 revsh rbit nop uxtah uxtab').split())
BRANCH={'b','bx','bl','blx','cbz','cbnz'}
SINGLE={'ldr','ldrb','ldrh','ldrsh','ldrsb','str','strb','strh'}
MANY={'ldm','ldmia','ldmdb','stm','stmia','stmdb','push','pop',
      'vldm','vldmia','vstm','vstmia','vpush','vpop'}
FPU=set(('vabs vadd vcmp vcmpe vcvt vcvtr vdiv vldr vmla vmls vmov vmrs '
         'vmsr vmul vneg vnmla vnmls vnmul vstr vsub vfma vfms').split())
EXTRA_OPS={'mrs','msr','ldrd','strd','udiv','sdiv'}
CONDITIONS='cc cs eq ne hi ls lt gt le ge pl mi vs vc lo hs al'.split()
OPS=INTEGER|BRANCH|SINGLE|MANY|FPU|EXTRA_OPS


def base(mnemonic):
    word=mnemonic.split('.')[0]
    if word in OPS:return word
    if re.fullmatch('it[et]{0,3}',word):return 'it'
    if word[-2:] in CONDITIONS and word[:-2] in OPS:return word[:-2]
    raise ValueError('Unmodeled opcode '+mnemonic)


def multiple(args):
    words=re.search(r'\{([^}]+)\}',args)
    need(words,'No register list '+args)
    count=0
    for token in words[1].split(','):
        token=token.strip()
        m=re.fullmatch(r'([dsr])(\d+)(?:-\1(\d+))?',token)
        if not m:
            need(token in ('ip','sl','fp','lr','pc','sp','sb'),'Unknown register '+token)
            count+=1
        else:
            n=1 if m[3] is None else 1+int(m[3])-int(m[2])
            need(n>=1,'Invalid register range')
            count+=n*(2 if m[1]=='d' else 1)
    return count


@dataclass(frozen=True)
class Cost:
    length:int
    memory:int=0
    extra:int=0
    refills:int=0
    branch:bool=False
    floating:bool=False
    conditional:bool=False


def decode(code,size,args):
    op=base(code)
    if op=='it':return Cost(size,conditional=True)
    if op in SINGLE:return Cost(size,1)
    if op in MANY:return Cost(size,multiple(args),refills=int('pc' in args))
    if op in BRANCH:return Cost(size,branch=True)
    if op in ('ldrd','strd'):return Cost(size,2)
    if op in ('mrs','msr'):return Cost(size,extra=1)
    if op in ('udiv','sdiv'):return Cost(size,extra=11)
    if op in ('vldr','vstr'):
        return Cost(size,2 if args.startswith('d') else 1)
    if op=='vmov':
        return Cost(size,extra=int(bool(re.search(r'r\d|ip|fp|lr|sl|sb',args))))
    if op in ('vmls','vmla','vnmla','vnmls','vfma','vfms'):
        return Cost(size,extra=2,floating=True)
    if op=='vdiv':return Cost(size,extra=13,floating=True)
    return Cost(size,floating=op in FPU and op not in ('vmrs','vmsr'))


def assembly(text):
    costs={}
    for line in text.splitlines():
        m=re.match(r'^\s*([a-f\d]+):\s+([a-f\d]{4}) (?:([a-f\d]{4}))?\s*\t(\S+)\s*(.*)$',line)
        if not m:continue
        addr=int(m[1],16)
        if m[4].startswith('.'):continue
        need(addr not in costs,'Repeated instruction')
        costs[addr]=decode(m[4],4 if m[3] else 2,m[5].strip())
    need(0 in costs,'Bad instruction format')
    return costs


def timing(raw,by):
    need(raw and raw[0]==0,'Not an entry')
    words=extra=branch=fp=it=0
    for current,following in zip(raw,raw[1:]+[-1],strict=True):
        x=by[current]
        words+=x.memory
        extra+=x.extra
        branch+=x.refills+int(x.branch and following!=current+x.length)
        fp+=x.floating
        it+=x.conditional
    n=len(raw)
    # Optimistic instruction count, serialized table arithmetic, and a
    # sensitivity case. None is a certified bound on silicon timing.
    middle=n+words+extra+2*branch
    return dict(instructions=n,transfers=words,non_unit=extra,branches=branch,
                optimistic=n-it,table=middle,busy=middle+words+branch+fp)


def score(raw,parser,control):
    for line in raw.splitlines():
        pitch,direction,saturate,phase,frame,used,between,n,*chain=map(int,line.split())
        count=chain[n]
        need(len(chain)==n+1+count and used<=24 and n>0 and count>0,'Incomplete trace')
        x=timing(chain[:n],parser)
        y=timing(chain[n+1:],control)
        need(direction in (-1,1) and saturate in (0,1) and 1<=frame<=12
             and phase in (0,1,2) and between in (0,1),'Scenario')
        result={k:x[k]+y[k] for k in x}
        yield rounded(dict(pitch=pitch,sign=direction,effort=saturate,phase=phase,
                  frame=frame,edges=used,overlap=between,four_edge_ticks=4*pitch,
                  heavy_rad_s=168.e6*math.tau/(pitch*4096*8) if pitch else 0.,
                  acquire=x['table'],current=y['table'],**result,
                  base_left=AVAILABLE-result['table'],busy_left=AVAILABLE-result['busy']))


def summarize(rows):
    for pitch in sorted(set(r['pitch'] for r in rows),reverse=True):
        part=[r for r in rows if r['pitch']==pitch]
        need(len(part)==144,'Missing path variants')
        def maximum(field):return max(r[field] for r in part)
        yield dict(pitch=pitch,heavy_rad_s=part[0]['heavy_rad_s'],max_edges=maximum('edges'),
                   max_capture=maximum('acquire'),max_current=maximum('current'),
                   optimistic=maximum('optimistic'),table=maximum('table'),busy=maximum('busy'),
                   available=AVAILABLE,spare=AVAILABLE-maximum('table'),
                   late_table=sum(r['base_left']<0 for r in part),
                   late_busy=sum(r['busy_left']<0 for r in part))


def measure():
    with m4run.test_program('service.cpp',EXTRA) as (wd,tool,info):
        info['collector']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        parser=tool('objdump','-d','collect.o')
        control=tool('objdump','-d','step.o')
        (WORK/'service.dis').write_text(parser+'\n'+control)
        raw=tool('./simulation')
        (WORK/'service.txt').write_text(raw)
    info.update(steps=data_hash(raw.encode()),sources_script={
                    k:digest(HERE/k) for k in ('m4run.py','service.py','acquired.py')})
    return list(score(raw,assembly(parser),assembly(control))),info


def verify(record=False):
    rows,info=measure()
    need(len(rows)==13*144 and m4drive.Run(n=7,shift=1680).slack==OFFER-52,
         'Workload assumption')
    summary=list(summarize(rows))
    need(max(r['max_edges'] for r in summary)==24,'Missing full buffer')
    print(tab(summary),flush=True)
    info.update(report=data_hash(tab(rows).encode()),envelope=data_hash(tab(summary).encode()))
    save(EVIDENCE/'service.csv',tab(rows),record)
    save(EVIDENCE/'service-summary.csv',tab(summary),record)
    save(EVIDENCE/'service.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
