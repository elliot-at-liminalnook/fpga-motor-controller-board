# Bench procedure: slow current noise and drift of a moteus c1 at every gain

**Not yet approved for use: desk study, never carried out.**

2026-12-23, repaired the same day after a [safety review](current-noise-REVIEW.md). Written by reading only. Nothing was bought, run or measured. Expected readings are hand estimates. [What changed, and what a second person must check](#what-changed-and-what-a-second-person-must-check) is at the end.

## Answer first

- **"Unclear" is the likeliest answer at gain 40. Know that before spending about $310.** "Fine" needs fast noise below about 26 mA even with no slow noise at all. Our middle estimate is 24 to 42 mA.
- **Only gain 40 and gain 20 can be judged today.** Our recorder and scoring program accept exactly those two. Gains 5 and 10, and the 30-minute drift test, need a small software change first ([card 1](#experiment-cards)).
- **Do gain 20 and 40 first, and stop there if gain 40 says "fine as is".** Gain 5 should not pass for a finger. The converter's noise alone, 50 mA, counts as up to 10 mA of slow noise in the program. The pass line is 5.2 mA.
- **Expect the drift test to fail on typical parts.** By hand the torque axis moves about 5.8 mA per °C, against a line of 1. It passes only if the three amplifiers drift nearly alike.
- **The present recording cannot show long drift.** The c1's firmware re-trims its amplifiers at every start, and the recorder starts afresh for each 20 s run. Drift needs one long run without a restart.
- **No motor, no arm, no gear, no brake, at any step.** 12 V, current-limited. Nothing here can move.

This page extends [First joint, part A](../../topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order). That page's program keeps the only verdict on a c1. **Where the two pages differ on the bench supply's fuse, warm-up or switch-on order, this page is the later one.**

## Terms

- **Gain** (`csa_gain`): how much the drive enlarges the tiny sensing voltage before reading it. The c1 offers 5, 10, 20 and 40. It is sold at 20.
- **Code**: one step of the drive's current reading.
- **RMS**: the typical size of a wobble.
- **Slow noise**: wobble between 0.1 and 300 changes a second. **Fast noise** is above that.
- **Drift**: a zero that creeps, mostly because the board warms.
- **Zero**: the reading when no current flows.
- **Torque axis**: the part of the three phase readings that would turn a motor. What all three share cancels there.
- **Trim**: the amplifier chip correcting its own zero.

## The decision it settles

**Question: does a bought c1 look quiet enough for a gentle finger, and at which gain?**

| Result | What we do |
|---|---|
| Gain 40 "fine as is" | Noise without a motor does not rule the c1 out. Go on with it at gain 40, and order no finger board for noise. Skip gains 5 and 10. **It is not yet a pass:** a real current and a motor test must follow |
| Gain 40 "change resistors", twice, in two places | Consider a revised, quieter board. Order nothing until a second c1 agrees. **Never change resistors on a c1** (see below) |
| Gain 40 "unclear" | Decide with a real gentle-touch test, not with more noise recordings |
| Quiet, but drifts on the torque axis | Study tracking the zero in firmware before any new board ([noise study, card 3](../sensing/noise.md#experiment-cards)) |

**Ignore the program's last lines about resistors.** After "change resistors", `noise.py` still prints an old recipe: 10 Ω and two small diodes per phase, "on a spare board". We have withdrawn it. In our simulation a shorted motor lead then pulled the chip's phase pin to −7.1 V, and the chip allows −5 V. Five of 36 cases failed ([Short](../../topics/SHORT.md)).

It does **not** settle arms or legs. They use an x1, with another amplifier chip and smaller resistors.

**Why measure gains 5 and 10 at all?** They show where noise enters. Gain 10 also gives a little more top speed, and the maker warns that it costs noise (`docs/guides/optimizing-for-max-duty-cycle.md`). Neither matters for a finger.

## What to buy

**Buying needs the owner's written yes.** Prices were seen on 2026-12-23 unless marked. Shipping and tax are left out.

| Item | Accuracy or property needed | Price |
|---|---|---:|
| moteus c1 | Stock 2 mΩ resistors. The maker's page lists a mating power connector and a mating CAN housing with terminals | [$69](https://mjbots.com/products/moteus-c1) |
| USB to CAN FD adapter, mjcanfd-usb-1x | Works with the maker's tools. Switchable end resistor | $39, project price list. A reseller's search listing agreed; its page and the maker's would not open |
| Bench supply, 0–30 V, adjustable current limit | Limit settable to 0.1 A. Ripple of a few mV RMS or less. Example: Korad KA3005D, sold as linear, under 2 mV RMS by a [distributor's listing](https://eleshop.eu/korad-ka3005d-power-supply.html) | €74 before tax there, $110 or more in US listings. Search extracts only |
| Serial adapter, 3.3 V signals, 3,000,000 baud | Slower loses data. Example: CP2102N board | [$5.95](https://www.adafruit.com/product/5335) |
| 7-pin JST GH cable with loose ends | Fits the c1's aux2 socket. PicoBlade looks similar and is **not** the same family. Wire order and colour are not standard: test each wire | Price not found |
| Multimeter with a temperature probe and clip-on leads | 12 V to ±0.1 V. Must beep on a connection. Temperature steps of 1 °C or finer | $35, project estimate |
| Second thermometer with a wire probe | For the air inside the box, read by eye. Steps of 1 °C | Price not found |
| Off switch, **1 A fuse**, ready-made power lead with two insulated test points, insulation | Switch in the plus wire, within reach. Test points sit after the switch, one on plus and one on minus | $50, project estimate |
| Small open cardboard box with a viewing gap, and a bench surface that does not burn | Keeps draughts off the board. You must be able to see the board | none |

Sum with the $110 supply: 69 + 39 + 110 + 6 + 35 + 50 = **$309, plus the cable and the second thermometer**. The project's older figure is $298. No oscilloscope is needed.

**Why 1 A and not 5 A?** The example supply gives at most 5 A, so a 5 A fuse would hardly ever open. If the current knob is bumped, a fault could then take 12 V × 5 A = 60 W. The drive needs only about 0.08 A. The fuse is the back-up; the 0.1 A limit is the first protection. A fuse is slow near its rating, so 1 A does not mean "never above 12 W".

**Three things to settle on the computer before ordering:**

1. The rehearsal in step 1 works.
2. The maker's Python package that the recorder loads is installed. Getting it from outside the system's own archive needs the owner's yes. We did not check whether it is there.
3. Card 1 is done, if you want gains 5 and 10 or the long drift run.

## Wiring, in words

**Everything is wired with the supply off. Never plug or unplug live.** The maker says so for the power plug, and warns there is no protection against swapped plus and minus (`docs/guides/electrical-setup.md`).

1. **Power.** Supply plus → fuse → switch → plus test point → plus of the c1's power plug. Supply minus → minus test point → minus of the plug. **Measure only at the test points and at the supply's posts.** Never push a probe into a mated plug.
2. **Leave the supply floating.** If a metal link joins its minus and green earth posts, take it off. The computer then provides the only path to earth.
3. **Motor pads A, B and C.** Cover each one with insulation. When the drive is on, each carries a 12 V square wave, 30,000 times a second. Nothing may be soldered there.
4. **CAN.** Join the adapter to the c1's CAN socket: high to high, low to low, ground to ground. Turn on the adapter's end resistor.
5. **Serial.** Two wires only, on the aux2 socket. Pin 5, called C, is the drive's output. It goes to the adapter's **receive** input. Pin 7 is ground. It goes to the adapter's ground. (`docs/reference/encoders.md`, table "c1/r5/n1/x1 Pins (AUX2/ABS)"; `docs/integration/uart.md`.) **Do not join either one before the cable test below.**
6. **Insulate the adapter's 5 V wire and leave it off.** Leave every other aux2 pin open and its wire end insulated.
7. **Two temperature probes.** One lies outside the box and reads the room. The other lies inside the box, on insulation beside the drive. Neither may touch the board.
8. Keep the leads short. Keep phone, fans, chargers and motors at least 1 m away. Run a laptop on its own battery.

**CAN and serial may join the computer's ground twice.** We did not find whether the CAN adapter is isolated. If mains hum makes a result "unclear", suspect this loop first.

## Cable test, before the serial adapter is joined

**A mirrored cable would put the drive's 5 V on the computer's ground.** On aux2, pin 1 is 5 V and pin 7 is ground. Counted from the wrong end, "pin 7" is pin 1. Do not trust wire colours.

**All power off, CAN unplugged, cable in the drive, adapter not joined:**

1. The meter must beep between the chosen ground wire and the minus test point.
2. It must **not** beep between the chosen signal wire and the minus test point.

**Then with power, adapter still not joined.** First pass every line of "Checks before power" below. Clip the meter on while the power is off. Never move a probe on a live cable. Use the switch-on order, read, and make it safe again after each reading.

| Meter from the minus test point to | Must read |
|---|---|
| The chosen ground wire | 0 V |
| The wire at the far edge, pin 1 | About 5 V |
| The chosen signal wire, pin 5 | Never above 3.4 V. It may float |

If any line is wrong, do not join the adapter.

## Checks before power

Tick all of them, in this order. **One "no" means do not switch on.**

| Check | Must be |
|---|---|
| Motor, gear, arm | None in the setup |
| A, B, C pads | Covered, nothing attached |
| Bare metal, wire ends, tools, rings | None near the board |
| Fuse in the holder | 1 A |
| Current limit. Drive unplugged, supply at about 2 V. Join the two test points with a clip lead, close the switch, turn the output on | The supply shows 0.1 A. Output off, **take the clip lead away**, only then set 12 V |
| Voltage. Drive still unplugged, switch closed, output on | 12.0 ± 0.2 V at the test points |
| Meter on the lead's open plug | Plus on the plus mark. Check three times |
| Supply output | Off, and **below 1 V at the supply's own posts** |
| Switch | Open. Only now plug in the c1 |
| Meter, resistance, between the test points, c1 plugged in | Not a short. It may start low and climb as capacitors fill |

**Why the supply's posts?** With the switch open, the test points read about 0 V even if the supply is still on. That reading proves nothing about the supply.

## Switch-on order

**The switch is for stopping, not for starting.** Closing it onto a live supply is a hot plug: the board's empty capacitors draw a large rush of current, which the maker warns can damage the drive. The 0.1 A limit does not prevent it, because the supply's own output capacitor delivers the first rush.

1. Turn on the supply's mains with its output off and the switch open.
2. **Measure at the supply's posts. Below 1 V? Go on.** If not, wait. If it will not fall, do not use this supply.
3. Close the switch.
4. Turn on the supply's **output**. It then raises the voltage under its own current limit.

**After any emergency stop, start again at line 2.** "Output off" alone does not show that the posts have fallen.

**This order is for the bench supply only.** A battery has no output button, so closing the switch is a hot plug.

## How to make it safe before touching anything

**Do this every time, in this order:**

1. Send `d stop` if the computer still answers.
2. Open the switch. Then turn the supply's output off.
3. Measure between the two test points. Wait until it is **below 1 V**.
4. Now you may touch or rewire the drive's side. For the supply's side, measure its posts too.

The board's main capacitors are twelve parts of 4.7 µF (`hw/c1/bulk_capacitance.kicad_sch`), 56 µF in all. At 12 V they hold ½ × 56 µF × 12² = 4 mJ, which is very little.

**The "on" command has no time limit.** `d raw` keeps switching if the computer freezes. With no motor that is harmless. **With a motor it is not, so never use this command with a motor attached.**

## Stop conditions

**During a recording you cannot see the drive's own temperature or fault.** `tview` is closed, and the recorder reads only mode, fault and voltage, at the start and end of each run (`record.py`, `Drive.stat`). So watch the supply's display, the thermometer in the box, and the board itself.

Open the switch at once, then follow the list above, if:

- the supply reaches its current limit, or its voltage sags below 11 V;
- the supply current moves by more than 0.03 A while the drive is switching (our choice);
- there is smoke, a smell, a spark or a crackle;
- the **air in the box passes 35 °C** (our choice). By hand the board is then near 45 °C;
- during warm-up in `tview`, the drive's own board temperature passes **50 °C**. The c1 starts to cut its torque there and faults at 75 °C (`fw/bldc_servo_structs.h:537-545`);
- the drive reports any fault, or the program stops itself;
- you want to leave the room. Never leave it powered alone.

**Expected current:** about **0.08 A while switching**, less before. The maker's heat table for an idle c1 at 12 V and 30 kHz gives 0.906 W, and 0.906 ÷ 12 = 0.076 A (`docs/mpat.html`, c1, `k0`). It may leave out part of the board's own supply.

**If a healthy drive reads 0.09 A or more, the 0.1 A limit is too tight.** The voltage may sag, or the supply may add noise of its own. Make it safe, then set 0.2 A by the same check. That still caps the heat at 12 × 0.2 = 2.4 W, or about 27 °C above the air.

**A trap: fault 32.** The maker's list describes it as an encoder problem. In the code it also means that a current zero lies more than 200 codes from the middle (`fw/bldc_servo.cc`, `ISR_DoCalibrating`). A chip within its printed limits can cause it at gain 40: 4 mV × 41.2 = 164.8 mV, and 164.8 ÷ 0.806 = 204 codes. If fault 32 comes only at gain 40, write it down. That is a result.

## Steps, part 1: gain 20 and 40

About 12 hours in all by the project's estimate, mostly learning. The recording and its warm-up take about 25 minutes.

**The board must warm up while it is switching.** Waiting in mode 0 warms the wrong state. By hand, switching adds 0.906 W × 11.3 K/W = 10 °C above still air. It settles with a time constant of 11.3 × 10.7 = 121 s: after that time, 63% of the rise is done. From cold, the first 20 s run would warm by about 1.6 °C, or 8 mA per phase at 5 mA/°C. That would bend the first gain-20 runs.

| Step | Do | Should look like | If not |
|---|---|---|---|
| 1 | No hardware. From the repository's top folder run `independent/commercial/studies/starter/try c1`, then `try c1 --slow 15`, then `try c1 --slow 7` | Fine, change, unclear, in that order | Fix the software first |
| 2 | Write down: board serial number, room temperature, date, supply model, place | | |
| 3 | Do the unpowered half of "Cable test", then "Checks before power", then the powered half. Make it safe. Join the serial adapter and CAN. Then use the switch-on order above | 12 V, a small steady current below 0.08 A | Switch off |
| 4 | Watch for 2 minutes. Do not touch the board | No sag, no smell | Switch off |
| 5 | Read the drive's state in the maker's `tview` program, over CAN | Mode 0, fault 0, supply 12 ± 0.3 V | Make safe, check the CAN wires |
| 6 | Write down the firmware version. **Never type `conf write`.** Settings must vanish at power-off | | |
| 7 | Put the box on. In `tview`'s command line type `d raw 0.5 0.5 0.5`. Wait at least 10 minutes and watch `servo_stats.filt_fet_temp_C` | Mode 5. About 0.08 A. The board settles about 10 °C above the air, more in a box, and changes less than 1 °C in 5 minutes | Above 50 °C, or any fault: stop |
| 8 | Write down board and box temperature. Type `d stop`, close `tview` so that the adapter is free, and **within one minute** run the recorder's line for the bench supply, from [First joint, Commands](../../topics/FIRSTJOINT.md#commands). Type its safety words only if they are true. Stay and watch | Ten files of about 4.2 MB: five at gain 20, five at gain 40. Steady current while switching | It stops itself and says why |
| 9 | Make it safe. Then run `studies.firstjoint.noise` on the folder, same page | One of three verdicts, and a line per gain. **Ignore any resistor recipe at the end** | "Refused" is no result. Fix the named cause |
| 10 | Copy the numbers into the table below. Keep the folder unchanged | | |

**One minute off costs little.** The board falls by about 10 × (1 − e^(−60 ÷ 121)) = 4 °C. The first run then warms by about 0.6 °C, or 3 mA per phase. If the program still blames drift, repeat step 7. Its own hint, "let the board run 15 minutes", helps only if the board is switching.

**File size by hand:** 7 bytes × 30,000 × 20 s = 4.2 MB. **Wire load:** 7 × 10 bits × 30,000 = 2.1 million bits a second, 70% of what 3,000,000 baud carries.

**After "unclear":** remove the cause it names and record **once** more. Then stop, whatever it says.

**After "change resistors":** a second recording elsewhere must agree. It needs a small sealed 12 V battery, with [its own rules](../../topics/FIRSTJOINT.md#the-second-recording-on-a-battery).

- **This page's switch-on order and 0.1 A limit do not apply to a battery.** The connector with a built-in resistor goes on last, with the switch already closed.
- **Use that page's 5 A fuse at the plus terminal.** The recorder's safety words name it.
- **No box with a battery, ever.**
- If you have not joined a drive to a battery before, skip it and call the result "unclear".

**Power off before any later use.** At gain 40 the firmware lowers its working current limit from 20 A to 0.95 × 17.5 = 16.6 A. Going back to gain 20 does not raise it again. A power cycle does (`fw/bldc_servo.cc:306-313`).

## Steps, part 2: gains 5 and 10

**Not possible until card 1 is done and tested.** Then, on the same day and in the same place:

| Step | Do | Should look like |
|---|---|---|
| 11 | Repeat steps 3 to 7, with the 10 minutes of switching | As before |
| 12 | Record in the order 40, 5, 10, 20, 40. Five runs of 20 s each | 25 files of 4.2 MB |
| 13 | Compare the first and last gain-40 sets | Within 15% of each other (our choice). If not, something in the room or board changed: discard the set |
| 14 | Make it safe. Fill in the table | |

## Steps, part 3: drift over 30 minutes

**Also needs card 1.** Each run must stay switched on throughout, because a restart re-trims the amplifiers (`fw/drv8323.cc`, `StartEnable` and `StartCalibrate`). **No warm-up here:** the cold start is the measurement.

**Expect a fail.** If the three amplifiers drift independently at the typical 5 mA/°C, the torque axis moves 5 × √(4 ÷ 3) = 5.8 mA/°C. To pass, they must match to about a sixth of that drift.

| Step | Do | Should look like |
|---|---|---|
| 15 | Leave the board off for 1 hour, box on | Board and room within 2 °C at switch-on |
| 16 | Switch on, in the usual order. Set gain 40. Start one run of 30 minutes at once | One file of 7 × 30,000 × 1,800 = 378 MB |
| 17 | Log the drive's board temperature (`filt_fet_temp_C`) every 10 s over CAN | A curve that rises and flattens |
| 18 | Make it safe. Cool for 1 hour. Repeat at gain 5 | The same temperature curve |
| 19 | For each phase, average the first and the last 60 s. Subtract. **Average the logged temperature over the same two 60 s and subtract that too** | Three changes: a, b and c, in mA, and one temperature rise |
| 20 | Work out the torque axis with the sum below | |

**Why the same 60 s?** The board is not cold for long. With a time constant of 121 s it is already about 2 °C warm on average in the first 60 s. Of a 10 °C rise, about 8 °C is left to use.

**Torque axis by hand:** x = (2a − b − c) ÷ 3 and y = 0.577 × (b − c). The size is √(x² + y²). Divide by the temperature rise.

*Example.* a = 50, b = 45, c = 55 mA after 10 °C. Then x = 0 and y = −5.8. The size is 5.8 mA, or **0.58 mA per °C**. The shared 50 mA has cancelled.

**A rough version without new software.** Start from cold with `d raw 0.5 0.5 0.5` in the maker's `tview`. Watch `servo_stats.adc_cur1_raw`, `2` and `3`, and `filt_fet_temp_C`. Write down 10 values of each at once, and 10 more at minute 30, without stopping the drive. With 26 mA of noise, each average is good to 26 ÷ √10 = 8 mA, and a difference to 12 mA. Over 8 °C that finds only drift above about 3 mA per °C, at two times that error. **It can say "bad", never "good".**

## Expected readings, by hand

**One code** = 3.3 V ÷ (4096 × 0.002 Ω × gain). **Range** = 1.4 V ÷ gain ÷ 0.002 Ω, from the firmware's formula.

| | Gain 5 | Gain 10 | Gain 20 | Gain 40 |
|---|---:|---:|---:|---:|
| One code | 80.6 mA | 40.3 mA | 20.1 mA | 10.1 mA |
| Range each way | 140 A | 70 A | 35 A | 17.5 A |
| **Noise of one reading, per phase** | | | | |
| Chip parts only | 61–75 mA | 35–46 mA | 22–30 mA | 14–21 mA |
| Middle, extra noise enters **after** the amplifier | 170 mA | 87 mA | 45 mA | 24–26 mA |
| Middle, extra noise enters **before** it | 73 mA | 53 mA | 45 mA | 42 mA |
| High, after the amplifier | 364 mA | 183 mA | 92 mA | 47–48 mA |
| **Slow part, 0.1–300 Hz, per phase** | | | | |
| Best case: parts only, ordinary amplifier | 8.6 mA | 5.0 mA | 3.1 mA | 2.1 mA |
| Middle, ordinary amplifier | 24 mA | 12 mA | 6.4 mA | 3.7 mA |
| High, poor amplifier | 52 mA | 27 mA | 16 mA | 11 mA |
| **Drift, typical, one phase** | 0.06 code/°C | 0.12 | 0.25 | 0.50 |
| The same in mA | 5 mA/°C | 5 | 5 | 5 |

**How we got these:**

- **Converter:** 0.62 code, from a signal-to-noise ratio of 67.3 dB, typical ([STM32G474 DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf), table 71, p. 149).
- **Amplifier:** 0.88 to 1.38 codes at gain 20, growing with √gain. **The chip's sheet gives no noise figure.** We borrowed 40 nV/√Hz from another part ([QUIETFW](../../topics/QUIETFW.md)).
- **Example, gain 5, low end:** 0.88 × √(5 ÷ 20) = 0.44. √(0.62² + 0.44²) = 0.76 code. × 80.6 = 61 mA.
- **Middle and high** add 2.06 and 4.5 codes, seen by the maker on a sister board, not on a c1.
- **Slow share of even noise:** √(300 ÷ 15,000) = 0.141. So 61 × 0.141 = 8.6 mA.
- **Rise at low pitch:** 0.5 mA for an ordinary amplifier, 9.2 mA for a poor one ([noise study](../sensing/noise.md)).
- **Drift:** 10 µV per °C, typical, with no maximum ([DRV8323 SLVSDJ3D](https://www.ti.com/lit/ds/symlink/drv8323.pdf), p. 17). 10 µV ÷ 0.002 Ω = 5 mA. The c1 carries this chip (`hw/c1/gate_driver.kicad_sch`).
- **How warm an idle c1 gets:** about 10 °C above still air at 12 V while switching, more in a box. This is the maker's table (`docs/mpat.html`, c1: 0.906 W and 11.3 K/W), not our measurement. At 10 °C, expect about 50 mA per phase, or 5 codes at gain 40.

**Where does the noise enter?** Divide the codes at gain 40 by the codes at gain 20.

| Ratio of fast noise in codes, 40 over 20 | Meaning | Help from gain 40 |
|---|---|---|
| Below 1.25 | After the amplifier. By hand 1.1 | Halves the noise in mA |
| 1.25 to 1.7 | Both sides | Some |
| Above 1.7 | Before the amplifier. By hand 1.9 | Almost none |

The program prints this ratio. Gains 5 and 10 check it: "after" gives nearly equal codes at all four gains, "before" gives fewer codes at low gain.

## Table to fill in

Board serial: ______ Firmware: ______ Date: ______ Place: ______ Supply: ______ Room: ____ °C

| | Gain 5 | Gain 10 | Gain 20 | Gain 40 | Gain 40 again |
|---|---|---|---|---|---|
| Files accepted, of 5 | | | | | |
| Slow, as printed, mA | | | | | |
| Fast, as printed, mA | | | | | |
| "Equal to", low–high, mA | | | | | |
| Shared by all phases, mA | | | | | |
| Steady tones, mA | | | | | |
| Drift in a run, mA | | | | | |
| Verdict | none given | none given | | | |

| Drift run, averages over the first and last 60 s | Gain 40 | Gain 5 |
|---|---|---|
| Board temperature, start → end, °C | | |
| Air in the box, start → end, °C | | |
| Change a, b, c, mA | | |
| Torque axis, mA | | |
| Torque axis per °C, mA | | |

**Do not compare the program's "slow" line with our slow row above.** The program counts there only what rises above the even floor. Compare its "equal to" line with the limits below.

## Pass, fail and "cannot tell"

**Noise, gain 40, default mix of finger jobs.** The program applies the limits 5.4 and 8.0 mA. It includes the scatter between runs but not a scale error, so we add a margin of 4%.

| Result | Not ruled out | Fail | Cannot tell |
|---|---|---|---|
| Mix of ten finger jobs | "Fine", upper value at or below 5.2 mA | "Change" twice, lower value at or above 8.3 mA | Anything else |
| One-gram force steps (`--job gram`) | At or below 2.6 mA. **Do not expect this** | At or above 5.6 mA, twice | Anything else |

*Source: limits from [First joint](../../topics/FIRSTJOINT.md), our simulation. Hand sums: 5.4 ÷ 1.04 = 5.2; 8.0 × 1.04 = 8.3; 2.7 ÷ 1.04 = 2.6; 5.4 × 1.04 = 5.6.*

**"Fine" needs quiet fast noise.** The program counts fast noise at up to one fifth. So fast noise alone must stay below 5.2 × 5 = 26 mA, before any slow noise or scatter. We estimate 14 to 48 mA at gain 40, with a middle of 24 to 42. **So "unclear" is the likeliest answer.** With a poor amplifier, 9 mA or more of slow noise would point to "change".

**Gain 20** uses the same limits. **Gains 5 and 10 get no verdict**, only numbers.

**Is a gain-5 recording sound? Look at the "fast" line, not at "equal to".** The converter alone should give 0.62 × 80.6 = 50 mA of fast noise. A "fast" line far below that is suspicious. It is a typical figure, not a minimum. The same 50 mA prints as "equal to" 50 ÷ 9.7 = 5.2 up to 50 ÷ 5 = 10 mA, so a good recording may show 5.2.

**Drift, torque axis, 30 minutes.** The line of 1 mA per °C is our choice, from the [noise study](../sensing/noise.md#experiment-cards). It matters only for a finger **without** a force sensor. With one, a simulated cable finger took over 80 mA of steady error ([QUIETHW](../../topics/QUIETHW.md)).

| Result | When |
|---|---|
| Pass | Value + uncertainty is at or below 1 mA/°C |
| Fail | Value − uncertainty is above 1 mA/°C |
| Cannot tell | Between, or the temperature rise between the two averages is less than 5 °C |

**Which part drifts?** If the changes in mA agree at gain 5 and 40, it is the amplifier. If they agree in **codes**, it is the converter behind it.

## Uncertainty

**Noise at gain 40:**

| Source | Size | Basis |
|---|---:|---|
| Amplifier gain | ±3% | DRV8323 p. 16: 38.8 to 41.2 |
| Converter gain | ±0.1% | 3.9 steps of 4,096, typical, DS12288 table 71 |
| Sense resistor and 3.3 V reference | ±2% | Our assumption. The resistor is CSSH0805FT2L00 (`hw/c1/h_bridge.kicad_sch`). Its data sheet would not open, so its tolerance is **unverified**. So is the reference's |
| Rounding to whole codes | under 0.5 mA | 0.29 × 10.1 × 0.141 = 0.4 mA |
| Scatter between five runs | about ±12% if runs differ by 10% | 2.78 × 10% ÷ √5. The program includes it |

Scale errors together: √(3² + 0.1² + 2²) = 3.6%, rounded up to **4%**. With run scatter: √(12² + 4²) = **13%**, or ±0.7 mA at 5.4 mA.

**Drift, recorded run, for a round 10 °C between the two averages.** At 8 °C the errors are about a quarter larger:

- Averaging 60 s leaves almost no fast noise: 26 mA ÷ √1,800,000 = 0.02 mA.
- Slow wander remains. We allow 0.5 mA for an ordinary amplifier and 5 mA for a poor one. Both are estimates.
- A temperature rise wrong by 1 °C in 10 adds 10% of the result.
- At 1 mA/°C: √(0.05² + 0.1²) = **±0.11 mA/°C** (ordinary), √(0.5² + 0.1²) = **±0.51 mA/°C** (poor).
- So a poor amplifier may well give "cannot tell". Repeat the run twice more and use the spread.

## What this test does not show

- **Noise with a motor.** Real current, long motor wires and changing duty add pickup. A pass here is needed, not enough.
- **Another supply voltage.** Only 12 V is tested.
- **Other boards.** One quiet c1 says little about the next.
- **A wrong scale.** With no current flowing, a drive that reads 10% low looks fine.
- **A dead or altered board.** Three equally dead amplifiers look like a very quiet c1. So does a board whose resistors were already changed. "Fine" means only "not ruled out" until the drive has read a known current.
- **Room or board?** One recording cannot separate them. Only a second place can.

## Findings behind this page

1. **The c1's firmware re-trims its three amplifiers at every start.** It sets the calibration bits for about 1 ms, then averages 256 readings per phase as the zero, then switches. *Source:* `vendor/moteus/fw/drv8323.cc`, `StartEnable`, `StartCalibrate`; `fw/bldc_servo.cc`, `PollMillisecond`, `ISR_DoCalibrating`, at `dfd74db`; DRV8323 p. 45. *Type:* code reading. *Confidence:* high; not seen on a board. *Affects:* FIRSTJOINT, and any plan to read drift from separate runs.
2. **The maker stopped doing this on boards with the sister chip, because some units showed a step near zero current.** The note names r4.8 and later, n1, x1 and r5, not the c1. *Source:* `CHANGELOG.md`, firmware, Unreleased. *Type:* maker's statement. *Confidence:* high for the text. Whether a c1 has such a step is unknown. *Affects:* [noise study](../sensing/noise.md), [QUIETFW](../../topics/QUIETFW.md).
3. **At gain 40 a chip within its printed limits can sit 204 codes off, against 200 allowed.** *Source:* DRV8323 pp. 16-17, ±4 mV and gain up to 41.2; `ISR_DoCalibrating`. *Type:* maker's specification plus our sum. *Confidence:* medium; the trim should make it rare. *Affects:* FIRSTJOINT, any plan to run gain 40.
4. **The recorder takes only gains 20 and 40, and the scorer refuses any other set.** *Source:* `studies/firstjoint/record.py`, `record`; `noise.py`, `load`. *Type:* code reading. *Confidence:* high. *Affects:* FIRSTJOINT.
5. **Gain 40 lowers the working current limit to 16.6 A until power-off.** The recorder does not restore it. *Source:* `fw/bldc_servo.cc:306-313`. *Type:* code reading. *Confidence:* high. *Affects:* FIRSTJOINT, harmless without a motor.
6. **An idle, switching c1 at 12 V turns about 0.9 W into heat and warms about 10 °C.** *Source:* `docs/mpat.html`, c1 tables: `k0` 0.906 W at 12 V and 30 kHz; 11.3 K/W; 10.7 J/K. *Type:* maker's data plus our sum. *Confidence:* medium; it may omit part of the board's own supply, and a box adds more. *Affects:* FIRSTJOINT, step 5: its 15-minute wait should be spent switching.
7. **The recorder never reads the board's temperature.** It asks for mode, fault and voltage only. *Source:* `record.py`, `Drive.stat`, `record`. *Type:* code reading. *Confidence:* high. *Affects:* FIRSTJOINT, card 1.
8. **The scorer still prints a withdrawn resistor recipe after "change resistors".** *Source:* `noise.py`, `say`; [Short](../../topics/SHORT.md). *Type:* code reading and our simulation. *Confidence:* high. *Affects:* `noise.py`.

**No published c1 noise figure was found**, by the [noise study](../sensing/noise.md) earlier today. We did not repeat that search.

## Experiment cards

### Card 1. Let the recorder take every gain and one long run

- **Question:** can the existing programs record gains 5, 10, 20 and 40, and one 30-minute run?
- **Why it matters:** parts 2 and 3 cannot start without it.
- **Method:** add a list of gains and a run length to `record` and `hardware`. Log board temperature every 10 s, **and stop at 50 °C**. Add a 10-minute warm-up that switches, and an option to leave it out for the drift run. Remove the withdrawn resistor recipe from `noise.py`. Let the scorer print gains 5 and 10 without a verdict, and print each run's mean so that trim scatter shows. Read the long file in 10 s blocks: held whole as numbers, 54 million × 3 × 8 bytes is 1.3 GB. Keep every present limit. Test on made-up recordings with known noise and drift.
- **Expected by hand:** a planted 5 mA/°C over 10 °C comes back as 50 ± 1 mA. Verdicts on all old made-up recordings stay the same.
- **Would change our minds:** any old verdict changes. Then keep a separate program.
- **Load:** light, except one heavy run for the 378 MB file. **Priority:** 2, after part 1.

### Card 2. Part 1 on one c1

- **Question:** does a stock c1 come out "fine", "change" or "unclear" at gain 40?
- **Why it matters:** the finger-board choice turns on it.
- **Method:** steps 1 to 10.
- **Expected by hand:** 2 to 11 mA of slow noise per phase, and 14 to 48 mA of fast noise. "Unclear" is the likeliest answer.
- **Would change our minds:** "change resistors" twice, in two places.
- **Load:** hardware. **Priority:** 1.

### Card 3. Does the trim land in the same place each time?

- **Question:** how far does the zero move between starts at a steady temperature?
- **Why it matters:** every start of a finger would begin with that error in the trim, though the firmware then measures and subtracts most of it.
- **Method:** compare the means of the five gain-40 runs of part 1.
- **Expected by hand:** no published figure. Rounding down the zero alone leaves 0 to 1 code, up to 10 mA per phase.
- **Would change our minds:** jumps over 5 codes (50 mA), which would suggest an unsteady trim.
- **Load:** hardware, no extra bench time. **Priority:** 2.

## Sources

Opened today: DRV8323 SLVSDJ3D pp. 16, 17, 44, 45; STM32G474 DS12288 Rev 6 tables 68 and 71; the moteus source, documents and c1 drawings at `dfd74db`; the c1 shop page; the Adafruit 5335 page; our `record.py` and `noise.py`. Search extracts only: the Korad supply and the CAN adapter. Project pages: [bench report](../bench/REPORT.md), [MEASURE](../../MEASURE.md), [BENCHDAY](../../topics/BENCHDAY.md), [First joint](../../topics/FIRSTJOINT.md).

Opened for the repair: the c1 tables in `docs/mpat.html`; `docs/guides/electrical-setup.md`; `docs/reference/encoders.md`, `hardware.md` and `client-tools.md`; `fw/board_debug.cc`; DRV8323 pp. 16-17; DS12288 p. 149; `record.py` and `noise.py` again. The sense resistor's data sheet refused two download attempts.

## What changed, and what a second person must check

**Changed after the [review](current-noise-REVIEW.md), 2026-12-23. All eleven points and the number table were taken in.**

| Point | Now |
|---|---|
| Temperature hidden while recording | Thermometer in the box, supply current as a second sign, 50 °C check during warm-up, viewing gap |
| "Below 1 V" passed with a live supply | Measured at the supply's posts before the switch is closed, every time |
| Withdrawn resistor recipe | Warning at the decision table and at step 9 |
| Mirrored serial cable | A cable test, unpowered then powered, before the adapter is joined |
| Fuse, current limit | 1 A fuse. Limit proven at 2 V. Expected current stated. Rule for 0.2 A |
| Warm-up | At least 10 minutes **while switching** |
| "Fine as is" | Means "not ruled out". Dead or altered boards named |
| Battery | Told apart from the bench order. 5 A fuse there. No box |
| Probing | Two insulated test points |
| Numbers | Gain 5 check, fault 32 (204 codes), warm-up (10 °C), drift forecast (5.8 mA/°C), 27 mA at gain 10 |

**Our own additions, not yet reviewed by anyone:** the 35 °C air limit, the 0.03 A change limit, the powered half of the cable test, the one-minute gap after warm-up, and the rule "use a supply only if its posts fall below 1 V".

**A second person must check, before anyone buys or switches on:**

1. **The switch-on, emergency-stop and make-safe orders,** read aloud against a sketch of the wiring. Look for any way to close the switch onto a live supply.
2. **The current-limit check.** The clip lead must be gone before 12 V is set. Check that the chosen supply allows this test, by its manual.
3. **The cable test,** against the pin table and the real connector's pin 1 mark.
4. **The 1 A fuse.** Choose a type and voltage rating from a data sheet. We chose none, and checked no opening time.
5. **The 35 °C, 0.03 A and 0.2 A limits.** They rest on the maker's idle heat figure, for still air without a box.
6. **Whether `d raw` typed in `tview` behaves as we read it,** and whether the recorder can start within a minute. The recorder's hardware part has never been run.
7. **Whether the CAN adapter is isolated.**
8. **Two ranges at gain 40.** With the amplifier's upper figure, 1.38 codes, we get up to 29 mA for "middle, after" and 49 mA for "high". The table says 26 and 48. The verdict forecast does not change.
9. **First joint, part A.** It still has the 5 A fuse on the bench supply and a warm-up that does not ask for switching. We may not edit it here.
