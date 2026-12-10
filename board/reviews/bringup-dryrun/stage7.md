# Dry run of BRINGUP.md stage 7: first motor, identify

**What to take away:** stage 7 as written is mostly a command and a table of
tolerances. It leaves out four things a first run needs. It never says to
plug in and check the encoder. It does not warn that the encoder's index
pulse can spoil the sensor offset. It gives no way to check the "current
afterwards" row. And it does not warn that the first second of
identification may trip the lowered hardware trip. Three of its claims are
also wrong or can't be checked as written:

- the motor's data sheet uses other conventions;
- a data sheet has no figure for the sensor's direction or offset;
- "the project has no figure for how fast identification spins a motor" is
  wrong, because `identify.v` sets the speed and it can be worked out.

Nothing was run for this review. Every figure below is read from the
project's files or worked out by hand from them, and each one says where it
comes from. Datasheet pages were read from `docs/datasheets/` for this
review.

Words used here:

- **Line-to-line:** measured between two of the motor's three wires. Most
  motor data sheets give resistance and inductance this way.
- **Per phase:** the figure for one winding of the equivalent star. This is
  what the board measures. Per phase is half the line-to-line figure,
  whichever way the motor is wound.
- **Index pulse (Z):** the encoder's once-per-turn pulse.
- **Electrical turn:** one turn of the magnetic field. A motor with p pole
  pairs makes p electrical turns per turn of its shaft.

## What was read

- `board/dual/BRINGUP.md`: the safety, equipment and settings tables, and stages 6, 7 and 8.
- `board/dual/bringup_check.py`: how the stage 7 table and `I_CAL` = 4 A are made (lines 412-416, 727-733).
- `sim/16_identify/README.md` (lesson 16).
- `fpga/dual/rtl/identify.v`, `channel_core.v`, `motion.v`, `foc_core2.v`, `fpga/trial/rtl/quad_enc.v` and `safety.v`.
- `host/motorctl/cli.py`, `controller.py` (identify, enable, stop) and `identify.py`. Also `registers.py`.
- `sim/14_closed_loop/sim.cpp` line 498, where the simulation ties `enc_z` to 0.
- `board/dual/circuit.py` block 8 (the encoder ports).
- The pads, as placed in `board/dual/kicad/dual.kicad_pcb`:

  | Pads | What they are | Where |
  |---|---|---|
  | J1, J2, J3 | MOTOR 1 A/B/C (`M1_MOT_A`...), 6 mm² solder-wire pads | top edge, F.Cu |
  | J4, J5, J6 | MOTOR 2 A/B/C | top edge, F.Cu |
  | J10 / J11 | MOTOR 1 / 2 ENCODER, JST GH 10-pin | |
  | JP1, JP2, JP3 | motor 1's end-resistor jumpers for A, B and Z | |
  | JP4, JP5, JP6 | motor 2's end-resistor jumpers for A, B and Z | |
  | U48 / U50 | encoder receivers. Pin 3 = A, pin 5 = B, pin 11 = Z to the FPGA (AM26LV32E p3, pin table) | |
  | R143 / R144 | 0.27 Ω, 1206, connector side = `M<n>_+5V_ENC` | |
  | R43 / R92 | 18.7 kΩ, 0603: the test resistors' places | F.Cu |
  | J15 / J16 | BATTERY + (`BATT_P`, before the fuse) and BATTERY − (GND) | |

- Datasheets:
  - IPB027N10N5 p4: R_DS(on) 2.4 mΩ typical, 2.7 mΩ at most, at V_GS = 10 V and 25 °C. This is where `identify.py`'s 3.2 mΩ board path comes from.
  - TPS2553 p6: DBV package, 85 mΩ typical and 95 mΩ at most at 25 °C; 135 mΩ at most from −40 to 125 °C.
  - AM26LV32E p1 and p3: ±200 mV input sensitivity, and the output pins.

## Step by step: what stage 7 says, and whether it holds

| Stage 7 as written | Probe point reachable? | Expected reading right? | Safe limit and stop given? | Wrong reading: meaning and action given? |
|---|---|---|---|---|
| Test resistors stay fitted | Yes: 1.5 kΩ across R43 and R92 (0603, top side). Their thresholds can be re-read at R43's pads (`M1_OC_HI_REF`, `M1_OC_LO_REF`) | Not restated. Should be row 6.1's 1.767 V and 1.551 V | Implied (trip at 8.3 to 13.4 A) | No |
| (missing) connect the motor to J1-J3 and its encoder to J10 | Yes, but no step says to do it | none given | none given | none given |
| "Its rotor must be free" | n/a | n/a | No guard is asked for. The rotor still coasts after the command returns | n/a |
| `identify --current 4 --save motor1.json` | n/a (host). The arguments match `cli.py` (global options come before the subcommand) | 4 A = floor(8.3 / 2) is correct | Supply 24 V and 1.5 A are not restated. No supply current is expected | Flags and timeouts are not explained |
| Table: R within 5 % of the data sheet | Read from the host | **Conventions missing** (per phase against line-to-line, board path, motor leads, temperature). The 5 % is the board's error in simulation, not a data sheet's | n/a | No |
| L within 10 % | same | **Same convention problem.** The data sheet's L is usually measured line-to-line with a small-signal meter | n/a | No |
| Pole pairs, sensor direction exact | same | Pole pairs: a data sheet may give *poles* (twice as many). **Direction: no data sheet has it.** It depends on wiring and how the encoder is fitted | n/a | No |
| Sensor offset within 8 electrical degrees | same | **No data sheet figure exists.** Only agreement between runs can be checked | n/a | No |
| Back-EMF constant within 6 % | same | The data sheet gives Kv (rpm/V). No conversion is given | n/a | No |
| Current afterwards within 5 % | **No step measures it** | none given | none given | none given |
| About 1.1 s | n/a | That is lesson 16, at 5 to 10 A. At 4 A the spin is slower. The host waits up to 5 s | n/a | Timeout not explained |
| "Watch the supply's voltage display; if it rises, clear and use the battery" | Supply display. Also register 28 via `status` | The premise is wrong: identification ends with zero current and coasts. It does not return energy (see gap 7) | `clear` is too slow for a run of about 1 s | Partly |

## Gaps and errors, each with the corrected step

### 1. The encoder is never connected or checked (gap)

`identify.v` measures pole pairs as 6 × 8192 / counts moved. `quad_enc.v`
assumes 8192 counts a turn and marks this "PLACEHOLDER: the encoder is not
chosen". An encoder with any other count gives a wrong pole-pair figure
and nothing flags it. A 4096-count encoder reads twice the pole pairs.

Since the audit, the end-resistor jumpers come open. `circuit.py` block 8
says a single-ended encoder on a bridged jumper "lost counts at speed", and
that is exactly what the spin step needs.

**Corrected step 7.1, before any current:**

- Board unpowered. For a differential encoder, bridge JP1, JP2 and JP3
  (motor 1) or JP4, JP5 and JP6 (motor 2). For a single-ended encoder,
  leave them open (`circuit.py` block 8).
- Plug the encoder into J10 (motor 1) or J11 (motor 2).
- Power up as in stage 6, at 24 V with a 1.5 A limit.
- Measure R143's connector-side pad (`M1_+5V_ENC`) against ground. Use
  R144 for motor 2. The GH connector is too fine to probe when mated.
  - Expect the 5 V rail (row 2.3: 4.85 to 5.17 V) less the encoder's
    current × (0.27 Ω + 0.095 Ω). The switch's 0.095 Ω is TPS2553 p6 at
    25 °C. That is about 18 mV at 50 mA (`circuit.py` block 8).
  - Much lower: the switch is in its limit, which means a short in the
    encoder or its cable. Stop and unplug.
- Turn the rotor slowly by hand through exactly one turn, reading
  `status` before and after.
  - Expect `position` to change by ±1.000 turn, within a few counts.
  - 0.500 or 2.000: the encoder is not 8192 counts a turn. Stop. The FPGA's
    CPR must change before identification means anything.
  - 0: no counts. Check pin 1, the jumpers, and A and B on U48 pins 3 and 5
    with the scope (0 to 3.3 V square waves while turning).
- The sign of the change is not checked. Identification works out the
  direction itself.

### 2. The index pulse resets the count, and this was never simulated (error that can spoil the result)

`quad_enc.v` sets the count to 0 on Z's rising edge. The offset that
identification reads in step 5 is a count. The spin in step 6 then turns
the rotor several turns.

If Z had not yet been passed since power-up, the first Z during the spin
moves the count by up to half a turn. The offset just measured, and the
angle the current loop uses, are then wrong mid-spin. `motion.v` turns the
same reset into a jump in `position`.

The simulation behind lesson 16 holds `enc_z = 0` (`sim/14_closed_loop/sim.cpp`
line 498), so this case has never run.

It works the other way too. With no Z wired, the count's zero is wherever
the rotor sat at power-up. A saved offset in `motor1.json` is then wrong
after any power cycle.

**Corrected step 7.2:**

- After every power-up, turn the rotor by hand through at least two full
  turns before `identify` or `load`.
- With Z wired, `position` jumps once, at the first index pulse, and never
  again.
  - A jump on every turn: the counts per turn are wrong (see gap 1).
  - No jump: Z is not wired or not seen. The scope on U48 pin 11 should
    show one pulse per turn.
- With no Z, identify again after every power-up. Do not `load` a saved
  offset.
- This step is a workaround. The design question, whether identification
  should wait for Z or refuse without it, belongs in `identify.v` and a
  test.

### 3. The data sheet comparison needs conventions (error)

`identify.py` prints resistance "measured" and "without the board's own
3.2 mΩ". The 3.2 mΩ is one MOSFET at 2.7 mΩ at most (IPB027N10N5 p4) plus
the 0.5 mΩ shunt. Both are per phase.

**Corrected comparison rows:**

| Figure | Compare with | Notes |
|---|---|---|
| Resistance | Half the data sheet's line-to-line figure, plus one motor lead's resistance | Use the "without the board's own" value. Motor and leads at room temperature: a warm winding reads higher |
| Inductance | Half the data sheet's line-to-line figure | A sanity check only. Data sheets measure with a small signal, and the board measures along the magnets at the test current (lesson 16, "not covered": saturation, two axes). Repeat runs (step 7.5) are the real check |
| Pole pairs | Half the data sheet's *pole* count (14 poles = 7 pairs) | |
| Back-EMF constant | ψ = 60 / (√3 × 2π × p × Kv), Kv in rpm per volt | This is the convention lesson 16's own figures use: 270 rpm/V and 7 pairs gives 2.917 mV s. A data sheet that is about 1.41 off is using the other convention. The host's "torque" figure is 1.5 × p × ψ (0.0306 N m/A for lesson 16's motor) |

**Better: measure the motor itself first.** This uses equipment already
on the list, and the motor is **not** connected to the board.

- **Resistance, four-wire:** drive supply 2 through two motor leads at a
  set current, for example 3 A. Read the voltage with the meter right at
  the motor's own leads, not at the supply.
  - Per phase = V / I / 2.
  - For lesson 16's motor, 39 mΩ per phase, expect about 0.23 V at 3 A.
- **Back-EMF and pole pairs:** put the scope across two leads and spin the
  rotor by hand. The ground clip can go on a lead because the motor is off
  the board.
  - Turn exactly one turn: the number of cycles is p.
  - From one cycle: ψ = V_peak / (√3 × 2π × f).

These give figures to compare against with the same conventions the board
uses.

### 4. Direction and offset have no data sheet figure (error)

**Corrected step 7.5:**

- Run identification three times, with the rotor left to stop between runs.
  - Direction: the same every time.
  - Pole pairs: the same every time.
  - Offsets: within 8 electrical degrees = 8 / 360 × 8192 / p counts of
    each other. That is ±26 counts for 7 pairs.
  - R, L and ψ: within lesson 16's tolerances of each other.
- A functional direction check: with the rotor free, `torque 1 --seconds 0.2`.
  - Expect a smooth start in one direction, positive speed in the printed
    line, and iq of about 1 A.
  - Jerking or locking means the direction or offset is wrong. `clear` and
    identify again.
  - By hand, lesson 16's motor at 1 A for 0.2 s reaches about
    0.0306 × 1 / 1e-4 × 0.2 = 61 rad/s, about 580 rpm. This uses lesson
    14's rotor inertia of 1e-4 kg m² (hazards table). It is under the
    1,700 rpm in that table.

### 5. "Current afterwards" has no step, and a single clamp reading would be wrong (gap)

At a standstill the three lead currents are steady DC. Their sizes depend
on where the rotor sits: I cos θ, I cos(θ − 120°) and I cos(θ + 120°). One
lead reads 2 A only at certain angles. Stage 6.5 makes the same
single-clamp claim and should be looked at as well.

**Corrected step 7.6:**

- Clamp the rotor, as in stage 8.
- If the board has been off, do step 7.2, then `load motor1.json`.
- Run `torque 2 --seconds 1` (half the test current, as lesson 16 did).
- Clamp each of the three motor wires at J1, J2 and J3 in turn.
- Expect √(2/3 × (a² + b² + c²)) = 2 A within 5 %, plus the clamp's own
  accuracy, and iq (register 10) at 2 A.
- The three currents should add to about zero.
  - If they do not, the clamp is not zeroed, or a lead is miswired.
  - If the size is off but the sum is right, the current scale is wrong:
    go back to row 6.5.

### 6. The supply settings, expected supply current and stop condition are not restated (gap)

The settings table gives 24 V and a 1.5 A limit for stages 6 and 7. Stage
7 should repeat them, with what the supply should read:

- **Board alone:** about 0.17 A. That is row 4.1's 100 mA plus row 5.10's
  69 mA.
- **Holding the test current (steps 1 and 2):** copper loss
  1.5 × 4² × 0.0422 = 1.0 W, so about 0.04 A more.
- **End of the spin:** the loop voltage there is 0.15 × bus / √3 (see gap 7).
  - Power = 1.5 × 0.15 × 24 / √3 × 4 = 12.5 W, so 0.52 A more.
  - In general this is 0.13 × the test current, on any bus.
  - So expect up to about 0.75 A at the end of the spin, under the 1.5 A
    limit.

**Stop condition:** the supply enters its current limit (its CC light). The
bus then sags during the measurement. The host scales R, L and ψ by the
bus it reads afterwards (`identify.py`, module text), so the figures would
be wrong. It also means far more current than expected. Switch off, find
out why, and do not trust that run.

### 7. "No figure for how fast identification spins" is wrong; it does not brake either (error)

In `identify.v`'s SPIN state, the spin stops once the loop's voltage has
risen by 1638 + 3277 = 4915 of 32768 above the hold voltage. That is 15 %
of a full unit. One unit is bus / √3, as written in `foc_core2.v` line 4,
`identify.py` and `run.py`.

So the motor's own voltage, wire to wire, ends near 0.15 × bus, and the
speed is about 0.15 × bus × Kv.

- 24 V with lesson 16's 270 rpm/V motor: about 970 rpm, a little more
  because the voltage is smoothed and lags (64 periods).
- Energy in the rotor, at lesson 14's 1e-4 kg m²: 0.52 J.

Identification ends with the torque current at 0 (DIV4, DONE). The host's
stop then ramps from zero. `channel_core.v` brakes on a stop only while
field weakening is working ("fast"), and field weakening is 0 after reset
(register 6, bits 15:8). So the rotor **coasts**. No energy goes back to
the bus, and the supply's voltage should not rise. If it does, something
is wrong (for example, braking that should not happen): stop.

The rotor keeps spinning for some seconds after the command has returned.

**Corrected text:**

- Identification spins the motor to about 0.15 × 24 V × Kv rpm: about
  970 rpm for 270 rpm/V. Keep hands and loose leads clear until it has
  stopped by itself.
- Do not start another run until the rotor is still. Each start first
  drives the three legs alike, which is a short across a turning motor.
  `channel_core.v` gives this up within a count, so it is brief, but it is
  avoidable.
- Two limits from the same code:
  - The spin must reach its second point within 12,000 periods (0.6 s),
    or the result is "never reached the speed".
  - At 4 A that limits lesson 16's motor to a rotor inertia of about
    7e-4 kg m², with no friction (hand sum: 0.0306 × 4 × 0.58 s / 102 rad/s).
    A wheel or pulley on the shaft may fail this.

### 8. The stop: `clear` is too slow, and the stop wire has a trap (gap)

The run lasts about 1 to 2 s. In it, what limits a fault is the lowered
hardware trip and the supply's limit, not a person.

To stop at once, use the stop wire or the supply's output switch.

The FPGA does not read SYS_OK (BRINGUP "what stands in the way"). If the
stop wire is pulled mid-run:

- `identify.v` carries on, believing the bridge is running. In RAMP1 it
  raises the voltage up to V_MAX = half a unit, 6.9 V on 24 V.
- If the wire is then released with the run request still standing, that
  voltage is put across the motor at once. With lesson 16's motor this
  asks for well over the trip, so the lowered trip would act.

**Corrected text:**

- Stop at once with the stop wire or the supply's output.
- Then `clear`, and see `status` read OFF.
- Only then release the stop wire (safety rule 6).

### 9. The first second may trip the lowered trip (risk, not in any document)

In step 1 the voltage rises at SLEW = 4 a period. That is
4 / 32768 × 13.86 V = 1.7 mV every 50 µs, or 34 V/s. RAMP1 freezes the
voltage the first time the d current reaches the test current.

While the rotor is still swinging into line, its own voltage holds that
current down. So the frozen voltage can be several times what the test
current needs. `identify.v`'s own comment says "the voltage has usually
gone too far".

RAMP2 then waits until everything is settled before walking the voltage
back. That takes at least 4 blocks of 32 periods, about 6 ms, then
1.7 mV a period. So the extra current flows for tens of milliseconds.

**Rough hand estimate.** Lesson 16's motor (42.2 mΩ, 2.917 mV s), 24 V,
4 A. Assumptions: the rotor creeps at the speed where its own induced
current balances the torque, and there is no inertia, friction, cogging,
dead-time loss or inductance.

| Rotor's starting angle from the field | Current once it lines up |
|---|---|
| 30° | about 4.8 A |
| 90° | about 9 A |
| 150° | about 14 A |
| 178° | about 22 A |

Against the trip's 8.3 to 13.4 A, a trip in the first ~30 ms is likely
whenever the rotor starts more than about a quarter of an electrical turn
away. This is an estimate, not a simulation. Lesson 16 checks only that
the full ~80 A trip did not act. It does not report the highest current in
step 1, so the project has no figure for this.

**Corrected text:**

- If `identify` ends "abandoned" within the first moment and `status`
  says tripped, the lowered trip met the swing's overshoot. The board did
  what it should.
- `clear` and run again **without touching the rotor**. It now sits lined
  up with the field, so the second start has almost no overshoot.
- A trip with the rotor already lined up is a real fault: go back to
  stage 6, rows 6.1 and 6.5.

**For the project:**

- Lesson 16 should report the peak |i| of each step, from several starting
  angles.
- Whether RAMP1 should wait for the rotor to settle before freezing the
  voltage is a design question for `identify.v`.

### 10. The test current is not checked against the motor; 4 A is outside lesson 16's runs (gap)

- **The motor's rating:** the test current must be no more than the
  motor's rated continuous current, from its data sheet.
- **Too high a resistance:** RAMP1 gives up at V_MAX = half a unit,
  6.9 V on 24 V. So R × test current must be under 6.9 V, which means
  R ≤ 1.7 Ω per phase at 4 A. Otherwise the result is "no current flowed".
- **Untested current:** lesson 16 ran lesson 16's motor at 10 A, not 4 A.
  - At 4 A the difference current is 1 A. That is about 12 converter steps
    of 0.08 A (lesson 16), and the resistance's voltage difference is
    about 100 counts.
  - The tolerances in the stage 7 table are borrowed from runs at 5 to
    10 A. Until stage 8 allows more, the three-run spread in step 7.5 is
    the evidence.

### 11. The result messages and what to do (gap)

| What the host says (`identify.py` FLAG_TEXT, `controller.py`) | Likely meaning on the bench | Do |
|---|---|---|
| "no current flowed" | A motor lead is not soldered at J1 to J3; R × I ≥ 6.9 V; a gate driver is asleep or faulted | Check `status` (gate driver ok, nFAULT), the leads, and R from step 3 |
| "the rotor did not turn" | Rotor held; encoder not counting; encoder not powered | Step 7.1's hand turn |
| "never reached the speed the back-EMF measurement needs" | Too much inertia or friction for 0.6 s at 4 A; counts lost at speed (single-ended encoder on bridged jumpers, `circuit.py` block 8); Z jumping mid-spin (gap 2) | Check the jumpers. Turn past Z first. Remove any load on the shaft |
| "abandoned" | The hardware trip (gap 9); the heartbeat lost; the other channel being identified (one shared block, lesson 16); started too early (the host waits 10 ms against the board's 2 ms of zero readings, so unlikely) | `status`: is "tripped" set? The message itself does not say so |
| "did not finish within 5.0 s" | "Settled" never reached. It needs the 32-period average to move by under test/512 + 6 units (35 mA at 4 A) three times in a row, with the encoder not moving one count. Converter noise or a rotor vibrating on an encoder edge can prevent this. Lesson 16 has no noise | Record it. This is lesson 16's "not covered: noise". Look at id and iq at rest in `status` |

### 12. Channel 2 is missing (gap)

The stage gives only `--channel 1`. **Corrected:** repeat steps 7.1 to 7.6
with the motor on J4 to J6, the encoder on J11, jumpers JP4 to JP6, R144
for the encoder supply, and
`... --channel 2 identify --current 4 --save motor2.json` (CAN ID 0x110).
Only one channel at a time: identification is one block shared by both
(lesson 16), and a second start is refused.

### 13. Smaller points

- "The test resistors stay fitted **for the first identification**" leaves
  the second one undecided. Say instead: all of stage 7 is done with them
  fitted, and they come off at the start of stage 8.
- Two labels say "Q15 of half the bus" where the conversion uses bus / √3:
  - `registers.py` for registers 21 and 25;
  - `identify.v` header ("5 % of half the bus") and the SLEW comment.

  Anyone working these out by hand from the raw registers would be 15 %
  off (2 / √3). Only the labels are wrong; `identify.py`'s sums use bus / √3.
- The host's "abandoned" text does not mention a hardware trip. Adding
  "or the hardware trip acted (see status)" would save a step.
- The FPGA takes the 3.3 V rail as exact, but it is 3.318 V. This and the
  bus divider's tolerance move R, L and ψ by under 1 %, well inside the
  tolerances. It is noted here only so it is not looked for later.

## Proposed stage 7, in order

1. **7.0.** Test resistors still fitted. Re-read row 6.1 at R43's and R92's
   pads: 1.767 V and 1.551 V. Supply 24 V with a 1.5 A limit.
2. **7.1.** Encoder jumpers, plug, supply and the one-turn count check
   (gap 1).
3. **7.2.** At least two hand turns after each power-up, watching for the
   Z jump (gap 2).
4. **7.3.** Optional but advised, motor off the board: four-wire R, and ψ
   and p from the scope (gap 3).
5. **7.4.** Run `identify --current 4 --save motor1.json`.
   - Supply up to about 0.75 A at the end.
   - About 970 rpm for a 270 rpm/V motor.
   - A trip in the first moment: `clear`, rerun without touching the rotor
     (gap 9).
   - Stop at once with the stop wire or supply output, then `clear`, then
     release (gap 8).
6. **7.5.** Three runs agree. Compare with the data sheet using the
   conventions in gap 3. Functional direction check (gap 4).
7. **7.6.** Rotor clamped, `torque 2`, three clamp readings combined (gap 5).
8. **7.7.** Channel 2 the same way (gap 12).

**Changing the file:** every table in BRINGUP.md is written by
`bringup_check.py`, and the script fails on a figure in a sentence that is
in no table. These corrections belong in `B["stage7"]` in that script.
Each figure here (0.15 × bus × Kv, 0.13 × I_test, 6.9 V, 0.6 s, the 26
counts) should be worked out there from `identify.v`'s parameters, not
typed in.

## What this dry run does not cover

- Nothing was simulated or run. The overshoot in gap 9 is a hand estimate
  that leaves out inertia, friction and dead time, and it should be
  replaced by lesson 16 reporting its own peaks.
- No encoder or motor is chosen. Every figure for "lesson 16's motor" is
  that made-up 5065 motor.
- Stage 6 is taken as passed. Its single-clamp reading (row 6.5) has the
  same problem as gap 5, but it was not reviewed here.
- The CAN adapter's setup and the host's first contact with real hardware
  are "UNTESTED" (BRINGUP, "what stands in the way").
