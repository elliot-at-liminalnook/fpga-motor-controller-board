"""Compiles the board's program for its processor. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.boardfirmware.build        (repository root, seconds, no network)

Compiler: the Arm GNU Toolchain 15.2.1 (GPL) that the maker's own pinned build of moteus fetched and checked. Register names: ST's device header from the same build. Neither is copied into this folder."""
import hashlib, json, re, subprocess as sp
from .board import HERE, WORK, bm
ROOT = bm.TOP / 'build/bazel'
FLAGS = ['-std=gnu99', '-mcpu=cortex-m4', '-mthumb', '-mfpu=fpv4-sp-d16', '-mfloat-abi=hard', '-O2', '-ffp-contract=off', '-ffreestanding', '-fno-builtin', '-ffunction-sections', '-fstack-usage', '-Wall', '-Wextra', '-Wconversion', '-Wdouble-promotion', '-Werror', '-DSTM32G474xx']


def tools():
    for d in sorted(ROOT.glob('*/external')):
        g, m = d / 'com_arm_developer_gcc/bin', d / 'com_github_ARMmbed_mbed-g4'; dev = m / 'targets/TARGET_STM/TARGET_STM32G4/TARGET_STM32G474xE/device'
        if (g / 'arm-none-eabi-gcc').exists() and (dev / 'stm32g474xx.h').exists(): return g, [dev, m / 'cmsis/TARGET_CORTEX_M']
    return None


def main(*defines):
    """defines: SB_OLD_... or SB_PLANT_..., only for the tests. They get files of their own."""
    t = tools()
    if t is None: raise SystemExit('no Arm compiler here: build moteus first (emulator/README.md)')
    g, inc = t; WORK.mkdir(parents=True, exist_ok=True); tag = ''.join('-' + d for d in defines); elf = WORK / f'stopboard{tag}.elf'; objs = []; stack = {}
    for f in ('stopboard.c', 'board_g474.c'):
        o = WORK / (f[:-2] + tag + '.o'); sp.run([str(g / 'arm-none-eabi-gcc'), *FLAGS, *(f'-D{d}' for d in defines), *(x for i in inc for x in ('-isystem', str(i))), '-c', str(HERE / 'fw' / f), '-o', str(o)], check=True); objs.append(str(o))
        for l in (o.with_suffix('.su')).read_text().splitlines(): a, n, kind = l.split('\t'); stack[a.split(':')[-1]] = [int(n), kind]
    sp.run([str(g / 'arm-none-eabi-gcc'), *FLAGS[1:5], '-nostdlib', '-Wl,--gc-sections', '-Wl,--fatal-warnings', '-T', str(HERE / 'fw/g474.ld'), *objs, '-lgcc', '-o', str(elf)], check=True)
    size = sp.run([str(g / 'arm-none-eabi-size'), str(elf)], capture_output=True, text=True, check=True).stdout.split('\n')[1].split(); dis = sp.run([str(g / 'arm-none-eabi-objdump'), '-d', str(elf)], capture_output=True, text=True, check=True).stdout
    odd = re.findall(r'\bv(?:n?ml[as])\S*', dis)
    if odd: raise SystemExit(f'the processor model does not execute {odd}')
    names = sorted({m for m in re.findall(r'<([\w.]+)>:', dis)}); r = dict(elf_sha256=hashlib.sha256(elf.read_bytes()).hexdigest(), flash_bytes=int(size[0]) + int(size[1]), ram_bytes=int(size[1]) + int(size[2]), stack_frames=stack, functions=names, heap_calls=[n for n in names if re.search('alloc|free|sbrk', n)], compiler='Arm GNU Toolchain 15.2.1')
    # deepest path through the calls, from the compiler's frame sizes. A loop in the calls would be a recursion
    calls = {}; f = None
    for l in dis.splitlines():
        m = re.match(r'[0-9a-f]+ <([\w.]+)>:', l)
        if m: f = calls.setdefault(m[1], set())
        elif f is not None and (m := re.search(r'\bbl?(?:x|\.w|\.n)?\s+[0-9a-f]+ <([\w.]+)>', l)): f.add(m[1])
    base = lambda n: re.sub(r'\.(?:constprop|isra|part)\.\d+$', '', n)
    def deep(n, path=()):
        if n in path: raise SystemExit(f'recursion: {path} {n}')
        return stack.get(n, stack.get(base(n), [0]))[0] + max((deep(k, (*path, n)) for k in calls.get(n, ()) if k != n), default=0)
    r.update(stack_bound_bytes=deep('Reset_Handler'), stack_kinds=sorted({v[1] for v in stack.values()}), indirect_calls=len(re.findall(r'\bblx\s+r\d', dis))); return elf, r


if __name__ == '__main__': e, r = main(); print(e); print(json.dumps(r, indent=1))
