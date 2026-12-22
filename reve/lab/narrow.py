"""Check the smallest FPGA with a bounded 12-bit quadrature history."""
import argparse
from contextlib import contextmanager
import gzip
from unittest.mock import patch
from . import listener_fit as fit,tap_serial as serial
from .monitor_proof import Check,FORM,change
from .listener_fit import f,EVIDENCE,csv_text,compare,receipt
from .records import check,digest,manifest

FORMAL=FORM/'position.sv'
INPUTS=[*serial.INPUTS,serial.__file__,__file__,'reve/lab/monitor_proof.py',FORMAL,
        'docs/rev-e/NARROW-TEST.md',EVIDENCE/'listener_fit.json',EVIDENCE/'tap.json']


def reduced(base):
    for a,b in [('reg [15:0] pos;','reg [11:0] pos;'),
                ('reg [15:0] sample,delayed,anchor;','reg [11:0] sample,delayed,anchor;'),
                ('wire [15:0] disc','wire [11:0] disc'),
                ('wire [15:0] motion','wire [11:0] motion'),
                ('motion<=65531','motion<=4091'),
                ('assign actual=disc;', "assign actual={4'b0,disc};"),
                ('reg [7:0] received;', 'reg checksum_ok;'),
                ('received<=0;', 'checksum_ok<=0;'),
                ('crc==received','checksum_ok'),
                ('if(words==5)received<=value;','if(words==5)checksum_ok<=left==0 && crc==value;')]:
        base=change(base,a,b)
    return base


@contextmanager
def alternative():
    tmp=f.OUT/'narrow'
    tmp.mkdir(exist_ok=True,parents=True)
    for name in fit.SOURCES:
        raw=(f.RTL/name).read_text()
        (tmp/name).write_text(reduced(raw) if name=='travel.sv' else raw)
    (tmp/serial.CPP).write_text(change((f.LAB/serial.CPP).read_text(),
                                      'rtl.actual!=disc','rtl.actual!=(disc&4095)'))
    (tmp/'tap_pins.hpp').write_bytes((f.LAB/'tap_pins.hpp').read_bytes())
    with patch.object(f,'RTL',tmp),patch.object(f,'LAB',tmp):
        yield manifest([tmp/n for n in [*fit.SOURCES,serial.CPP,'tap_pins.hpp']])


def cases():
    case=FORMAL.read_text()
    yield Check('counter12',case,'alias_check','prove',7,engine='smtbmc z3')
    yield Check('alias11',change(case,'WIDTH=12','WIDTH=11'),'alias_check','bmc',8,'FAIL')


def prove(record=False):
    status,info=f.proof(list(cases()),'motion')
    file=EVIDENCE/'narrow-formal.csv'
    compare(file,csv_text(status),record)
    receipt('narrow_formal',INPUTS,info,record,[file])


def place(record=False):
    with alternative() as generated,patch.object(fit.full,'TOP','e_listener'):
        build=serial.model()
        signals=serial.parse(f.simulate(build))
        with gzip.open(EVIDENCE/'tap-checks.csv.gz','rt') as fd:
            check(signals==serial.parse(fd.read()),'narrow UART changed a decision')
        results,meta=fit.full.fit('narrow',fit.SOURCES,('up5k',))
    path=EVIDENCE/'narrow-fit.csv'
    compare(path,csv_text(results),record)
    receipt('narrow_fit',INPUTS,dict(generated=generated,build=meta,
       diagnostics=len(signals),version=f.version(),bench=digest(build)),record,[path])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--fit',action='store_true')
    args=p.parse_args()
    (place if args.fit else prove)(args.record)
