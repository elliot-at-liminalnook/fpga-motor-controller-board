"""Build what the falling joints of this study run. SPDX-License-Identifier: MIT

    bin/light python3 -B studies/weakout/build.py        from independent/commercial; about a minute. Writes results/build.json

1. moteus for the x1, n1 and c1 with the current check of ../currentcheck and ext_asked.h, compiled for this computer behind bench/bm_api.h as ../currentcheck/build.py does it.
2. Revision E's early control loop (adapters/reve, b4a9646), with a side door that shows what a monitor would be told.
3. Revision E's newest committed control loop and its sender (PIN), compiled from their own files behind the same interface.
"""
import hashlib, importlib.util, json, shutil, subprocess as sp, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; BASE = HERE.parents[1]; ROOT = BASE.parents[1]; WORK = BASE / 'build/weakout'
PIN = 'af219cca010a524380d54a8a75b2994e36319a94'; EARLY = 'b4a964611aa18faf94900b588df1fafdd03a2535'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
CC = 'bldc_servo.cc'
EDITS = {'fw/bldc_servo.cc': [('#include "fw/ext_current.h"\n', '#include "fw/ext_current.h"\n#define EXT_ASKED_TEST 1\n#include "fw/ext_asked.h"\n'),
    ('    persistent_config->Register("servopos", &position_config_,\n', '    persistent_config->Register("ext_asked", &ext_asked_.config,\n                                std::bind(&Impl::UpdateConfig, this));\n    persistent_config->Register("servopos", &position_config_,\n'),
    ('    ISR_DoControl(sin_cos, data);\n\n#ifdef MOTEUS_PERFORMANCE_MEASURE\n    status_.dwt.control', '    ISR_ExtAsked();\n    ISR_DoControl(sin_cos, data);\n\n#ifdef MOTEUS_PERFORMANCE_MEASURE\n    status_.dwt.control'),
    ('  // Left in flash: CCM is nearly full.\n  __attribute__((noinline))\n  void ISR_ExtCurrent() {\n', '''  __attribute__((noinline))
  void ISR_ExtAsked() {
    ++ext_asked_.step;
    if (!ext_asked_.on()) { return; }
    const bool looping = status_.mode == kCurrent || status_.mode == kPosition || status_.mode == kPositionTimeout || status_.mode == kZeroVelocity;
    if (!looping || config_.voltage_mode_control) { ext_asked_.Reset(); return; }
    // The timer gets a share of the bus, worked out with the filtered bus voltage. The motor sees that share of the true one.
    const float g = status_.bus_V / status_.filt_bus_V;
    ExtAsked::Input x{status_.d_A, status_.q_A, control_.i_d_A, control_.i_q_A, status_.pid_d.desired, status_.pid_q.desired, motor_.resistance_ohm * config_.current_feedforward, control_.d_V * g, control_.q_V * g, max_V_factor_ * status_.bus_V,
      position_.velocity * inv_rotor_to_output_ratio_ * k2Pi * (motor_.poles * 0.5f), lambda_m_, motor_.resistance_ohm, motor_.inductance_q_H, pid_dq_w_, rate_config_.period_s};
    const int why = ext_asked_.ISR_Step(x);
    if (!why) { return; }
    status_.mode = kFault;
    status_.fault = why == 1 ? errc::kExtNotAsked : errc::kExtNotVoltage;
    status_.cooldown_count = 0;
  }

  // Left in flash: CCM is nearly full.
  __attribute__((noinline))
  void ISR_ExtCurrent() {
'''),
    ('  ExtCurrent ext_current_;\n', '  ExtCurrent ext_current_;\n  ExtAsked ext_asked_;\n')],
  'fw/bldc_servo_control.h': [('    self().control_.d_V = d_V;\n    self().control_.q_V = q_V;\n', '    if (self().ext_asked_.config.plant_share != 0.0f && self().ext_asked_.step >= self().ext_asked_.config.plant_step) { d_V = 0.0f; q_V = self().ext_asked_.config.plant_share * self().status_.filt_bus_V * (0.95f * 0.57735f); }      // TEST ONLY\n    self().control_.d_V = d_V;\n    self().control_.q_V = q_V;\n')],
  'fw/error.h': [('  kExtOverCurrent = 68,\n', '  kExtOverCurrent = 68,\n\n  // fw/ext_asked.h\n  kExtNotAsked = 74,\n  kExtNotVoltage = 75,\n')]}


def moteus():
    f = BASE / 'studies/currentcheck/build.py'; spec = importlib.util.spec_from_file_location('currentcheck_build', f); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
    tree = WORK / 'moteus/alone'; shutil.rmtree(tree, ignore_errors=True); shutil.copytree(BASE / 'vendor/moteus/fw', tree / 'fw', symlinks=True)
    for p in cc.CHECK: sp.run(['patch', '-p1', '--quiet', '--no-backup-if-mismatch', '-i', str(p)], cwd=tree, check=True)
    shutil.copy(HERE / 'ext_asked.h', tree / 'fw')
    for name, edits in EDITS.items():
        t = (tree / name).read_text()
        for a, b in edits: assert t.count(a) == 1, (name, a, t.count(a)); t = t.replace(a, b)
        (tree / name).write_text(t)
    cc.WORK = WORK; return cc.libraries()


def patch():
    """patches/0006-...: what an owner would load, without the test hooks. Then the real target image: does it still build and fit? Not run on hardware or in the emulator."""
    f = BASE / 'studies/currentcheck/build.py'; spec = importlib.util.spec_from_file_location('currentcheck_build', f); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
    a, b = WORK / 'patch/a', WORK / 'patch/b'; shutil.rmtree(WORK / 'patch', ignore_errors=True); shutil.copytree(BASE / 'vendor/moteus/fw', a / 'fw', symlinks=True)
    for p in cc.CHECK: sp.run(['patch', '-p1', '--quiet', '--no-backup-if-mismatch', '-i', str(p)], cwd=a, check=True)
    shutil.copytree(a, b, symlinks=True); (b / 'fw/ext_asked.h').write_text(sp.run(['unifdef', '-UEXT_ASKED_TEST', str(HERE / 'ext_asked.h')], capture_output=True, text=True).stdout if shutil.which('unifdef') else strip((HERE / 'ext_asked.h').read_text()))
    for name, edits in EDITS.items():
        t = (b / name).read_text()
        for x, y in edits:
            if 'TEST ONLY' not in y: t = t.replace(x, y.replace('#define EXT_ASKED_TEST 1\n', '').replace('    ++ext_asked_.step;\n', ''))
        (b / name).write_text(t)
    d = sp.run(['diff', '-ruN', 'a/fw', 'b/fw'], cwd=WORK / 'patch', capture_output=True, text=True).stdout; d = ''.join(l.split('\t')[0] + '\n' if l.startswith(('--- ', '+++ ')) else l for l in d.splitlines(True) if not l.startswith('diff '))
    out = HERE / 'patches/0006-asked-and-voltage.patch'; out.write_text(HEAD + d); fw = cc.fw; fw.WORK = WORK / 'target'; fw.WORK.mkdir(exist_ok=True); r = {}
    for n, ps in (('check', cc.CHECK), ('check+asked', cc.CHECK + [out])): fw.IMAGES = {'alone': ps}; r[n] = {k: v for k, v in fw.build('alone').items() if k != 'patches'}
    return dict(sha256=sha(out), target=r, extra_program_bytes=r['check+asked']['program'] - r['check']['program'], extra_fast_memory=r['check+asked']['fast_memory'] - r['check']['fast_memory'])


def strip(t):
    out, skip = [], False
    for l in t.splitlines(True):
        if l.startswith('#ifdef EXT_ASKED_TEST'): skip = True
        elif skip and l.startswith('#endif'): skip = False
        elif not skip: out.append(l)
    return ''.join(out)


HEAD = """Subject: [PATCH] Turn the motor off when the current is not what the program asked for

Two rules, each off as delivered (limit 0). ext_asked.error_A: the maker's current loop is run a second time on a motor
model; the drive stops when the measured current stays further than this from the model for ext_asked.steps steps.
ext_asked.error_V: the voltage the program believes it puts out must explain the current and its change. Faults 74 and 75.

Part of the program it watches. Blind when the current readings or the motor angle are wrong. The voltage rule is also blind when
the program works out the wrong voltage itself and believes it. Neither looks at whether the asked torque is sensible.

Applies after studies/currentcheck/patches/0004-current-check.patch. For moteus dfd74db (Apache-2.0); offered under the same licence.
Written by an independent study, not by the maker. Never run on hardware. Limits tested: studies/weakout/results/limits.json.
---
"""


def reve():
    out = {}; d = WORK / 'reve_now'; d.mkdir(parents=True, exist_ok=True); show = lambda pin, p: sp.run(['git', '-C', str(ROOT), 'show', f'{pin}:{p}'], check=True, capture_output=True).stdout
    # their own files, and nothing else, for the newest loop, the sender and the monitor
    names = sorted(x.split('/')[-1] for x in sp.run(['git', '-C', str(ROOT), 'ls-tree', '--name-only', PIN, 'reve/controller/'], check=True, capture_output=True, text=True).stdout.split() if x.endswith('.h'))
    (d / 'controller').mkdir(exist_ok=True); (d / 'lab').mkdir(exist_ok=True); [(d / 'controller' / n).write_bytes(show(PIN, f'reve/controller/{n}')) for n in names]; (d / 'lab/short_case.h').write_bytes(show(PIN, 'reve/lab/short_case.h'))
    early = WORK / 'reve_early'; early.mkdir(exist_ok=True); [(early / n).write_bytes(show(EARLY, f'reve/controller/{n}')) for n in ('vector.h', 'observe.h', 'current.h', 'angle.h', 'track.h')]
    gcc = ['gcc', '-std=c11', '-O2', '-ffp-contract=off', '-Wall', '-shared', '-fPIC', f'-I{BASE / "bench"}', f'-I{HERE}']
    sp.run([*gcc, f'-I{early}', f'-DREVE_PIN=\"{EARLY}\"', str(HERE / 'reve_early.c'), '-o', str(WORK / 'reve_early.so'), '-lm'], check=True)
    sp.run([*gcc, f'-I{d}', f'-DREVE_PIN=\"{PIN}\"', str(HERE / 'reve_now.c'), '-o', str(WORK / 'reve_now.so'), '-lm'], check=True)
    return {'pin': PIN, 'early': EARLY, **{n: sha(WORK / f'{n}.so') for n in ('reve_early', 'reve_now')}, 'monitor': {n: hashlib.sha256((d / 'controller' / n).read_bytes()).hexdigest() for n in ('inspect.h', 'sender.h', 'prepared.h', 'advance.h')}}


if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True); what = sys.argv[1:] or ['moteus', 'reve', 'patch']; f = HERE / 'results/build.json'; rep = json.loads(f.read_text()) if f.exists() else {}
    for w in what: rep[w] = globals()[w]()
    f.write_text(json.dumps(dict(rep, command='bin/light python3 -B studies/weakout/build.py'), indent=1) + '\n'); print(json.dumps(rep, indent=1))
