"""Compiles the virtual joint's drive library once more, with the two extra doors of host_more.cc. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.build        repository root; about a minute, one thread. Needs joint/image/build.py to have run.

Reads joint/image's generated files and writes only build/benchday/."""
import re, subprocess as sp
from ...joint import native
TOP = native.TOP; OUT = TOP / 'build/benchday'; SO = OUT / 'bd_x1.so'; HERE = TOP / 'studies/benchday'


def build():
    g = TOP / 'build/joint/image/host'; fw = TOP / 'build/joint/image/moteus/joint'; v = TOP / 'vendor'; OUT.mkdir(parents=True, exist_ok=True)
    boost = re.search(r'BOOST_INCLUDE:-([^}]+)}', (TOP / 'adapters/moteus/build.sh').read_text())[1]
    flags = ['-std=c++20', '-O2', '-fPIC', '-fvisibility=hidden', '-fpermissive', '-w', '-fno-access-control', '-ffp-contract=off', '-DTARGET_STM32G4', '-DSTM32G474xx', '-DMOTEUS_FAMILY=3', '-I', TOP / 'joint/image/shim', '-I', g / 'shim', '-I', TOP / 'bench', '-I', fw, '-I', fw / 'fw', '-I', v / 'moteus', '-I', v / 'mjlib', '-isystem', boost, '-idirafter', g]      # g last: it also holds a second mbed.h
    sp.run([TOP / 'bin/light', 'g++', *flags, '-c', HERE / 'host_more.cc', '-o', OUT / 'host_more.o'], check=True)
    old = [o for o in sorted((TOP / 'build/moteus/obj').glob('*.o')) if o.name.startswith(('base_', 'micro_'))]; new = [g / f'{n}.o' for n in ('enable_adc', 'drv8323', 'moteus_hw', 'foc', 'error')]; m = OUT / 'export.map'; m.write_text('{ global: bm_get_api; joint_*; bd_*; local: *; };')
    t = OUT / 'bd_x1.new'; sp.run([TOP / 'bin/light', 'g++', '-shared', '-Wl,--no-undefined', f'-Wl,--version-script={m}', '-o', t, OUT / 'host_more.o', *new, *old, '-lfmt'], check=True); t.replace(SO); return SO


if __name__ == '__main__': print(build().relative_to(TOP))
