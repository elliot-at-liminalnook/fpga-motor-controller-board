#!/usr/bin/env python3
"""Build moteus with the health wire and the stop input.  SPDX-License-Identifier: Apache-2.0

  python3 -B studies/faultwire/build.py            # every image below, results/build.json; under a minute each, one thread
  python3 -B studies/faultwire/build.py wire       # one of them

Development build, as ../watchdog/quick.sh: the changed files are compiled with the vendor's flags and linked with the objects of the
finished stock build. Images: `wire` = watchdog + health + stop, `alone` = health + stop without the watchdog patch,
`watchdog` = that patch only, `all` = the eight patches of ../image and ours on top (does it still fit?).
"""
import hashlib, importlib.util, json, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; WORK = BASE / 'build/faultwire'; VENDOR = BASE / 'vendor/moteus'
spec = importlib.util.spec_from_file_location('watchdog_build', BASE / 'studies/watchdog/build.py'); wd = importlib.util.module_from_spec(spec); spec.loader.exec_module(wd)
DOG = [BASE / 'studies/watchdog/patch/0001-watchdog.patch']; OURS = sorted((HERE / 'patches').glob('*.patch')); IMAGE = sorted((BASE / 'studies/image/patches').glob('*.patch'))
IMAGES = {'watchdog': DOG, 'wire': DOG + OURS, 'alone': OURS, 'all': IMAGE + OURS}; CCM = 32768; BANK1 = 0x8040000
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def source(name):
    fw = WORK / 'moteus' / name / 'fw'; shutil.rmtree(fw.parent, ignore_errors=True); shutil.copytree(VENDOR / 'fw', fw, symlinks=True)
    for p in IMAGES[name]:
        subprocess.run(['patch', '-p1', '--quiet', '--no-backup-if-mismatch', '-i', str(p)], cwd=fw.parent, check=True)
        if p in DOG: shutil.copy(p.parent / 'ext_watchdog.h', fw)
    return fw


def build(name):
    fw = source(name); root = next(d.parent for d in (BASE / 'build/bazel').glob('*/DO_NOT_BUILD_HERE') if d.read_text().strip() == str(VENDOR)); ext = root / 'external'
    out = root / 'execroot/com_github_mjbots_moteus/bazel-out/stm32g4-opt-ST-fa0d6b09e77b/bin'; q = WORK / 'objects' / name; shutil.rmtree(q, ignore_errors=True); q.mkdir(parents=True); gcc = wd.tool('g++')
    flags = WORK / f'flags.{name}'; flags.write_text((BASE / 'studies/watchdog/flags.in').read_text().replace('@EXTERNAL@', str(ext)))
    for o in (out / 'fw/_objs/moteus.elf').rglob('*.o'): shutil.copyfile(o, q / o.name)
    changed = {p.name for p in fw.glob('*') if p.is_file() and (not (VENDOR / 'fw' / p.name).exists() or sha(p) != sha(VENDOR / 'fw' / p.name))}
    # every file that includes a changed header, directly or not
    text = {p.name: p.read_text() for p in fw.glob('*') if p.suffix in ('.h', '.cc')}; grow = True
    while grow: more = {n for n, t in text.items() if any(f'"fw/{c}"' in t for c in changed)} - changed; changed |= more; grow = bool(more)
    todo = sorted(n[:-3] for n in changed if n.endswith('.cc') and (q / f'{n[:-3]}.o').exists())
    for f in todo: subprocess.run([BASE / 'bin/light', gcc, f'@{flags}', '-Wno-error', '-w', '-DNDEBUG', '-gdwarf-4', '-ffunction-sections', '-fdata-sections', f'-frandom-seed={f}', '-c', f'fw/{f}.cc', '-o', q / f'{f}.o'], cwd=fw.parent, check=True)
    wrap = [f'-Wl,--wrap,{s}' for s in 'main _malloc_r _free_r _realloc_r _memalign_r _calloc_r exit atexit'.split()]; elf = WORK / f'{name}.elf'
    r = subprocess.run([BASE / 'bin/light', gcc, '-mthumb', '-mfloat-abi=softfp', '-mcpu=cortex-m4', '-mfpu=fpv4-sp-d16', '-Wl,--gc-sections', f'-L{out}', '-T', fw / 'stm32g474.ld', '-Wl,--undefined=__wrap__free_r', *wrap, '-o', WORK / 'new.elf', *sorted(q.glob('*.o')),
        '-Wl,--start-group', out / 'fw/libgit_info.a', out / 'fw/libcommon.a', out / 'external/com_github_ARMmbed_mbed-g4/libmbed.a', *sorted((out / 'external/com_github_mjbots_mjlib').rglob('*.a')), '-lstdc++', '-lsupc++', '-lm', '-lc', '-lgcc', '-lnosys', '-Wl,--end-group'], text=True, capture_output=True)
    if r.returncode: elf.unlink(missing_ok=True); return {'does_not_link': [l.split('ld: ')[-1] for l in r.stderr.splitlines() if 'overflow' in l or 'will not fit' in l or 'bank' in l] or r.stderr[-800:], 'compiled': todo}
    (WORK / 'new.elf').replace(elf); s = wd.sections(elf)
    d = {'sha256': sha(elf), 'program': sum(s[k] for k in ('text', 'ARM.extab', 'ARM.exidx', 'data', 'ccmram')), 'fast_memory': s['ccmram'], 'fast_memory_left': CCM - s['ccmram'], 'compiled': todo, 'patches': [f'{p.parent.parent.name}/{p.name} {sha(p)[:12]}' for p in IMAGES[name]]}
    if name != 'alone': d.update(g_ext_watchdog=wd.symbol(elf, 'moteus::g_ext_watchdog'), bank1_left=BANK1 - wd.symbol(elf, '__bank1_only_end'), control_interrupt_reaches_bank2=wd.bank2_from_isr(elf)['in_bank2'])
    return d


def main():
    f = HERE / 'results/build.json'; rep = json.loads(f.read_text()) if f.exists() else {}
    rep['command'] = 'python3 -B studies/faultwire/build.py'
    for n in sys.argv[1:] or IMAGES: rep[n] = build(n); print(n, json.dumps(rep[n]), flush=True)
    rep['lines'] = {p.name: {k: sum(l.startswith(c) and not l.startswith(c * 3) for l in p.read_text().split('\n---\n', 1)[1].splitlines()) for k, c in (('added', '+'), ('removed', '-'))} for p in OURS}
    f.write_text(json.dumps(rep, indent=1) + '\n')


if __name__ == '__main__': main()
