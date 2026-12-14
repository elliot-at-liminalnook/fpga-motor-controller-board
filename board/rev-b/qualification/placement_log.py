"""Recover the placement generator's coordinates without saving either KiCad source."""
import argparse
from pathlib import Path
import sys
import tempfile

DESIGN=Path(__file__).resolve().parents[1]
FILE=DESIGN/'out/physical/placement.csv'


def build(path):
    sys.path.insert(0,str(DESIGN))
    import layout as l
    assembly=l.Layout()
    l.place(assembly)
    devices=assembly.placed|assembly.mounts
    if len(devices)!=len(assembly.c.parts)+len(assembly.mounts):
        raise ValueError('Missing generator placement or duplicate board function')
    l.table(path,'Function Reference X_mm Y_mm Degrees',
            [(key,fp.GetReference(),*l.xy(fp.GetPosition()),fp.GetOrientationDegrees())
             for key,fp in devices.items()])
    return len(devices)


def run(path,verify=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        ref=Path(tmp)/path.name
        n=build(ref)
        if verify:
            if not path.exists() or path.read_bytes()!=ref.read_bytes():
                raise ValueError('Existing placement record differs from placement generator')
        else:
            ref.replace(path)
    print(n,'placement entries from design instructions. Check against PCB and position export with inventory.py.')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--verify',action='store_true',help='compare the existing log without replacing it')
    run(FILE,args.parse_args().verify)
