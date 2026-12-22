"""Build the merged moteus with the maker's build system.  SPDX-License-Identifier: Apache-2.0

  python3 -B studies/image/build.py            # full, then every smaller image in IMAGES (one heavy job each)
  python3 -B studies/image/build.py full       # only this one
  python3 -B studies/image/build.py --sizes    # only write results/size.json again

One image serves c1, n1 and x1: the firmware asks the board what it is (fw/moteus_hw.cc). What is compiled is the
vendor tree with patches/ applied, or for the smaller images the same with some additions left out.
"""
import hashlib, importlib.util, json, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import patchset
BASE, WORK = patchset.BASE, patchset.WORK; COPY = WORK / 'moteus'
spec = importlib.util.spec_from_file_location('watchdog_build', BASE / 'studies/watchdog/build.py'); wd = importlib.util.module_from_spec(spec); spec.loader.exec_module(wd)
FULL = patchset.FULL
IMAGES = {'full': FULL, 'none': (), 'counter': ('COUNTER',), 'lowtrip': (*FULL, 'LOWTRIP'), 'nocheck': tuple(f for f in FULL if f != 'SUPERVISOR'), 'fivems': FULL}
# Kept failure: with our first limit for a stopped main loop, listing the settings stopped a healthy motor on every board.
CHANGE = {'fivems': ('ext_watchdog.h', 'kMainFaultS = 0.030f', 'kMainFaultS = 0.005f')}
CCM = 32768; BANK1_END = 0x8040000; FLASH_END = 0x807f000   # settings start there (fw/stm32g4_flash.h)


def source_hash(files):
    """One hash for {file: text}, as patchset.read and patchset.tree give it."""
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def source(name):
    files = patchset.tree(IMAGES[name], patchset.master())
    if name in CHANGE: where, old, new = CHANGE[name]; assert files[where].count(old) == 1; files[where] = files[where].replace(old, new)
    return files


def build(name):
    fw = COPY / 'fw'; shutil.rmtree(fw); shutil.copytree(patchset.VENDOR, fw, symlinks=True)
    if name == 'full':      # from the numbered patches themselves, so that they are what was tested
        for p in sorted((HERE / 'patches').glob('*.patch')): subprocess.run(['patch', '-p1', '--quiet', '-i', str(p)], cwd=COPY, check=True)
    else:
        for n, text in source(name).items(): (fw / n).write_text(text)
    compiled = source_hash(patchset.read(fw))      # of what the compiler is about to read, kept beside the image
    with (WORK / f'{name}.log').open('w') as log: ok = subprocess.run([HERE / 'bazel.sh', 'build', '//fw/emulator:firmware'], stdout=subprocess.DEVNULL, stderr=log).returncode == 0
    if not ok: print(name, 'did not build, see', WORK / f'{name}.log'); return False
    root = [d for d in (BASE / 'build/bazel').glob('*/DO_NOT_BUILD_HERE') if d.read_text().strip() == str(COPY)][0].parent
    built = sorted(root.glob('execroot/com_github_mjbots_moteus/bazel-out/stm32g4-opt-*/bin/fw/moteus.elf'), key=lambda p: p.stat().st_mtime)[-1]
    out = WORK / f'{name}.elf'; out.unlink(missing_ok=True); shutil.copy(built, out); (WORK / f'{name}.source').write_text(f'{hashlib.sha256(out.read_bytes()).hexdigest()} {compiled}\n'); print(name, wd.sections(out)); return True


def size(elf, on):
    s = wd.sections(elf); r = {'sha256': hashlib.sha256(elf.read_bytes()).hexdigest(), 'additions': list(on), 'program': sum(s[k] for k in ('text', 'ARM.extab', 'ARM.exidx', 'data', 'ccmram')),
        'fast_memory': s['ccmram'], 'fast_memory_left': CCM - s['ccmram'], 'static_ram': s['data'] + s['bss']}
    note = elf.with_suffix('.source')
    if note.exists():
        image, compiled = note.read_text().split(); assert image == r['sha256'], elf; r['source_sha256'] = compiled
    if 'WATCHDOG' in on:
        r['bank1_left'] = BANK1_END - wd.symbol(elf, '__bank1_only_end'); r['control_interrupt_reaches_bank2'] = wd.bank2_from_isr(elf)['in_bank2']; r['g_ext_watchdog'] = wd.symbol(elf, 'moteus::g_ext_watchdog')
    return r


def main():
    if sys.argv[1:] != ['--sizes']:
        for name in sys.argv[1:] or IMAGES: build(name)
    stock = BASE / 'build/firmware/moteus.elf'
    rep = {'command': 'python3 -B studies/image/build.py', 'stock': size(stock, ()), **{n: size(WORK / f'{n}.elf', on) for n, on in IMAGES.items() if (WORK / f'{n}.elf').exists()}}
    rep['patches'] = {}
    for p in sorted((HERE / 'patches').glob('*.patch')):
        body = p.read_text().split('\n---\n', 1)[1].splitlines()
        rep['patches'][p.name] = {'added': sum(l.startswith('+') and not l.startswith('+++') for l in body), 'removed': sum(l.startswith('-') and not l.startswith('--- ') for l in body)}
    (HERE / 'results').mkdir(exist_ok=True); (HERE / 'results/size.json').write_text(json.dumps(rep, indent=1) + '\n'); print(json.dumps(rep, indent=1))


if __name__ == '__main__': main()
