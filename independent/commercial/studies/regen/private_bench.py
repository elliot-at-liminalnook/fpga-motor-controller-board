"""Our own copy of the shared bench with suppressor diodes and a drive-controlled brake resistor on the bus.
SPDX-License-Identifier: MIT

bench/ is left alone. This reads its sources, applies the edits below (each must match exactly once) and builds
build/regen_bench/bm_run. The case file gains  bus.sink = {n, vbr_v, rd_ohm, n2, vbr2_v, rd2_ohm}:
two groups of diodes, each group carrying n*(v - vbr)/rd amperes above its breakdown voltage.
An adapter that exports regen_brake_siemens() also gets that conductance across the bus (ODrive's brake resistor, averaged over its PWM).
Limits: no bus series resistance with a sink; diodes keep their starting temperature.
"""
import hashlib, os, subprocess as sp, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; B = TOP / 'bench'; OUT = TOP / 'build/regen_bench'; EXE = OUT / 'bm_run'
HEADERS = ('json.hpp', 'bm_api.h', 'bm_ext.h', 'bm_sup.h')
PLANT = [
    ('struct FricP {', '''struct SinkP { double n[2] = {0, 0}, vb[2] = {0, 0}, rd[2] = {1, 1}, g = 0, E[2] = {0, 0}, Eg = 0, pk[2] = {0, 0}; bool on = false;
  double amp(int k, double v) const { return n[k] > 0 && v > vb[k] ? n[k] * (v - vb[k]) / rd[k] : 0; }
  double all(double v) const { return amp(0, v) + amp(1, v) + g * v; }
  void note(double v, double h) { for (int k = 0; k < 2; ++k) { double p = v * amp(k, v); E[k] += p * h; pk[k] = std::max(pk[k], p); } Eg += g * v * v * h; } };
struct FricP {'''),
    ('SenseP se; ClampP cl;', 'SenseP se; ClampP cl; SinkP sk;'),
    ('ic = v * gc; dy[2]', 'ic = v * gc + (sk.on ? sk.all(v) : 0); dy[2]'),
    # False alarm in the shared bench: 'diode commutation did not settle' counted tiny steps even when full steps lay between them.
    # A rounding error of 1e-8 A in the open phase makes one tiny step per full step. Only tiny steps in a row mean it is stuck.
    ('if (who >= 0) { ++crossings; h = best;', 'if (who < 0) stuck = 0; if (who >= 0) { ++crossings; h = best;'),
    ('tot.add(q, 1); half.add(q, 1);', 'tot.add(q, 1); half.add(q, 1); if (sk.on) sk.note(vt, h);'),
]
RUNNER = [
    ('  const double local_c = c.at("bus").num("local_c_f", 0);', '''  { const J &k = c.at("bus").at("sink"); auto &q = P.sk; if (!k.o.empty()) { q.on = true; q.n[0] = k.num("n", 0); q.vb[0] = k.num("vbr_v", 0); q.rd[0] = k.num("rd_ohm", 1); q.n[1] = k.num("n2", 0); q.vb[1] = k.num("vbr2_v", 0); q.rd[1] = k.num("rd2_ohm", 1);
      if (P.bus.esr > 0 || P.bus.stiff) die("bus.sink needs a plain capacitor"); } }
  auto brake_g = (double (*)())dlsym(h, "regen_brake_siemens"); if (brake_g) P.sk.on = true;
  const double local_c = c.at("bus").num("local_c_f", 0);'''),
    ('int r = api->step(&obs, &x);', 'int r = api->step(&obs, &x); if (brake_g) P.sk.g = brake_g();'),
    ('  if (sup) { o.key("supervisor");', '''  if (P.sk.on) { o.key("sink"); Out e; e.s.precision(10); e.s << '{'; e.num("energy_j", P.sk.E[0]); e.num("energy2_j", P.sk.E[1]); e.num("brake_j", P.sk.Eg); e.num("peak_w", P.sk.pk[0]); e.num("peak2_w", P.sk.pk[1]); e.s << '}'; o.s << e.s.str(); }
  if (sup) { o.key("supervisor");'''),
]


def edit(text, edits):
    for a, b in edits:
        if text.count(a) != 1: raise RuntimeError(f'bench changed: {a[:50]!r} found {text.count(a)} times')
        text = text.replace(a, b)
    return text


def build():
    src = {'plant.hpp': edit((B / 'plant.hpp').read_text(), PLANT), 'runner.cpp': edit((B / 'runner.cpp').read_text(), RUNNER), **{n: (B / n).read_text() for n in HEADERS}}
    key = hashlib.sha256(repr(sorted(src.items())).encode()).hexdigest(); stamp = OUT / 'source.sha256'
    if EXE.exists() and stamp.exists() and stamp.read_text() == key: return EXE
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        for n, t in src.items(): Path(d, n).write_text(t)
        sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-w', d + '/runner.cpp', '-o', d + '/x', '-ldl'], check=True)
        os.replace(d + '/x', EXE); stamp.write_text(key)
    return EXE


def wrap():
    """Thin layers that switch on each maker's own regeneration feature. Compiler settings follow adapters/*/build.sh."""
    build(); fw = TOP / 'vendor/ODrive/Firmware'; g = TOP / 'build/odrive/gen'; hal = fw / 'ThirdParty/STM32F4xx_HAL_Driver'; sh = TOP / 'adapters/odrive/shim'
    out = {'odrive': OUT / 'libregen_odrive.so', 'vesc': OUT / 'libregen_vesc.so'}
    def stale(o, src, dep): return not o.exists() or o.stat().st_mtime < max(src.stat().st_mtime, dep.stat().st_mtime)
    s, dep = HERE / 'odrive_brake.cpp', TOP / 'build/odrive/libodrive56.so'
    if stale(out['odrive'], s, dep):
        inc = [sh, g, fw, fw / 'MotorControl', fw / 'Board/v3', fw / 'Board/v3/Inc', fw / 'fibre-cpp/include', hal / 'Inc', fw / 'ThirdParty/CMSIS/Include', fw / 'ThirdParty/CMSIS/Device/ST/STM32F4xx/Include',
               fw / 'ThirdParty/STM32_USB_Device_Library/Core/Inc', fw / 'ThirdParty/STM32_USB_Device_Library/Class/CDC/Inc', B]
        sp.run(['g++', '-std=gnu++17', '-fpermissive', '-O2', '-fPIC', '-shared', '-fvisibility=hidden', '-w', '-fno-strict-aliasing', '-include', str(sh / 'prelude.h'), f'-DODRIVE_LIB="{dep}"', '-DSTM32F405xx', '-DHW_VERSION_MAJOR=3',
                '-DHW_VERSION_MINOR=6', '-DHW_VERSION_VOLTAGE=56', '-DUSE_HAL_DRIVER', '-DARM_MATH_CM4', '-D__FPU_PRESENT=1', '-DFIBRE_ENABLE_SERVER', '-D__weak=__attribute__((weak))', '-D__packed=__attribute__((__packed__))',
                *[f'-I{x}' for x in inc], str(s), '-o', str(out['odrive']), '-ldl'], check=True)
    s, dep = HERE / 'vesc_cut.c', TOP / 'build/vesc/libvesc.so'; v = TOP / 'vendor/bldc'; p = v / 'ChibiOS_3.0.5'
    if stale(out['vesc'], s, dep):
        inc = [TOP / 'adapters/vesc/shim', TOP / 'adapters/vesc', v, *[v / k for k in ('motor', 'util', 'comm', 'driver', 'encoder', 'applications', 'hwconf', 'hwconf/trampa/vesc6', 'imu', 'driver/nrf', 'driver/lora', 'blackmagic', 'lispBM')],
               p / 'os/ext/CMSIS/ST', p / 'os/ext/CMSIS/include', p / 'ext/stdperiph_stm32f4/inc', B]
        sp.run(['gcc', '-std=gnu99', '-D_GNU_SOURCE', '-O2', '-fPIC', '-shared', '-fvisibility=hidden', '-w', '-DUSE_STDPERIPH_DRIVER', '-DSTM32F40_41xxx', '-include', 'stdbool.h', f'-DVESC_LIB="{dep}"',
                '-DHW_SOURCE="hw_60_core.c"', '-DHW_HEADER="hw_60_mk6.h"', *[f'-I{x}' for x in inc], str(s), '-o', str(out['vesc']), '-ldl'], check=True)
    return out


if __name__ == '__main__': print(build(), wrap(), {n: hashlib.sha256((B / n).read_bytes()).hexdigest()[:16] for n in ('plant.hpp', 'runner.cpp')})
