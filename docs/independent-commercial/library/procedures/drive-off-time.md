**Not yet approved for use: desk study, never carried out.**

# Drive-off time: three stop signals, one question. When is the motor current really zero?

2026-12-23, corrected the same day after a [safety review](drive-off-time-REVIEW.md). **Nothing was bought, run or measured.** Expected values are hand sums, or our simulation where it says so.

**Expect 0.03 to 0.08 ms after the reset order, 0.08 to 0.15 ms after the stop wire opens, and 0.4 to 0.5 ms after the health wire goes quiet.** (moteus x1, 12 V.) Use resistors before a motor. The motor has no arm, gear or load, and sits bolted down behind a fixed cover.

**The most dangerous step is the calibration, not the stop test.** The motor then turns fast, and the drive's time limit does not work.

**Nobody touches the motor, its cover or the wiring while the supply is on.** This procedure gives no certified stop and protects nobody.

## What it decides

| Signal | If it passes | If it fails |
|---|---|---|
| **Reset low** | The reset lead stays in the plan | [RECOMMENDATION](../../RECOMMENDATION.md) result 1: look for a drive with a proper stop input |
| **Stop wire open** | The wire may serve for planned stops, on an unloaded motor | Keep only the reset lead. Repair the patch |
| **Health wire quiet** | A timer chip can turn a missing pulse into a reset | Change the timer values, or the receiver |

**This does not clear a loaded joint.** The brake needs 24 to 32 ms in our simulation, roughly 50 times longer than the slowest result here.

**It also leaves out a frozen processor.** Here the program is healthy, and we break the wire. Freezing the program needs a debug probe and an experienced helper: [MEASURE](../../MEASURE.md) test 3. Result 1 of RECOMMENDATION is about a *frozen* drive. So a fail here is enough to act on, but a pass is only half the answer.

## Words

- **Health wire:** the drive flips this wire at the end of every healthy control step. It is quiet when the flips stop.
- **Stop wire:** the drive runs only while this wire is held low.
- **Reset lead:** a wire to pin 2 of the drive's debug plug. Low means that the processor restarts and lets go of the transistors.
- **Control step:** one run of the motor code. 33 µs on c1, 67 µs on x1 ([FAULTWIRE](../../topics/FAULTWIRE.md)).
- **Phase:** one of the three motor wires, A, B and C.
- **Bus:** the drive's own plus wire, behind the diode, with its capacitors.
- **Off** and **shorted:** off means that all six transistors have let go. Shorted means that all three phases are joined to plus or minus, which brakes a motor.
- **Trigger box:** a small breadboard circuit, described below, that gives one clean "stop" edge.
- **ORDER:** the box's output that goes high when you flip the switch. **t = 0** for the reset and stop-wire tests.
- **c1** always means the drive in this text. The command option is written as "`c` with 5 A" outside the command lines.

## Six facts that shape the test

1. **A free motor draws almost no current, so there would be nothing to time.** The option `c` in `d pos` sends a fixed current that holds the rotor still. It works inside position mode, so the time limit still counts, and so do the health pulses.
   *Source:* moteus `docs/protocol/diagnostic.md`, "d pos"; `fw/bldc_servo_control.h` 1304–1317 and 1805–1809; our `first.patch`, `kHealthy`. *Type:* code reading. *Confidence:* high for the code, untested on a board.
2. **A command typed by hand has no time limit unless you add one.** Always type `t10`: the drive then lets go after 10 s by itself. After that it ignores new `d pos` commands until it gets `d stop`.
   *Source:* `fw/board_debug.cc` 712–713; `docs/protocol/diagnostic.md`, "d tmt"; `fw/bldc_servo_control.h` 1755. *Type:* code reading. *Confidence:* high.
3. **The drive arrives with position limits of −0.01 and +0.01 turn.** A start outside them is fault 39. With a start inside them, a "turn slowly" command stays stuck at 0.01 turn, while the current looks right. So this test switches the limits off, and writes them back at the end.
   *Source:* `fw/bldc_servo_structs.h` 784–785; `fw/bldc_servo_control.h` 1728–1733; `fw/bldc_servo_position.h` 814–820; `fw/error.h` 43. *Type:* code reading. *Confidence:* high.
4. **Calibration has no time limit in the drive.** The maker's tool uses `d pwm` and `d vdq`. The drive's time limit works only in position and stay-within-bounds modes. If the computer hangs or its cable falls out, the motor goes on turning until the supply is cut.
   *Source:* `lib/python/moteus/moteus_tool.py` 1836, 1915, 2498; `fw/bldc_servo_control.h` 1805–1809. *Type:* code reading. *Confidence:* high.
5. **As delivered, the drive does not let go at once after a time-out, a `d stop` or a fault of its own.** It first steers the current to zero for 192 control steps: 6.4 ms on c1, 12.8 ms on x1. With 0 motor poles that would also raise fault 36 after every time-out. `servo.cooldown_cycles 64` removes the wait. The reset lead and our stop wire do not wait in either case.
   *Source:* `fw/bldc_servo_structs.h` 694–695; `fw/bldc_servo_control.h` 944–946 and 1565–1574; our `first.patch`, `ISR_ExtStop`; [PACKAGE](../../topics/PACKAGE.md). *Type:* code reading. *Confidence:* high for the code, untested on a board.
6. **The drive cannot measure this itself.** After a reset it reports nothing. Use separate current sensors.

**Danger: the letter `o` instead of `c`.** `o3` puts 3 V on the winding. By hand, 3 V ÷ (24 mΩ winding + 3.1 mΩ drive, our model's figure) = 111 A. The maker says that this mode does not use the current sensing (`docs/reference/configuration.md`, `servo.fixed_voltage_mode`). A small supply cannot keep that up: 1.5 × 111² × 0.0271 = 501 W, and the capacitors hold 0.24 J, enough for about 0.5 ms. It is still a hard kick. **Use `o` only with resistors, and `c` only with the motor.**

**Paste commands from a card, never type them from memory.** Make one card for the resistors and another for the motor. The motor card has no line with an `o` option.

## Parts and instruments

| Item | Needed | Price seen |
|---|---|---|
| moteus c1 | The first, cheapest drive | [$69](https://mjbots.com/products/moteus-c1), 2026-12-23 |
| moteus x1 | The one that counts. It has another driver chip | $175 in a search result, page not opened. Our older figure: $197 with fan |
| ODrive M8325s motor | 24 mΩ, 9.9 µH, 20 pole pairs. Whether it comes with the magnet that the x1 needs is unverified | $149 ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)) |
| Rigid mount for x1 and motor | Holds the drive centred behind the rotor's magnet, about 2 mm of air (maker, `docs/guides/mechanical-setup.md`) | not looked up |
| Four-channel oscilloscope | 10 million readings a second on all channels, single trigger | [DHO804, $459](https://www.rigolna.com/products/rigol-digital-oscilloscopes/dho800/): 70 MHz, 1.25 billion readings a second. $373 seen elsewhere |
| Two current sensors | ±20 A, under 10 µs | [Pololu 4045, $9.95 each](https://www.pololu.com/product/4045): 100 mV per ampere, 4 µs typical, for use below 30 V |
| Three resistors | 10 Ω, 10 W | not looked up |
| Two resistors for the joined point | 1 kΩ, 0.25 W | cents |
| Bench supply | 12 V with a current limit you can set | $50–150, estimate in MEASURE |
| USB-to-CAN adapter | The maker's | $39 (MEASURE) |
| Maker's SWD programmer | Rescues a board after a failed update | Shop refused us |
| Series diode | At least 5 A and 60 V, our choice | with the next two: $15–60 |
| Capacitor | 2.2 mF, 50 V or more | |
| Discharge resistor | 470 Ω, **10 W** | |
| Fuse 5 A, supply switch | As in MEASURE | |
| Meter | 0.1 V, 1 Ω | $20–60 |
| Trigger box parts | Below | not looked up. A few dollars each at most, our guess |
| Bolt-down plate, fixed cover, eye protection | Cover needs a tool to remove. It must let you see the rotor | part of $25–90 (MEASURE) |

**Why 10 W for the discharge resistor?** At 12 V it burns 0.31 W. At 51 V, the worst sum below, it burns 51² ÷ 470 = 5.5 W.

### Trigger box

Run it from the drive's own 3.3 V and 5 V outputs. A c1 gives 50 mA and 100 mA, an x1 100 mA and 200 mA (maker, `docs/reference/hardware.md`). The logic chips take 3.3 V, the current sensors 5 V. All are small chips, so buy them on adapter boards.

| Part of the box | Parts | Job |
|---|---|---|
| Clean edge | Toggle switch, 10 kΩ, 1 µF, one SN74LVC1G17 | Gives ORDER, without contact bounce |
| Inverse | SN74LVC1G14 | RUN, the opposite of ORDER |
| Reset pull | BSS138, 1 kΩ and 10 nF at its gate, 100 kΩ gate to ground, 100 Ω to pin 2 | Pulls reset low |
| Stop wire | BSS138 driven by RUN, 4.7 kΩ from the wire to 3.3 V | Wire low while RUN is high |
| Health receiver | BREAK switch in the wire, then 1 kΩ to ground, 10 kΩ and 2.2 nF, SN74LVC1G17, timer SN74LVC1G123 with 36 kΩ and 10 nF | Timer output stays high while pulses arrive |
| Arming | SN74LVC1G14 on the timer output, then SN74LVC1G08 with an ARM switch | Lets a quiet wire pull reset only when armed |
| Quiet supply | 0.1 µF from supply to ground, close to **every** chip (TI SN74LVC1G17 data sheet, power supply section) | Keeps motor noise from causing false trips |

**Four jumper settings. Move jumpers only with the supply off and the bus below 1 V.**

| Setting | What pulls reset | Stop wire |
|---|---|---|
| Reset | ORDER | tied to ground |
| Stop wire | nothing | the RUN transistor |
| Health wire | the arming output | tied to ground |
| **Calibration** | **nothing. ARM off** | tied to ground |

- Without the ties to ground, flipping the switch would send two stop signals at once.
- The health wire is quiet during calibration (`first.patch`, `kHealthy`). An armed box would then reset the drive in the middle of it.
- **Timer pins:** A (1) to ground, B (2) to the pulses, CLR (3) to 3.3 V, Q (5) is the output. The capacitor sits between 6 and 7, the resistor from 7 to 3.3 V. TI SCES586E pp. 1 and 3.
- **Why 36 kΩ and 10 nF?** The timer restarts on rising edges only. Our older 0.23 ms could stop a healthy x1 ([relay](../stopboards/relay.md), finding 3).
- **Why an ARM switch?** Before the motor runs there are no pulses. Without ARM the box would hold the drive in reset for ever.
- **The BSS138 is only just suitable.** It switches on at 0.8 to 1.5 V (onsemi BSS138 p. 2). [RESETSTOP](../../topics/RESETSTOP.md) rule 3 asks for 1.0 V or more, so [STOPBOARD](../../topics/STOPBOARD.md) contradicts it. Here a false trip only spoils one reading.
- Its data sheet gives its on-resistance at 4.5 V (6 Ω at most) and not at 3.3 V. Step 9 checks it.

## Wiring

**Power:** supply plus, fuse, switch, diode, then the drive. The 2.2 mF capacitor and the 470 Ω resistor sit across the drive's plus and minus, on the drive's side of the diode, **inside the cover**. No battery.

**Ground:** one star point at the drive's minus. Scope clips go only there. A scope clip is usually joined to mains earth. The USB adapter may join the drive's minus to earth as well: we could not find out whether it is isolated. So a clip on any other wire can be a hard short, even with a floating supply. **Never move a clip with the supply on.**

**Reset:** box to debug plug pin 2. Box ground to pin 4 ([VETO](../../VETO.md)). **The SWD programmer uses the same plug.** Only one of the two is fitted. Change over only with the supply off and the bus below 1 V. Whether the programmer feeds power into the drive is unverified.

**Stop and health:** AUX1 pin D is stop, pin E is health ([FAULTWIRE](../../topics/FAULTWIRE.md)). Find both, and the 3.3 V and 5 V outputs, on the maker's drawing for your board. Confirm ground with a meter. **Leave D and E unconnected in stage 1.** With the maker's program the x1 uses AUX1 as a serial port (`docs/reference/configuration.md`, `uart.mode`).

**Load, stage 1 and 2:** the three 10 Ω resistors, one end each to A, B and C, other ends joined. **From the joined point, 1 kΩ to the drive's plus and 1 kΩ to its minus.**

**Why the two 1 kΩ resistors?** Without them "off" and "shorted" look the same: both traces go flat. With them, by hand:

| State | A and B read |
|---|---|
| Off | about half the bus, near 6 V |
| Shorted to minus | 0 V |
| Shorted to plus | the bus, near 12 V |

They carry 12 V ÷ 2 kΩ = 6 mA and burn 36 mW each. The review proposed 10 kΩ. We chose 1 kΩ, because the drive's own transistors add capacitance to each phase. Per 1 nF, half of 10 kΩ gives a 5 µs delay, half of 1 kΩ only 0.5 µs. The real capacitance is unverified.

**Load, stage 3:** motor wires A and B each pass through one current sensor. C goes straight to the motor.

| Scope channel | Resistors | Motor |
|---|---|---|
| 1 | ORDER (health test: health wire at the box, after BREAK) | the same |
| 2 | Pin 2, or the stop wire, or the arming output | the same |
| 3 | Phase A | Current sensor A |
| 4 | Phase B | Current sensor B |

Use ×10 probes.

## Check before power

- [ ] Two people have looked at plus and minus, or you have three times. The drive has **no** reverse protection (maker, `electrical-setup.md`).
- [ ] **Capacitor the right way round, checked by a second look.** On most parts the stripe marks minus. Check your part's own data sheet. Fitted backwards it can burst, and the 5 A fuse will not blow on a 0.5 A supply.
- [ ] Diode: its band points towards the drive.
- [ ] Meter: plus to minus is not a short.
- [ ] **Meter: debug pin 2 to pin 4 is not a short.** If it is, stop: the reset lead would do nothing.
- [ ] Meter: no resistor or motor wire touches minus or the plate.
- [ ] Scope and USB plugged in, clips fitted: each clip reads near 0 Ω to the drive's minus, and not to its plus.
- [ ] BREAK closed, ARM off, switch at RUN, jumpers as the step says.
- [ ] Motor stage: bolted down, drive mounted rigidly behind the magnet, rotor bare, cover screwed on. No gap over 6 mm. No key, hub or tape on the rotor. A pen mark on its face.
- [ ] Motor stage: the resistor card with the `o` commands is out of the room.
- [ ] No rings or watch. Eye protection on.
- [ ] The supply switch is within reach, outside the cover.

**Set the supply to 12 V before you connect it.** Limit 0.1 A for the first switch-on, then 0.5 A.

**Why 12 V?** The motor can then reach about 1,200 rpm if everything goes wrong, with ½ × 5.33e-4 × 126² = 4.2 J in the rotor. At 24 V it would be 17 J. (Rotor inertia is our estimate.)

**What 0.5 A still allows:** 6 W, about 12 A in a stalled winding, or 1.0 N·m. That can twist a loose motor off the bench.

**Where braking energy goes.** The diode keeps it out of the supply, so it stays in 2.2 mF + 1.2 mF = 3.4 mF. Worst case, no losses, from 12 V:

| Rotor speed | Energy | Bus rises to |
|---|---:|---:|
| 12 turns a second, the calibration's target | 1.5 J | √(144 + 2 × 1.5 ÷ 0.0034) = **32 V** |
| 1,200 rpm | 4.2 J | √(144 + 2 × 4.2 ÷ 0.0034) = **51 V** |

51 V is over the capacitor's 50 V, over the sensor's 30 V and close to the x1's 54 V. The real rise should be smaller, because the winding burns part of it. The delivered x1 lets go only at 56 V. **So the 17 V limit goes in before the first turn.** It makes the drive fault and let go in every running mode (`fw/bldc_servo_control.h` 1786–1789). The regeneration limit alone is not enough: we found it only in the position law, not in the calibration modes or under the `c` option.

## Steps

**Three rules for every recording**

- Send `d stop` before every new `d pos`.
- Flip the switch within 5 s of the command.
- **Count it only if the output is seen working right up to t = 0:** switching with resistors, at least 2.5 A with the motor. Otherwise the 10 s limit may have ended it, which looks like a perfect stop. Reject it and write down why.

### Stage 1. Reset only, resistors, maker's program

Start with the c1. Then do the whole stage again with the x1. **A pass on the c1 does not clear the x1.**

1. Supply off. Connect resistors, box, CAN adapter and probes. Jumpers to "reset". AUX1 D and E unconnected.
2. Supply on, 0.1 A limit. **The supply will sit in its limit for up to about 2 s while the capacitors fill.** By hand, 3.4 mF × 12 V ÷ 0.074 A = 0.55 s. Then expect about 12 V and a small steady current. Off again if it is still in the limit after 2 s, or if anything warms or smells. Whether an x1 starts on 0.1 A is unverified.
3. Raise the limit to 0.5 A. Save the settings as delivered: `python3 -m moteus.moteus_tool --target 1 --dump-config > before.cfg`. Then start the maker's `tview`. The drive must report mode 0 and fault 0.
4. Send these, then `conf write`, because every reset wipes unsaved settings. Wait 1 s before anything else: never reset during a save.
   - `conf set servo.timeout_mode 0`, so that a time-out means "off"
   - `conf set servo.cooldown_cycles 64`, so that it lets go at once (fact 5)
   - `conf set servopos.position_min nan` and `conf set servopos.position_max nan`, for this bench only
5. Read all four back with `conf get`. Also `conf get motor.poles`. On a new board we expect 0, and the 3 V then goes to phase A. A board calibrated before may send it to other phases: then watch whichever phase switches.
6. **Time-out test.** Send `d pos 0 0 0 o3 t2`. Phase A should switch for 2 s, then stop by itself at about 6 V. If it goes on, switch off and stop the day.
7. If a fault appears instead, write down its number and stop. By code reading, a drive with 0 poles accepts this command. Nobody has tried it.
8. Scope: single trigger on ORDER rising, 20 µs per division, 10 million readings a second or more.
9. `d stop`. Flip the switch with the output off. Pin 2 must fall below 0.3 V and stay there. **Check that the 3.3 V output stays up.** Record the resting level of A and B: that is your "off" level. Flip back.
10. Send `d pos 0 0 0 o3 t10`. Flip the switch within 5 s.
11. Read two times from ORDER: pin 2 below 0.99 V, and the last switching edge on A or B. **A and B must then go to the "off" level.** If they stay at 0 V or 12 V, the drive is shorted, not off. That is a fail.
12. Look at 100 ms after ORDER in a second, slower recording. Nothing may switch again.
13. `d stop`, then flip back to RUN. The drive restarts. It must stay in mode 0 for 10 s without a command.
14. Repeat steps 10 to 13 until you have 20 good recordings.

### Stage 2. All three signals, resistors, patched program

15. Load `first.patch`, exactly as [PATCHREVIEW](../../topics/PATCHREVIEW.md) says. **Not the older separate patches:** with those the stop wire can go dead without a word.
16. Set `aux1.uart.mode 0`, `aux1.pins.3.mode 0`, `aux1.pins.4.mode 0`, `ext_wire.stop_pin 13`, `ext_wire.health_pin 14`. Check that the four settings of step 4 are still there. Then `conf write`, wait 1 s, supply off, bus below 1 V. Now connect D and E.
17. Jumpers to "health wire", ARM off, supply on. `d pos 0 0 0 o3 t10`. The health wire must show a square wave: about 15 kHz on c1, 7.5 kHz on x1.
18. **Stop wire:** supply off, jumpers to "stop wire", supply on. Start the output, flip the switch, read the last edge and the "off" level on A and B. The health wire must go quiet too, and the drive must report fault 66. 20 times.
19. **Health wire:** supply off, jumpers to "health wire", supply on. Trigger on the arming output, with 0.6 ms shown before it. Start the output, switch ARM on, then open BREAK, all within 5 s. **t = 0 is the last rising edge on channel 1.** A bouncing switch does no harm, because only the last edge counts. 20 times.
20. After each one: ARM off, BREAK closed, wait for the restart, `d stop`.

**Go on only if every recording so far is a pass.**

### Stage 3. x1 with the free motor

**Not alone.** MEASURE and [FIRSTJOINT](../../topics/FIRSTJOINT.md) step 11 forbid a reset test with a motor without a helper. Their main reason is the halted program, which we leave out. We keep the rule until the owner changes it.

21. Supply off, bus below 1 V. Take the resistors off. Fit motor, x1 and sensors as listed under "Check before power". **Jumpers to "calibration".** Close the cover.
22. **Set the limits before the first turn.** Supply on. Send `d stop`, then:
    - `conf set servo.max_voltage 17`
    - `conf set servo.max_regen_power_W 0`
    - `conf set servo.timeout_mode 0`
    - `conf set servo.cooldown_cycles 64`
    - `conf set servopos.position_min nan` and `conf set servopos.position_max nan`
    - `conf write`, wait 1 s, supply off and on
23. **Read all six back with `conf get`. If one is wrong, do not calibrate.**
24. Calibrate with less power than the maker's default: `python3 -m moteus.moteus_tool --target 1 --calibrate --cal-motor-power 3`. **The motor spins fast in both directions, up to about 12 turns a second.** Everyone stays back. One person keeps a hand on the supply switch, because the drive has no time limit here (fact 4).
25. Watch the supply. If it goes into its limit, or the drive reports a fault, switch off. Do not use that calibration.
26. `d stop`. Set `servo.max_current_A 6`, `conf write`, wait 1 s, supply off and on. Read back the six settings of step 22 and this one: the tool changes the position limits while it works, and writes them back.
27. **Time-out test:** `d pos nan 0 0 c1 t2`. The rotor may jump up to 9 degrees, then stands still. The current ends after 2 s. `d stop`.
28. `d pos nan 0 0 c5 t10`. Read both sensors. At least one must show 2.5 A or more. The supply current should rise by only about 0.1 A.
29. Do the three tests as before, with the jumpers for each: reset, stop wire, health wire. 20 of each, then 100 if all 20 pass. Read the last moment when A **or** B is more than 0.5 A from its own zero. Take that zero from the same recording, 1 ms after the end.
30. **Phase C once:** supply off, bus below 1 V, move sensor B to wire C. 20 more reset tests. With A and B both under 0.5 A, C can still carry almost 1.0 A. Move the sensor back.
31. **Turning slowly:** `d pos nan 1 0 c5 a2 t10`. One turn a second. **Watch the pen mark and write down that it turned.** Without that note the recording does not count. Repeat each test 20 times. The rotor may coast for a moment.
32. `d stop`. **Write the old position limits back** from `before.cfg` (delivered: −0.01 and 0.01). Keep the safer limits of step 22. Then `conf write`, wait 1 s. Supply off. Go to "Make it safe".

**Never send an old position after a reset.** The drive has forgotten its turn, and in our emulator it drove three full turns. With the limits off, nothing else holds it back. All commands with the motor use `nan`, which means "from where you are".

**Why 3 W?** The maker's default is 7.5 W in the motor (`moteus_tool.py` 2963), but 12 V × 0.5 A is only 6 W.

| Setting | Winding current, √(P ÷ (1.5 × 0.0271)) | Torque at 0.083 N·m/A |
|---:|---:|---:|
| 7.5 W | 13.6 A | 1.1 N·m |
| 3 W | 8.6 A | 0.7 N·m |

Whether 3 W gives a good calibration is unverified.

## Expected readings, by hand

**Current dying away.** With all transistors off, one winding in line with two side by side sees the supply voltage: 1.5 × 9.9 µH = 14.9 µH. From 5 A down to 0.5 A at 12 V: 14.9 µH × 4.5 A ÷ 12 V = **5.6 µs**. The diodes make it slightly faster.

**Pin 2.** 0.1 µF through 106 Ω, from 3.3 V to 0.99 V: 10.6 µs × ln(3.3 ÷ 0.99) = **12.8 µs**. The limit 0.3 × 3.3 V is from ST DS12288 p. 133.

**Gate filter.** 10 µs × ln(3.3 ÷ (3.3 − 0.8 to 1.5)) = **3 to 6 µs**.

| From t = 0 | Reset | Stop wire, x1 | Health wire |
|---|---:|---:|---:|
| Receiver filter | – | – | 15–23 µs |
| Timer, 36 kΩ and 10 nF | – | – | 340–420 µs |
| Gate filter | 3–6 µs | – | 3–6 µs |
| Drive lets go | 15–61 µs | 67–140 µs | 15–61 µs |
| Current falls to 0.5 A | 6 µs | 6 µs | 6 µs |
| Sensor delay | 4 µs | 4 µs | 4 µs |
| **Reading, motor** | **28–77 µs** | **77–150 µs** | **0.38–0.52 ms** |
| **Reading, resistors** | 18–67 µs | c1 33–70, x1 67–140 µs | 0.37–0.51 ms |

- 15 and 61 µs: our simulation, typical and worst corner, with **no guaranteed maximum** (RESETSTOP).
- 140 µs and 70 µs: our emulator's slowest. The low ends are one control step.
- Timer: TI gives 100 to 110 µs at 10 kΩ and 10 nF (p. 7). Scaled by 3.6, with 1 % and 5 % parts. TI does not test 36 kΩ.
- **Resistor readings can end early.** For up to 11 µs on c1 and 21 µs on x1, all outputs are equally high or low and the last edge is not yet the "off". (3 V steps, 12 V supply: 31 % of one switching period.) The move to the "off" level should show the true moment. Until that has been seen on a board, the pass limits below allow for the hidden time.

**Resistor stage, as a check:** phase A should average 4.5 V above B and C. A's resistor carries 0.30 A. All three burn 1.35 W.

### Table to fill in

| | Drive, serial | Load | Trials | Fastest | Middle | Slowest | Went to "off" level? | Came back on? |
|---|---|---|---:|---:|---:|---:|---|---|
| Reset | c1 | resistors | 20 | | | | | |
| Reset | x1 | resistors | 20 | | | | | |
| Stop wire | c1 | resistors | 20 | | | | | |
| Stop wire | x1 | resistors | 20 | | | | | |
| Health wire | c1 | resistors | 20 | | | | | |
| Health wire | x1 | resistors | 20 | | | | | |
| Reset | x1 | motor still | 100 | | | | – | |
| Stop wire | x1 | motor still | 100 | | | | – | |
| Health wire | x1 | motor still | 100 | | | | – | |
| Reset, sensor on C | x1 | motor still | 20 | | | | – | |
| Each of the three | x1 | motor turning, mark seen to turn | 20 | | | | – | |

Also note: date, room temperature, supply voltage, program version, both sensor zeros, pin 2 time, the "off" level, and every recording you rejected with the reason.

## Pass, fail, cannot tell

Judge the **slowest** recording, never the average. These limits are our choice, made before any data. The base limits are 100, 300 and 600 µs. We take off what the reading can be short by: 4 µs with the motor, 11 + 1 µs on c1 and 21 + 1 µs on x1 with resistors.

| | Pass, motor | Pass, resistors c1 | Pass, resistors x1 | Cannot tell | Fail |
|---|---:|---:|---:|---|---|
| Reset | all ≤ 96 µs | ≤ 88 µs | ≤ 78 µs | above the pass limit, up to 1,000 µs | any > 1,000 µs |
| Stop wire | all ≤ 296 µs | ≤ 288 µs | ≤ 278 µs | the same | any > 1,000 µs |
| Health wire | all ≤ 596 µs | ≤ 588 µs | ≤ 578 µs | the same | any > 1,000 µs, or a reset while pulses still arrive |

| Any test | |
|---|---|
| Also needed to pass | no output in the next 100 ms, no motion after restart, resistors at the "off" level |
| Cannot tell | recording cut off, noisy, t = 0 unclear, or output not seen up to t = 0 |
| Fail | output or motion comes back without a command, or phases end shorted |

- **Why 100 µs?** RESETSTOP's own bench limit. It leaves 23 µs over our worst corner.
- **Why 300 µs?** FAULTWIRE pulls the reset lead if the pulses have not ended 0.3 ms after the stop wire opened.
- **Why 600 µs?** The slowest hand sum is 520 µs.
- **Why 1,000 µs?** MEASURE's limit.
- **What "zero" means here:** A and B under 0.5 A, so C under 1 A.
- **"Cannot tell" on reset means** that the drive stops, but our model of it is wrong. Find the slow part first: pin 2, or the drive.
- **Faster than the table is also a warning.** You may be looking at the wrong channel, at a command that had already timed out, or at a drive that faulted by itself.

**What 100 passes prove:** with 95 % confidence, fewer than 3 in 100 stops on **this** board are slower. Twenty passes only show fewer than 14 in 100. Neither says anything about other boards.

## Uncertainty

| Source | Size |
|---|---:|
| Sensor delay, 4 µs typical, no maximum printed (Allegro ACS724 p. 5) | ± 3 µs, our allowance |
| Moment when ORDER crosses the trigger level | ± 0.5 µs |
| Sensor noise: 150 µA/√Hz over about 190 kHz = 65 mA, against 0.8 A per µs | ± 0.1 µs |
| Sensor zero: up to 30 mV = 0.3 A when cold (p. 12), removed by reading its own zero | ± 0.1 µs |
| Reading interval at 10 million a second | ± 0.1 µs |
| **Motor stage, added straight** | **± 4 µs** |
| **Resistor stage: hidden "off"** | **up to 11 µs (c1) or 21 µs (x1) too short** |

## Stop at once and switch the supply off if

- current or motion does not end when it should, even once
- the drive moves or switches after a restart without a command
- the supply stays in its limit for more than 2 s at switch-on, or at all at any later time
- the bus passes 16 V, or the drive reports an over-voltage fault (34)
- the motor turns faster than about one turn a second outside calibration, or faster than about 12 during it
- the computer, its program or its cable fails during calibration
- anything smells, smokes, buzzes or is too hot. Judge heat from a distance, not by touch
- the 3.3 V output sags while reset is held
- you are unsure what the last command was

**The supply switch is the way out, not the trigger box.** The box is what we are testing.

**The switch does not stop the motor at once.** The drive can run on its capacitors from 12 V down to 4 V. By hand, ½ × 0.0034 × (144 − 16) = 0.22 J, or about 0.1 s at a guessed 2 W. After that the rotor coasts. So the cover stays on.

At 5 A the windings hold only 0.2 mJ, so cutting the supply during the tests does not harm the drive. That is **not** true at robot currents (RESETSTOP rule 2).

## Make it safe before touching anything

1. `d stop`, then supply off, then its lead unplugged at the supply.
2. Watch the rotor through the cover until it stands still.
3. Wait 10 s. By hand, 470 Ω × 3.4 mF = 1.6 s, so 12 V falls to 1 V in 4 s, and 51 V in 6.3 s.
4. Meter across the drive's plus and minus: **below 1 V**. A dark LED is not proof.
5. Only now open the cover. The resistors may still be hot.

## What it does not show

- A frozen program, a stopped clock, a damaged pin, a failed driver chip or a shorted transistor.
- Current above 5 A, 24 V or 37.8 V, or a motor pushed by a load.
- Long cables and motor noise near a robot.
- The planned stop board. That board waits 3 ms after the pulses end before it resets. In our simulation the push then ends after 4.0 ms, not 0.5.

## Published values to compare with

**We know of no published reset-to-off time for a moteus.** The [methods page](../bench/methods.md) searched and found none. We did not search again. One industrial drive lists 2 ms typical and 5 ms at most for its torque-off input (same page, finding 14).

## Not settled

- Whether a new drive really accepts `d pos ... o3` with 0 poles (step 7).
- Whether the 3.3 V output holds during reset (step 9).
- Whether 3 W and a 0.5 A supply give a good calibration.
- How cleanly the phases move to the "off" level with 1 kΩ.
- Whether the USB adapter is isolated. One generic search did not answer it.
- Whether the motor's own magnet suits the x1, and the shape of the mount.
- Whether a person working alone may do the reset test with a motor, now that no probe is involved. **The owner decides.**
- Prices of the x1, the programmer and the small parts on the day.

## Sources

| Source | Used for |
|---|---|
| moteus source and documents, project copy in `independent/commercial/vendor/moteus` | Commands, limits, time-out, polarity, calibration |
| [TI SN74LVC1G123, SCES586E](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) pp. 1, 3, 7 | Timer pins and time |
| TI SN74LVC1G17 data sheet, power supply section | 0.1 µF at each chip |
| ST DS12288 Rev 6 p. 133 | Reset pin level, 25–55 kΩ pull-up |
| onsemi BSS138 p. 2 | Threshold, on-resistance |
| [Allegro ACS724](https://www.allegromicro.com/-/media/files/datasheets/acs724-datasheet.pdf) pp. 5, 12 | Sensor delay, noise, zero error |
| [Pololu 4045](https://www.pololu.com/product/4045) | Sensor board, 30 V limit |
| [RESETSTOP](../../topics/RESETSTOP.md), [FAULTWIRE](../../topics/FAULTWIRE.md), [PATCHREVIEW](../../topics/PATCHREVIEW.md), [STOPBOARD](../../topics/STOPBOARD.md) | Our simulation and emulator values |
| [Bench report](../bench/REPORT.md), [safety](../bench/safety.md), [final count](../bench/SECOND.md) | Order of tests, cover, discharge, "a c1 pass does not clear the x1" |

## What changed after the review

All 18 points and the wrong numbers were taken up. Items 1 to 4 were checked again in the drive's source, and all four hold.

| Review item | Change |
|---|---|
| 1. Limits after the first spin | 17 V limit, regeneration limit and time-out go in, and are read back, before calibration (steps 22, 23) |
| 2. Calibration power | `--cal-motor-power 3` (step 24) |
| 3. Delivered position limits | Set to `nan` for the bench, written back at the end (steps 4, 22, 32). Pen mark on the rotor |
| 4. Time-out looks like a stop | `d stop` first, flip within 5 s, output visible up to t = 0 |
| 5. Off or shorted | Two resistors at the joined point. **Different from the review:** 1 kΩ, not 10 kΩ |
| 6. Capacitor polarity | On the checklist, with the diode |
| 7–18 | Switch-off delay, mounting, calibration jumpers, AUX1 left open, shared plug, earth path, first switch-on, 10 W resistor, diode rating, command cards, chip capacitors, phase C |
| Wrong numbers | Headline, pass limits, 111 A with its resistance, bus rise to 51 V |

**Found while repairing, not in the review:**

- Calibration runs in modes where the drive's time limit does not work (fact 4). A hung computer leaves the motor turning.
- The delivered cooldown keeps the outputs working for up to 12.8 ms after a time-out or a fault (fact 5). The procedure now sets it to 64.
- The headline's 0.16 ms for the stop wire is now 0.15, as in the table.

## What a second person must check

1. Steps 22 to 26 against the drive's source: does the 17 V fault act during `d pwm` and `d vdq`, and are the settings still there after calibration?
2. Fact 4, and whether the supply switch alone is an acceptable way out of a runaway calibration.
3. Facts 3 and 5, and that the delivered position limits really are back after step 32.
4. The two 1 kΩ resistors: is the "off" level clear of 0 V and 12 V on a real drive?
5. Step 5: that 0 poles lets the `o` command through, and sends it to phase A.
6. The four jumper settings, drawn as a circuit. We have no drawing, only the tables.
7. Capacitor and diode direction on the real parts, and every scope clip.
8. The pass limits, before the first recording.
9. The program version on the bought drive. All code reading here is of our copy.
