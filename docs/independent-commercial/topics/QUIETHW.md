# Larger sense resistors give a bought drive a quiet fingertip, but they need a revised board to survive a short

Revised 2026-12-22 06:49 UTC after an outside review, and corrected again on 2026-12-22 for short circuits. This is all simulation. No motor, drive, resistor or sensor was tested.

## Finding

**Tune the force loop first. If objects are hard, the finger is a tendon, or noise is high, use a c1 with 20 mΩ sense resistors in place of its 2 mΩ ones.**

**Do not just swap the resistors on a bought c1.** We first said no new board is needed, at $3 a joint and 6.5 hours. That is withdrawn. With 20 mΩ alone, 34 of 36 simulated shorted motor leads took the driver chip past its limits. Small protective parts at the amplifier pins still left 5 of 36. Adding a power diode at each motor terminal left none ([short circuits](SHORT.md)). That needs a revised copy of the c1 board. Moving the resistors into the motor leads is another way, also on a new board ([copy study](FORK.md)). Nobody has shown that the c1's transistors survive such a short with any resistor.

**This result survived harsher noise.** Our first runs had only fast noise, new at every reading. We reran the main options with slow noise and noise that repeats within a switching cycle, on fresh units, with one equal search for every drive. One set of gains had to handle four objects, from soft to hard. The 20 mΩ c1 passed 48 of 48 with each kind of noise. Revision E's own code passed 35 and 43. The c1 with setting 40 passed 24 and 24, all on the two softer objects.

**That lead comes from the resistor, not from the controller.** Every board was given the same noise in codes. A larger resistor turns the same code into fewer milliamperes. Revision E with larger resistors should gain too; we did not run it.

**On a soft object with a cable finger, no part is needed.** A stronger force loop at setting 40 matched Revision E at four of five noise settings. The exception is noise that enters before the amplifier, 15 of 24 against 24, and part of that was our search ([QUIETFW](QUIETFW.md)).

**Averaging readings in firmware is an optional extra.** We first called it the best option with no parts. With realistic noise it added nothing on the soft cable finger, and it did not rescue hard objects.

**A force sensor at the fingertip comes before all of this.** With friction in the joint and no force sensor, even perfect current passed 0 of 24. No drive can fix that.

**This page is about cable, tendon and gearless fingers. Do not use it to buy parts for a finger with spur gears.** *Added on 2026-12-23.* With the fast fingertip sensor and perfect current, our spur-gear finger passed only 2 of 24 (`need.json`). We found no dependable settings for it, so quieter current is not its cure. The gearless finger did worse with the fast sensor, 14 of 24, than with none, 22 of 24.

**Bare resistors above 2 mΩ are not safe on the c1.** 2 mΩ, as sold, is the largest we tried that passed every short with nothing added.

## Terms

- **Sense resistor (shunt):** a small resistor the drive uses to measure motor current. The c1 has one for each of its three motor wires.
- **Code:** the smallest step the current reading can take. 20 mA on a c1 as sold.
- **Noise in codes:** the random error of one reading, as RMS (a kind of average size).
- **Amplifier setting (gain):** how much the c1 enlarges the resistor's voltage. Sold at 20, can be set to 40.
- **Zero drift:** a steady error that grows as the board warms.
- **Force loop:** control that compares the force sensor with the request and corrects the current. A stronger loop corrects faster.
- **Helper:** a small processor board that reads the force sensor and commands the drive.
- **gf:** the weight of one gram, 9.81 mN.
- Currents are peak phase values unless marked RMS.

## How quiet must the current be?

The example finger has a small motor (0.02 N·m per ampere), a 10:1 reduction and a 35 mm lever. By hand:

> 0.02 × 10 / 0.035 = **5.7 mN at the fingertip per milliampere**

The job asks for 0.05, 0.1, 0.3, 1 and 0.1 N in turn. The average must be within 5 to 20 mN, depending on the step. So without a force sensor, the zero must hold within about 1 mA.

The fingertip and object act as a filter near 28 Hz. Fast noise barely moves them; slow wander does. We therefore tested each kind alone, on an otherwise ideal drive. Each cell is the largest level tried that still passed within 4 of perfect current (24 simulated fingers).

<!-- table need -->
| Finger and sensor | Perfect current | Slow wander, RMS | Random error per reading, RMS | Size of one code | Steady error |
|---|---:|---:|---:|---:|---:|
| No friction or cogging, no force sensor | 22 of 24 | 1.25 mA | 20 mA | 5 mA | 0.6 mA |
| Gearless, no force sensor | 22 of 24 | 2.5 mA | 40 mA | 20 mA | 5 mA |
| Cable, slow sensor | 24 of 24 | 1.25 mA | 20 mA | 20 mA | over 80 mA |
| Cable, slow sensor, stronger loop | 24 of 24 | 5 mA | 40 mA | 80 mA | over 80 mA |
| Cable, fast sensor | 24 of 24 | 5 mA | 20 mA | 80 mA | over 80 mA |
| Tendon, slow sensor | 24 of 24 | 2.5 mA | 20 mA | 10 mA | 20 mA |
| Tendon, fast sensor | 24 of 24 | 2.5 mA | 20 mA | 10 mA | 20 mA |
| Cable, 1 gf steps, slow sensor | 23 of 24 | 0.3 mA | below 5 mA | below 2.5 mA | over 80 mA |
| Cable, 1 gf steps, fast sensor | 24 of 24 | 2.5 mA | 40 mA | 20 mA | over 80 mA |
<!-- end -->

What to take from this:

- **A force sensor removes the need for a steady zero.** The limit goes from 0.6 mA to over 80 mA on the cable finger. This matters because the c1's amplifier drifts by about 5 mA per °C (typical data-sheet value; no maximum is given).
- **Fine steps matter less than expected.** Random noise blurs the steps, and the force loop corrects the rest.
- **Slow wander is the strictest need.** We found no published figure for the c1. It must be measured. The option, object and ranking tables marked "fast noise only" below leave it out.
- **The tendon finger is stricter**, because its soft tendon limits how strong the force loop can be.
- **Steps of 1 gf need the fast, quieter sensor.** With the slow one, almost no current error is allowed.

Levels double from row to row and gains were chosen on only 4 fingers. Read each limit as "within a factor of two".

## The deciding test: soft to hard objects with harsher noise

**Vendor code executed** for the c1, project code for Revision E. Cable finger, 12 fresh units per cell, middle noise from [QUIETFW](QUIETFW.md): about 2 codes at gain 20, 2.6 at gain 40, including slow noise. "Changes" means the unexplained part is new at every reading; "repeats" means it is constant through one switching cycle.

<!-- equal changes -->
| Middle noise, changes | 0.8 N/mm | 2.5 N/mm | 8 N/mm | 20 N/mm |
|---|---:|---:|---:|---:|
| c1, setting 40 | 12 of 12 | 12 of 12 | 0 of 12 | 0 of 12 |
| c1, setting 40, 16 averaged | 12 of 12 | 12 of 12 | 8 of 12 | 0 of 12 |
| **c1, 20 mΩ, setting 40** | 12 of 12 | 12 of 12 | 12 of 12 | 12 of 12 |
| Revision E | 12 of 12 | 12 of 12 | 12 of 12 | 7 of 12 |
<!-- end -->

<!-- equal repeats -->
| Middle noise, repeats | 0.8 N/mm | 2.5 N/mm | 8 N/mm | 20 N/mm |
|---|---:|---:|---:|---:|
| c1, setting 40 | 12 of 12 | 12 of 12 | 0 of 12 | 0 of 12 |
| c1, setting 40, 16 averaged | 12 of 12 | 12 of 12 | 1 of 12 | 0 of 12 |
| **c1, 20 mΩ, setting 40** | 12 of 12 | 12 of 12 | 12 of 12 | 12 of 12 |
| Revision E | 12 of 12 | 12 of 12 | 9 of 12 | 2 of 12 |
<!-- end -->

- **The 2 mΩ boards fail from 8 N/mm up**, except with averaging when noise changes at every reading.
- **Revision E weakens on the hardest object**, most when noise repeats, because it then averages only three independent switching cycles per update. Its current noise is then 4.8 mA, against 2.6 mA for the 20 mΩ c1.
- **On the tendon finger** the 20 mΩ c1 passed 23, 23 and 19 of 24 at three noise settings, against 20, 15 and 13 for Revision E ([QUIETFW](QUIETFW.md)). Only the middle pair is clearly more than luck.
- **For 1 gram-force steps** nothing is settled: Revision E 9 of 12, the 20 mΩ c1 6, with the slow 5 kg sensor.

## Every option, with fast noise only

**These tables assume no slow noise and no repeating noise.** Use them to compare parts, not to predict success. They use the maker's own c1 control code, or Revision E's, on our simulated finger. Twelve fingers per cell, never used by an earlier study. Noise is 2.1 codes per reading unless the column says 4.5. We measured neither: 2.1 is a middle guess, and the related n1 and x1 boards show 1.8 to 4.7.

<!-- table options -->
| Change | Cable force | Tendon force | 1 gf steps, cable | Total of 36 | Cable, 4.5 codes | Tendon, 4.5 codes |
|---|---:|---:|---:|---:|---:|---:|
| c1 as sold | 4 | 6 | 0 | 10 | 0 | 2 |
| Amplifier setting 40 | 10 | 7 | 0 | 17 | 1 | 1 |
| Setting 40, 8 readings averaged | 12 | 7 | 7 | 26 | 12 | 6 |
| **Stronger force loop, nothing else** | 11 | 6 | 3 | 20 | 7 | 1 |
| **Stronger loop, setting 40** | 11 | 7 | 7 | 25 | 11 | not run |
| Stronger loop, run at 1 kHz on a computer | 10 | not run | not run | – | not run | not run |
| Motor with 4 times the current | 10 | 7 | 7 | 24 | not run | not run |
| 10 mΩ sense resistors | 12 | 8 | 7 | 27 | not run | not run |
| 10 mΩ, setting 40 | 12 | 10 | 7 | 29 | 12 | not run |
| **20 mΩ, setting 40** | 12 | 12 | 7 | 31 | 12 | 8 |
| 1 kg sensor and helper, stronger loop | 11 | 7 | 7 | 25 | 9 | not run |
| 1 kg sensor and helper, setting 40 | 11 | 7 | 12 | 30 | not run | not run |
| 1 kg sensor, 1 kHz computer | 5 | 3 | not run | – | not run | not run |
| 1 kg sensor and helper, 20 mΩ, setting 40 | 11 | 11 | 12 | 34 | not run | not run |
| Fast fingertip sensor and helper | 11 | 6 | 11 | 28 | 9 | not run |
| Fast sensor and helper, setting 40 | 11 | 7 | 12 | 30 | not run | not run |
| **Fast sensor and helper, 20 mΩ, setting 40** | 11 | 12 | 12 | 35 | not run | not run |
| Fast sensor, 1 kHz computer, setting 40 | 11 | 7 | 12 | 30 | not run | not run |
| Fast sensor and helper, 4 times the current | 9 | 7 | not run | – | not run | not run |
| Revision E | 11 | 12 | 11 | 34 | not run | not run |
| Revision E, fast sensor | 12 | not run | not run | – | not run | not run |
<!-- end -->

A difference of one or two passes means nothing here. A difference of 4 against 12 does.

- **For holding force, 20 mΩ is the best change to the drive.** It was the only change to the c1 alone that passed all 12 on both fingers. At 4.5 codes the tendon fell to 8.
- **For steps of 1 gf, the force sensor is the limit.** The assumed sensor is a 5 kg cell. A quieter one lifts 7 passes to 12. Even perfect current needs a good sensor there.
- **The fast sensor and 20 mΩ together passed 35 of 36**, the best score here.
- **Revision E passed 34 of 36** with the slow sensor, against 31 for the 20 mΩ c1. The gap is all in 1 gf steps.
- **Setting 40 alone is not dependable.** It passed 10 of 12 at 2.1 codes and 1 of 12 at 4.5 codes. Pair it with the stronger loop.
- **Averaging looks too good here.** With slow noise added, the same averaged settings failed: the reviewer got 1 of 24 at high noise, against 15 of 16 without it. A stronger force loop brings it back, to 23 of 24 in our rerun.

## Soft and hard objects, with fast noise only

One set of gains had to handle all four objects. The top rows use the fast simulator. The rows marked "maker code" repeat the chosen gains on the c1's own code.

**The Revision E row is not its code.** It is a noise figure: the same 2.1 codes, averaged over 75 readings of each lead. We first used 25 and got 22 of 24 on the hardest object; it is now 24. The deciding test above runs the real code.

<!-- table robust -->
| Cable finger, one set of gains for all objects | 0.8 N/mm, soft | 2.5 N/mm | 8 N/mm | 20 N/mm, hard |
|---|---:|---:|---:|---:|
| c1 as sold | 18 of 24 | 24 of 24 | 3 of 24 | 0 of 24 |
| Setting 40 | 23 of 24 | 23 of 24 | 4 of 24 | 0 of 24 |
| Setting 40, 8 readings averaged | 24 of 24 | 24 of 24 | 17 of 24 | 3 of 24 |
| Setting 40, 8 readings averaged, noise 4.5 codes | 24 of 24 | 24 of 24 | 10 of 24 | 0 of 24 |
| c1 as sold, fast sensor and helper | 18 of 24 | 24 of 24 | 6 of 24 | 0 of 24 |
| 20 mΩ, setting 20 | 24 of 24 | 24 of 24 | 24 of 24 | 18 of 24 |
| 10 mΩ, setting 40 | 24 of 24 | 24 of 24 | 24 of 24 | 18 of 24 |
| **20 mΩ, setting 40** | 24 of 24 | 24 of 24 | 24 of 24 | 22 of 24 |
| 20 mΩ, setting 40, noise 4.5 codes | 24 of 24 | 24 of 24 | 24 of 24 | 14 of 24 |
| 20 mΩ, setting 40, fast sensor and helper | 24 of 24 | 24 of 24 | 24 of 24 | 22 of 24 |
| Revision E noise as assumed (1.2 mA), not its code | 24 of 24 | 24 of 24 | 24 of 24 | 24 of 24 |
| Perfect current | 24 of 24 | 24 of 24 | 24 of 24 | 19 of 24 |
| c1 as sold, maker code | 10 of 12 | 11 of 12 | 1 of 12 | 0 of 12 |
| Setting 40, maker code | 12 of 12 | 12 of 12 | 4 of 12 | 0 of 12 |
| Setting 40, 8 readings averaged, maker code | 12 of 12 | 11 of 12 | 7 of 12 | 4 of 12 |
| 20 mΩ, setting 20, maker code | 12 of 12 | 12 of 12 | 11 of 12 | 9 of 12 |
| 10 mΩ, setting 40, maker code | 12 of 12 | 12 of 12 | 11 of 12 | 9 of 12 |
| **20 mΩ, setting 40**, maker code | 12 of 12 | 12 of 12 | 11 of 12 | 11 of 12 |
<!-- end -->

A faster force sensor does not rescue the c1 as sold on hard objects. Neither does setting 40. Larger resistors do. On the hardest object perfect current scored 19 of 24, below some noisier rows. So up to 5 passes in that column can be luck in the search for gains.

## What larger resistors cost

<!-- table shunts -->
| c1 sense resistor and amplifier setting | One code | Range each way | Usable supply | Zero drift per 10 °C, typical | Lowest built-in trip | Heat in all three at 5 A peak |
|---|---:|---:|---:|---:|---:|---:|
| 2 mΩ, 20 | 20.1 mA | 35 A | 82% | 50 mA | 125.0 A | 0.04 W |
| 2 mΩ, 40 | 10.1 mA | 17.5 A | 70% | 50 mA | 125.0 A | 0.04 W |
| 10 mΩ, 20 | 4.0 mA | 7 A | 82% | 10 mA | 25.0 A | 0.19 W |
| 10 mΩ, 40 | 2.0 mA | 3.5 A | 70% | 10 mA | 25.0 A | 0.19 W |
| 20 mΩ, 20 | 2.0 mA | 3.5 A | 82% | 5 mA | 12.5 A | 0.38 W |
| 20 mΩ, 40 | 1.0 mA | 1.75 A | 70% | 5 mA | 12.5 A | 0.38 W |
<!-- end -->

- **Less current.** With 20 mΩ and setting 40 the c1 reads ±1.75 A. The firmware then limits itself to 95% of that, about 9.5 N at this fingertip. The motor could take 5 A. The board can no longer drive a large joint.
- **Less speed.** Setting 40 makes the firmware reserve more time to measure. It leaves 70% of the supply usable instead of 82%, so top speed falls about 15%. To avoid this, use 20 mΩ at setting 20: 2 mA codes, ±3.5 A and full speed. It scores like 10 mΩ at setting 40, because the code size is the same.
- **Little heat.** At the 1.66 A limit, all three resistors together make 0.04 W by hand. The part we found is rated 0.5 W each.
- **Protection: better for overload, not safe in a dead short without added parts.** The lowest sense trip falls from 125 A to 12.5 A, which suits a finger. You must select it (`sen_lvl_mv` 250); the default of 500 gives 25 A. In a short through 1 µH of wire at 24 V (our example), current keeps rising until the trip delay ends. The amplifier pins allow 1 V continuously and 3 V for 200 ns. With the default 4 µs delay the pins see 1.9 V at 20 mΩ. With `ocp_deg_us` set to 2 they see 0.96 V, just inside. That leaves no margin for the time the transistors take to turn off, or for a shorter wire. It may also cause false trips. **This hand sum was too kind.** A circuit simulation found that a short drags the phase pin to −7.1 V, where −5 V is allowed, even with small protective parts fitted ([short circuits](SHORT.md)).
- **The reset-line stop does not change.** The resistors are not in that path.
- **The firmware must be told.** Set `servo.current_sense_ohm`. If you forget, the drive makes one fifth of the current with 10 mΩ parts (tested). With 20 mΩ, expect one tenth.
- **Hand work.** Swapping the three 0805 parts, about 2 mm long, is possible on a finished board. It is suitable only for a guarded bench trial, because of the short above.

## Options we could run only in the fast simulator

<!-- table extra -->
| Fast simulator only, 24 units | Cable force | Tendon force | 1 gf steps | Cable, 4.5 codes | Tendon 4 times stiffer |
|---|---:|---:|---:|---:|---:|
| integrated driver, 0.6 V/A | 24 | 23 | 16 | 24 | 23 |
| perfect current | 24 | 24 | 23 | 24 | 23 |
| perfect current, 1 kg bar, strong loop | 22 | 23 | 24 | 22 | 24 |
| stock c1 + 1 kg bar, strong loop | 23 | 9 | 15 | 19 | 22 |
| stock c1 + 5 kg bar, strong loop | 23 | 8 | 5 | 17 | 22 |
| stock c1 + separate current sensor | 20 | 17 | 10 | 9 | 18 |
| stock c1 | 3 | 8 | 0 | 0 | 11 |
| stock c1, button in drive | 16 | 9 | 16 | 20 | 21 |
<!-- end -->

- **An integrated driver board** (DRV8316 class, 1.3 mA codes, ±50 mA zero error) also works well. Open designs exist. But you would need to add a command timeout and bus safety yourself. SimpleFOC never shut off in our 21 earlier fault trials.
- **A separate current sensor over a spare port** helps at medium noise (3 to 20 of 24 on the cable finger) but only 9 of 24 at 4.5 codes. It removes slow errors, not the fast noise inside the c1's own loop. It needs a new board, as safe larger resistors do.
- **An extra averaging converter** cannot simply attach to the c1. Its resistors carry the motor current only while the lower transistors are on. It would need resistors in the motor wires, which is a new board. Averaging in firmware is covered in [QUIETFW](QUIETFW.md).
- **An output filter for ripple gains nothing.** Ripple at 30 kHz is about a thousand times above the finger's 28 Hz, so the finger already removes it.
- **A stiffer tendon** helps a lot, if the force loop is made stronger too. A tendon four times stiffer raised that c1 from 8 to 22 passes of 24. On the maker's code it was 6 to 10 of 12.

## Change the motor or the sensor first?

**Motor: worth considering if you have not bought one.** A faster-wound motor makes less force per ampere, so each error matters less. Four times the current for the same torque gave 24 passes of 36, free at purchase. It did not fix the tendon finger, and it needs four times the wire current. We assumed the same motor rewound. Real small drone motors make about 4 times more heat for the same torque and may have worse cogging.

**Sensor: needed in any case, but it does not replace quiet current.** The sensor that fits is the FSS005 button with a helper, about $111 to $130 per fingertip ([FORCESENSOR](FORCESENSOR.md)). The cheap bar cells we simulated are 47 mm long and do not fit a 35 mm finger.

## Ranking

Extra passes are out of 36 and compared with the c1 as sold. Hours are our estimates. **Fast noise only, one soft object, one noise level.** So the order of the top rows is not robust: free changes look best here and fail on hard objects.

**The $3 and 6 to 6.5 hours in the resistor rows cover the swap only.** They leave out the protective parts, the revised board and the testing. Our [decision study](SHAKE.md) first allowed 20 to 150 hours once, plus 0.5 to 4 hours per drive, to design, fit and test a protected swap. A revised board takes more. A safe version costs at least what "Own c1 copy" does in the second table. The passes stand.

<!-- table rank -->
| Change | Extra passes of 36, fast noise only | Added cost per joint | Your hours, once | Passes per $10 | Passes per 10 h |
|---|---:|---:|---:|---:|---:|
| Amplifier setting 40 | +7 | $0 | 0.5 | free | 140.0 |
| Motor with 4 times the current | +14 | $0 | 4 | free | 35.0 |
| 20 mΩ, setting 40 | +21 | $3 | 6.5 | 70.0 | 32.3 |
| 10 mΩ, setting 40 | +19 | $3 | 6.5 | 63.3 | 29.2 |
| 10 mΩ sense resistors | +17 | $3 | 6 | 56.7 | 28.3 |
| Stronger loop, setting 40 | +15 | $0 | 8.5 | free | 17.6 |
| Stronger force loop, nothing else | +10 | $0 | 8 | free | 12.5 |
| Setting 40, 8 readings averaged | +16 | $0 | 25 | free | 6.4 |
| 1 kg sensor and helper, 20 mΩ, setting 40 | +24 | $41 | 66.5 | 5.9 | 3.6 |
| Fast sensor and helper, 20 mΩ, setting 40 | +25 | $97 | 66.5 | 2.6 | 3.8 |
| 1 kg sensor and helper, setting 40 | +20 | $38 | 60.5 | 5.3 | 3.3 |
| Fast fingertip sensor and helper | +18 | $94 | 60 | 1.9 | 3.0 |
| 1 kg sensor and helper, stronger loop | +15 | $38 | 60 | 3.9 | 2.5 |
| Revision E | +24 | $95 | 1110 | 2.5 | 0.2 |
<!-- end -->

With hard objects and slow noise included, **we rank a stronger loop at setting 40 first, because it is free, and 20 mΩ next, because it also held force on every object**. The second one now needs the third row below:

| Option | Added cost per joint | Your hours, once |
|---|---:|---:|
| Separate current sensor board | $40 | 160 |
| Integrated driver board | $30 | 300 |
| Own c1 copy with larger resistors | $64, plus $1,500 once | 610 |
| Revision E small card | $95 | 1,110 |

Basis for each figure: [costs.csv](../../../independent/commercial/studies/quiethw/costs.csv). A changed copy of the c1 is allowed by its Apache-2.0 licence, under another name. The control code and board files stay open. The driver, sensor and converter chips are closed in every option, Revision E included.

## What to do

*Corrected on 2026-12-23:* step 2 had you record with a motor connected, which is not safe. The motor and sensor now come after the noise test.

1. Buy one c1 and the noise-test kit ($298 in all), nothing else.
2. **With no motor connected and the three motor terminals insulated**, follow [First joint, part A](FIRSTJOINT.md#checklist-for-a-beginner-in-order) and take the verdict from its program. Buy the finger motor and the force sensor after that.
3. **Before the first force loop, add a lost-contact check** and take part of the damping from motor speed ([why](FORCESENSOR.md#losing-contact)). With nothing to touch, any force loop speeds up.
4. If the finger is cable-driven and objects are near 2.5 N/mm or softer, try setting 40 and a stronger force loop.
5. Otherwise plan a revised c1 copy with 20 mΩ resistors and short-circuit protection. If you need more than 9 N or full speed, use the same resistors at setting 20.
6. Consider a full custom controller only if step 5 fails on a real finger.

**Minimum extra hardware: none for soft objects on a cable finger. Otherwise a revised c1 board.** The force sensor is extra for every drive, custom ones included.

## What we checked

- **Hand sums against the simulator:** within about 7% for random noise, slow wander and steady error. The test allows 15%, or 20% with the fast force loop.
- **New options switched off:** the vendor-code run is identical to the earlier tasks study, sample for sample.
- **Planted mistake:** resistors changed but the setting forgotten. The test catches it.
- **Bad gains we caught:** a strong loop with weak damping fitted 4 fingers and failed new ones. We removed that pairing from the search.

## What the review changed

| Objection | Result |
|---|---|
| The tables had no slow or repeating noise | Right. Main options rerun with both; old tables labelled |
| The two quiet-current reports contradicted each other | Right. Both now quote one file, [`equal.json`](../../../independent/commercial/studies/quietfw/equal.json) |
| "20 mΩ matched Revision E" was built into the inputs | Right. The two were given nearly equal milliamperes. Real code now run |
| Revision E averages 75 readings per lead, not 25 | Right. Corrected and rerun. Its real-code scores did not change |
| Revision E's code never met a hard object | Right. Now run, with both kinds of noise |
| The ranking is fast-noise only | Right. Labelled |
| A 2 µs trip delay exists | Right. Added, with its limits |

## Sources

Part facts: DRV8323 data sheet SLVSDJ3D, pages 12 and 16–18; DRV8316C, SLVSH07, pages 6, 12 and 13. c1 resistors: `vendor/moteus/hw/c1/h_bridge.kicad_sch:1093`. Firmware: `fw/bldc_servo.cc:307-327`, `fw/drv8323.h:58`, `fw/bldc_servo_control.h:171`, at moteus `dfd74db`. Finger and jobs: [TASKS](../TASKS.md), [FINGERS](FINGERS.md). Fault trials: [CONTROLLERS](../CONTROLLERS.md). Labels: the deciding test and the "every option" table are vendor or project code executed on our simulated motor, as are rows marked "maker code"; the other tables of passes are our simulation; costs and hours are estimates.

## Repeat it

From the repository root, with `PYTHONPATH=.` set:

```
(cd independent/commercial && bin/light python3 -B -m studies.quiethw.build)
independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.need force/cable/bar
independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.options "shunt20 gain40/force/cable/2.1"
independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.robust "shunt20 gain40"
independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.extra "stock c1"
independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.report write
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_quiethw
```

Results are in `need.json`, `options.json`, `robust.json` and `extra.json` in `independent/commercial/studies/quiethw/`.

The deciding test is `studies/quietfw/equal.py`; its commands are in [QUIETFW](QUIETFW.md). Revision E inputs are from commit `b4a9646`, through the tasks study's build.

## What this does not show

- **Real noise, slow wander, finger friction and tendon stiffness.** Any of them could change the ranking.
- **Noise per board.** We assumed equal noise in codes for every resistor and setting. If a larger resistor picks up more switching noise, its lead shrinks.
- **Hard objects** were run only on the cable finger, at middle noise, with 12 units per cell. The search there used one unit first and two more after, on each object.
- **Only four options** met the harsher noise: setting 40, averaging, 20 mΩ and Revision E. The helper, fast sensor, rewound motor and other boards did not.
- **Loss of contact** with the stronger force loop.
- Resistor heating errors, solder joints, timing jitter on the helper's link, and the short-circuit question above.
- Several prices come from search summaries, not opened shop pages. The 20 mΩ part (CSRF0805FT20L0) was listed as out of stock.
- In the fast-noise tables, tuning used 4 fingers and several rounds on the same 12 scoring fingers. Those best scores may be flattered.
