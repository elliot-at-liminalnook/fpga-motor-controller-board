"""Count nonoverlapping pin functions on a candidate 32-pin monitor."""
import argparse
import csv
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import save,tab

SOURCE=HERE/'reference'/'monitor-mux.csv'
# These are design options, not pin assignments. Reserve power, reset,
# debug, the default bootstrap entry and two general-purpose pins.
RESERVED={3,4,5,22,28,29,32}
BOOT={1,2,14,15}
CORE=('A0_0 A0_1 VREF+ VREF- TIMG8_C0 TIMG8_C1 TIMG8_IDX '
      'SPI0_CS0 SPI0_SCK SPI0_PICO TIMA0_C0 TIMA0_C2 TIMA1_C0 TIMG12_C0 '
      'SWDIO SWCLK CAN_TX CAN_RX CLK_OUT').split()
OLD=dict(TIMG8_C0=2,TIMG8_C1=1,SPI0_CS0=6,SPI0_SCK=10,SPI0_PICO=9)
DOCUMENTS={
    'mspm0g3507':'e34570a2550fb8056a28d5a05bd911568e4f740e6e437574ffbaf2b9537956d0',
    'slau846g':'09020850c0826dad96466058f9dadfa2aa9f35283c88f5b7a767a08ade471bdf',
    'slaz742h':'140901042026bfaee5bf002c24f51146eb10a876c7cab43b090d9f490414fff8'}


def functions():
    with SOURCE.open() as f:rows=list(csv.DictReader(f))
    options={x['signal']:tuple(map(int,x['pins'].split())) for x in rows}
    need(len(options)==len(rows)==24 and all(set(p)<=set(range(1,33)) and len(set(p))==len(p)
         for p in options.values()),'RHB functions')
    return options


def resolve(options,signals,forbidden=RESERVED,locked=None):
    need(set(signals)<=set(options) and len(signals)==len(set(signals)),'Missing or repeated role')
    locked=locked or {}
    need(all(k in signals and p in options[k] for k,p in locked.items()),'Invalid frozen function')
    pending={k:set((locked[k],) if k in locked else options[k])-forbidden for k in signals}
    def place(left,used):
        if not left:
            yield {}
            return
        k=min(left,key=lambda x:(len(left[x]-used),x))
        for p in sorted(left[k]-used):
            for rest in place({a:b for a,b in left.items() if a!=k},used|{p}):
                yield {k:p,**rest}
    yield from place(pending,set())


def cases():
    options=functions()
    for base in ('earlier','free','avoid_boot'):
        for osc in ('internal','resistor','crystal'):
            for sense in ('A1_0','A1_1'):
                roles=[*CORE,sense]
                if osc=='resistor':roles+=['ROSC']
                if osc=='crystal':roles+=['HFXIN','HFXOUT']
                blocked=RESERVED|BOOT if base=='avoid_boot' else RESERVED
                rows=list(resolve(options,roles,blocked,OLD if base=='earlier' else None))
                need(all(len(set(m.values()))==len(m) and not set(m.values())&blocked for m in rows),
                     'Pin conflict in candidate')
                def score(m):return (len(set(m.values())&BOOT),sum(m[k]!=v for k,v in OLD.items()),
                                     tuple(m[k] for k in sorted(m)))
                m=min(rows,key=score) if rows else {}
                yield dict(setup=base,oscillator=osc,reference=sense,possible=len(rows),
                           boot_shared=len(set(m.values())&BOOT) if m else '',
                           **{k:m.get(k,'') for k in options})


def verify(record=False):
    rows=list(cases())
    need(len(rows)==18,'Coverage')
    info=dict(manual_transcription=DOCUMENTS,input=digest(SOURCE),program=digest(HERE/'monitor_mux.py'),
              table=data_hash(tab(rows).encode()),reserved=sorted(RESERVED),boot=sorted(BOOT))
    save(EVIDENCE/'monitor-mux.csv',tab(rows),record)
    save(EVIDENCE/'monitor-mux.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
