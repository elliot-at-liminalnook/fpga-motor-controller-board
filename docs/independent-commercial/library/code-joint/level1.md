# Desk review: the level 1 drive

Reviewed 2026-12-23 by reading only. Nothing was run, so every bug below is "suspected" until its test is done.
All project numbers here are **our simulation**, unless marked otherwise.

**Read completely:** `joint/image/level1.py`, `joint/image/settings.py`, `adapters/moteus/adapter.cc`. **Read as needed:** `drives.py`, `core.cpp`, `core.py`, `build.py`, `shim/*.h`, `studies/capstone/joint.hpp`, `twin.cpp`, `twin/__init__.py`, `bench/plant.hpp`, the four `ext_*.h` files, `outside/data.py`, `cases/level1.py`, stored results. Paths are under `independent/commercial/`.

## Verdict

**The motor equations, units, signs and gear side are right where we checked them. The errors are in timing and in what the model leaves out.**

- One bug moves a published row: **a crashed drive goes on sending health pulses** (bug 1).
- Three timing slips of 25 to 50 µs partly cancel. They hardly move the hand (bugs 2, 3, 4).
- Levels 0 and 1 run with **different speed-filter settings**, so their agreement is not a like-for-like check (bug 5).
- The stored healthy runs have **no current-sensor noise, offset or gain error**. "No false stops" was shown for perfect sensors only.
- We found nothing that overturns "buy moteus and add stop boards".

## Words used

- **Level 1:** the maker's control source with our patches, compiled for a PC. **Level 0:** the compiled firmware on a processor model.
- **Control step:** one run of the fast control program. Here every 50 µs, at 20 kHz.
- **Exchange step:** how often the joint model swaps values with the drive. Also 50 µs.
- **Health wire:** a line the drive toggles once per good control step.
- **Voltage rule:** our check that current changes fit the voltage the program believes it puts out (fault 75).
- **Dead time:** the short gap when both transistors of a leg are off.

## Suspected bugs

| # | Short name | Size | Confidence |
|---|---|---|---|
| 1 | Crashed or reset drive still pulses | 0.5 to 8.7 ms in one fault row | high |
| 2 | Health edge dated one step early | 50 µs | high |
| 3 | Stop wire read one step late | 50 µs | high |
| 4 | Guard timer started at the wrong moment | about 25 µs, either way by rounding | high |
| 5 | Speed filter 400 Hz here, 600 Hz at level 0 | 1.5 times | high on the code, low on the effect |
| 6 | "Full voltage" fault is cut off at the top and bottom | 7% on average, up to 13% | high |
| 7 | Voltage delay does not follow the patched program | 25 µs | medium |
| 8 | "1 is a trip" is not true for the "asked" score | wording | high |

### 1. A crashed or reset drive goes on sending health pulses

- **Where:** `joint/image/level1.py:47-49`, with `studies/capstone/joint.hpp`, `control()`, and `joint/cases/level1.py:47`.
- **What it does:** a reset only calls `jc_reset`, which turns the transistors off. The control program keeps stepping. `ImageDrive.advance` takes the edge from the program's own pin and ignores the reset.
- **What it should do:** a chip in reset lets its pins go, so the pulses stop at once. `core.cpp:27` does this right (`lives` is false after `gate_stop`), but `level1.py:49` throws that value away. Level 0 also does it right (`image/joint.rs:103`).
- **Hand example:** crash at t = 0. The last true pulse is at or before 0. The board's timer lapses 0.17 to 0.29 ms later. In the model the pulses go on until the program itself sees that its current no longer fits its voltage.
- **Stored evidence:** `cases/results/level1-confirmation.md`, 16 machines each, middle / worst:

| Fault | Noticed, ms | Beyond a planned stop, mm |
|---|---:|---:|
| drive program frozen | 0.2 / 0.2 | 9.2 / 17 |
| drive clock stopped | 0.2 / 0.2 | 8.6 / 17 |
| **drive crashes in motion** | **0.7 / 8.9** | **9.7 / 25** |

A crash should look like the first two rows. In one of the 16 crash runs the watcher acted first, not the health timer.

- **Moves:** "drive crashes in motion" should fall to about 0.2 to 0.3 ms, and its worst distance probably towards 17 to 18 mm. **The published row is too pessimistic.** "Drive dead at start" should be rerun too. After a normal board reset the pulses also go on, but the brake is already closed by then.
- **Confidence:** high for the code path. Medium for the new distance, which is an estimate.

### 2. The health edge is dated one step too early

- **Where:** `joint/image/level1.py:48`.
- **What it does:** it assumes the last control step came strictly before `t_end`: `ceil((t_end - 1e-9) / period) - 1`.
- **Why that is wrong:** `until()` in `studies/capstone/joint.hpp` handles a sample and a control step that fall exactly on `t_end` **before** it returns. At 20 kHz the control step and the exchange step are both 50 µs, so this happens every time.
- **Hand example:** `t_end` = 0.190000 s, period 50 µs. The step at 0.190000 has run and toggled the pin. The formula gives (3800 − 1) × 50 µs = **0.189950 s**.
- **Check against stored rows:** program frozen at 0.19 s. With a 0.23 ms lapse, 0.18995 + 0.23 = 0.19018, seen at the 0.2 ms tick. Level 1 says 0.2 ms. From the right edge it would be 0.19023, seen at 0.25 ms.
- **Also:** `core.cpp:27` uses `nst - 1` and gets the right time. So the two level 1 drives disagree by one step.
- **It should also add** the length of the program, because the pin moves at the end of the step: about 4,550 cycles / 170 MHz = 27 µs. In all the edge is about 77 µs early.
- **Moves:** every "health wire quiet" time is 50 µs too short. At 1.9 m/s (4.7 rad/s × 0.4 m) that is 0.09 mm. It also makes false stops slightly **more** likely than they should be, which is the careful side.
- **Confidence:** high.

### 3. The stop wire is read one control step late

- **Where:** `image/build.py:61` and `image/shim/wires.h:6-7`, used by `level1.py:46`.
- **What it does:** `joint_stop_wire` only sets a flag. The input pin gets its new level in `sync_pins()`, which the adapter calls **after** the control program has run (`adapter.cc:203-205`).
- **What it should do:** set the pin before the program reads it.
- **Hand example,** wire opens just after the step at 30.00 ms:

| Step at | Real pin | Pin the program sees |
|---|---|---|
| 30.05 ms | high, first | still low |
| 30.10 ms | high, second: off | high, first |
| 30.15 ms | | high, second: off |

The transistors open half a period after the last step, so at 30.175 ms instead of 30.125 ms.

- **Stored evidence:** `levels.json`, `alone`, `stop_wire`: 0.1 ms at level 0, 0.2 ms at level 1. In the joint run the board notices at 0.25 and 0.3 ms. Part of the 0.1 ms is a different clock phase.
- **Moves:** stop-wire times are 50 µs too long. This is the careful side and under 0.1 mm.
- **Confidence:** high.

### 4. The 200 µs guard counts from the freeze, not from the last good step

- **Where:** `studies/capstone/joint.hpp`, `control()`: `t - hang_t > watch`; the time is set at `level1.py:35`.
- **What it does:** it counts from the moment of the fault, looks only once per control step, and then adds 2 µs.
- **What it should do:** `ext_watchdog.h` rewinds a hardware timer at the end of every good step. The timer needs no program step to fire.
- **Hand example,** freeze 40 µs after a step: hardware turns off at 27 + 200 − 40 = **187 µs** after the freeze. The model turns off at the first step more than 200 µs later: 250 − 40 + 2 = **212 µs**.
- **Rounding decides one step.** A freeze exactly on a step compares 200 µs with 200 µs. The stored results show both answers: off after 0.3 ms in `alone`, `hang`, and 0.25 ms in the joint runs. Same fault, same drive.
- **Moves:** the frozen drive stays on about 25 µs too long. When rounding goes the other way, on an exact step, it is 25 µs too short (202 instead of 227 µs). For a freeze at full voltage current climbs by up to 20.7 V / 9.9 µH = 2.1 A/µs, so the peak current could be up to about **50 A too high**, before the winding resistance and the motor's own voltage slow it.
- **Confidence:** high for the code. Medium for the 50 A.

### 5. The two levels run different speed filters

- **Where:** `adapters/moteus/adapter.cc:163` against `:169`; `openstack/twin/__init__.py:32, 74, 105`; `joint/image/chip.py:58`.
- **What it does:** the adapter first sets the filter by the maker's rule: min(20,000 / 10, max(10, 600)) = **600 Hz**. Then it applies all extra settings. Those include a factory table with `pll_filter_hz` = **400 Hz**, which wins. Level 0 applies the 600 Hz last.
- **What it should do:** both levels need one stated value. The adapter README says the maker's rule is used. For these joints it is not.
- **Hand example:** the README measured the reported speed as 3 dB down at 0.26 × the setting. That is 104 Hz at level 1 and 156 Hz at level 0.
- **The same trap for current bandwidth:** `current_bw_hz` is overwritten too, by `servo.pid_dq_hz`. For the heavy joint both are 600 Hz, so no harm. A joint that sets only `current_bw_hz` would silently run at the factory 100 Hz.
- **Moves:** part of the 1.0 to 1.5 mm difference between levels, and speed-based fault times. The joint's own motion is near sqrt(400 / 0.308) = 36 rad/s = 5.7 Hz, far below both filters, so we expect little change.
- **Confidence:** high that the settings differ. Low on the size.

### 6. The planted "full voltage" is weaker and bent

- **Where:** `joint/image/shim/doors.h:10-11`.
- **What it does:** it asks each phase for 0.5 ± 0.5485 of the supply. That runs from −0.05 to 1.05. The lower end is cut at 0 and the upper end at 0.94, the largest duty at 20 kHz.
- **What it should do:** shift all three phases together so they fit, as `freeze()` and `cases/level1.py` do. The swing is then ±0.475 and only 0.035 is cut, at the top.
- **Hand example,** 37.8 V: wanted 0.5485 × 37.8 = 20.7 V. A sine cut at 0.44 above and 0.50 below keeps 0.897 and 0.969 of its size, so 0.933 on average: **19.3 V**. With a phase exactly at its top, the voltage arrow loses 2/3 × 0.1085 = 0.072 of the supply, which is **13%**.
- **Moves:** peak currents in `levels.json` (251 A, and 293 A with the voltage rules off) and `n1.json` (260 A) are too **low** by up to about a tenth. Time to off hardly moves. The weak fault (−0.12) is not cut at all. The confirmation tables use the other, better routine.
- **Confidence:** high.

### 7. The voltage delay belongs to the unpatched program

- **Where:** `adapters/moteus/adapter.cc:117-118`.
- **What it does:** it uses 3,316 cycles for every image. At 20 kHz that is 19.5 µs, inside the 25 µs half period, so the new voltage acts after one half period.
- **What it should do:** use the time of the image that is being modelled. The joint image takes 4,554 to 4,566 cycles (26.8 µs, `levels.json`, `cycles`). Half a period is 4,250.
- **Already found** by [the patch review](../patches/current.md), finding 1, which puts the write near 4,344 cycles. We checked the adapter line separately and agree. The exact write moment is still not logged.
- **Hand example:** at 4.7 rad/s at the joint the magnet runs at 4.7 × 15 × 20 = 1,410 rad/s and makes 1,410 × 0.00277 Wb = 3.9 V. In 25 µs it turns 0.035 rad. Unexplained voltage: 0.035 × 3.9 = **0.14 V**, about 7% of the voltage limit. At 12 rad/s it is 0.09 × 10 = **0.9 V**, more than a third of it.
- **Moves:** the "nearest" score of healthy runs goes **up**, and false stops become more likely at high speed.
- **Confidence:** medium.

### 8. "1 is a trip" holds for only one of the two scores

- **Where:** `level1.py:63`, `shim/doors.h:6`.
- **What it does:** the "asked" score keeps the largest single value. The rule itself needs 12 steps in a row.
- **Hand example:** a healthy 60 A error for 5 steps scores 60 / 50 = 1.2 and does not trip.
- **Moves:** no published result. The highest healthy score is about 0.10. Fix the sentence.
- **Confidence:** high.

## Hidden assumptions

**Current sensing is perfect.** `outside/data.py:32` has `sense={}`, and the machines with hidden differences (`:37-42`) do not fill it. So noise, offset and gain error are all zero. The adapter README gives 4.5 codes of noise for x1, from the maker's own test file. That is 4.5 × 0.0806 A = 0.36 A.

By hand the noise alone looks harmless to the voltage rule:

- Noise on one motor axis: 0.36 × 0.816 = 0.30 A. Step to step: 0.42 A.
- Times inductance over step time, 9.9 µH / 50 µs = 0.198 ohm: **0.08 V**, before smoothing. The limit is 1.7 V.
- Gain errors and offsets were not worked out. They grow with current and turn with the motor.

**Dead time fills half the healthy margin.** x1 uses 875 ns, which the adapter README calls a pessimistic guess. By hand each leg loses 875 ns × 20 kHz × 37.8 V = 0.66 V. As a voltage arrow that is 4/π × 0.66 = 0.84 V, and 0.84 / 1.7 = **0.50**. The stored score is **0.506**. So the published margin mostly reports this guess, not the motor. Level 0 has no dead time at all and cannot check it.

**The weak-voltage fault is close to the right voltage.** A share of −0.12 is −2.49 V. In the "lower" job at top speed the motor itself makes about −3.9 V. The fault is then only a volt or so away from correct, and the rule trips at a score of 1.0007. That probably explains why level 1 needs 4.65 ms and level 0 only 0.95 ms. This one value should not stand for "weak voltage".

**Others, in short:**

- The motor angle is taken at the same instant as the current, without sensor delay (`shim/fw/aux_port.h`). The real delay was not looked up here: **unverified**.
- The driver chip's own overcurrent trip is absent (adapter README). Peaks of 250 A are therefore not predictions for a real board.
- The motor is not temperature-limited by its drive in these runs. The level 1 settings do not switch that on.
- Voltage limits were chosen at 15 kHz and run at 20 kHz (`settings.py:3`). Twelve steps are then 0.6 ms, not 0.8 ms.
- `max_torque_nm` of 0 means "no limit" to the adapter (`adapter.cc:175`), not "no torque". Nobody sends 0 today.
- `period` is one switching period. Above 30 kHz the control step is two periods, so the edge and stop-wire times would be wrong. Not used today.
- Two nominal joints both have seed 1, so they would share the same sensor noise once noise is switched on (`data.py:36`). Harmless while noise is zero.
- `limit_lost` **replaces** the feed-forward torque. The comment says "also asks". The value is on the motor side: 200 N·m there is 3,000 N·m at the joint.

## Checked and found right

| Item | Hand check |
|---|---|
| Speed constant to magnet flux | Flux 0.083 / 30 = 0.002767 Wb gives 60 / (√3 × 2π × 20 × 0.002767) = 99.6 rpm/V. The maker sells it as 100 |
| Flux back inside the firmware | 0.57735 × 60 / Kv, divided by π × 40 poles, returns 0.002767 Wb |
| Stiffness | 400 / 15² = 1.78 N·m/rad on the motor side, × 2π = 11.2 per turn. The adapter divides it out again, scale 1 |
| Supply reading | The adapter and the firmware both use 0.017947 V per code |
| Transistor temperature | The adapter's formula is the exact inverse of the maker's table: 47 kohm, 10 kohm, 4050 |
| Direction of planted voltage | A sine 90 degrees ahead of the magnet, positive lifts. Matches `bm_api.h` |
| Its timing | Voltage acts from half a period to one and a half after the sample. The middle is one period, as the code uses |
| Gear side | Orders and answers are on the motor side, gear torque on the joint side. The rig converts once |
| Order of messages | Orders are read at the first control step after they arrive, never before |
| Permission | The time runs down in the control program. 20 ms gives 18 to 20 ms after the last order, as stored |
| Energy | The unexplained share is at most 0.0000015 in the level 1 rows of `levels.json` |
| Separate state | Each drive loads its own copy of the library, so two joints share no memory |
| Information | The program gets converter codes and angle words only. True values go to the scorer and fault player |
| Limit codes | Codes 96 to 106 are kept apart from faults, as the maker's `error.h` describes |

"Right" means that the arithmetic and code agree. It does not mean that friction, dead time or motor data match a real part.

## Tests we propose

All are light runs. None is coded here.

| Bug | Test | Must show |
|---|---|---|
| 1 | Crash a healthy, loaded drive. Record the health edge for 5 ms | No edge after the crash. Then rerun both crash rows on the same 16 machines |
| 2 | Healthy drive for 10 ms at 20 kHz and 15 kHz. Compare the reported edge with the step counter | Equal at both rates. Plant the old formula: the test must fail at 20 kHz |
| 3 | Open the stop wire 10 µs after a step. Count the steps until fault 66 | Exactly two |
| 4 | Freeze at 0, 10, 25 and 40 µs after a step | Off at 200 µs plus program length minus that offset, within 5 µs, with no jump |
| 5 | Read all settings back from both levels and compare the lists | No difference except a written list of exceptions. Then run "lower" at 400 and 600 Hz |
| 6 | Plant full voltage at 12 angles over one magnet turn with the shaft held | Voltage arrow within 5% of 20.7 V, or the reachable value written down |
| 7 | Set `latch_halves` to 2 and repeat healthy moves up to 12 rad/s | The highest "nearest" score. Above 1 is a false stop |
| 8 | Feed the rule a 60 A error for 5 steps, then for 12 | No trip, then a trip. The score's text says which is meant |

### Experiment card: healthy work with imperfect sensors

- **Question:** do the current check and the voltage rule still leave healthy work alone with real sensor errors?
- **Why:** all healthy runs so far had perfect current sensing.
- **Method:** repeat the healthy jobs with 4.5 codes of noise, then add gain and offset errors from a stated source. Run dead times of 50 and 875 ns. Give every joint its own seed.
- **Expected by hand:** noise adds well under 0.1 to the score. Going from 875 to 50 ns takes off about 0.47.
- **Would change our minds:** any healthy stop, or a score above 0.8.
- **Load:** light. **Priority:** high, before the limits go on hardware.

## What to do first

1. Repair bug 1 and rerun the two crash rows.
2. Repair bugs 2, 3 and 4 together, because each one shifts the same stored times by 25 to 50 µs.
3. Make both levels read one settings list (bug 5), then repeat the level 0 against level 1 comparison.
4. Run the experiment card.
