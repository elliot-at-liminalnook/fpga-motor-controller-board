#!/usr/bin/env python3
"""Add hardware oversampling of the three phase currents to a COPY of moteus firmware (Apache-2.0, pin dfd74db).
    bin/light python3 -B studies/quietfw/patch_fw.py        writes build/quietfw/src/ and studies/quietfw/oversample.patch
Every change is listed here and each old text must occur exactly once. vendor/ is only read. SPDX-License-Identifier: Apache-2.0
Default (servo.adc_cur_oversample = 1) keeps the maker's converter set-up unchanged."""
import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; SRC = TOP / 'vendor/moteus'; OUT = TOP / 'build/quietfw/src'

STRUCTS = [('  uint16_t adc_aux_cycles = 47;\n', '''  uint16_t adc_aux_cycles = 47;

  // Conversions of each phase current averaged by the converter itself per
  // control cycle: 1, 2, 4, 8, 16 or 32.  Above 1 the converters also run at
  // AHB/4 = 42.5 MHz, inside the datasheet's 52 MHz limit.
  uint16_t adc_cur_oversample = 1;
'''), ('    a->Visit(MJ_NVP(adc_aux_cycles));\n', '    a->Visit(MJ_NVP(adc_aux_cycles));\n    a->Visit(MJ_NVP(adc_cur_oversample));\n')]

SERVO = [
    # 1. how long the low-side switches must stay on: capture delay, then every conversion
    ('        std::max(kIsrSampleTime, motor_driver_->csa_settling_time()));\n    // Update', '''        std::max(std::max(kIsrSampleTime, motor_driver_->csa_settling_time()),
                 OversampleWindow()));
    // Update'''),
    # 2. raw readings and their zero now carry 1/16 code; amperes per count shrink to match
    ('    adc_scale_ = 3.3f / (4096.0f *\n', '    adc_scale_ = 3.3f / (4096.0f * RawPerCode() *\n'),
    ('  void ConfigureADC() {\n', '''  // Read from the setting once, at start.  A later change waits for a restart,
  // so the converters and the ampere scale can never disagree.
  int OversampleLog2() const { return oversample_log2_; }

  // Sums of up to 16 fit the 16-bit result; a sum of 32 is halved.
  int RawPerCode() const { return 1 << std::min(4, OversampleLog2()); }

  float OversampleWindow() const {
    const int n = 1 << OversampleLog2();
    if (n == 1) { return 0.0f; }
    constexpr float kCycles[] = {2.5f, 6.5f, 12.5f, 24.5f, 47.5f, 92.5f, 247.5f, 640.5f};
    constexpr uint16_t kCycleMap[] = {2, 6, 12, 24, 47, 92, 247, 640};
    // 0.4 us covers the trigger chain, 0.2 us the gate driver.
    return 0.6e-6f + n * (kCycles[MapConfig(kCycleMap, config_.adc_cur_cycles)] + 12.5f) / 42.5e6f;
  }

  void ConfigureADC() {
'''),
    # 3. converter clock and separate (not paired) converters. CKMODE needs the converters off (RM0440 21.7), as in the maker's order
    ('''    ADC12_COMMON->CCR =
        (2 << ADC_CCR_CKMODE_Pos) |  // synchronous AHB/2
        (1 << ADC_CCR_DUAL_Pos); // dual mode, regular + injected
    ADC345_COMMON->CCR =
        (2 << ADC_CCR_CKMODE_Pos) |  // synchronous AHB/2
        (1 << ADC_CCR_DUAL_Pos); // dual mode, regular + injected

    constexpr int kAdcPrescale = 2;  // from the CKMODE above
''', '''    // Paired converters must share one oversampling setting (RM0440 21.4.29),
    // but ADC3 reads a current and ADC4 a temperature.  All five already have
    // the same hardware trigger, so run them unpaired when oversampling.
    oversample_log2_ = 0;
    while (oversample_log2_ < 5 && (2 << oversample_log2_) <= config_.adc_cur_oversample) { oversample_log2_++; }
    UpdateConfig();
    const int oversample_log2 = oversample_log2_;
    const uint32_t ckmode = oversample_log2 ? 3 : 2;  // AHB/4 or AHB/2
    const uint32_t dual = oversample_log2 ? 0 : 1;
    ADC12_COMMON->CCR =
        (ckmode << ADC_CCR_CKMODE_Pos) | (dual << ADC_CCR_DUAL_Pos);
    ADC345_COMMON->CCR =
        (ckmode << ADC_CCR_CKMODE_Pos) | (dual << ADC_CCR_DUAL_Pos);

    const int kAdcPrescale = oversample_log2 ? 4 : 2;  // from the CKMODE above
    const uint32_t cfgr2 = oversample_log2 == 0 ? 0 :
        (1 << 0) |                          // ROVSE
        ((oversample_log2 - 1) << 2) |      // OVSR: 2x ... 32x
        ((oversample_log2 > 4 ? 1 : 0) << 5);  // OVSS: keep 16 bits
'''),
    # 3b. the oversampler and the sampling times. RM0440 21.4.10 (p. 608-609) allows these only while a converter is ENABLED and not
    # converting. Before EnableAdc it is still powered down; after it, it is already started. So: stop, write, read back, start again.
    # An earlier version wrote them before EnableAdc, which is also outside the rule (found by review, 2026-12-22).
    ('''    ADC5->SMPR1 = all_aux_cycles;
    ADC5->SMPR2 = all_aux_cycles;
  }
''', '''    ADC5->SMPR1 = all_aux_cycles;
    ADC5->SMPR2 = all_aux_cycles;

    adc_setup_bad_ = false;
    if (oversample_log2) {
      for (ADC_TypeDef* adc : {ADC1, ADC2, ADC3, ADC4, ADC5}) {
        const bool current = adc == ADC1 || adc == ADC2 || adc == ADC3;
        const uint32_t smpr = current ? all_cur_cycles : all_aux_cycles;
        const uint32_t want = current ? cfgr2 : 0;
        const bool started = adc->CR & ADC_CR_ADSTART;
        if (started) {
          adc->CR |= ADC_CR_ADSTP;
          for (int i = 0; i < 10000 && (adc->CR & ADC_CR_ADSTART); i++) {}
          if (adc->CR & ADC_CR_ADSTART) { adc_setup_bad_ = true; continue; }
        }
        adc->CFGR2 = want;
        adc->SMPR1 = smpr;
        adc->SMPR2 = smpr;
        if (adc->CFGR2 != want || adc->SMPR1 != smpr || adc->SMPR2 != smpr) { adc_setup_bad_ = true; }
        if (started) { adc->CR |= ADC_CR_ADSTART; }
      }
    }
  }
'''),
    # 4. the zero-current check compares against mid-scale
    ('''    if (std::abs(static_cast<int>(new_adc1_offset) - 2048) > 200 ||
        std::abs(static_cast<int>(new_adc2_offset) - 2048) > 200 ||
        std::abs(static_cast<int>(new_adc3_offset) - 2048) > 200) {''', '''    const int raw = RawPerCode();
    if (adc_setup_bad_ ||
        std::abs(static_cast<int>(new_adc1_offset) - 2048 * raw) > 200 * raw ||
        std::abs(static_cast<int>(new_adc2_offset) - 2048 * raw) > 200 * raw ||
        std::abs(static_cast<int>(new_adc3_offset) - 2048 * raw) > 200 * raw) {'''),
    ('  float adc_scale_ = 0.0f;\n', '  float adc_scale_ = 0.0f;\n  int oversample_log2_ = 0;\n  bool adc_setup_bad_ = false;  // a converter setting did not read back\n'),
]
# Our own adapter, not vendor code: let a converter register hold a 16-bit oversampled word, and re-run the converter set-up after settings are known.
ADAPTER = [('std::min(4095, std::max(0, v))', 'std::min(65535, std::max(0, v))'),
           ('  isr_dt = brd.control_halves * .5 / brd.pwm_hz; have_cfg = ok;', '  dev->impl().ConfigureADC(); isr_dt = brd.control_halves * .5 / brd.pwm_hz; have_cfg = ok;')]


def edit(text, changes):
    for a, b in changes:
        if text.count(a) != 1: raise SystemExit(f'expected once, found {text.count(a)}: {a[:70]!r}')
        text = text.replace(a, b)
    return text


def main():
    (OUT / 'fw').mkdir(parents=True, exist_ok=True); diff = []
    for rel, ch in (('fw/bldc_servo.cc', SERVO), ('fw/bldc_servo_structs.h', STRUCTS)):
        a = (SRC / rel).read_text(); b = edit(a, ch); (OUT / rel).write_text(b); diff += difflib.unified_diff(a.splitlines(True), b.splitlines(True), 'a/' + rel, 'b/' + rel)
    (OUT / 'adapter.cc').write_text(edit((TOP / 'adapters/moteus/adapter.cc').read_text(), ADAPTER)); (HERE / 'oversample.patch').write_text(''.join(diff))


if __name__ == '__main__': main()
