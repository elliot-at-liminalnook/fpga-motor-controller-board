#!/usr/bin/env python3
"""One firmware with all repaired additions, for the chip (level 0) and for this computer (level 1), from the same patched files. SPDX-License-Identifier: Apache-2.0

    python3 -B -m independent.commercial.joint.image.build            (repository root; under two minutes, one thread, no network)

`ORDER` is the list of patches; nothing else changes the maker's source. The chip image is a development build: ../../studies/faultwire/build.py, imported unchanged.
The host library is ../../adapters/moteus/adapter.cc with the substitutions of `host()`, each checked to apply once. results/build.json holds what came out."""
import importlib.util, json, re, shutil, subprocess as sp, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/joint/image'; S = TOP / 'studies'
_one = lambda d, n: next((S / d).glob(f'{n}*.patch'))
ORDER = [_one('image/patches', '0001'), _one('image/patches', '0002'), _one('image/patches', '0003'), _one('faultwire/patches', '0002'), _one('faultwire/patches', '0003'), _one('patchreview/patches', '0101'), _one('patchreview/patches', '0102'), _one('patchreview/patches', '0104'),
         _one('currentcheck/patches', '0004'), _one('weakout/patches', '0006'), HERE / 'patches/0007-room-for-a-hot-winding.patch']
ALL = HERE / 'combined/joint.patch'; ELF = WORK / 'joint.elf'; LIBS = {'n1': 1, 'x1': 3}; SEATS = 16      # settings groups the maker's library can hold: PATCHREVIEW.md hazard 7
WHY = '''Subject: [PATCH] One image for one joint: watchdogs, step counter, permission, health and stop wire, current check, voltage rules

Everything of ours that a loaded joint needs, repaired. Oversampling and the self-check are left out on purpose. Every rule except
the watchdogs is off until its settings are made; see joint/image/settings.py for the ones that were tested together.
'''


def _module(path, name): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def tree(to, patches, fuzz=2):
    """The maker's fw/ with these patches. -> hunks that needed `patch` to skip a changed line of context, by file. A refused hunk is an error."""
    if to.is_symlink(): raise SystemExit(f'{to} is a link')
    shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); shutil.copytree(TOP / 'vendor/moteus/fw', to / 'fw', symlinks=True); loose = {}
    for p in patches:
        r = sp.run(['patch', '-p1', f'-F{fuzz}', '--no-backup-if-mismatch', '-i', str(p)], cwd=to, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'{p.name}: {r.stdout}')
        if n := r.stdout.count('with fuzz'): loose[p.name] = n
    return loose


def combine():
    """combined/joint.patch: one file against the maker's source. It must apply without any guessing and give the same files."""
    a, b, c = WORK / 'tree/a', WORK / 'tree/b', WORK / 'tree/c'; tree(a, []); loose = tree(b, ORDER); d = sp.run(['diff', '-ruN', 'a/fw', 'b/fw'], cwd=WORK / 'tree', capture_output=True, text=True).stdout
    d = re.sub(r'^((?:---|\+\+\+) \S+)\t.*$', r'\1', d, flags=re.M); d = re.sub(r'^diff -ruN .*\n', '', d, flags=re.M)
    ALL.write_text(WHY + '\nMade by joint/image/build.py from:\n' + ''.join(f'  {p.relative_to(TOP)}\n' for p in ORDER) + '\nFor moteus dfd74db (Apache-2.0). This change is offered under the same licence.\nWritten by an independent study, not by the maker. Never run on hardware.\n---\n' + d)
    tree(c, [ALL], fuzz=0); same = sp.run(['diff', '-r', 'b/fw', 'c/fw'], cwd=WORK / 'tree', capture_output=True).returncode == 0
    if not same: raise SystemExit('combined/joint.patch gives other files than the pieces')
    return loose


def clashes(fw):
    """What two patches could take twice without `patch` noticing: fault numbers, bus registers, settings groups."""
    text = {p.name: p.read_text() for p in fw.glob('*') if p.suffix in ('.h', '.cc')}; codes = re.findall(r'^\s+k\w+ = (\d+),', text['error.h'].split('enum class errc')[1].split('};')[0], re.M)
    regs = {k: re.findall(r'case (0x1[89a-f][0-9a-f]):', body) for k, body in zip(('write', 'read'), re.split(r'\n  [^\n]*Read\(', text['moteus_controller.cc'], maxsplit=1))}
    groups = sorted(set(re.findall(r'(?:persistent_config|config)(?:->|\.)Register\(\s*"(\w+)"', '\n'.join(text.values()))))
    return dict(fault_numbers_twice=sorted({c for c in codes if codes.count(c) > 1}), registers={k: sorted(v) for k, v in regs.items()}, registers_twice={k: sorted({r for r in v if v.count(r) > 1}) for k, v in regs.items()}, settings_groups=groups)


def chip():
    fb = _module(S / 'faultwire/build.py', 'faultwire_build'); fb.WORK = WORK; fb.DOG = []; fb.IMAGES = {'joint': [ALL]}; return fb.build('joint')


SUBS = [      # adapters/moteus/adapter.cc -> host.cc
    ('#include "fw/drv8323.h"\n', '#include "fw/drv8323.h"\n#include "fw/ext_watchdog.h"\n'),
    ('MoteusHwPins g_hw_pins;\n}\n', 'MoteusHwPins g_hw_pins;\nExtWatchdog g_ext_watchdog;\n}\n#include "wires.h"\n'),
    ('void sync_pins() { ', 'void sync_pins() { joint_pins(); '),
    ('a[i]->DR = code(o->adc_i[i]);', 'a[i]->DR = code(i == 0 && joint.reads >= 0 ? joint.reads : o->adc_i[i]);'),
    ('  while (t_s >= next_ms) { next_ms += 1e-3; ', '  while (t_s >= next_ms) { next_ms += 1e-3; if (joint.main_stuck) { continue; } '),
    ('dev->events.Poll(); sync_pins(); }\n  gate_on', 'dev->events.Poll(); moteus::g_ext_watchdog.MainProgress(); sync_pins(); }\n  gate_on'),
    ('  if (!have_cfg) return -1;\n  BldcServoCommandData d;', '  if (!have_cfg) return -1;\n  if (joint.main_stuck) { return 0; }\n  if (joint.permit_ms > 0 && c->mode != BM_STOP) { dev->servo->ext_reflex()->Arm((++joint.number & 0xffff) << 16 | static_cast<uint32_t>(joint.permit_ms)); }\n  BldcServoCommandData d;'),
    ('  isr_dt = brd.control_halves * .5 / brd.pwm_hz; have_cfg = ok;', '  if (joint.pins_free) { dev->aux1.config_.pins[3].mode = dev->aux1.config_.pins[4].mode = aux::Pin::kNC; }      // the owner sets aux1.pins.3.mode and .4.mode to 0, as image/chip.py does\n  moteus::g_ext_watchdog.Start(g_hw_pins.drv8323_hiz); sync_pins();\n  isr_dt = brd.control_halves * .5 / brd.pwm_hz; have_cfg = ok;'),
    ('  if (latch_current > 0 && dev->servo->status().mode', '  joint_output(o, out);\n  if (latch_current > 0 && dev->servo->status().mode'),
    ('extern "C" __attribute__((visibility("default"))) const bm_api* bm_get_api(void) { return &api; }\n', 'extern "C" __attribute__((visibility("default"))) const bm_api* bm_get_api(void) { return &api; }\n#include "doors.h"\n')]
MBED = [      # adapters/moteus/shim/mbed.h -> mbed.h: a pin remembers whether it is an input or an output, as fix 0101 needs
    ('inline void gpio_init_out(gpio_t* g, PinName p) { g->pin = p; }\n', '#include "pins.h"\n')]


def _sub(src, subs, to):
    t = src.read_text()
    for a, b in subs:
        if t.count(a) != 1: raise SystemExit(f'{src.name} has changed: {t.count(a)} times {a!r}')
        t = t.replace(a, b)
    to.write_text(t)


def host():
    """joint_x1.so and joint_n1.so. The maker's files that see a pin are all compiled anew with our mbed.h; only its library objects, which see none, are reused."""
    a = TOP / 'adapters/moteus'; v = TOP / 'vendor'; g = WORK / 'host'; g.mkdir(parents=True, exist_ok=True); fw = WORK / 'moteus/joint'; shim = g / 'shim'; shutil.copytree(a / 'shim', shim, dirs_exist_ok=True); _sub(a / 'adapter.cc', SUBS, g / 'host.cc'); _sub(a / 'shim/mbed.h', MBED, shim / 'mbed.h')
    boost = re.search(r'BOOST_INCLUDE:-([^}]+)}', (a / 'build.sh').read_text())[1]; flags = ['-std=c++20', '-O2', '-fPIC', '-fvisibility=hidden', '-fpermissive', '-w', '-fno-access-control', '-ffp-contract=off', '-DTARGET_STM32G4', '-DSTM32G474xx', '-I', HERE / 'shim', '-I', shim, '-I', TOP / 'bench', '-I', fw, '-I', fw / 'fw', '-I', v / 'moteus', '-I', v / 'mjlib', '-isystem', boost]
    old = [o for o in sorted((TOP / 'build/moteus/obj').glob('*.o')) if o.name.startswith(('base_', 'micro_'))]; new = []; build = lambda src, o, *x: (sp.run([TOP / 'bin/light', 'g++', *flags, *x, '-c', src, '-o', o], check=True), o)[1]
    for f in (shim / 'enable_adc.cc', *(fw / f'fw/{n}.cc' for n in ('drv8323', 'moteus_hw', 'foc', 'error'))): new.append(build(f, g / f'{f.stem}.o'))
    (g / 'export.map').write_text('{ global: bm_get_api; joint_*; local: *; };'); out = {}; sha = _module(S / 'faultwire/build.py', 'faultwire_build').sha
    for b, family in LIBS.items():
        o = build(g / 'host.cc', g / f'host_{b}.o', f'-DMOTEUS_FAMILY={family}'); t = WORK / f'joint_{b}.new'; sp.run(['g++', '-shared', '-Wl,--no-undefined', f'-Wl,--version-script={g / "export.map"}', '-o', t, o, *new, *old, '-lfmt'], check=True); t.replace(WORK / f'joint_{b}.so'); out[b] = sha(WORK / f'joint_{b}.so')
    return out


def main():
    WORK.mkdir(parents=True, exist_ok=True); f = HERE / 'results/build.json'; r = json.loads(f.read_text()) if f.exists() else {}; r['command'] = 'python3 -B -m independent.commercial.joint.image.build'; r['label'] = "development build with the maker's compiler flags, not the maker's official build"
    for n in sys.argv[1:] or ('combine', 'chip', 'clashes', 'host'):
        r[n] = clashes(WORK / 'tree/b/fw') if n == 'clashes' else globals()[n](); print(n, json.dumps(r[n]), flush=True)
    r['order'] = [str(p.relative_to(TOP)) for p in ORDER]; f.write_text(json.dumps(r, indent=1) + '\n')


if __name__ == '__main__': main()
