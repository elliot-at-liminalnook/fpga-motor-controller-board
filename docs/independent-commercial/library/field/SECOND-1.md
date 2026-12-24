# Second look 1 of 3: are the sources right?

**The advice holds, with corrections to five findings. The largest: the old n1 gate current was about 800 mA, not 300 mA.** The report quotes a stored setting. The driver chip read that setting from the wrong table.

Written 2026-12-23. I opened the cited pages, saved source and board files myself. I did not read the other second looks. I measured nothing and ran no code. "Pin" means our saved copy of the maker's source, commit `dfd74db`.

Web pages were read through a tool that returns extracts, not the raw page. Local files were read directly.

## Verdicts

| No. | Change to our design | Verdict | My evidence |
|---|---|---|---|
| 1 | Record the firmware by git hash; use the pin for joints with our wires | **Uphold with correction** | At tag 1.2.1 the driver code still sets the calibration bit to 1. The pin sets 0. The maker's current changelog still lists the fix under Unreleased. Both define version `0x010100`. But n1 releases before 1.1.0 did not have this fault, see below |
| 2 | Load no joint below 0.1-20260505 | **Uphold** | The handler at 0.1-20260430 clears PC3 and PA3 only. The pin puts the driver enable on PC14 and all-off on PC15 for the newer boards (`fw/moteus_hw.cc:398-399`). The release note agrees |
| 3 | No n1 below 1.1.2 | **Uphold with correction** | The version rule is right. The "300 mA" is not the real current, see below |
| 4 | Leave the regen limit off on the battery, for a new reason | **Uphold with correction** | `fw/bldc_servo_control.h:1431-1494` adds the heating current and leaves braking current alone. The arithmetic holds. One conflicting page was missed, see below |
| 5 | Put a series diode in BENCHDAY's plan | **Uphold with correction** | The trip, the cure at 30 V and the 27.6 to 32.4 V range are all in the sources. The cited sources do not propose a diode |
| 6 | Cover every n1 against light | **Uphold** | `docs/guides/mechanical-setup.md`, "moteus-n1 light sensitivity", says so and clears c1, r4, r5 and x1 |
| 7 | Meter debug pin 2 on every board | **Uphold** | Net `NRST` joins SWD pad 2, processor pad 7 and one capacitor on r4.11, n1 r1.2 and n1 r1.3. The 2024 pin list says pin 2 is NRST. The n1 and r4 drawings show ground there |
| 8 | Ask for n1 r1.3 | **Uphold** | r1.2: R33 and R34, 2 kΩ each, meet at one net. r1.3: diodes D13 and D14 sit between them |
| 9 | 15-value reports need 1.2.1 or the pin | **Uphold with correction** | The byte count is right. The cited issue does not show that 1.0.0 is affected, see below |
| 10 | Expect to solder AUX1 on c1 | **Uphold** | `hw/c1/r1.2/aux1.kicad_sch`: four-pin, 1.27 mm header with `POPULATE` 0. This is the design file, not a delivered board |
| 11 | Start check for magnet, wire and saved settings | **Uphold** | All four faults are in the arm log. One machine only |
| 12 | None | **Uphold as reports** | All three pages say it. None gives a voltage or firmware version, so none supports a cause |
| 13 | None; keeps "reset first, cut later" | **Uphold with correction** | The A-version values are right. I found a seller's figure for the fitted D version, see below |

## Corrections

### Finding 3: about 800 mA, not 300 mA

- **What a gate current is:** the current that switches a power transistor on or off. More current switches faster and causes more ringing.
- At release 1.0.0 the n1 settings were 150 mA on and 300 mA off, for both sides.
- That release treated the n1 as having a DRV8323 chip. The n1 has a DRV8353.
- The chip receives only a code from 0 to 15. Each chip type gives a code its own current.
- **Off:** 300 mA picks the first DRV8323 entry of at least 300. That is 340 mA, code 6. On a DRV8353, code 6 is **800 mA**.
- **On:** 150 mA picks 170 mA, code 6. On a DRV8353, code 6 is **400 mA**.
- **Now:** 150 mA on, 200 mA off on the high side, 100 mA off on the low side. The right table is used, so these are the real settings.
- So turn-off on the high side fell by 800 ÷ 200 = 4 times, not 1.5 times. On the low side it fell 8 times, not 3.
- Source: tables in pin `fw/drv8323.cc:43-61`; [chip choice at 1.0.0](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.cc); [settings at 1.0.0](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.h); old and new defaults in `lib/python/moteus/moteus_tool.py:172-188`.
- Type: code reading and hand lookup. Confidence: high. I did not check the tables against the chip maker's data sheet.
- The [blog](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) says "1.1.x or newer". The changelog calls 1.1.0 and 1.1.1 erroneous. So 1.1.2 is the right floor.

### Finding 1: the older n1 is an exception

- The table row "every release does" lack the amplifier fix is too broad.
- At 0.1-20240430 and 1.0.0 the n1 took the DRV8323 path. That path writes 0 to the calibration bit, which is what the fix does.
- At 1.1.2 the n1 moved to the right path, and the bit became 1. This matches the changelog: "most visibly on the moteus-n1 since firmware 1.1.0".
- **This does not make old n1 firmware safe.** It has the gate fault of finding 3.
- For an n1 the choice is: gate fault before 1.1.2, possible current step from 1.1.2 to 1.2.1, neither at the pin.
- For the x1 the finding stands as written.

### Finding 4: one more page conflicts

- **MEASURE.md:69** repeats the maker's advice to set `servo.max_regen_power_W` near 0 on a supply that cannot absorb energy. The report's conflict table does not list it.
- The maker does advise this (`docs/guides/electrical-setup.md:96`). It is valid for a bench supply, at the price of winding heat. MEASURE.md should state that price.
- 85 A is the worst case, not the usual one. The heating current reaches 60 A only when braking power exceeds the limit by 1.5 × 60² × 0.024 Ω = 130 W.
- The x1 power limit checks out: 2000 − 1000 × (37.8 − 36) ÷ (44 − 36) = 1,775 W, and 1,775 × 20 ÷ 30 = 1,183 W.
- ODrive's [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) gives 80 A for 3 s, 24 mΩ and 0.083 N·m/A, all as phase amplitude.

### Finding 5: the diode is our own idea

- The [arm log](https://raw.githubusercontent.com/rioharper/CineWave/j3-commissioning-and-travel/docs/motor-commissioning.md) cured the trip with `servo.max_voltage` 30, not with a diode.
- The [supply data sheet](https://www.meanwell.com/Upload/PDF/RSP-1500/RSP-1500-SPEC.PDF) gives 27.6 to 32.4 V for the 24 V model, and it needs its power removed to recover.
- The diode agrees with MEASURE.md:68. Log it as "no reference, design decision".
- With a diode the supply takes nothing back. The capacitor and clamp must then take all returned energy, so fit them first.

### Finding 9: the first bad release is not proven by the citation

- The [issue](https://github.com/mjbots/moteus/issues/124) says "newer than 1.0.0". Its bad capture is from 1.1.2 and its good one from January 2026.
- Release 1.0.0 does use a different mjlib commit from the January build. I did not read that commit, so I could not confirm that 1.0.0 is bad.
- Write "1.1.2 shown bad; 1.0.0 by our code reading".
- I recounted our request: 3 + 23 + 8 + 8 = 42 bytes. The next block starts at 42 and is lost. That is 3 of 15 values.
- The fix commit says the same: blocks starting "at offset 42 or later".

### Finding 13: a figure for the fitted part

- A seller lists [SMBJ51D-M3](https://www.digikey.com.mx/en/products/detail/vishay-general-semiconductor-diodes-division/SMBJ51D-M3-H/5253046) at 81.2 V and 7.4 A. I saw this in a search extract only.
- The A version is 82.4 V at 7.3 A (`docs/datasheets/vishay_smbj.pdf`). The two are close, so the conclusion stands.
- The D version starts to conduct at 57.6 to 61.8 V ([Vishay 87606](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf), p. 2, read later in the correction pass).

## Smaller notes

- **Finding 6:** a search extract again showed the forum post about an ADP5301 shutting down in sun. The page itself did not answer. It stays a user report. n1 r1.2 uses a different regulator, XC9265, and the maker's warning names no revision. Covering every n1 is right.
- **Finding 8:** our stop patch needs two high readings in a row, and the health pin changes every step. So the report's reasoning holds on paper.
- **Finding 11:** the loose wire raised resistance from 51.27 to 54.32 and 54.70 mΩ. That is 5.9 and 6.7%, so "6 to 7%" is fairer than "only 6%".
- **Finding 12:** the garden robot page says only that the board was "accidentally" destroyed.

## What I could not check

- GitHub's data interface refused access, so I compared tagged files and web pages instead.
- The fix commit's page showed me no date.
- Which n1 revision shops deliver today.
- Any delivered board. Every board claim here is from design files.
