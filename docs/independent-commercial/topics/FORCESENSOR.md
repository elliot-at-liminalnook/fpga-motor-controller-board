# A bought drive can close a force loop, but the cheap load cell does not fit a fingertip

**Yes, for changes in force.** An unmodified moteus drive held a set contact force using a sensor on its spare port. We ran its real firmware in the vendor's emulator to check. No new motor board is needed for this. Whether a bought drive holds *fine* force as well as Revision E is a separate question, and our [task](../TASKS.md) and [finger](FINGERS.md) studies disagree on it.

**Not at the price we first gave.** The $15.50 load cell we recommended is 47 mm long, and the example finger is 35 mm. A 9 mm button sensor fits, but costs $82–100. That makes about **$111–130 per fingertip**, against the project's $60 allowance. On a joint with room for the load cell, about $45 of parts still works.

**No, for two things.** No sensor here promises ±0.25 gf *absolute* force. And no loop, bought or custom, softens the first millisecond of a sudden bump. That needs a soft pad.

Nothing was measured on hardware. The firmware is real. The motor, contact, sensor and serial hardware around it are our simulation. This is the second version: a reviewer found ten problems in the first, [listed below](#what-the-review-changed).

## Terms

- **gf**, gram-force: the weight of one gram, 9.81 mN.
- **Load cell:** a metal bar with strain gauges that gives millivolts when it bends.
- **Helper:** a small processor board that reads the sensor and sends torque commands to the drive's serial port.
- **Peak to peak:** the full width of the shaking over 0.2 s.
- **Rejects up to:** the fastest disturbance the loop still reduces. Higher is better.
- **Damping:** the part of the control that stops bouncing. It can come from real motor speed, or from how fast the force changes.

## What to build

| | Fingertip | Joint with room for a 47 mm bar |
|---|---|---|
| Sensor | Honeywell FSS005 button, 9.1 × 5.6 × 3.2 mm, 5 N | TAL221 bar, 500 g |
| Converter | ADS131M02 | ADS1220 for slow, quiet loops |
| Processor | NUCLEO-G431KB helper | same |
| Added parts per joint | **$111–130** | **about $45** |

Mounting is not included. $8 of each total is a guess for adapter and wire, and several prices come from search summaries ([prices.csv](../../../independent/commercial/studies/forcesensor/prices.csv)).

Three details matter:

1. **Lower the bridge voltage.** At high gain the ADS131M02 allows inputs only up to its supply minus 1.8 V (data sheet, section 6.3). A sensor fed from 3.3 V sits at 1.65 V, over the 1.5 V limit. A resistor above the sensor fixes it: 200 Ω for the TAL221, 910 Ω for the FSS005.
2. **Split the damping.** Let the drive make 20–50% of it from real motor speed. The helper makes the rest.
3. **Add a lost-contact check to the helper.** Arm it only after first contact, or the finger never approaches. We made that mistake.

## Losing contact

This is the main hazard. The same firmware, motor and held force, after the object vanished:

| Who closes the loop | Motor speed after 50 ms |
|---|---:|
| Drive, with force posing as position (amplifier or fake encoder) | **59 rev/s** |
| Helper, damping from force only | **56 rev/s** |
| Helper, half the damping from motor speed | 2.4 rev/s (4.7 at 100 ms) |
| Helper, split damping and lost-contact check | about 0 |

The drive's speed limit does not help the first row, because it watches the *force* signal.

**A bounded speed can still be too fast.** The example finger is lighter than the emulated motor. In our model its split-damped helper still reaches 24 rev/s, about 0.5 m/s at the fingertip, in 50 ms. The check is needed there, and we tested it only on the emulated motor.

## How fast, and how steady

We chose settings that keep a safety margin at half, normal and double contact stiffness. Then we ran each once on 12 random contacts it had not seen. None swung by more than 10% of the hold. Both routes have the same converter and the same damping choices.

| Loop | Finger, normal / softest | Arm joint, normal / softest | Finger shake with FSS005, typical / worst |
|---|---:|---:|---:|
| Amplifier into the drive | 66 / 39 Hz | 74 / 44 Hz | 0.08 / 0.20 gf |
| Fake encoder into the drive | 53 / 33 Hz | 59 / 34 Hz | 0.02 / 0.06 gf |
| **Helper, 4 kHz** | **66 / 40 Hz** | **56 / 35 Hz** | **0.09 / 0.43 gf** |
| Main computer, 1 kHz, answer in the same cycle | 44 / 21 Hz | 40 / 26 Hz | 0.04 / 0.60 gf |
| Main computer, 1 kHz, one cycle late | 16 / 10 Hz | 16 / 11 Hz | 0.02 / 0.04 gf |
| Main computer, 200 Hz | 9 / 8 Hz | 10 / 7 Hz | 0.01 / 0.01 gf |

- **A helper is 1.3–1.9 times faster than a prompt main computer**, and 3–4 times faster than one that answers a cycle late. If 40 Hz is enough and the computer is prompt, skip the helper.
- **We ran the chosen finger settings in the real firmware too**, for the helper and the prompt computer. Both held at half, normal and double stiffness. The emulated contact bounces at the finger's 35 Hz but has no friction.
- Margins are not large. At a design speed of 60 Hz the helper held. At 85 Hz it swung.
- A 50 µm bump in 1 ms gives 10.2 gf at once on the normal object. No loop trimmed more than 7% from the typical peak.
- Sticky friction can leave force more than 10% of the bump away after 0.4 s, on some contacts.

**The load cell with the fast converter shakes too much.** With the TAL221 the 4 kHz helper shakes the finger by 3.1 gf typical and 3.9 gf worst. Slowing it to 6–11 Hz still left 0.8 gf. The cause is uneven command timing. Commands typically take 142 µs to act, but one in ten takes 185 to 539 µs. Noisy commands then stop cancelling each other. The firmware shook by 1.0% of the hold (rms). Our model gives 0.85% with uneven timing and 0.12% without.

These TAL221 combinations stayed under 0.5 gf in our model: the ADS1220 with a helper (18 / 12 Hz, 0.10 / 0.45 gf), and the amplifier into the drive (70 / 41 Hz, 0.11 / 0.28 gf). The second has the runaway problem above.

## Slow errors are larger than the noise

At a 100 gf hold. Maker's figures, turned into force by us:

| Error | TAL221 + ADS131M02 | FSS005 + ADS131M02 |
|---|---:|---:|
| Sensor zero, per 10 °C | 0.5 gf | 0.28 gf |
| Converter zero, per 10 °C | **0.77 gf** | 0.02 gf |
| Sensor sensitivity, per 10 °C | 0.1 gf | **2.0 gf** |
| Hysteresis or repeatability | 0.25 gf | **1.0 gf** |
| Supply changes by 0.25% | 0.25 gf | 0.25 gf |

- The ADS131M02 has only an internal reference, so a supply change looks like force. Its second channel can measure the supply. The ADS1220 can use the supply as its reference and avoids this.
- The TAL221 also creeps 0.25 gf in 3 minutes. The weakest one its maker allows gives 27% more noise.
- Zero in free air before each touch. That does not help during a long grip.
- Magnet-in-rubber pads suit touch and slip. [One published pad](https://eprints.whiterose.ac.uk/104227/) reached 0.145 gf, with up to 3.4% hysteresis.

## Which open firmware can do this

Only moteus was run. The rest is read from source ([exact lines](../../../independent/commercial/studies/forcesensor/sources.json)). None has a driver for common load-cell chips that we found.

| Firmware | Ways in without new firmware |
|---|---|
| moteus c1, n1, x1 | Sine/cosine pins or a fake AksIM-2 encoder; serial torque commands; CAN. All four held force on all three boards |
| ODrive 0.5.6 | Control can use the *other* axis's encoder input as sine/cosine at 8 kHz, in steps of 1/1000 radian. Or serial or CAN torque commands |
| VESC | Current commands over its packet protocol; scripts that read analog, serial, I2C and CAN; compiled add-ons |
| SimpleFOC | Your own function reads any sensor and returns the current request |

On ODrive, motor speed would come from the force signal too, so expect the same runaway. On moteus, analog is refused on aux1 pins D and E.

## Other failures, seen in the real firmware

| Failure | What happened | Defence |
|---|---|---|
| Amplifier wire broken | The motor pushed 32 times harder than asked, with no fault | Set `servo.fault_position_error`; it then stopped. It does **not** catch lost contact |
| Fake encoder silent | Old force trusted for 0.2 s, then a stop | Shorten `timeout_s` (not tested) |
| Helper silent | The drive left force control by itself. Force never rose more than 21% | Keep the drive's timeout on |
| Amplifier powered after the drive | Wrong zero learned, motor ran away | Power the sensor first |
| Fake encoder reports exactly zero at start | Drive refuses to run | Offset the zero |
| Serial port left at its default speed | One command takes 391 µs, too long for 4 kHz | Set 3 Mbit/s |

## Does this need custom hardware?

**No custom motor controller is needed for the force loop.** The remaining gaps are the sensor, a soft pad and a safe response to lost contact. A custom motor board fixes neither of the first two. The third is software in the helper, or a small change to open firmware. Custom hardware would tidy the wiring and avoid uneven serial timing, which a force mode in open firmware could also do.

## What the review changed

We checked each objection against the source or data sheet, or by running it.

| Objection | Verdict |
|---|---|
| The fast helper settings lose the speed protection | **Right.** 56 rev/s. Split damping is now recommended and run in the firmware |
| Converter input range exceeded | **Right.** The suggested 3.0 V leaves no room, so we use 2.8 V. A check now covers every pair |
| Load cell does not fit | **Right.** We named and priced one that does |
| Helper against bus was unfair | **Right.** The advantage fell from "four times" to 1.3–1.9 |
| ODrive and VESC routes missed | **Right**, by reading |
| Shake quoted in mixed units | **Right, and worse than the review said.** It gave 0.5–1.8 gf. Uneven timing makes it 3–4 gf |
| Converter drift and supply left out | **Right.** Added |
| Amplifier input below its guaranteed range | **Right.** The sensor now runs from 5 V |
| Emulated load and zero noise not stated | **Mostly right.** Three routes had no noise. The amplifier route already did. All have it now |
| Only normal stiffness shown | **Right.** Both are shown |

No objection was rejected outright.

## What this does not show

- That it works on hardware. No drive, motor, sensor or cable was tested. The emulator has no serial port, so we wrote that part.
- Finger behaviour in the firmware. The emulated motor is a bare rotor on a spring, with no gears or friction. At its small movement one encoder count is 3.5% of the held force, so speed damping hunts within a count. That made the ADS1220 settings shake 3.8% there, so the 0.10 gf above rests on our model alone.
- The amplifier with a real pin. Its output must be clamped to 3.3 V. We did not verify what the pin tolerates, or noise beside the power stage.
- How the FSS005 behaves under a rubber pad or a sideways push. Its low-frequency noise is not published in the sheet we read.
- A fast-retreating object. It might trip the lost-contact check.
- Uneven timing below 4 kHz. There our model shows up to 1.6 times less shake than the firmware.
- The arm joint in detail. Its contact stiffness and 50 N·m torque arm are our estimates. So is the finger's rotor inertia.

## Reproduce

From `independent/commercial`, after the shared emulator and firmware builds:

```
studies/forcesensor/build.sh
for g in boards n1 x1 delay c1 damping faster slower loss guard finger_helper finger_bus jitter jitter2 fault; do RTIMEOUT=280 bin/light python3 -B studies/forcesensor/emulate.py $g; done
RTIMEOUT=400 bin/light python3 -B studies/forcesensor/model.py
bin/light python3 -B -m unittest tests.test_forcesensor
```

Results: [emulated.json](../../../independent/commercial/studies/forcesensor/emulated.json), [model.json](../../../independent/commercial/studies/forcesensor/model.json). Data sheets: [receipts.json](../../../independent/commercial/studies/forcesensor/receipts.json). Project figures use pin `b4a9646`; moteus is `dfd74db`.
