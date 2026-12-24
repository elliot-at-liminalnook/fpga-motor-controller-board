# Attack on the finger showdown code review

Written 2026-12-23 by a second desk reader. Reading, counting stored passes and hand sums only. Nothing was run, built or measured. All pass counts are our simulation.

This page checks [the first review](showdown.md) against `independent/commercial/studies/showdown/`, both drive adapters, the full bench (`bench/runner.cpp`) and the moteus source. The page affected is [SHOWDOWN](../../topics/SHOWDOWN.md).

## Verdict

**The first review's main find stands: "damping in the drive did not help Revision E" was never tested.** Withdraw that column and its sentence.

**Its code readings are right, but four of its explanations are not.** The 150 Hz ring, the frozen zero, "the lead is one job" and the noise-table argument fail or weaken when checked.

**I found three more unequal or mismatched things.** Revision E's borrowed damping is 2.5 to 12 times fresher than moteus's real damping. moteus has a command shortcut that Revision E lacks. The bench table compares an instant reading with an average.

**None of this overturns the limit of 6 to 8 mA slow noise against a 3 mA Revision E.** It was still found without fast noise present.

## Words

- **Damping:** torque that opposes speed.
- **Bandwidth:** how fast the current loop follows; the settings use 200 or 1,000 Hz.
- **Speed filter:** the code that turns encoder positions into speed. A slower filter gives older speed.
- **Feedforward:** voltage sent straight from the command, without waiting for an error.
- **TASKS law / FINGERS law:** the two force laws. Only TASKS asks for damping by the drive.
- **Zero:** the converter reading at no current, averaged once at start.

## The reported bugs

| # | Bug | Code fact | First reader's explanation |
|---|---|---|---|
| 1 | Refused command scored as failure | **Upheld** | **Upheld** |
| 2 | "Damping in helper" runs inside the drive | **Upheld** | **Partly refuted** (size) |
| 3 | Revision E's readings 33 µs too old | **Upheld** | Size unclear; one proof weakened |
| 4 | Same settings were chosen on moteus | **Upheld** | **Partly refuted** ("one job") |
| 5 | Slow noise freezes into the zero | **Upheld** | **Refuted as the main cause** |
| 6 | Equal-milliamp rows not equal | **Upheld** | Upheld, but it cuts both ways |
| 7 | Spikes between windows ignored | **Upheld** | **Not a code bug:** follows the written protocol |
| 8 | Small label errors | **Upheld** where checked | Upheld |

### 1. Upheld, high confidence

- `loop.cpp:105` sends `BM_IMPEDANCE` when `native=1` and the law is TASKS. `command()` in `reve_adapter.c` accepts only stop, current and torque. So the run ends at its first step with −12, and `show.py:112` scores a failure.
- I tried to find a legitimate −12 that a hard stop would break. There is none. The Revision E adapter does not refuse later commands after a fault, because `running` stays set. The moteus adapter refuses only unknown modes or a missing set-up.
- The stored strings agree: tendon hold 45 against 0, tendon bare staircase 7 against 0, tendon squeeze 0 against 0.
- Sum: 45 / 945 = 4.8 points, and 8.0 − 4.8 = 3.2. 7 / 405 = 1.7 points, and 7.9 − 1.7 = 6.2. These are the "as first run" column again.
- **Do not publish +3.3 and +6.2 as corrected "both in drive" values.** That test has no result.
- `test_corrected_findings` asserts these rows, so it must change with them.

### 2. Upheld for the code, size partly refuted

**Upheld.** Speed is updated and torque recomputed every drive period (`loop.cpp:99` and `105`). My recount agrees: 19 of 150 Revision E settings use the TASKS law at 0.25 ms, and 65 of 150 at 1 ms.

**Refuted: "a 150 Hz ring, 81 degrees late".** No finger has a main ring at 150 Hz. On the bare wall, contact stiffness at the joint is 2,500 × 0.035² = 3.06 N.m/rad.

| finger | inertia at the joint, kg.m² | ring by hand |
|---|---|---|
| GL30 | 1.73e-4 | 21 Hz, plus an inner one near 194 Hz |
| cable | 1.0e-4 | 28 Hz |
| tendon | 5e-5 + 5e-5, joined by 2 N.m/rad | 23 and 55 Hz |

At 55 Hz, 1.5 ms is 360 × 55 × 0.0015 = 30 degrees, not 81.

**Corrected: the simulator's damping is not 0.075 ms old.** Its speed filter adds 2 / (2π × 1,000) = 0.32 ms. The total is about 0.4 ms.

**A better test of true helper damping.** Take a free inertia J, damping D, helper period T, speed from two positions, one period of delay and one of hold.

- With a = D·T/J, the motion follows z³ − z² + (a/2)(z + 1) = 0. It is stable only for a below 0.83.
- At 0.25 ms the largest tendon setting is 0.073: a = 0.073 × 0.00025 / 5e-5 = 0.37. Fine.
- At 1 ms the largest cable setting is 0.062: a = 0.62. The largest GL30 setting is 0.099: a = 0.57. Both are stable with a thin margin.
- On the tendon the motor side alone counts at high frequency, so the limit is D = 0.041. Two of its 1 ms settings exceed that: 0.076 and 0.045, both at 23 mA slow.

So most 1 ms rows might survive true helper damping, with more ringing. The "92 of 98 unstable" result used other gains and does not transfer directly. This sum ignores contact and the force loop. Confidence: medium.

### 3. Upheld for the code, small effect likely

- The cheap simulator centres the 75 readings 25 µs before the event. The bench centres them 8 µs after. The voltage starts 50 µs after the event in both. So the age is 75 µs against 42 µs.
- The angle correction is not upset at finger speeds. The encoder word and the middle of the readings stay half a period apart in both programs.
- **The proof from the bench table is weak.** moteus has no such timing error, yet the cheap simulator overstates its noise too: 5.4 against 3.9 mA on the cable, 15.3 against 13.8 on GL30. Part of the gap is a comparison error (new bug C).
- By hand, at 1,100 Hz bandwidth the extra delay raises reading noise by about 10 to 15 %. The table shows about 40 %.
- 83 of Revision E's 300 settings use 200 Hz, where 33 µs hardly matters.

### 4. Upheld, but "the lead is one job" is only half true

- Five objects: my count gives moteus +25 trials, of which one-gram steps give +24. Upheld.
- Bare wall: moteus +28 of 405. One-gram steps give +16 and the staircase +12. So there it is two jobs.
- The lead does not rest on this run alone. At 10 / 10 mA, where **each drive had its own search**, moteus led in all four sets: +3.1, +3.7, +3.7 and +4.4. At 21 / 23 mA on the bare wall it did not.
- So "settings chosen for moteus" cannot be the whole reason. The mirror run is still worth doing.

### 5. Code upheld, conclusion refuted as the main cause

**Upheld.** Revision E's zero averages 17 ms. moteus averages 256 readings, 8.5 ms at 30 kHz (`bldc_servo.cc:57`). The first reader's shares of frozen noise are right: 0.84 and 0.30 for 10 and 100 Hz.

**Why the conclusion fails:**

1. A frozen zero is a constant current error on a nearly still motor. The force loop integrates it away. Wandering noise is not removed that way.
2. The stored file `corner.json` tests it. Slowing the noise from 30 to 3 Hz raises the frozen share from 0.63 to 0.95. Passes did not fall:

| slow noise | 3 Hz | 30 Hz | 100 Hz | 1,000 Hz |
|---|---|---|---|---|
| 10 mA, passes of 135 | 75 | 73 | 90 | 118 |
| 21 mA, passes of 135 | 47 | 43 | 45 | 83 |

3. A simpler cause fits. At equal total noise, a lower corner puts more power where the finger can move. Below 30 Hz that share is (2/π) × atan(30 / corner): 80 % at 10 Hz, 19 % at 100 Hz, 2 % at 1,000 Hz.

**So do not raise the torque-axis limit by 14 %.** Limits: these are development fingers, with settings tuned for 100 Hz. Confidence: medium to high.

### 6. Upheld, and it cuts both ways

- 2.1 × 10.07 = 21.1 mA and 4.7 × 4.88 = 22.9 mA. The slope of 0.85 point per mA is right for five objects with slow noise at 0.25 ms.
- The first reader missed the other side. In the one row Revision E wins (−6.4 points, bare wall, 1 ms, fast), Revision E carried **more** noise. At truly equal noise its lead there would be the same or larger.

### 7. Not a code bug

The protocol at the pinned commit sets windows for hold, wave and one-gram steps and gives no peak limit for them. The code follows it. The question is fair, but it is a protocol question.

Two protocol rules are **not** scored, and the page does not say so. Squeeze should end by opening completely. Driven travel above 8 mm should be rejected.

### 8. Upheld where checked

- Pad noise is 2 / √0.25 = 4 mN per reading at 0.25 ms.
- 16 of 60 perfect-source settings carry a 200 Hz lag.
- The "full image, 25 kHz" late row sets no control rate, so it runs at 30 kHz.
- `report.py` uses `abs()` in the `reference` table and would hide a "below".

## New bugs and mismatches

### A. Revision E's borrowed damping is far fresher than moteus's real damping

**Where:** `loop.cpp:99` always uses a 1,000 Hz speed filter for Revision E. The moteus adapter ties the vendor's speed filter to the current bandwidth, 200 or 1,000 Hz. The vendor divides that by 2.48 (`motor_position.h:832`).

| speed source | age of speed, 2 / filter frequency in rad/s |
|---|---|
| simulator, used by Revision E and the perfect source | 0.32 ms |
| moteus own code at 1,000 Hz | 0.79 ms |
| moteus own code at 200 Hz | 3.9 ms |

**Size:** 76 of moteus's 120 TASKS-law settings use 200 Hz. There its damping is 12 times older than the one Revision E was given for free.

**Which way:** it favours Revision E in the TASKS-law rows, mostly at 1 ms. The −6.4 row is in that group. moteus's age is a real property of these settings, so it should stay. Revision E's should come from its own code.

**Confidence:** high for the code, unknown for the effect in points.

### B. "Same bandwidth" is not the same command response

**Where:** moteus adds resistance × commanded current to its voltage (`bldc_servo_control.h`, `current_feedforward`, default 1). Revision E's `current.h` has only the error terms.

**By hand:** with matched gains, Revision E's current trails a changing command by 1 / (2π × bandwidth). That is 0.16 ms at 1,000 Hz and 0.80 ms at 200 Hz. For moteus the feedforward cancels this to about zero. The helper loop is 0.25 ms, so this is not small.

**What it means:** this is a real firmware difference, not a simulator error. It is a candidate for the lead the page could not explain. It is not proven. Revision E could add the same term in one line.

**Confidence:** high for the code, low as the cause.

### C. The bench table compares two different quantities

**Where:** the cheap simulator records the current at one instant (`loop.cpp:120`). The bench records the average over each control period (`runner.cpp`, `d.iq / T`). `bridge.py` takes the spread of both.

**By hand:** averaging two neighbouring samples lowers the spread by about 4 to 6 % at these bandwidths. So part of "the cheap one mostly overstates noise" is this. Force figures are not affected.

**Confidence:** high for the code, medium for the size.

### D. moteus's zero is rounded down, and nobody counts it

The vendor divides sums by 256 in whole numbers. The zero is therefore low by 0 to 1 code. The shared part cancels. The rest is about 0.29 code, 2.9 mA per phase, or 2.4 mA on the torque axis. It is constant, so the force loop should remove it. This is real vendor behaviour and correctly included. It only needs a sentence on the page.

## Ranked list of what to fix

1. **Bug 1.** Stop on −12, delete the "in drive" column for Revision E, change the test. Light work, wrong result published.
2. **Slow and fast noise were never combined.** Not a bug, but the largest gap in the headline. By hand 47 mA of fast noise alone leaves 47 × 0.816 × √(1571 / 15000) = 12.4 mA on the torque axis.
3. **Bugs 2 and A together.** Give Revision E damping it can really run: true delayed helper damping, or its own drive code. Repeat the 1 ms rows.
4. **Bug 3.** Shift the readings by 32.8 µs. One line, then repeat the equal-milliamp rows.
5. **Bugs B and 4.** Find the source of moteus's lead with the two runs below.
6. **Bug 6.** Run Revision E at 4.33 codes.
7. **Bug C.** Average the cheap current over each period before comparing.
8. **Bugs 7, 8 and D.** Text only: name the two unscored protocol rules, the pad noise per reading and the rounded zero.

**Drop** the first review's advice to blame the frozen zero for the 10 Hz result.

## Experiment cards

**Card 1: does feedforward explain moteus's lead?**

- **Question:** does the lead vanish when moteus's `servo.current_feedforward` is 0?
- **Why:** the page says "I did not find the rest".
- **Method:** same settings, both drives, 10 mA slow, one-gram steps on all fingers and the bare staircase. Three rows: as now, moteus without feedforward, and Revision E with bug 3 fixed. The adapter already accepts vendor settings by name.
- **Expected by hand:** moteus loses 0.16 ms of response at 1,000 Hz. If that is the cause, GL30 one-gram steps fall from 15 of 45 towards 3.
- **Would change our minds:** no change, which leaves the lead unexplained.
- **Load:** light to medium. **Priority:** medium.

**Card 2: is the Revision E win at 1 ms real?**

- **Question:** does −6.4 points on the bare wall survive honest damping?
- **Why:** it is the only equal-noise row where the custom drive wins.
- **Method:** Revision E with damping from sampled, delayed helper positions. New settings search. Noise at 21.1 mA for both.
- **Expected by hand:** gains stay under the limit of 0.83, but with thin margins. We expect Revision E to lose some of its lead.
- **Would change our minds:** a lead of 5 points or more remains.
- **Load:** heavy, a new search. **Priority:** medium; high if a 1 ms loop is ever chosen.

## What this review does not cover

I did not recheck the settings search code line by line, the late-command lists, or the friction model against its source. The stability rule treats the joint as a free inertia. No effect in points was computed for bugs A and B, because that needs a run.
