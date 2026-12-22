"""Screen internal clocks separately from an assumed external turnaround budget."""
import argparse
from . import fabric as f
from .records import EVIDENCE,compare,csv_text,receipt,check

SOURCES=['checker.sv','rearm.sv','reader.sv','monitor.sv']
TARGET='e_monitor'
INPUTS=[*f.INPUTS,*(f.RTL/p for p in SOURCES),'docs/rev-e/LOGIC-TEST.md']
SEEDS=[1,2,3]
SAMPLES=24
EXT=25.


def budget(row,ticks):
    # Use the longest reported paths of both types. They need not be on the
    # same pair. No credit here for minimum delay or board setup/hold.
    a=row['reg_pin_ns']
    b=row['pin_reg_ns']
    check(a>0. and b>0.,'pin delays missing')
    available=1000.*ticks/SAMPLES-a-b
    return dict(max_external_ns=round(available,3),room_after_25_ns=round(available-EXT,3),
                setup_proxy=int(available>EXT),hold='unknown')


def run(record=False):
    all_rows=[]
    info={}
    for name,clocks,flags in [('full',2,''),('half',1,'-DE_EARLY')]:
        results,settings=f.place('period_'+name,TARGET,SOURCES,['up5k','25k'],29,SEEDS,flags=flags)
        rows=[dict(edge=name,**r,**budget(r,clocks)) for r in results]
        info[name]=settings
        all_rows.extend(rows)
    path=EVIDENCE/'monitor-fit.csv'
    compare(path,csv_text(all_rows),record)
    receipt('monitor_fit',[*INPUTS,__file__],dict(options=info,external_ns=EXT,
                                clock_MHz=SAMPLES),record,[path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
