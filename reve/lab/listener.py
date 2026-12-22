"""Compare reduced and full motion counters in the entire protection and recorder path."""
import argparse
import shutil
from . import narrow as n
from .narrow import f,fit,serial,check,compare,csv_text,receipt,EVIDENCE,digest

CPP='listener.cpp'
INPUTS=[*n.INPUTS,n.__file__,f.LAB/CPP]


def exercise():
    exe=f.compile_model('e_listener',fit.SOURCES,CPP,['-DREVE_TEST'],[serial.HEADER])
    cases=serial.parse(f.simulate(exe))
    check(len(cases)==42,'combined listener tests')
    return cases,digest(exe)


def run(record=False):
    path=f.LAB/CPP
    normal,program=exercise()
    with n.alternative() as output:
        shutil.copyfile(path,f.LAB/CPP)
        reduced,small=exercise()
    check(normal==reduced,'change in listener behavior')
    target=EVIDENCE/'listener-pins.csv'
    compare(target,csv_text(normal),record)
    receipt('listener_pins',INPUTS,dict(version=f.version(),normal=program,reduced=small,
               cases=len(normal),generated=output),record,[target])


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    run(**vars(cmd.parse_args()))
