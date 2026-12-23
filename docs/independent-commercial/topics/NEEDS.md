# Several current limits are stricter than one planetary joint needs. The fast-loop limits follow from one choice we made

**Of 35 acceptance numbers in the project's contract, 14 are tighter than the task needs, 10 follow from it, 1 is too loose and 10 cannot be derived.** Only 10 of the 14 stay tighter whichever reasonable choice we make. Nine verdicts in all change with a choice named in the table below.

**No drive here is shown to stop a heavy joint in time.** The contract sets no time for torque to end after a drive fault. From rest and unloaded, 12.0 ms lets the hand move 5 mm. With a 17.3 N·m load pushing the same way it is 9.8 ms. **Both are for 8:1 gears. At 15:1 with the same 60 A limit our hand calculation gives about 9.8 and 8.7 ms, so the joint we now suggest has less time.** Both include noticing the fault, and nobody has timed that. The fastest stop, a reset wire, uses almost none of it, so noticing is what remains.

**Where this stands now:** the joints here use 8:1 gears. [Package](PACKAGE.md) sized the leg at 14:1, where the same torque takes about 34 A, not 60 (60 × 8 / 14). It passes at 14:1 to 15:1 on a bad day, or 11.5:1 to 16:1 if the motor carries only the load at rest. No 14:1 gear was found for sale, so [start at 15:1](LEGRATIO.md). So the burst rows A28 and A29 matter much less. Fingers are open ([showdown](SHOWDOWN.md)).

**Nothing here was measured on hardware.** An independent review changed several results. The last table lists what we accepted and rejected.

## Can a bought drive meet the derived numbers?

**Often, but the evidence does not allow a contest.** Only 12 rows have enough evidence for both moteus and Revision E.

| | Meets the derived number | Misses |
|---|---:|---|
| moteus as calibrated | 8 of 12 | A09, A12, A19, A23 |
| moteus with settings changed | 9 of 12 | A09, A19, A23 |
| Revision E proposal | 11 of 12 | A23 |

moteus means its c1 board on the finger and x1 on the heavy joint, running the maker's code on our simulated motor. Revision E is a simulation, because no board exists.

- **A09, update rate.** x1 runs at 15 kHz against 17.3. Its whole delay is 67 µs, inside the 87 µs that the rate is there to protect, so this miss may not matter. These scores leave x1 at its factory rate. [Package](PACKAGE.md) now sets 20 kHz, which meets 17.3, so A09 is not a miss with those settings. The other rows were not rerun at 20 kHz.
- **A19, timing spread.** 453 µs against 88. A trial patch in the maker's emulator reached 44 µs.
- **A23, fault record.** We found none in the moteus manual. Revision E keeps 100 ms and needs 317.
- **A28 and A29, the 0.2 s burst.** In the project's heat model a warm x1 at 8:1 starts cutting current after 100 ms. It lasts the full 0.2 s at 8.5:1. [Our later study](THERMAL.md) passes the burst at 8:1 in the expected case. Revision E has since simulated 0.24 s bursts every 2 s. Its hottest switch reaches 127 °C at 8:1 and 99 °C at 12:1, in 50 °C air with an assumed extra 5 K/W between board and cooler. Nothing is measured.
- **A04, finger noise, is undecided for both.** moteus gives 1.0 or 5.6 mA depending on assumed converter noise. Revision E gives 0.06 to 3.5 mA depending on switch capacitance and temperature. The limit is 2.1 mA.

**The accuracy rows (A01, A02, A05) were run under different conditions:**

| | moteus | Revision E |
|---|---|---|
| Dead time, when both switches are off | 50 ns. The maker's loss data suggests up to 875 ns on x1 | 400 ns |
| Motor | mj5208 | P and H |
| Converter noise, in steps (*codes*) of the converter | Worst of 0.6 and 4.5 codes. The maker's figure for x1 is 4.5. c1 has none | 0.6 codes, our guess |
| Reported noise | Median of 12 simulated units | Worst of 16 cases on one sensor with no offset error |

The maker's own plots of an n1 show 1.8 to 4.7 codes, so 0.6 is probably too kind to both columns ([drive evidence](../EVIDENCE-DRIVES.md)). We ran an n1 at its maker's noise, 2.1 codes in use and 2.9 at zero current. Worst error up to 5 A was 36–42 mA and wander 9–19 mA. That meets the derived heavy-joint limits (226 and 115 mA) and misses the project's own (20 and 10 mA).

These push in both directions. With switch capacitance added, Revision E's finger error falls from 1.56 to 0.05 mA.

## How fast must a stop be?

**"5 mm" means extra travel over a healthy joint.** A joint already turning at 4 rad/s covers 5 mm in 2.9 ms with full fault torque, and in 3.1 ms with no fault at all.

| Stop | Torque ends after the fault is noticed | Left for noticing | Left with a load pushing | Hand travel if noticed at once |
|---|---:|---:|---:|---:|
| Reset wire on a moteus board, typical parts | 0.04 ms | 12.0 ms | 9.8 ms | 0 mm |
| Certified drive, 6.3 ms | 6.3 ms | 5.7 ms | 3.5 ms | 12 mm |
| Supply cut by the supervisor card, two heavy joints | 8.0 ms | 4.0 ms | 1.8 ms | 16 mm |
| Certified drive, 50 ms | 50.0 ms | nothing | nothing | 255 mm |

The first four columns are for the heavy joint. Travel is from rest with no load, until a 30 N·m brake stops the joint.

**0 mm does not mean the arm stays still.** It counts only travel beyond a healthy stop. A held 17.3 N·m load still drops about 32 mm (4.6°) before a brake that closes in 28 ms stops it, or about 42 mm if the brake takes 32 ms.

- **The reset wire is the main way to end motor torque. It holds nothing up.** Order the brake first, then follow the [stop sequence](../PROTECTION.md#the-stop-sequence). If the brake, gear or coupling fails, the load falls. The card holds a drive's reset line low, which should turn off all six transistors without the processor. 0.04 ms is our simulation of an isolated lead. Worst data-sheet leakage gives about 0.06 ms with a bare switch. **No maximum can be guaranteed, and no board has been tested** ([reset stop](RESETSTOP.md)). It cannot stop a drive with a shorted transistor.
- **6.3 ms is for the Everest XCR, the version we priced.** The NET version is listed at 4.8 ms.
- **The supply cut is a backup for a slow heavy joint only.** Above 7.3 rad/s the motor's own voltage keeps the gate driver awake, so the fault must start below about 5.2 rad/s. **While a heavy load is being lowered it fails sooner**, above 4.9 rad/s on x1 and r4.11 and 3.6 on c1's driver, because the falling load feeds the drive. The proposal asks for 12.
- **The cut leaves little time to notice.** Unloaded, it must act by the time the hand has moved 0.6 mm.
- **On a four-arm branch the cut is too slow.** It takes 15 ms and the arm joint allows 11.4.
- **A 12 ms stop still costs travel.** The extra is 24 mm from rest, 51 mm if the 9.8 ms stop has the load pushing, and 91 mm from 12 rad/s. A healthy stop from 12 rad/s already takes 326 mm.

### A hung processor is a different fault

**It does not give steady full torque.** We assume the timer repeats its last switch timings. That voltage stands still and pulls the rotor to one place.

| Processor hangs while the motor is | 7 pole pairs | 20 pole pairs |
|---|---:|---:|
| Pushing at 60 A from rest, no load | 18 mm, then holds | 7 mm, then holds |
| Same, 17.3 N.m load pushing the same way | 28 mm, then holds | keeps moving |
| Same, already turning at 12 rad/s | 119 mm, then holds | 168 mm, then holds |
| Holding 90 % of what 30 A can hold | 4 mm, then holds | 2 mm, then holds |
| Holding 1 % more than 30 A can hold | keeps moving | keeps moving |

No friction, supply limit or driver protection is included. From 12 rad/s the current passes 270 A, so the drive may fail first. **Unloaded from rest it stops by itself. With a load it can slip and keep going, so an independent stop is still needed.**

The worse case is a processor that keeps running on a wrong angle. In the maker's emulator a slipped encoder ran away on default settings. With error limits set, faults on a moving motor ended torque in 7 to 38 ms, and an encoder frozen at rest was never caught.

moteus does switch its driver off after a crash its processor detects (`fw/moteus_hw.cc:745`). A text search of `fw/` found no hardware watchdog for a hang.

## Every number

An error counts as hidden when it is at most a third of one already there. *Tighter* means the derived value is at least 1.5 times easier, *looser* at least 1.5 times harder. One rule now applies throughout: miss 5% of a sine, and keep 58.8° of margin so that 30° is left when inductance falls to 52%. Currents are peak phase amperes. Reasons are in [acceptance.csv](../../../independent/commercial/studies/needs/acceptance.csv), and evidence for each drive in [delivered.csv](../../../independent/commercial/studies/needs/delivered.csv).

| | Number | Project | Derived | Verdict | Under another choice |
|---|---|---:|---:|---|---|
| A01 | Finger current error near zero, mA | 2 | 11.2 | Tighter ×5.6 | 54.3, tighter ×27: loss measured on a real tendon finger |
| A02 | Heavy current error near zero, mA | 20 | 226 | Tighter ×11 | 20, physically derived: single cable stage |
| A03 | Current gain error, % of reading | 0.5 | 1.43 | Tighter ×2.9 |  |
| A04 | Finger current noise, 0-100 Hz, mA RMS | 1 | 2.08 | Tighter ×2.1 |  |
| A05 | Heavy current noise, 0-100 Hz, mA RMS | 10 | 115 | Tighter ×12 | 10.2, physically derived: single cable stage |
| A06 | Finger smallest repeatable change, mA | 5 | 25 | Tighter ×5 |  |
| A07 | Heavy smallest repeatable change, mA | 50 | 677 | Tighter ×14 | 60, physically derived: single cable stage |
| A08 | Error of a small change; 29 of 30 right signs, % | 20 | none | Unprovable |  |
| A09 | Current loop update, kHz | 20 | 17.3 | Physically derived | 6.11, tighter ×3.3: 10 % miss and 45 deg margin |
| A10 | Current sample to new duty, us | 50 | 57.9 | Physically derived | 168, tighter ×3.4: 10 % miss and 45 deg margin |
| A11 | Update timing jitter, us | 0.5 | 0.561 | Physically derived |  |
| A12 | Current loop bandwidth, Hz | 1,000 | 999 | Physically derived | 497, tighter ×2: misses 10 % |
| A13 | Phase margin, deg | 45 | 58.8 | Physically derived |  |
| A14 | Current step overshoot, % | 15 | 20 | Physically derived |  |
| A15 | Local stiffness loop, kHz | 2 | 1.21 | Tighter ×1.7 | 1.39, physically derived: current loop missing 10 % |
| A16 | Output torque bandwidth, Hz | 50 | 49.9 | Physically derived | 24.9, tighter ×2: misses 10 % |
| A17 | Disturbance to first corrective duty, ms | 1 | 1.9 | Tighter ×1.9 | 1.74, tighter ×1.7: current loop missing 10 % |
| A18 | Command and state rate per joint, kHz | 1 | 1 | Physically derived | 0.25, tighter ×4: each joint closes its own stiffness loop |
| A19 | Timing spread between joints, us | 5 | 87.7 | Tighter ×18 |  |
| A20 | Command bytes per joint, bytes | 48 | none | Unprovable |  |
| A21 | Delivery deadline in the cycle, us | 945 | none | Unprovable |  |
| A22 | Periods tested without a timing miss, periods | 1,000,000 | none | Unprovable |  |
| A23 | Fault record length, ms | 100 | 317 | Looser ×3.2 |  |
| A24 | Optional fast record length, ms | 2,000 | 24.7 | Tighter ×81 |  |
| A25 | Spare logic, memory, arithmetic and clock, % | 20 | none | Unprovable |  |
| A26 | Heavy peak current, A | 60 | none | Unprovable |  |
| A27 | Heavy holding current, A | 30 | none | Unprovable |  |
| A28 | Heavy burst, short, s | 0.2 | 0.206 | Physically derived |  |
| A29 | Heavy burst, long, s | 2 | 0.206 | Tighter ×9.7 |  |
| A30 | Heavy joint speed, rad/s | 12 | 12.1 | Physically derived |  |
| A31 | Heavy joint speed, challenge, rad/s | 24 | 12.1 | Tighter ×2 |  |
| A32 | Fingertip torque sine, 50 Hz, mN.m | 0.7 | 4.7 | Tighter ×6.7 | 22.8, tighter ×33: loss measured on a real tendon finger |
| A33 | Brushed finger current peak, A | 0.75 | none | Unprovable |  |
| A34 | Task retention, average, % | 90 | none | Unprovable |  |
| A35 | Task retention, each family, % | 75 | none | Unprovable |  |

- **A01 and A32 rest on our tendon projection, 0.0047 N·m, which is probably low.** It counts two bearing pulleys only. A real tendon finger ([PACT](https://arxiv.org/abs/2611.05302)) lost 14% at its first joint, about 0.023 N·m here. We keep the low figure because it is the harder test. Neither verdict changes.
- **A02, A05 and A07 rest on one planetary actuator**, with 0.39 N·m of error left after a friction model. For a single cable stage the project's numbers are right.
- **A05 and A07 hold only near standstill.** In a joint moving steadily one way, friction is nearly constant and a small current change can reach the output. Nobody has tested that.
- **A18 depends on where the loop closes.** A grasp closed by the host failed at 250 Hz in our simulation, and at 500 Hz with the longer delay. A legged machine stood at 250 Hz.
- **A28 to A31 rest on one assumed 0.3 m jump.** The owner has named no robot.

## What each kind of drive provides

**Of the project's 29 challenges, stock moteus fails 9 and settings cut that to 4.** An outside supervisor leaves 2 failures on paper. One of the two it removes becomes "unknown", not "solved", and the other only "partly". Revision E also fails 2: earlier power stages showed damaging stress in simulation, and no board exists. Six challenges belong to sensors, mechanisms or the host with any drive. These are our readings of evidence, listed in [functions.tsv](../../../independent/commercial/studies/needs/functions.tsv).

**Patched moteus** means our six additions to the maker's firmware, run in its emulator ([firmware study](../FIRMWARE.md)). An earlier copy of those results said the reflex failed and the full build would not start. Both work in the study's final results, and our copy is now those. A test now fails if the two differ.

- The reflex cut the drive voltage 18–66 µs after a force reading changed, 60 times out of 60, also with all six additions in one build. The reading was placed straight into the converter, so sensor delay is missing.
- With all six, no reply was late on n1 at 20 kHz. A c1 at its default 30 kHz was late 34 times in 500.
- The separate watchdog patch is not in that build. A later [combined image](IMAGE.md) holds both, and works on all three. *Corrected on 2026-12-22:* a c1 needs 25 kHz or less only in field weakening with jerk limits, or above 1,000 messages a second.

## Proposed replacement requirements

**PROPOSAL. The owner has not accepted it.** R05 was 20 ms in our first version. It is now 50 ms, because 20 ms stopped healthy arms when the computer paused ([simulated arm](CAPSTONE.md)). Who provides each item and how to check it are in [proposed.tsv](../../../independent/commercial/studies/needs/proposed.tsv).

| | Proposed requirement | Value | Applies to |
|---|---|---:|---|
| R01 | From the start of a drive fault, motor torque ends without help from the drive's own processor. Noticing the fault is included. Torque stays off until a person restarts it, and the cut is proved at every start | 9.8 ms | Heavy joint with 17.3 N.m pushing the same way, at any speed up to its rated one. 12 ms with no load. Redo for each joint |
| R02 | Extra hand travel after a single drive fault, beyond what a healthy stop with the same brake would take | 25 mm | Heavy joint from rest with no load. Allow 50 mm with the 17.3 N.m load and 90 mm from 12 rad/s |
| R03 | A joint that can fall is held with power off. Where any drop is unacceptable the support already carries the load | 4.6 deg | Heavy joint with a 30 N.m brake that closes in 28 ms |
| R04 | The supply stays under the lowest drive limit when every joint brakes and the battery is disconnected. Time allowed before the clamp acts | 175 us | One heavy joint returning 250 W to 470 uF from 12 cells, 54 V limit. Divide by the number of joints braking together |
| R05 | Each joint notices its own lost commands and does what was chosen for it: stop and hold, damp or release | 50 ms | All joints. Never use a mode with no timeout |
| R06 | A frozen, slipped or reversed angle sensor is caught and torque has ended before the hand has moved 5 mm further than a healthy joint. This includes a freeze at rest | 9.8 ms | Joints covered by R01 |
| R07 | Heavy joint current offset, geared | 225 mA | Planetary or similar gears |
| R08 | Heavy joint current noise, 0-100 Hz RMS, geared | 115 mA | Same, near standstill. Unknown while moving |
| R09 | Heavy joint smallest repeatable change, geared | 600 mA | Same, near standstill. Unknown while moving |
| R10 | The project's 20, 10 and 50 mA numbers, kept only for joints that can use them | 20 mA | Direct drive or single cable stage |
| R11 | Finger force is measured at the pad and held within 0.02 N on average | 0.02 N | Fingers that touch gently |
| R12 | Finger current offset | 11 mA | Fingers |
| R13 | Finger current noise, 0-100 Hz RMS | 2 mA | Fingers that track a moving force without a pad sensor |
| R14 | Current loop bandwidth, with 30 deg of margin left at the lowest inductance. Update rate and delay are the maker's choice | 1000 Hz | Joints that must follow a 50 Hz torque within 5 %. 500 Hz follows it within 10 % |
| R15 | Stiffness loop closed beside the motor, not across the bus | 1.2 kHz | All joints |
| R16 | Touch to first corrective duty | 1.9 ms | Joints that meet stiff surfaces at up to 0.12 m/s. Otherwise slow the approach or soften the hand |
| R17 | Torque bandwidth measured after the gears | 50 Hz | Legs. Other joints by their own task |
| R18 | Command rate with interpolation on the drive | 250 Hz | Joints that keep R15 local. 1,000 Hz if the host closes the grasp loop |
| R19 | Timing spread between joints, or a known spread that is corrected | 85 us | Limbs sharing a stiff object |
| R20 | Joint strength at the output, in N.m: 34.6 for 0.2 s and 17.3 held, at up to 12 rad/s | 34.6 N.m | Heavy joints, until the owner names a robot. Choose the gear to suit the drive |
| R21 | Fault record reaches 100 ms back and runs until the joint stops | 317 ms | Each joint. May be stored outside the drive |
| R22 | Setup refuses swapped wires, reversed sensors and the wrong motor before allowing normal torque | 0 accepted faults | All joints |
| R23 | A claimed rate is stated as its 95 % lower limit, with the number of separate units | 95 % | Every claim |

**Four rows need more care than the table shows.** *Added on 2026-12-23:*

- **R01 and R06** are for 8:1 gears. At 15:1 and 60 A, use about 8.7 ms loaded and 9.8 ms unloaded.
- **R04** is for a moteus n1 or x1. **Do not use 12 cells with a c1:** its limit is 51 V ([maker's table](../../../independent/commercial/studies/ripple/sources.tsv)) and 12 full cells are 50.4 V. Nine cells allow about four times longer on n1 or x1.
- **R15 is too wide at "all joints".** Light motors with low gearing need it, and so does any joint that must be this stiff. The heavy geared leg joint managed one simulated landing with up to 2 ms of total bus delay ([newer work](REVENEW.md)). Test before requiring it there.
- **R17 holds only while the gears stay loaded one way.** Nothing we tried reached 50 Hz when torque reversed through 0.33° of gear play, and we found no task that needs it ([output loop](OUTPUTLOOP.md)).

ELE2, EXT1, FAB1, FUT1 and REC2 carry no number to challenge. Keep them as written. Dropped because they describe one way to build a controller: update rate, sample delay, command bytes, delivery deadline, spare logic, the two second fast record and the million-period test.

## What the review changed

| Objection | Our check | Result |
|---|---|---|
| A28 fails at 8:1, hidden by an unstated 3% allowance | Confirmed in the project's heat table | Now a miss. A29 too. Allowance removed |
| A20 is moteus's own frame size | Confirmed | Now unprovable, out of every score |
| A09, A10, A12 use looser rules than A13, A16 | Confirmed | One rule. The three now follow from physics. A15 becomes tighter |
| Revision E's margin came from another controller | Source wrong, confirmed. The proposed fail is **rejected** | 66.3° nominal for the controller with 1,038 Hz. The 57.0° offered instead already includes low inductance. At 52% it keeps 45.9°, and 30° is needed |
| A frozen processor is not steady full torque | Confirmed with two solvers | Table above |
| Stop times leave out noticing and the 7.3 rad/s limit | Confirmed | Both drives now "unknown" on the stop. The arm branch fails |
| 12 ms and 25 mm hold only from rest, unloaded | Confirmed | Now extra travel, with load and speed |
| Heavy current limits do not cover steady motion | Confirmed for A05 and A07. **Rejected** for A02, which is a constant error | Scope added |
| A18 used the easier task | Confirmed | Now 1 kHz, or 250 Hz with local stiffness |
| Accuracy conditions differ | Confirmed, except the frequency band, which is 10–100 Hz for both. Converter noise also differs | Table above. Not rerun |
| Scores use different rows | Confirmed | Shared rows only, without the jump |

We also found one of our own: a held load falls 4.6°, not 2°, because it keeps falling while the brake slows it.

*Corrected on 2026-12-23 after another reading:* the reset wire was called "the main stop" with no word about the falling load. The gear ratio behind the stop limits and the limits of R01, R04, R06, R15 and R17 are now stated.

## What this does not show

- **The joints are invented.** A real motor and gear change every row that uses them.
- **Several limits rest on our choices:** 5 mm of travel, 10 N of contact, a one-third share, 5% of a sine, 5,000 N/m at the hand and a 30 N·m brake. [results.json](../../../independent/commercial/studies/needs/results.json) shows how some answers move.
- **The controllers were not rerun on one motor under one set of conditions.** Until that is done, the counts do not rank them. Revision E's bandwidth is its worst case and moteus's is one nominal motor.
- **The hang model is simple.** We did not check in the chip's manual that its timer keeps running, or test it on a drive.
- **Tendon friction is an estimate.** With our low figure A01 passes for moteus by only 2%. With the PACT loss it would pass by a factor of five.
- **"Not found" is not "impossible".** We may have missed a feature.
- **No number here is a safety approval.**

## Reproduce

Project inputs come from commit `e77d0b5`. The Revision E current baseline is the project's code at `b4a9646`.

```
cd independent/commercial
bin/light python3 -B -m studies.needs.needs            # about 5 s, rewrites the tables
bin/light python3 -B -m studies.needs.needs --tables   # prints the tables above
bin/light python3 -B -m studies.needs.n1_noise         # n1 at its maker's noise
cd ../.. && independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_needs
```
