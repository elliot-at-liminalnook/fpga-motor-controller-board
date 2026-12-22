#!/usr/bin/env python3
"""Build moteus with the watchdog patch.  SPDX-License-Identifier: Apache-2.0

  python3 studies/watchdog/build.py          # patch a fresh copy of vendor/moteus and build it
  python3 studies/watchdog/build.py --quick  # link the patched files with the stock objects (quick.sh), for the study
  python3 studies/watchdog/build.py --diff   # turn edits in the copy back into the patch

vendor/moteus is only read. patch/0001-watchdog.patch and patch/ext_watchdog.h are all the changes.
"""
import bisect, hashlib, json, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]
VENDOR = BASE / 'vendor/moteus'; WORK = BASE / 'build/watchdog'; COPY = WORK / 'moteus'; PATCH = HERE / 'patch/0001-watchdog.patch'


def diff():
    out = subprocess.run(['diff', '-urN', '-xext_watchdog.h', 'a/fw', 'b/fw'], cwd=WORK, text=True, capture_output=True).stdout
    out = re.sub(r'^((?:---|\+\+\+) \S+)\t.*$', r'\1', out, flags=re.M).replace('diff -urN -xext_watchdog.h', 'diff')
    PATCH.write_text(out); shutil.copy(COPY / 'fw/ext_watchdog.h', HERE / 'patch/ext_watchdog.h')


def refresh():
    if not COPY.exists(): shutil.copytree(VENDOR, COPY, symlinks=True)
    shutil.rmtree(COPY / 'fw'); shutil.copytree(VENDOR / 'fw', COPY / 'fw', symlinks=True)
    subprocess.run(['patch', '-p1', '--quiet', '-i', str(PATCH)], cwd=COPY, check=True)
    shutil.copy(HERE / 'patch/ext_watchdog.h', COPY / 'fw/ext_watchdog.h')


def tool(name): return next((BASE / 'build/bazel').glob(f'*/external/com_arm_developer_gcc/bin/arm-none-eabi-{name}'))


def sections(elf):
    out = subprocess.run([tool('size'), '-A', elf], text=True, capture_output=True, check=True).stdout
    return {m[1]: int(m[2]) for m in re.finditer(r'^\.(\S+)\s+(\d+)', out, re.M)}


def loaded(elf):
    """Sections which must be in flash for the program to start."""
    out = subprocess.run([tool('objdump'), '-h', elf], text=True, capture_output=True, check=True).stdout
    return re.findall(r'^ *\d+ (\S+) .*\n.*\bLOAD\b', out, re.M)


def symbol(elf, name):
    out = subprocess.run([tool('nm'), '-C', elf], text=True, capture_output=True, check=True).stdout
    return next(int(l.split()[0], 16) for l in out.splitlines() if l.endswith(' ' + name))


def bank2_from_isr(elf):
    """Functions and constants at or above 0x8040000 which code in the fast RAM (the control interrupt) reaches through
    branches and address constants, other than by a failed assertion. Calls through pointers are not followed: the emulator
    has to catch those."""
    out = subprocess.run([tool('objdump'), '-dC', '--no-show-raw-insn', '-j', '.text', '-j', '.ccmram', elf], text=True, capture_output=True, check=True).stdout
    to, name, at = {}, {}, None
    for l in out.splitlines():
        if m := re.match(r'([0-9a-f]{8}) <(.*)>:$', l): at = int(m[1], 16); name[at] = m[2]; to[at] = set()
        elif m := re.search(r'\tb\S*\s+([0-9a-f]{7,8}) <', l) or re.search(r'\t\.word\t0x([0-9a-f]{8})', l): to[at].add(int(m[1], 16) & ~1)
    start = sorted(to); todo = [a for a in start if a >> 24 == 0x10]; seen = set(todo); bad = set()
    while todo:
        for t in to[todo.pop()]:
            if not (0x8010000 <= t < 0x8080000 or t >> 24 == 0x10): continue
            f = start[bisect.bisect_right(start, t) - 1]
            if f in seen or 'assertion_failed' in name[f]: continue
            seen.add(f); todo.append(f)
            if t >= 0x8040000: bad.add(name[f])
    return {'functions_followed': len(seen), 'in_bank2': sorted(bad)}


def main():
    for k, v in (('a', VENDOR), ('b', COPY)):
        if not (WORK / k).exists(): (WORK / k).symlink_to(v)
    if sys.argv[1:] == ['--diff']: return diff()
    quick = sys.argv[1:] == ['--quick']; refresh()
    if quick:
        subprocess.run([HERE / 'quick.sh', 'first-layout'], check=True); shutil.copy(WORK / 'quick/first-layout.elf', WORK / 'first-layout.elf')
        subprocess.run([HERE / 'quick.sh', 'fivems'], check=True); shutil.copy(WORK / 'quick/fivems.elf', WORK / 'fivems.elf')
        subprocess.run([HERE / 'quick.sh'], check=True); return report(WORK / 'quick/watchdog.elf', 'watchdog.elf', 'build.json', '--quick')
    subprocess.run([HERE / 'bazel.sh', 'build', '//fw/emulator:firmware'], check=True)
    root = [d for d in (BASE / 'build/bazel').glob('*/DO_NOT_BUILD_HERE') if d.read_text().strip() == str(COPY)][0].parent
    built = next(root.glob('execroot/com_github_mjbots_moteus/bazel-out/stm32g4-opt-*/bin/fw/moteus.elf'))
    report(built, 'clean.elf', 'clean_30ms.json', '')


def report(built, name, result, arg):
    out = WORK / name; shutil.copy(built, WORK / 'new.elf'); (WORK / 'new.elf').replace(out)
    text = PATCH.read_text().splitlines(); hdr = [l for l in (HERE / 'patch/ext_watchdog.h').read_text().splitlines()]
    rep = {'command': f'python3 studies/watchdog/build.py {arg}'.strip(), 'g_ext_watchdog': symbol(out, 'moteus::g_ext_watchdog'),
           'hook_lines_added': sum(l.startswith('+') and not l.startswith('+++') for l in text), 'vendor_lines_removed': sum(l.startswith('-') and not l.startswith('---') for l in text),
           'sections_to_flash': loaded(out), 'bank1_only_end': symbol(out, '__bank1_only_end'), 'control_interrupt_reaches': bank2_from_isr(out), 'first_layout_reaches': len(bank2_from_isr(WORK / 'first-layout.elf')['in_bank2']), 'first_layout_g_ext_watchdog': symbol(WORK / 'first-layout.elf', 'moteus::g_ext_watchdog'),
           'fivems_g_ext_watchdog': symbol(WORK / 'fivems.elf', 'moteus::g_ext_watchdog'),
           'header_code_lines': sum(bool(l.strip()) and not l.strip().startswith('//') for l in hdr)}
    for n, e in (('stock', BASE / 'build/firmware/moteus.elf'), ('watchdog', out)):
        s = sections(e); rep[n] = {'sha256': hashlib.sha256(e.read_bytes()).hexdigest(), 'flash': sum(s[k] for k in ('text', 'ARM.extab', 'ARM.exidx', 'data', 'ccmram')), 'ccm': s['ccmram'], 'static_ram': s['data'] + s['bss']}
    (HERE / 'results' / result).write_text(json.dumps(rep, indent=1) + '\n'); print(json.dumps(rep, indent=1))


if __name__ == '__main__': main()
