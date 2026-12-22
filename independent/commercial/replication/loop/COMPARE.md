# Current loop: blind answer against ours

**The two answers agree on loop speed, phase margin and zero error once they use the same motor and the same definition.** Seven moteus rows match within 3% and four VESC rows within 5%. Four things need correcting in our documents, and two in the blind answer:

1. **Neither side reported a moteus speed limit on current.** The firmware changes its requested current by at most 10,000 A/s by default. Our 2,115 Hz for c1 was held down by it. The blind answer left it out, so its cap figures hold only for swings below about 0.6 A.
2. **Our VESC figure at 30 kHz switching assumed a calculation faster than the maker says.** It should be about 2.0 kHz with 70 degrees of margin, not 1.5 kHz with 77.
3. **Our headline bandwidths were taken with the motor already loaded.** Around zero current, stock VESC settings on motor H pass at most 14 to 37% of a 2 A swing at 60 Hz and above.
4. **"Passes 5 mA steps" is not "accurate to 5 mA".** The 0.5 milliohm moteus boards carry a fixed error of about 19 mA RMS.

None of this makes a case for custom hardware. Items 1 and 4 are firmware matters: one setting, and one rounding choice.

Nothing was measured. Labels: **[F]** blind formula, reimplementation; **[V]** vendor code executed on our simulated motor; **[E]** the maker's firmware image executed in the maker's emulator; **[S]** vendor source or documents. Vendor pins: moteus `dfd74db6`, bldc `87253a99`.

## Terms

- **Command bandwidth**: the frequency where true current falls to 71% (-3 dB) of the request.
- **Crossover**: where loop gain is one. **Phase margin**: how far the loop is from oscillating there.
- **Count**: one step of the current converter. **RMS over units**: typical size of a fixed error across simulated boards.
- **Half period**: PWM timers count up then down. New duty can take effect only at either end of the count.

## Bandwidth on the same motor

The blind work used 22 uH. Our table used the maker's motor, 28.6 uH and 0.052 ohm including the bridge. Running the blind formula with our values removes nearly all of the difference. Our runs carry 3 A of steady current with a 1 A tone.

| moteus setting | Blind formula [F]: Hz, degrees | Ours [V]: Hz, degrees | Gap in Hz |
|---|---:|---:|---:|
| c1, 100 Hz | 486, 88.7 | 475, 89.0 | -2% |
| c1, 200 Hz | 660, 87.2 | 652, 87.1 | -1% |
| **c1, 1000 Hz cap** | 2445, 71.9 | 2115, 72.1 | **-13%** |
| **c1, 2000 Hz by hand** | 5637, 52.9 | 3601, 52.7 | **-36%** |
| n1, 100 Hz | 486, 89.0 | 486, 89.0 | 0% |
| n1, 200 Hz | 660, 87.6 | 658, 87.5 | 0% |
| n1, 667 Hz cap | 1514, 78.6 | 1531, 79.0 | +1% |
| **n1, 1500 Hz by hand** | 3500, 63.1 | 2772, 63.4 | **-21%** |
| x1, 200 Hz | 679, 86.8 | 678, 86.5 | 0% |
| x1, 500 Hz cap | 1272, 79.1 | 1292, 79.2 | +2% |

The three bold gaps are all rows where a 1 A tone would need more than 10,000 A/s.

| VESC, motor H, 12 A steady | Blind formula [F] | Ours [V] |
|---|---:|---:|
| Default, 1000 us | 167, 87.9 | 160, 87.7 |
| 1100 Hz, 15 kHz loop | 2285, 64.3 | 2392, 63.0 |
| 1100 Hz, V0+V7 sampling | 2014, 70.2 | 1954, 70.0 |
| 1100 Hz, 30 kHz PWM, duty after half a period | 1527, 77.3 | 1538, 76.9 |
| 1100 Hz, 30 kHz PWM, duty after a full period | **2014, 70.2** | not run |

Higher bandwidth with less margin is normal here: extra delay adds a resonance that holds the curve up.

## Disagreements, decided

### 1. The missing current slew limit: both sides need a change

`max_current_desired_rate = 10000` A/s is a default (`fw/bldc_servo_structs.h:597`). It is applied inside the current loop (`fw/simple_pi.h`, `Apply`; `fw/bldc_servo_control.h:486,489`). Zero means no limit. By hand, a tone of A amperes reaches it at 10,000 / (2 pi A) hertz: 1592 Hz at 1 A, 318 Hz at 5 A.

| Run [V], motor mj5208, cap setting | Limit on | Limit off |
|---|---:|---:|
| c1, 1 A tone | 2135 Hz | 2391 Hz |
| c1, 0.3 A tone | 2391 Hz | 2392 Hz |
| n1, 5 A tone on 6 A | **641 Hz** | 1530 Hz |

Reading a crossing between test tones adds up to about 2% here, so repeat runs with other tones differ slightly.

Our README blamed a "flat curve" for the 2000 Hz row. That explanation is wrong. The blind transcription in `sim.cpp` has no limit, so its 2577 / 2697 / 1798 Hz are small-swing numbers. For a robot this matters most in large torque changes: the loop's target needs 6 ms to climb 60 A. Resistance feedforward is not limited, so real current may run somewhat ahead of that.

### 2. moteus delay in raw current mode: the blind question is now settled

The blind answer could not say whether raw current mode finishes before the half period (2833 cycles at 30 kHz). We ran the firmware image with `d dq` commands [E]. The duty write comes about 90 to 105 cycles before the `final_timer` reading.

| Firmware, c1 or r4 at 30 kHz | `final_timer`, raw current mode | New duty acts after |
|---|---:|---|
| Pinned commit | 2748 to 2815 | **half a period** |
| Release 1.2.1 (c1 only) | 2984 to 3004 | a full period, missing the half by roughly 0.4 us (estimate) |
| Either, position mode | 3298 or more | a full period |

Our c1 bandwidth runs used raw current mode with a full period. That is right for release 1.2.1 and for the torque command on the bus, but wrong for the pinned commit we say we ran. With half a period c1 at its cap gives 78 degrees and 1890 Hz with a 1 A tone (2005 Hz with 0.3 A) [V]. The slack is under 1 us, so added features could move it back.

### 3. VESC at 30 kHz PWM: the blind answer is right

Our adapter fixes the delay at one half period (`adapters/vesc/adapter.c:217`). At 30 kHz PWM that is 16.7 us. The maker says the calculation takes about 25 us (`conf_general.h:161-163`), so the new duty must wait for the next load point. Our own V0+V7 row has that same delay and control rate, and confirms the corrected value: 1954 Hz and 70 degrees. The 25 us is a vendor comment, not a measurement.

### 4. Response around zero current: the blind warning is right

| Run [V] | Response |
|---|---|
| VESC default, motor H, 2 A tone on 12 A | 164 to 166 Hz |
| VESC default, same tone around zero, cut-off removed | never reaches 71%; peak 14% (1 nF) or 37% (4 nF) at 60 Hz and above |
| VESC 1100 Hz, 2 A tone around zero, 4 nF | 178 Hz, against 2342 Hz on 12 A |
| moteus c1, 200 Hz setting, 50 ns, 2 A / 0.3 A tone around zero | 451 / 207 Hz, against 643 Hz on 3 A |

The capacitance is charge stored at each switching node; both values are guesses. The blind model gave 14% at 50 Hz with 1 nF, the same as the vendor code. Our bench guide already reports this effect. STATUS and both adapter READMEs do not attach it to their headline figures.

### 5. Fixed current error: same result, different statistic

Ours was an average of absolute errors; theirs is RMS, about 1.25 times larger. With 24 development units, 50 mA requested and 1 count of noise:

| Board | Blind, 12 units | Ours [V], 24 units | Hand |
|---|---:|---:|---:|
| 0.5 milliohm x20 (r4 / n1) | 18.1 mA RMS, worst 33 | 19.8 mA RMS, worst 37 | 19.5 |
| c1 | 4.5 mA RMS, worst 8 | 5.2 mA RMS, worst 9 | 4.9 |
| 0.5 milliohm x20, 4.5 counts | 31.6 mA RMS | 27.6 mA RMS | 26.5 |
| c1, 4.5 counts | 7.9 mA RMS | 7.3 mA RMS | 6.6 |

Our published n1 average of 12.7 mA came from 12 units and was a lucky draw. With 24 units it is 15.4 mA (18.9 RMS) at 0.6 counts.

The cause is the same in both answers: the zero is stored as a whole number (`fw/bldc_servo.cc:1097`). By hand, keeping the fraction would cut 19.5 to 4.3 mA at 1 count, but only 26.5 to 18.4 mA at 4.5 counts. So our README is wrong to say the limit is "not of software". It is partly software when the electronics are quiet. The blind answer adds that the error averages to about 1 mA over whole electrical turns; we did not check that.

### 6. VESC fixed error near zero: agree, but it hangs on a guess

Motor H, 50 mA, 1 count, vendor code: 25 mA RMS at 1 nF and 4.5 mA at 4 nF (8 units). The blind value at 1 nF is 23 mA. Quote neither without its capacitance.

## Agreed without change

- One count is 80.6 mA on 0.5 milliohm x20 boards, 20.1 mA on c1, 32.2 mA on VESC EDU.
- The tool caps the moteus loop at control rate / 30 and defaults to 200 Hz. The firmware alone uses 100 Hz.
- In position mode, delay is two half periods on c1 and one on n1 and x1. VESC at its default has one.
- VESC releases the motor below 50 mA. Neither firmware corrects switching for dead time.
- The maker's 0.36 A noise remark equals 4.5 counts, and names no board.
- Noise figures match their own hand values but are different quantities: ours is 10 to 100 Hz RMS, theirs is scatter of 10 ms averages.

## Corrections our documents need

| File | Sentence now | Change to |
|---|---|---|
| STATUS.md | "\| moteus c1 \| 475 Hz \| 2,115 Hz \| 5 mA steps passed 11 of 12 trials \|" | "\| moteus c1 \| 652 Hz, tool default \| 2,115 Hz for a 1 A swing; 2,390 Hz for small swings \| 5 mA steps passed 11 of 12 trials; fixed error about 5 mA RMS \|" |
| STATUS.md | "\| moteus n1 \| 486 Hz \| 1,531 Hz \| 5 mA steps passed 6 of 6 trials with quiet electronics, 0 of 6 with the noise level written in the maker's test code \|" | Use "658 Hz, tool default" so all three rows mean the same thing, and add "fixed error about 19 mA RMS even when quiet". A drive must be calibrated before use, and the tool then writes 200 Hz |
| STATUS.md | "Each figure is the frequency at which current response has dropped by 3 dB, about 30%." | Add: "The moteus and VESC figures are for a small swing on top of a steady current. Around zero current, dead time can cut them severely. moteus also limits current changes to 10,000 A/s by default, so a 5 A swing on n1 reaches only about 650 Hz until that setting is changed." |
| moteus README | "The first three agree within 10%. The 2000 Hz row does not (31% low): the curve is nearly flat there, so a small gain error moves the -3 dB point a long way." | "The 1000 and 2000 Hz rows read low because the firmware limits current changes to 10,000 A/s (`servo.max_current_desired_rate`). With the limit off, the 1000 Hz row gives 2391 Hz." |
| moteus README | "Current mode may be shorter on c1, so `latch_halves` sets it for all modes and `latch_halves_current_mode` for current mode alone. Neither is used by default." | "Current mode is shorter. At this commit the duty is written before the 2833-cycle half period, so c1 needs `latch_halves_current_mode=1`; release 1.2.1 just misses it. The c1 rows below use the longer delay. With the shorter one the 1000 Hz row is about 1890 Hz and 78 degrees." |
| moteus README | "That is a limit of shunt size and amplifier noise, not of software." | "The step result is limited by shunt size and noise. The fixed error of about 19 mA RMS comes mostly from firmware storing the zero as a whole count." |
| moteus README | "Averaging cannot remove it." | "Averaging at standstill cannot remove it." |
| moteus README | "\| n1 \| 0.6 code \| 12.7 / 37 mA \| 4.2 mA \|" | Note that 24 units give 15.4 / 38 mA, 18.9 mA RMS |
| VESC README | "In the shared bench on motor H, 1100 Hz gives a −3 dB point of 2.4 kHz (15 kHz loop) or 1.5 kHz (30 kHz PWM), with 63° and 77° of phase margin." | "... 2.4 kHz (15 kHz loop) with 63°. At 30 kHz PWM our adapter assumes the calculation fits in 16.7 µs; the maker says 25 µs. The matching figures are then about 2.0 kHz and 70°. All are for 12 A of steady current." |
| VESC README | "As shipped it ignores commands below 50 mA and closes its current loop at about 160 Hz." | Add "under load; around zero current, dead time leaves far less" |
| emulator README | "\| c1, n1, x1 at 30 kHz \| 3184-3813 cycles, half period 2833 \| 2 half periods \|" | Add "position modes only; raw current mode on c1 is about 550 cycles shorter and takes 1" |

The blind `README.md` needs two: state that cap bandwidths ignore the 10,000 A/s limit, and replace "not settled" with the raw current mode result above.

## Not settled

- VESC calculation time on the real chip, and noise on any real board. The last still decides whether n1 passes 5 mA.
- Real dead time and node capacitance. Every near-zero number depends on them.
- Margin at 500 Hz electrical (blind: 20 to 38 degrees for moteus r4, 12 to 33 for VESC, both at default). We have no matching run.
- The blind VESC EDU rows assume 50 ns. The driver chip's own dead time is unknown.

## Reproduce

From `independent/commercial`, using libraries already built. Each run takes under 15 s.

```sh
bin/light build/firmware/vendor-emulator --board=c1 --motor build/firmware/moteus.elf 600 "conf set motor.poles 14" \
  "conf set motor.resistance_ohm 0.047" "conf set motor.inductance_d_H 2.86e-5" "conf set motor.inductance_q_H 2.86e-5" \
  "conf set motor.Kv 304" "d dq 0 1" 3000 | grep final_timer        # "d pos nan 0 nan" for position mode
sed -n '/^```python/,/^```$/p' replication/loop/COMPARE.md | sed '1d;$d' > /tmp/loop_compare.py
PYTHONPATH=.:replication/loop bin/light python3 /tmp/loop_compare.py formula   # or slew, latch, zero, offset
```

```python
import math, sys
from bench import bm
import loop
def bw(lib, m, bias, amp, hz, opt=None, **more):
    r = bm.bandwidth(lib, m, bias, amp=amp, span=.08, settle=.04, freqs=(60, 100, 160, 250, 400, 700, 1000, 1300, 1700, 2100, 2500, 3000),
                     more=bm.merge({'config': {'current_bw_hz': hz}, 'options': opt or {}}, more))
    print(lib, m, bias, amp, hz, opt, {k: round(r[k], 2) for k in ('bw_3db_hz', 'crossover_hz', 'phase_margin_deg', 'peak_gain')}, flush=True)
def formula():
    for n, hz, T, D in (('c1', 200, 1/30e3, 1), ('c1', 1000, 1/30e3, 1), ('c1', 2000, 1/30e3, 1), ('n1', 2e4/30, 1/20e3, .5), ('x1', 500, 1/15e3, .5)):
        print(n, hz, loop.metrics(.052, 28.6e-6, T, D, *loop.moteus(.052, 28.6e-6, hz)))
    for T, D in ((1/15e3, .5), (1/30e3, .5), (1/30e3, 1)):
        print('VESC 1100 Hz', T, D, loop.metrics(.044, 16e-6, T, D, *loop.vesc(.044, 16e-6, 1/(2*math.pi*1100))))
def slew():
    for o in ({}, {'servo.max_current_desired_rate': 0}):
        bw('libmoteus', 'mj5208', 3., 1., 1e9, o); bw('libmoteus', 'mj5208', 3., .3, 1e9, o); bw('libmoteus_n1', 'mj5208', 6., 5., 1e9, o)
def latch():
    for a in (1., .3): bw('libmoteus', 'mj5208', 3., a, 1e9, {'latch_halves_current_mode': 1})
def zero():
    n = {'sense': {'noise_codes': .6}}
    for c in (1e-9, 4e-9):
        for bias in (12., 0.): bw('libvesc', 'H', bias, 2., 0, {'cc_min_current': 0}, **bm.merge(n, {'bridge': {'coss_f': c}}))
    bw('libvesc', 'H', 0., 2., 1100, {'cc_min_current': 0}, **bm.merge(n, {'bridge': {'coss_f': 4e-9}}))
    for bias, a in ((0., 2.), (0., .3), (3., 1.)): bw('libmoteus', 'mj5208', bias, a, 200, **bm.merge(n, bm.stage('moteus_c1')))
def offset():
    for lib, span in (('libmoteus_n1', 330), ('libmoteus', 82.5)):
        for s in (.6, 1., 4.47):
            e = [1e3*bm.current(lib, 'mj5208', .05, 0., settle=.06, more=bm.merge(bm.device('development', k, span), {'sense': {'noise_codes': s}}))['error_a'] for k in range(24)]
            print(lib, s, 'rms %.1f mean abs %.1f worst %.1f mA' % (math.sqrt(sum(x*x for x in e)/24), sum(map(abs, e))/24, max(map(abs, e))), flush=True)
globals()[sys.argv[1]]()
```
