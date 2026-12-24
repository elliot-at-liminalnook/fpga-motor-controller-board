# Compared: slow current noise of a moteus c1, blind value against ours

**The two agree where they can be compared. Put on the c1's own resistor and gain, the blind estimate is about 3 mA per phase below 300 Hz, with a range of 1 to 13 mA. Our pass limit is about 5 to 7 mA in the same band.** So the blind middle passes, but both ranges cross the limit and paper cannot settle it.

- **Keep SHOWDOWN's limit of 6 to 8 mA.** It is a limit found in simulation, not a noise estimate. The blind page does not test it.
- **Reword one sentence.** SHOWDOWN says our estimate "starts at 14 mA per reading". That number covers all frequencies. It must not be set beside 6 to 8 mA of slow noise.
- **One gap in the virtual joint: it has no random current noise at all.** Its drive is an x1, not a c1. See the last section.
- **Agreement is not a measurement.** Both sides are paper estimates and share the same data sheets. Nobody has published a c1 figure.

"Ours" means [SHOWDOWN](../../topics/SHOWDOWN.md), and [QUIETFW](../../topics/QUIETFW.md) where SHOWDOWN takes its number. "Blind" means [c1-noise](c1-noise.md). All values are RMS (the typical size of a wobble), per motor phase.

## The headline numbers are three different things

| Number | What it is | Band | Conditions |
|---|---|---|---|
| Blind, 5 mA | Estimate of slow noise | 0.1 to 100 Hz | 1 to 2 mΩ mixed, gain 20, bridge quiet |
| Ours, 14 to 48 mA | Estimate for one reading | all, up to 15 kHz | 2 mΩ, gain 40 |
| Ours, 6 to 8 mA | Limit for a tie in simulation | mostly below 100 Hz | 0.25 ms force loop, against a Revision E with 3 mA |

- **The c1 has 2 mΩ resistors** (`vendor/moteus/fw/bldc_servo_structs.h:513-515`, code reading). The blind page did not know this. Its 2 mΩ row, **3 mA, range 1 to 13**, is the one to use, not its headline of 5 mA.
- **SHOWDOWN's slow noise is a wobble filtered at 100 Hz** (`studies/showdown/loop.cpp`, `slow_hz`). A simple filter leaves half its power above 100 Hz. So 6 to 8 mA in total is 4.2 to 5.7 mA below 100 Hz, or 5.3 to 7.1 mA below 300 Hz (times 0.71 and 0.89).

## The same reading, side by side

One reading, 2 mΩ. The blind values are our conversion of its parts: converter 0.65 to 1.0 code, amplifier middle 26.7 mA at 1 mΩ.

| | Blind, middle | Ours, parts only | Ours, with unexplained noise |
|---|---:|---:|---:|
| Gain 20 | √(13² + 13²) to √(20² + 13²) = 19 to 24 mA | 22 to 30 mA | 45 to 92 mA |
| Gain 40 | √(6.5² + 9.4²) to √(10² + 9.4²) = 11 to 14 mA | 14 to 21 mA | 26 to 48 mA |

**The parts agree within about a third.** Ours is higher because it takes 40 nV/√Hz and a wider bandwidth for the amplifier. The blind middle is 30 nV/√Hz. Both are borrowed from other chips.

**The last column is the real difference.** We raise the total to match the maker's plots of sister boards, which show 1.6 to 4.7 codes. The blind page puts that kind of noise only in its high case, at 4 codes.

## The same slow band, side by side

Below 300 Hz, 2 mΩ. The even part of the blind sum grows by √3 from 100 to 300 Hz. Its flicker part (noise that grows as frequency falls) grows by 1.08. At gain 40 we halve its converter part and divide its broadband part by √2.

| | Blind: low / middle / high | [Our later page](../sensing/noise.md): low / middle / high |
|---|---:|---:|
| Gain 20 | 2.1 / 4.1 / 17 mA | 3.1–9.7 / 6.4–11.2 / 13–16 mA |
| Gain 40 | 1.2 / 3.0 / 13 mA | 2.1–9.4 / 3.7–9.9 / 6.8–11.4 mA |

Worked example, blind middle at gain 40: converter 1.65 ÷ 2 × 1.73 = 1.4. Flicker 2.15 × 1.08 = 2.3. Broadband 1.05 ÷ 1.41 × 1.73 = 1.3. Together √(1.4² + 2.3² + 1.3²) = 3.0 mA.

- **The ranges overlap almost fully.** The blind middle lies just below ours, because of the unexplained noise above.
- **This is weaker support than it looks.** Both pages use the same two stand-in amplifiers and the same converter table. Two readers did the same sum and got the same answer.

## Which is better supported

| Question | Better | Why |
|---|---|---|
| Noise of one reading | **Ours** | Right resistor and gain, and it is checked against the maker's plots |
| Slow share of it | **Blind**, over SHOWDOWN and QUIETFW | Those two say nobody knows. The blind page gives a bracket and separates flicker from even noise |
| Slow noise of a c1, overall | **Our later page** | Same method as the blind one, with the c1's resistor, both gains and the 300 Hz band |
| What a finger tolerates | **Ours** | Only we have a value. It is simulation |

Confidence in "single milliamps to low tens": medium. Confidence in any single digit: low. The driver chip's data sheet gives no noise figure, and both pages found that independently.

## Should our value change?

**The limit: no. The estimate beside it: yes, in words.** Suggested text for SHOWDOWN, STATUS and FIRSTJOINT:

> Our estimate for a c1 at gain 40 is 14 to 48 mA per reading. Below 300 Hz that is about 3 to 10 mA, with a full range of 1 to 13 mA. Nobody has measured it.

What that would move:

- **"It may well be over the limit" becomes "it could go either way".** The blind middle passes. Our own middle passes with ordinary flicker and fails with heavy flicker.
- **The fingertip decision stays open.** The range crosses 5 to 7 mA, so paper cannot settle it.
- **One-gram force steps stay doubtful.** Their limit is 2.7 mA below 300 Hz ([First joint](../../topics/FIRSTJOINT.md)). The blind middle of 3.0 mA already misses it.
- **The c1 measurement stays worth doing.** Expect about 3 to 4 mA of slow noise at gain 40 if flicker is ordinary.
- **Arms, legs and wheels should not move.** SHOWDOWN is about fingers only. We did not recheck the other pages.

**Warming is separate.** Both pages use the data sheet's 10 µV/°C, typical. On 2 mΩ that is 5 mA per °C. It is not in any total above. The part shared by all three phases makes no torque.

## The virtual joint has no current noise

This is a code reading, with high confidence. `joint/outside/data.py:32` passes `sense={}`. `studies/capstone/joint.hpp:50` then uses `noise_codes` = 0. Readings are still rounded to whole codes.

- **The blind c1 value does not belong there.** The joint uses an x1 with 0.5 mΩ, where one code is 80.6 mA. The same volts give four times the milliamps.
- **A first value for an x1:** the maker's test file uses 0.36 A per phase per reading, or 4.5 codes (`vendor/moteus/fw/test/simulation_fixture.h`). It is derived from the sum of three phases, so treat it as a rough upper figure.
- **What it could move:** false stops from any check that reads current. It should hardly move how far the hand falls. Neither has been run.

## Experiment card

- **Question:** does realistic current noise cause false stops in the virtual joint?
- **Why it matters:** its healthy runs were made with noise-free current readings.
- **Method:** set `noise_codes` to 0.6, 2.1 and 4.5 in `sense`, and repeat the healthy list and the fault list.
- **Expected by hand:** 4.5 codes is 0.36 A per reading. Even noise at 15 kHz leaves 0.36 × √(100 ÷ 7,500) = 0.042 A below 100 Hz. The load needs 17.3 ÷ (15 × 0.083) = 13.9 A, so this is 0.3%. At the joint it is 0.042 × 0.82 × 0.083 × 15 = 0.04 N·m, against 0.61 N·m of modelled fixed friction. Constants are from `joint/outside/data.py:21-22`.
- **Would change our minds:** any new stop of a healthy joint, or a fault that is no longer caught.
- **Load:** heavy. **Priority:** medium.

The measurement that settles the c1 is already described in [First joint, part A](../../topics/FIRSTJOINT.md) and in the blind page's card.
