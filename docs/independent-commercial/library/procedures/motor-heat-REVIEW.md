# Safety review of the motor heat test

**Verdict: do not start it yet. Six things must change in Part A, and one in Part B.** The basic idea is sound: one bare motor, low voltage, no arm, and no drive in Part A. But two stop limits act too late, one wiring mistake gives believable wrong numbers, and nothing cuts the power if the person stops watching.

2026-12-23. Reviews [motor-heat](motor-heat.md). Reading and hand sums only: nothing was built, run or measured. This is not a safety certificate.

**Korad** = the KWR series [manual](https://www.welectron.com/mediafiles/manuals/korad/Korad_KWR100_Manual.pdf), printed page numbers. The two heat models are the procedure's own: *project* (2.55 K/W in the worst winding) and *two-part* (1.57 K/W).

## Must fix

### 1. Two stop limits let the worst winding pass 100 °C

- **The voltage stop, "1.3 times cold".** It shows the *average* copper, 0.3 / 0.00393 = 76 K warmer. The worst winding is hotter than that average.
  - Two-part model: 76 × 1.57 / 1.42 = 84 K, so 109 °C.
  - Project model: the average is ⅔ × 2.55 + ⅓ × 0.63 = 1.91 K/W. Then 76 × 2.55 / 1.91 = 102 K, so **127 °C**.
- **The motor's own sensor, "below 987 Ω, which is 100 °C".** The same page says this sensor may read 4 to 18 K low. The winding could then be at 104 to 118 °C.
- These matter most if the coils cannot be reached, because then no sensor sits on the copper.
- **Fix:** stop at **1.2 times** cold voltage (51 K average, worst winding about 81 to 93 °C in the two models). Stop at **1,660 Ω** (80 °C) on the own sensor. Print the stop voltage for each run on a card beside the meter.

### 2. A diode fitted backwards passes every check, then gives a false pass

- At 1 A the motor shows 0.036 V and at 5 A 0.24 V. That is too little to open a typical power diode, so A1 and A2 look perfect.
- At 20 A the motor needs 0.72 V. A backwards diode now conducts and takes part of the current.
- **By hand, if the diode holds 0.5 V** (assumed, no diode is chosen): the motor takes 0.5 / 0.036 = 14 A and the diode 6 A. Real motor heat is 7 W. The table says 0.5 × 20 = 10 W. **K/W reads 30 % too low, which can turn a fail into a pass.** The diode also heats, inside the guard.
- The only defence today is looking at the stripe.
- **Fix:** compare the resistance at 1, 5 and 20 A, all cold. At 20 A it must match the 5 A value within 2 %. A lower value means stop and look at the diode. Repeat this when the diode moves for feed 2. Put a temperature sensor on the diode.
- **Ask first whether Part A needs the diode at all.** The stored energy is 3 mJ. The supply's maker should answer that.

### 3. One failure or one key press gives 30 A, and nothing independent stops it

- The Korad recalls stored settings with **one short press** of M1 to M5 (p. 5). A stored 30 A is a finger away.
- **By hand at 30 A:** 1.5 × 0.024 × 900 = 32 W. The project model gives 32.4 × 2.55 = 83 K, and hot copper raises it to 83 / (1 − 0.00393 × 83) = 123 K. That is **about 148 °C**.
- The 2.5 V limit does not help: 30 A needs only about 1.5 V at the motor when hot.
- **Over-voltage protection has its own on/off step** (p. 5). Setting 3.5 V does not switch it on. The page does not say so.
- Part A has no fuse and no automatic heat cut-off. The page relies on a person for hours.
- **Fix:**
  1. Run 20 A once for ten minutes. Then set the voltage limit to about 1.25 times what the supply shows. New rule: the C.V. light comes on, output off.
  2. Switch on over-voltage *and* over-current protection, and prove each one trips at a low setting. Set over-current 10 % above the run's current.
  3. Store 0 V and 0 A in M1 to M5. Lock the keys during a run (LOCK, p. 6).
  4. Add a cut-off outside the supply: a temperature switch or relay on the motor that opens the supply's **mains**, plus a mains timer set to 2.5 hours. Choose both from data sheets.

### 4. The Korad's front sockets are limited to 10 A

- The manual gives the front output 10 A at most, with automatic cut-off above it (p. 3). **Only the rear terminals carry 30 A** (p. 4).
- A beginner will use the front. At best the run stops. At worst, if the cut-off fails, the sockets overheat at 20 A.
- **Fix:** say "rear terminals only", and cover them. Also check the **115/230 V switch on the back** (p. 4) before the first plug-in.
- "Unplug the motor's lead at the supply end" now means bare rear terminals. Fit a connector rated for 30 A or more near the supply, and open it only with the mains off.

### 5. Run S3 is planned to end at the stop limit

- The table predicts 99 °C for S3. The stop is 100 °C.
- The A8 rule leaves out that hot copper makes more heat. Project model: *h* = 65 / 42.9 = 1.52, so 24.6 A and 21.8 W. Then 55.6 / (1 − 0.00393 × 55.6) = 71 K, or **96 °C in a 25 °C room and 101 °C in a 30 °C room**.
- **Fix:** use **55** in place of 65. That gives 22.6 A and about 83 °C.

### 6. The expected result is "cannot tell"

- The project's guess is 2.55 ± 0.16 K/W, so 2.39 to 2.71. The lines are at 2.4 and 2.6. **That range crosses both.**
- A clear pass needs a reading of about 2.25 or less. The narrow 2.4 to 2.6 band can never be confirmed: it is 0.2 wide and the range is 0.32 wide.
- A tired beginner will then round to the nearest line.
- **Fix:** say this before the test. Merge the band into "2.4 to 4.2: change the taper or add cooling". Write the ± range first, and the verdict second.

### 7. Part B removes the shell sensor but keeps the shell limit

- The 60 °C shell stop cannot be seen while the motor turns. Drag heat in the bearings and shell goes straight there.
- The current stop does not cover it. 2.5 A × 15 V = 37.5 W, less 1.8 W for the drive, is 36 W. At 1.27 K/W the motor rises 45 K, to **about 70 °C**.
- **Fix:** stop at **1.9 A**. That is (1.9 × 15 − 1.8) × 1.27 = 34 K, or 59 °C at 25 °C. The high friction guess needs 1.8 A, so this may end the run early. That is a safe result. A contactless thermometer behind the mesh would be better.

## Should fix

1. **It is not a one-day test.** Five runs take about 6.5 hours, four cool-downs 2 to 4 hours, and the motor must rest 4 hours first. Plan two days plus the repeat. Tired people skip steps.
2. **Feed 2 has no cold reading at full current.** Its only one is at 5 A, where the shunt shows 7.5 mV and one 0.01 mV step is 0.13 %. A 0.4 % meter error is 1 K of copper and 1.5 K in T_worst. Take a 17.3 A cold reading in feed 2 on the first morning. Let the motor cool fully before the feed 1 reading.
3. **The cold reading is probably late.** At 2 to 3 s the hot winding has already warmed by an unknown amount. That makes the copper method read **low**, the unsafe direction. Read every video frame and extend the line back to zero time.
4. **"Worst winding" is an average along that winding.** Copper deep in a slot can be hotter than both the average and a sensor on the coil end. Say so beside the pass table.
5. **The copper constant may be tied to the wrong temperature.** If 0.393 % belongs to 20 °C, the value from 25 °C is 0.00393 / (1 + 0.00393 × 5) = 0.00385. Real rises are then 2 % larger, about 1 K in S1. We could not open a standard to settle it: **unverified**.
6. **Leave remote sensing off.** One long press of the OCP key turns it on (Korad p. 6). Behaviour with open sense terminals is not described.
7. **Leave the external trigger off.** With it on, joining two rear terminals starts the output (p. 6).
8. **Check the sensors' insulation again before Part B,** and between sensors too. The logger may join its channels inside. Two worn films would then link two phases through a thin wire, now at 15 V.
9. **The screw warning needs a number.** Neither the maker's motor page nor our notes give a depth. Ask the maker, or measure and stay 1 mm short. Repeat the lead-to-body check after tightening.
10. **Say the shell can kick.** 20 A × 0.083 N·m/A is up to 1.7 N·m for a moment at switch-on. The guard must be closed for A1 to A5 too, not only for the long runs.
11. **Fan off is a failure in S4 and S5.** If the fan stops, the winding climbs back to the still-air value. Add "fan stops: output off".
12. **Stop MEASURE and this page from clashing.** MEASURE rule 8 bans direct current with a motor attached. State that Part A is an exception because no drive, arm or lever is present.

## Wrong numbers

| Place | It says | Should be |
|---|---|---|
| Stop conditions | 1.3 times cold voltage | 1.2 times |
| Stop conditions | Own sensor 987 Ω | 1,660 Ω |
| Stop conditions, Part B | 2.5 A | 1.9 A |
| Step A8 | 65 ÷ worst rise | 55 ÷ worst rise |
| S3 in the table | 25 A, 99 °C | The page's own A8 rule gives 24.6 A and 96 °C. With 55: 22.6 A and 83 °C |
| Opening | "About one day" | Two days, plus the repeat |
| Uncertainty table | No line for the feed 2 cold reading | Add about 1.5 K, or take the reading at 17.3 A |

## Checked and right

- **Heat split 4 : 1 : 1** for feed 1 in a star and feed 2 in a delta. The 0.866 factor and the T_worst formula also repeat.
- **Maker's figures:** 24 mΩ, 9.9 µH, 20 pole pairs, 40 A and 60 A, 10 kΩ with constant 3435 ([motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)). It gives no temperature limit and no screw depth.
- **Korad:** 30 V, 30 A, 300 W, current set to 0.5 % + 5 mA, load regulation 0.1 % + 5 mA (p. 10). We also found no line about motors.
- **Own-sensor table, S1 and S2 rows, time constant, drag heat and rotor energies** all repeat.
- **A typed `d pos` has no timeout** (`board_debug.cc:712-713`). Timeout mode 0 is "stopped", and the factory value is 12 (`bldc_servo_structs.h:650-654`).
- **Part B voltages:** 11.5 V from the motor is below the 15 V supply, so a coasting stop should not push energy back. With 20 V set, the drive's own voltage limiting starts at 17 V, above the supply.

## Not checked

- Prices, stock, the Manson manual, the fan data, the logger and the sensor tolerance table.
- The shop page refused our request, so the supplied screws are unconfirmed.
- Whether the Korad keeps its output off after a mains return. The manual does not say. **Test it with nothing connected.**

## Experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

- **Question:** do the supply's own trips and the outside cut-off work before a motor is connected?
- **Why:** must-fix 3 rests on them.
- **Method:** a power resistor in place of the motor, rated for the heat. Trip over-current, over-voltage, the temperature switch and the timer, one at a time. Then cut and return the mains.
- **By hand:** each one turns the output off, and it stays off.
- **Would change our minds:** any trip that fails, or an output that returns by itself.
- **Load:** hardware. **Priority:** 1, before step A1.
