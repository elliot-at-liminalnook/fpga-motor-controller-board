"""Build the timing program for each processor and run it. Run through bin/heavy for the first cargo build. SPDX-License-Identifier: MIT"""
import hashlib, os, pathlib, shutil, subprocess as sp, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; REPO = ROOT.parents[1]; OUT = ROOT / 'build/multiaxis'
# Bazel names its folder after the path of the checkout, so look for it. Sorted, so that several folders always give the same one.
GCC = next(iter(sorted((ROOT / 'build/bazel').glob('*/external/com_arm_developer_gcc'))), ROOT / 'build/bazel/missing/external/com_arm_developer_gcc')
MBED = GCC.parent / 'com_github_ARMmbed_mbed-g4'
PIN = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
FOC, MOT = ROOT / 'vendor/Arduino-FOC/src', ROOT / 'vendor/moteus'
CORE = {'m4': '-mcpu=cortex-m4 -mfpu=fpv4-sp-d16', 'm7': '-mcpu=cortex-m7 -mfpu=fpv5-sp-d16', 'm33': '-mcpu=cortex-m33 -mfpu=fpv5-sp-d16'}
SF = ['BLDCMotor.cpp', 'common/base_classes/FOCMotor.cpp', 'common/base_classes/CurrentSense.cpp', 'common/base_classes/Sensor.cpp', 'common/foc_utils.cpp',
      'common/pid.cpp', 'common/lowpass_filter.cpp', 'common/time_utils.cpp']

def sh(cmd, **k): return sp.run([str(x) for x in cmd], check=True, capture_output=True, text=True, **k).stdout

def project_headers():
    d = OUT / 'reve'; d.mkdir(parents=True, exist_ok=True)
    for f in ('current.h', 'observe.h', 'vector.h'): (d / f).write_text(sh(['git', '-C', REPO, 'show', f'{PIN}:reve/controller/{f}']))
    return d

def build(name, core='m4', what=(), opt='-O2', at=0x10000000):
    """what: any of cordic, reve, sfoc"""
    o = OUT / name; o.mkdir(parents=True, exist_ok=True); b = GCC / 'bin'
    base = [*CORE[core].split(), '-mthumb', '-mfloat-abi=hard', opt, '-ffunction-sections', '-fdata-sections', '-fno-math-errno', '-ffp-contract=fast', '-g1']
    inc = ['-I', HERE / 'fw', '-I', MOT, '-I', ROOT / 'vendor/mjlib']; dfn = []
    if 'cordic' in what:
        t = MBED / 'targets/TARGET_STM/TARGET_STM32G4'
        dfn += ['-DUSE_CORDIC', '-DTARGET_STM32G4', '-DSTM32G474xx', '-DUSE_HAL_DRIVER', '-DUSE_FULL_LL_DRIVER']
        inc += ['-isystem', t / 'device', '-isystem', t / 'TARGET_STM32G474xE/device', '-isystem', t, '-isystem', MBED / 'cmsis/TARGET_CORTEX_M', '-isystem', MBED / 'cmsis', '-include', 'stm32g4xx_hal.h']
    cxx = ['-std=gnu++20', '-fno-exceptions', '-fno-rtti', '-fno-threadsafe-statics', '-w']; objs = []
    def cc(src, extra):
        out = o / (pathlib.Path(src).stem + '.o'); objs.append(out)
        sh([b / ('arm-none-eabi-gcc' if str(src).endswith('.c') else 'arm-none-eabi-g++'), *base, *extra, '-c', src, '-o', out])
    if 'reve' in what: dfn.append('-DWITH_REVE'); cc(HERE / 'fw/reve.c', ['-I', project_headers()])
    if 'sfoc' in what:
        dfn.append('-DWITH_SFOC'); a = [*cxx, '-DSIMPLEFOC_DISABLE_DEBUG', '-I', HERE / 'fw/arduino', '-I', FOC]
        for s in SF: cc(FOC / s, a)
        cc(HERE / 'fw/sfoc.cpp', a)
    if at >> 24 == 8:
        (o / 'v.s').write_text('.syntax unified\n.section .vectors,"a"\n.word 0x20014000, Start+1\n'); cc(o / 'v.s', []); dfn.append('-DIN_FLASH')
    cc(HERE / 'fw/main.cpp', [*cxx, *inc, *dfn])
    sh([b / 'arm-none-eabi-g++', *base, '-nostartfiles', '-specs=nano.specs', '-Wl,--gc-sections', f'-Wl,--defsym=CODE_AT={at:#x}', f'-Wl,--defsym=CODE_LEN={0x20000 if at >> 24 == 8 or core != "m4" else 0x8000:#x}',
        '-T', HERE / 'fw/link.ld', *objs, '-lm', '-o', o / 'fw.elf'])
    sh([b / 'arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', '-j', '.data', o / 'fw.elf', o / 'fw.bin'])
    sym = {l.split()[2]: int(l.split()[0], 16) for l in sh([b / 'arm-none-eabi-nm', o / 'fw.elf']).splitlines() if len(l.split()) == 3}
    return o / 'fw.bin', at, sym

def runner():
    exe = OUT / 'target/release/multiaxis_run'
    if not exe.exists() or exe.stat().st_mtime < (HERE / 'run/src/main.rs').stat().st_mtime:
        env = dict(os.environ, CARGO_HOME=str(ROOT / 'build/cargo-home'), CARGO_TARGET_DIR=str(OUT / 'target'), CARGO_BUILD_JOBS='2', MOTEUS_VENDOR=str(MOT))
        sp.run(['cargo', 'build', '--release', '--offline', '--bin', 'multiaxis_run'], cwd=HERE / 'run', env=env, check=True)
    return exe

def missing():
    """What the emulated runs still need on this computer, in words, or None."""
    exe, src = OUT / 'target/release/multiaxis_run', HERE / 'run/src/main.rs'
    if not (GCC / 'bin/arm-none-eabi-g++').exists(): return 'the Arm compiler is not fetched: build the processor model first (emulator/README.md, section 8)'
    if not (MOT / 'fw').exists(): return 'vendor sources are not fetched: studies/fresh/setup.sh'
    if (not exe.exists() or exe.stat().st_mtime < src.stat().st_mtime) and not (shutil.which('cargo') and (ROOT / 'build/cargo-home/registry').exists()): return 'the Rust runner cannot be built: build the processor model first (emulator/README.md, section 8)'
    return None

def m4(built):
    f, at, sym = built; marks, res = [], {}
    for l in sh([runner(), f, hex(at), hex(sym['mark'])]).splitlines():
        t = l.split()
        if t[0] == 'M': marks.append(tuple(map(int, t[1:])))
        else: res[int(t[1])] = int(t[2])
    return marks, res

def spans(marks, col):
    """{id: [cost, ...]}, less the cost of the marking calls themselves"""
    empty = marks[1][col] - marks[0][col]; got = {}
    for a, b in zip(marks[2:], marks[3:]):
        if a[0] >= 100 and b[0] == 2: got.setdefault(a[0], []).append(b[col] - a[col] - empty)
    return got

def host():
    """The same source on this PC. Returns {result index: value} and the closed-loop lines."""
    o = OUT / 'host'; o.mkdir(parents=True, exist_ok=True); d = project_headers()
    sh(['gcc', '-O2', '-mfma', '-ffp-contract=fast', '-I', d, '-c', HERE / 'fw/reve.c', '-o', o / 'reve.o'])
    sh(['g++', '-std=gnu++20', '-O2', '-mfma', '-ffp-contract=fast', '-w', '-DWITH_REVE', '-I', HERE / 'fw', '-I', MOT, '-I', ROOT / 'vendor/mjlib', HERE / 'fw/host.cpp', o / 'reve.o', '-o', o / 'host'])
    r, loop = {}, []
    for l in sh([o / 'host']).splitlines():
        t = l.split(); (r.__setitem__(int(t[1]), int(t[2])) if t[0] == 'R' else loop.append([float(x) for x in t[1:]]))
    return r, loop
