#!/usr/bin/env python3
"""Build moteus with the current check.  SPDX-License-Identifier: Apache-2.0

  python3 -B studies/currentcheck/build.py               # every image below and the three simulator libraries, results/build.json; about two minutes
  python3 -B studies/currentcheck/build.py image+check   # one of them

Development build with ../faultwire/build.py, unchanged and only imported: changed files are compiled with the vendor's flags and linked with the
objects of the finished stock build. Then the same patched source is compiled for this computer behind bench/bm_api.h, as adapters/moteus/build.sh
does for stock moteus, so the falling joints and the false-stop counts run the patch itself and not a copy of its rule.
"""
import importlib.util, json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; WORK = BASE / 'build/currentcheck-r2'      # r2: the patch as repaired after the review; the first version is still in build/currentcheck
spec = importlib.util.spec_from_file_location('faultwire_build', BASE / 'studies/faultwire/build.py'); fw = importlib.util.module_from_spec(spec); spec.loader.exec_module(fw)
CHECK = [HERE / 'patches/0004-current-check.patch']; fw.WORK = WORK
IMAGES = {'alone': CHECK, 'wire': fw.DOG + fw.OURS, 'wire+check': fw.DOG + fw.OURS + CHECK, 'image': fw.IMAGE, 'image+check': fw.IMAGE + CHECK, 'image+wire+check': fw.IMAGE + fw.OURS + CHECK,
          **{f'{n}+check': [BASE / f'studies/patchreview/combined/{n}-and-check.patch'] for n in ('first', 'motor')}}; fw.IMAGES = IMAGES      # first+check, motor+check: the files an owner would load. ../patchreview/hosts.py writes them; run it first when a patch changed
SEATS = HERE / 'patches/0005-one-more-settings-group.patch'   # the image with everything has 17 settings groups; the maker's library stops at 16
_tool = fw.wd.tool


def seats(name):
    """Put the one changed library file among the objects of this image, where the linker takes it before the library's own. Called when the build asks for its compiler."""
    if name != 'image+wire+check': fw.wd.tool = _tool; return
    def tool(t):
        gcc = _tool(t); d = WORK / 'seats'; f = d / 'mjlib/micro/persistent_config.cc'
        if t != 'g++': return gcc
        f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes((BASE / 'vendor/mjlib/mjlib/micro/persistent_config.cc').read_bytes()); subprocess.run(['patch', '-p1', '--quiet', '--no-backup-if-mismatch', '-i', str(SEATS)], cwd=d, check=True)
        ext = next(d.parent for d in (BASE / 'build/bazel').glob('*/DO_NOT_BUILD_HERE') if d.read_text().strip() == str(fw.VENDOR)) / 'external'; flags = WORK / 'flags.seats'; flags.write_text((BASE / 'studies/watchdog/flags.in').read_text().replace('@EXTERNAL@', str(ext)))
        subprocess.run([BASE / 'bin/light', gcc, f'@{flags}', '-Wno-error', '-w', '-DNDEBUG', '-gdwarf-4', '-ffunction-sections', '-fdata-sections', '-frandom-seed=persistent_config', '-c', f, '-o', WORK / 'objects' / name / 'persistent_config.o'], cwd=WORK / 'moteus' / name, check=True)
        ld = WORK / 'moteus' / name / 'fw/stm32g474.ld'; s = ld.read_text(); lib = '*libpersistent_config.a:*'; assert s.count(lib) == 1      # here a loose file, not inside its library as in the maker's own build
        ld.write_text(s.replace(lib, lib + ' *persistent_config.o')); return gcc
    fw.wd.tool = tool


LIBS = {'c1': 2, 'n1': 1, 'x1': 3}


def libraries():
    """moteus with this patch only, as build/currentcheck-r2/cc_BOARD.so"""
    v = BASE / 'vendor'; a = BASE / 'adapters/moteus'; tree = WORK / 'moteus/alone'; objects = [BASE / 'build/moteus/obj' / f'{pathlib.Path(p).name}' for p in sorted((BASE / 'build/moteus/obj').glob('*.o')) if not p.name.startswith(('adapter', 'fw_error', 'moteus_adapter'))]
    boost = '/home/elliot/.local/opt/arch-build/usr/include'; text = (a / 'build.sh').read_text(); assert boost in text
    flags = ['-std=c++20', '-O2', '-fPIC', '-fvisibility=hidden', '-fpermissive', '-w', '-fno-access-control', '-ffp-contract=off', '-DTARGET_STM32G4', '-DSTM32G474xx', '-I', a / 'shim', '-I', BASE / 'bench', '-I', tree, '-I', tree / 'fw', '-I', v / 'moteus', '-I', v / 'mjlib', '-isystem', boost]
    subprocess.run([BASE / 'bin/light', 'g++', *flags, '-c', tree / 'fw/error.cc', '-o', WORK / 'error.o'], check=True); out = {}
    for board, family in LIBS.items():
        o = WORK / f'cc_{board}.o'; subprocess.run([BASE / 'bin/light', 'g++', *flags, f'-DMOTEUS_FAMILY={family}', '-c', a / 'adapter.cc', '-o', o], check=True)
        subprocess.run(['g++', '-shared', '-Wl,--no-undefined', f'-Wl,--version-script={BASE / "build/moteus/export.map"}', '-o', WORK / f'cc_{board}.so', o, WORK / 'error.o', *objects, '-lfmt'], check=True); out[board] = fw.sha(WORK / f'cc_{board}.so')
    return out


def main():
    f = HERE / 'results/build.json'; rep = json.loads(f.read_text()) if f.exists() else {}
    rep['command'] = 'python3 -B studies/currentcheck/build.py'
    for n in sys.argv[1:] or [*IMAGES, 'libraries']:
        rep[n] = libraries() if n == 'libraries' else (seats(n), fw.build(n))[1]; print(n, json.dumps(rep[n]), flush=True)
    rep['seats'] = {'sha256': fw.sha(SEATS), 'in': ['image+wire+check']}
    body = CHECK[0].read_text().split('\n---\n', 1)[1].splitlines()
    rep['patch'] = {'sha256': fw.sha(CHECK[0]), 'added': sum(l.startswith('+') and not l.startswith('+++') for l in body), 'removed': sum(l.startswith('-') and not l.startswith('---') for l in body)}
    f.write_text(json.dumps(rep, indent=1) + '\n')


if __name__ == '__main__': main()
