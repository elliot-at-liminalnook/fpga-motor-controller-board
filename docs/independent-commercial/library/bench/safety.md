# Bench safety: the supply's current limit does not make the arm safe, and one switch must close the brake as well as cut the power

> **Corrected on 2026-12-23; the [report](REPORT.md) and [SECOND](SECOND.md) win where they differ.** Overruled here: the largest return is 57 W (light arm) or 165 W (heavy arm), not 52 W. 51 mm is not a safety distance. The 28 V clamp must come out before the full-voltage step, where 1 Ω would burn 1,430 W. Finding 10: 0.53 and 1.42 s are second-hand, from Sugimoto and others, 1984. The EX354 "source only" statement is on printed page 9. BENCHDAY line numbers are older than its 17:13 version.

Written 2026-12-23. Nothing was built or measured by us. Sums marked "estimate" are ours, by hand. This is not a safety certificate.

## The answer

1. **Keep people out with distance and a fixed panel.** A stop button is the back-up, not the protection. A person needs about 0.3 to 0.5 s to press it. The raised arm reaches the bottom in about 0.2 to 0.4 s.
2. **A current-limited supply does not limit the push.** At 24 V and 0.5 A it can hold about 21 N.m at the joint, more than the 17.3 N.m arm. It does limit how fast a *runaway* gains energy, which is useful.
3. **An ordinary bench supply cannot take braking energy back, and some are damaged by it.** Put a diode in its plus wire. Put the clamp on the drive's side of that diode.
4. **Our 40.8 V clamp setting does not suit a 24 V bench.** One bench supply we checked withstands only 40 V from outside. Use about 28 V for the bench, or a diode, preferably both.
5. **One stop action must do two things: cut the motor power and cut the brake coil.** The bench-day kit gives the coil its own switch. If only the motor power is cut, the brake stays open and the arm falls.
6. **After stopping, wait for the meter.** A fixed discharge resistor of about 470 ohm brings 2.4 mF from 24 V to 2 V in about 3 s.
7. **No lithium pack for first tests.** This agrees with our present advice.

**Words.** *Clamp*: a switch and resistor that burn returned energy. *Bus*: the plus and minus wires feeding the drive. *Back-feeding*: current pushed into a supply's output. *Runaway*: the motor drives on without being asked. *Hold-to-run*: a button that allows motion only while held.

## What it would change in our design

| Change | Where | Status |
|---|---|---|
| Add a series diode to the bench-day list. MEASURE has it, BENCHDAY does not | BENCHDAY, `studies/benchday/steps.py` | proposal |
| Give the bench its own clamp setting, about 28 V on and 27 V off, for a 24 V supply | BENCHDAY, STOPBOARD | proposal, untested |
| For the bench only, lower `servo.max_voltage` from 47.8 V to about 32 V | bench settings | proposal. 47.8 V stays right for the 9-cell robot |
| One stop contact chain opens both the motor-power contactor and the brake-coil relay | BENCHDAY, STOPBOARD emergency loop | proposal |
| State the supply's current limit for every step. Today the kit says only "24 V with a fuse" | `steps.py` | gap |
| Replace "guard" by a fixed panel that needs a tool to remove, with stated gaps and distances | MEASURE shopping list | proposal |
| State a DC breaking rating for the cut-off switch | MEASURE shopping list | gap |

**Suggested voltage order for the bench** (our design choice): supply 24 V, clamp 28 V, drive starts heating the motor at 29 V, drive faults at 32 V, supply damage at 40 V on the one model we checked.

## The energy sums (estimates)

Inputs from `joint/outside/data.py`: arm torque 17.28 N.m when level, arm inertia 0.18 kg m2, gear 15:1, rotor 5.69e-4 kg m2, 0.083 N.m/A, 24 + 3.1 mohm, 1.2 mF per drive. Two drives give 2.4 mF, as in the kit. Friction is ignored, so speeds are upper values.

**Two versions of the arm.** The model's 0.18 kg m2 is low for a weight 0.4 m out. A 17.28 N.m load sitting entirely at 0.4 m is 17.28 / (9.81 x 0.4) = 4.40 kg, with 4.40 x 0.4^2 = 0.70 kg m2. Moving parts together:

- Model arm: 0.18 + 5.69e-4 x 15^2 = 0.18 + 0.128 = **0.308 kg m2**
- All weight at the hand: 0.70 + 0.128 = **0.83 kg m2**

| Case | Sum | Result |
|---|---|---:|
| Drop from 70 degrees to hanging | 17.28 x (1 - 0.342) | 11.4 J |
| Drop from level | 17.28 x 1 | 17.3 J |
| Drop from straight up | 17.28 x 2 | 34.6 J |
| Hand speed after a 70 degree drop, model arm | sqrt(2 x 11.4 / 0.308) = 8.6 rad/s x 0.4 m | 3.4 m/s |
| Same, weight at the hand | sqrt(2 x 11.4 / 0.83) = 5.2 rad/s x 0.4 m | 2.1 m/s |
| Time to fall from 70 degrees | 1.57 x sqrt(J / 17.28) x 1.09 | 0.23 to 0.38 s |
| No-load joint speed at 24 V | 100 rpm/V x 24 / 15 = 160 rpm | 16.8 rad/s, hand 6.7 m/s |
| No-load joint speed at 37.8 V | 252 rpm | 26.4 rad/s, hand 10.6 m/s |
| Motion energy there, 24 V | 0.5 x (0.308 to 0.83) x 16.8^2 | 43 to 117 J |
| Motion energy there, 37.8 V | 0.5 x (0.308 to 0.83) x 26.4^2 | 107 to 289 J |
| Bare rotor at 24 V, 2,400 rpm | 0.5 x 5.33e-4 x 251^2 | 17 J |
| Bare rotor at 37.8 V, 3,780 rpm | 0.5 x 5.33e-4 x 396^2 | 42 J |
| Stored in 2.4 mF at 24 V / 37.8 V | 0.5 x 0.0024 x V^2 | 0.7 / 1.7 J |
| One amp-hour of a 9-cell pack at 3.7 V a cell | 33.3 V x 3,600 C | 120,000 J |

- **The motor can be more dangerous than the fall.** A runaway at 24 V can hold more energy than the whole drop from straight up.
- **These speeds assume that the drive's own speed limit has failed too.** Our settings limit it to about 18 rad/s at the joint.
- **Staying at 24 V matters.** Going to 37.8 V multiplies possible runaway energy by (37.8 / 24)^2 = 2.5.
- **A weight that comes loose can fly.** From 1 m high it falls for 0.45 s. At 3.4 m/s it lands 1.5 m away, at 6.7 m/s 3 m away. A line on the floor does not stop it. A panel can.

**What the supply limit does.** Added energy is at most power x time. For a 0.53 s reaction, plus up to 0.7 J already in the capacitors:

| Setting at 24 V | Power | Added in 0.53 s | Added in 1.42 s | Torque it can sustain at stall |
|---:|---:|---:|---:|---:|
| 0.5 A | 12 W | 6 J | 17 J | 21 N.m, 53 N at the hand |
| 1 A | 24 W | 13 J | 34 J | 30 N.m, 76 N |
| 5 A | 120 W | 64 J | 170 J | 68 N.m, 169 N |

Stall sum for 0.5 A: I = sqrt(12 / (1.5 x 0.0271)) = 17.2 A. Then 17.2 x 0.083 x 15 = 21.4 N.m. The arm's fall energy is **not** in this table, because gravity needs no supply.

**How fast returned energy lifts a 24 V bus of 2.4 mF.** Energy = 0.0012 x (V^2 - 576).

| Bus reaches | Energy needed | Meaning |
|---:|---:|---|
| 28 V | 0.25 J | proposed bench clamp |
| 30 V | 0.39 J | highest value `measurement.before` accepts |
| 40 V | 1.23 J | external limit of one bench supply |
| 40.8 V | 1.31 J | our stop board's clamp switches on |
| 47.8 V | 2.05 J | our drive setting faults |
| 54 V | 2.81 J | moteus x1 absolute limit |

The 11.4 J stroke is far above all of these. Capacitors alone would need 11.4 / (0.5 x (30^2 - 24^2)) = 70 mF to stay under 30 V. That is why a clamp is needed.

**Largest return in the bench day.** At 3 rad/s gravity supplies at most 17.28 x 3 = 52 W. A 1 ohm clamp at 28 V burns 28^2 / 1 = 784 W, so it would be on about 7 % of the time.

**Discharge.** 470 ohm x 2.4 mF = 1.13 s. From 24 V to 2 V takes 1.13 x ln(12) = 2.8 s. At 40.8 V the resistor burns 40.8^2 / 470 = 3.5 W, so use a 10 W part.

## Findings

**1. The maker of our drive calls a cheap lab supply the most dangerous source.**
- Value: such supplies typically cannot sink current. The maker names a two-quadrant supply, one that can also absorb current, as the right device.
- Source: moteus `docs/guides/electrical-setup.md`, "Hardware design considerations", in `vendor/moteus`.
- Type: maker's guidance. Confidence: high for this drive. Affects: BENCHDAY, MEASURE.

**2. A real bench supply states 40 V as the most it withstands from outside.**
- Value: main output 0 to 35 V, 4 A. Withstands up to 40 V "forward voltage". Reverse current through its diode at most 3 A. It can only source current.
- Source: Thurlby Thandar EX354D/EX354Tv manual, pp. 2 and 8, and "Series or Parallel Connection": [manual copy at a university](https://people.ece.ubc.ca/~eng-services/files/manuals/Man_PowerSupply_TTI-EX354Tv.pdf).
- Type: maker's specification. Confidence: high for this model, unknown for others. Affects: STOPBOARD clamp setting when used on a bench.

**3. Rigol tells users not to connect loads that can push current back.**
- Value: returned current can upset the supply's control loop. Only passive loads are intended.
- Source: Rigol DP832 user manual, page 5 of 144: [manual copy](https://www.manualsdir.com/manuals/841582/rigol-dp832.html?page=5). The March 2013 DP800A guide we also opened does not contain the words we searched for.
- Type: maker's warning. Confidence: medium, read through a page reader. Affects: BENCHDAY, MEASURE shopping list.

**4. A diode protects the supply, not the bus.**
- Value: it blocks returned current. The energy left on the bus still needs a braking resistor. Magna-Power says back-feeding an unprotected supply can damage its output beyond repair.
- Source: [Magna-Power, blocking diode or bidirectional supply](https://magna-power.com/blog/blocking-diode-vs-bidirectional-reverse-energy).
- Type: vendor claim, and this vendor sells the diode option. Confidence: medium. The physics agrees. Affects: MEASURE safety step 4, BENCHDAY.

**5. The supply's output capacitor ignores the current limit.**
- Value: shorting the output gives a pulse that does not depend on the limit setting. The manual says all precision bench supplies share this.
- Source: EX354 manual, p. 8, "Instantaneous Current Output".
- Type: maker's statement. Confidence: high. Affects: MEASURE. Set the voltage, output off, connect, then switch on.

**6. Over-voltage protection in the supply is not a clamp.**
- Value: on the Rigol DP800A it switches the *output* off, in 1.5 ms when set to 3 V or more. The factory setting is off.
- Source: DP800A User's Guide UGH03102-1110, pp. 2-50 and 5-2: [copy](https://www.csulb.edu/sites/default/files/document/rigol-dp800-dc-power-supply-user-guide.pdf).
- Type: maker's specification. That it leaves the energy on the bus is our inference. Confidence: medium. Affects: BENCHDAY.

**7. The drive can burn returned energy in the motor, but only while its program is in control.**
- Value: `servo.max_regen_power_W` adds a current that makes heat and no torque. The factory value turns this off. For 52 W the code asks for sqrt(52 / (1.5 x 0.0271)) = 36 A. A second method starts 3 V below `servo.max_voltage` and adds 1 A per 0.025 V. With 32 V set, 52 W should hold the bus near 29.9 V (estimate).
- Source: `fw/bldc_servo_control.h` lines 1434-1477, `fw/bldc_servo_structs.h` lines 518 and 657-669.
- Type: code reading plus estimate. Confidence: high for the code, medium for the voltage. Affects: bench settings.
- **Evidence against needing a clamp:** with these settings the healthy bench day might pass without one. We still advise it, because the settings stop working after a fault, a reset or a frozen program.

**8. A limp falling arm should not lift the bus by itself.**
- Value: at 8.6 rad/s the motor turns at 1,230 rpm and makes about 12 V, below 24 V. Above 16.8 rad/s at the joint it would push current back even with the drive off.
- Source: our sum with ODrive's 100 rpm/V from `joint/outside/PARTS.md`.
- Type: estimate. Confidence: medium. Affects: BENCHDAY. The voltage risk is controlled braking and runaway, not the fall.

**9. If the supply limits, the drive gives no early warning.**
- Value: moteus reports under-voltage only below 4.0 V. Its hardware table gives 10 V as the lowest supply. Between them torque may be lost without this fault.
- Source: `fw/bldc_servo_control.h` lines 1790-1793, `docs/reference/hardware.md`, "Electrical Limits". The gate driver has its own low-voltage check, whose level we did not look up.
- Type: code reading. Confidence: high for the 4 V, medium for the effect. Affects: BENCHDAY. **A limit set too low can itself drop the arm.** The kit should stop when the bus sags below about 20 V.

**10. People are slower than the arm.**
- Value: 0.53 s mean from unexpected robot movement to the stop button. The mean plus two standard deviations is 1.42 s. In a second experiment practised subjects took about 0.25 s at 0.45 m/s and 0.40 s at 0.15 m/s.
- Source: Etherton, Helander and Karwan, 1987, pp. 191-195: [CDC archive](https://stacks.cdc.gov/view/cdc/185415). The 0.53 s is their report of Sugimoto et al., 1984, which we did not open.
- Type: measured. Nine men in the second experiment, who had practised. The group size of the first is not given there. Confidence: medium. Affects: BENCHDAY, ROBOTSTOP. At 3 rad/s the hand moves 1.2 m/s x 0.53 s = 0.64 m before anybody presses.

**11. An emergency stop is only a back-up, and it is not a lock-out.**
- Value: it must not replace other measures. It must not be used to make a machine safe to work on, because the button can separate from its contacts and look "off".
- Source: WorkSafe New Zealand, *Safe use of machinery*, September 2026, pp. 40-41: [free PDF](https://www.worksafe.govt.nz/dmsdocument/20169-safe-use-of-machinery/latest/). Page 47 adds that stored energy must be released or held back.
- Type: official guidance. Confidence: high. Affects: BENCHDAY, FIRSTJOINT. Before hands go in: supply output off, its lead unplugged at the supply, meter near 0 V, arm hanging.

**12. Official numbers exist for guard openings.**
- Value, New Zealand: gap up to 6 mm at least 20 mm from the danger, 12 mm at 120 mm, 40 mm at 850 mm.
- Value, United States, for presses: 1/4 inch (6 mm) at 1/2 to 1 1/2 inch, up to 2 1/8 inch (54 mm) at 17 1/2 to 31 1/2 inch (445 to 800 mm).
- Source: WorkSafe NZ, p. 34, Table 3. [OSHA 1910.217](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217), Table O-10.
- Type: official guidance and regulation. Confidence: high for the values. They describe reaching in, not parts flying out. Affects: MEASURE "guard". New Zealand's guide also rejects wing nuts and other fasteners that fingers can undo (p. 32).

**13. OSHA uses 1.6 m/s for a moving hand.**
- Value: safety distance = 63 inch/s x stopping time. For a 32 ms brake alone that is 51 mm. For 0.5 s it is 0.8 m.
- Source: OSHA 1910.217(c)(3)(iii)(e) and (h)(9)(v).
- Type: regulation for presses, borrowed here. Confidence: medium for our use. Affects: any later light curtain or door switch.

**14. People get hurt when they enter a robot's space while power is available.**
- Value: the manual describes accidents of this kind. It says operators should have no access to hazards in automatic mode, and at most 250 mm/s when a trained person must be near in manual mode.
- Source: [OSHA Technical Manual, Section IV, Chapter 4](https://osha.gov/otm/section-4-safety-hazards/chapter-4), V.4, VI.4.4, VI.5, VIII.1. We read about the first three quarters through a page reader.
- Type: official guidance. Confidence: high. Affects: BENCHDAY. It supports the rule "nobody within reach". 250 mm/s at 0.4 m is only 0.63 rad/s. **We do not propose using it to allow people near.**

**15. The arm's energy is in the range where a head injury is a concern.**
- Value: thresholds used for falling debris and drones are 14.9 J (meant to protect against serious injury), 33.9 J and 79 J. Our cases: 11.4 J from 70 degrees, 34.6 J from straight up, 43 J or more in a 24 V runaway.
- Source: according to PubMed, Svatý et al., 2022, sections 2 and 2.2: [DOI](https://doi.org/10.1016/j.heliyon.2022.e11677).
- Type: review of other work plus crash tests. Confidence: low for our arm. The authors found such thresholds too strict for soft drones. A stiff metal arm is closer to the rigid case, and it can also **crush** against a stop, which these figures do not cover. Affects: BENCHDAY.

**16. An ordinary stop-button contact is not rated to break the motor supply.**
- Value: Schneider ZBE102 carries 10 A, but for inductive direct current (class DC-13) it is rated 0.55 A at 125 V. Its endurance figure at 24 V is 0.5 A. It has *positive opening*: the button forces the contact apart.
- Source: Schneider ZBE102 datasheet, 24 May 2023, pp. 1-2: [copy](https://cdn.yesss.co.uk/documents/2106395_03_ZBE102_Datasheet_b1fc3fc4f792a17633b6ce747494b316.pdf).
- Type: maker's specification. Confidence: high. No DC-13 maximum for 24 V is stated there. Affects: MEASURE "cut-off switch". Let the button open the coil of a DC-rated contactor. STOPBOARD's loop already works this way.

**17. At 24 to 40 V, burns and sudden motion matter more than shock.**
- Value: OSHA exempts live parts below 50 V from the switch-off rule only if there is no added risk of burns or arc explosion. Rings and watch bands may not be worn where they could touch live parts. Capacitors must be discharged where their energy could hurt someone.
- Source: [OSHA 1910.333](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333), (a)(1), (b)(2)(ii)(C), (c)(8).
- Type: regulation. Confidence: high. Affects: MEASURE. "No rings, no watch" is missing from the motor steps.

**18. Free rotation is required for the drive's set-up, so the motor is unguarded by its load.**
- Value: the maker warns that the motor must spin freely. One option limits it to a turn each way.
- Source: moteus `docs/guides/calibration.md`, lines 24 and 44.
- Type: maker's guidance. Confidence: high. Affects: MEASURE safety step 6, which already says this. Bolt the motor down: 60 A x 0.083 = 5 N.m tries to twist it off the bench.

## A bench layout that follows from this (proposal)

- **Wiring order:** bench supply, fuse, diode, contactor, then on the drive's side: clamp, discharge resistor, voltmeter, drive. The clamp must stay connected to the drive when the contactor opens.
- **Stop:** one red button, with separate contacts for contactor and brake coil. A hold-to-run button in the same chain is better, because letting go is enough. Restart only by a second, deliberate action.
- **Panel:** fixed, needs a tool, higher than the arm's reach. No gap over 12 mm within 850 mm of the arm, and none over 6 mm within 120 mm. Panel material and thickness for a thrown 4 kg weight are **unknown**.
- **Operator:** at least 0.4 m arm + 0.85 m reach = 1.25 m from the axis, outside the panel. This is our sum, not an official distance.
- **Arm:** bolted hard stops with pads, weight fixed by a screw and a second retainer.
- **Rule for hands:** arm hanging, output off, lead unplugged at the supply, meter near 0 V.

## Contradictions with our pages

| File and line | It says | The source or sum says |
|---|---|---|
| `topics/BENCHDAY.md` 39 | Connect the clamp before step 3 | A clamp alone does not protect the supply. MEASURE line 68 asks for a diode, and BENCHDAY never mentions one. The clamp's 40.8 V is above the 40 V one supply withstands |
| `topics/STOPBOARD.md` 270 | Clamp on at 40.8 V | Right for 37.8 V, too high for a 24 V bench supply without a diode |
| `studies/benchday/steps.py` 94 | Brake coil in "its own switch"; line 13 puts "the switch-off" in your hand | It does not say that one action does both. Cutting only motor power leaves the brake open |
| `studies/benchday/steps.py` 94 | "24 V with a fuse" | No current limit is given. A fuse is no substitute |
| `studies/benchday/steps.py` 94 | Load the settings of `joint/outside/data.py` | Those include `servo.max_voltage` 47.8 V, 23.8 V above the bench supply |
| `MEASURE.md` 79 and `measurement/before.py` | Run it before each new setup | It has no input for a clamp. With 11.4 J against 0.39 J of room it refuses the bench day. BENCHDAY does not mention it |
| `MEASURE.md` 163 | "Cut-off switch" | No DC breaking rating |
| `topics/BENCHDAY.md`, step table | Steps numbered 0 to 7, brake delay after quick strokes | The program now has ten steps and tests silence and brake first. The program is newer, so the page needs updating |
| `joint/outside/data.py` | 17.28 N.m, 0.18 kg m2, hand at 0.4 m | Possible only if the weight sits near 0.10 m and is about 17 kg (0.18 x 9.81 / 17.28 = 0.10 m). A real arm with the weight at the hand has about 0.70 kg m2. It falls more slowly and holds more energy at the same speed |

**Agreement:** nobody within reach, 24 V at first, no lithium pack, test the switch before each session, eye protection. We found nothing against these.

## What remains unknown

- **How our own supply behaves when back-fed.** No model is chosen. We found published limits for one model only.
- **Whether the bench day fits a given current limit.** Gravity alone needs up to 52 W at 3 rad/s, plus about 8 W of winding heat. That is 2.5 A at 24 V before any acceleration.
- **What the brake relay does when the computer freezes.** It depends on a function the owner must write. A relay may simply stay on.
- **What panel stops a thrown 4 kg weight.** We opened no source on this.
- **The free text of ISO 13850, IEC 60204-1 and ISO/TS 15066.** We did not open them. No figure here comes from them.
- **Fire handling for a lithium pack.** The university guides we found could not be opened, so we give no advice beyond "do not use one yet".

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

No person within reach in any of these.

**A. Does the chosen supply survive returned energy?**
- Why: it decides diode and clamp settings.
- Method: no motor. First read the supply's manual for its external voltage limit. Then, with diode fitted and output at 12 V, charge a 2.2 mF capacitor behind the diode from a second supply to 20 V. Watch the first supply's terminals.
- Expected by hand: the first supply stays at 12 V. The capacitor holds 0.5 x 0.0022 x 400 = 0.44 J.
- Would change our minds: its terminals rise above 12.5 V.
- Load: hardware. Priority: high.

**B. Does one button do everything?**
- Why: cutting only the motor power drops the arm.
- Method: brake on the bench, no arm. Press once. Record contactor output, brake-coil current and bus voltage. Repeat with the computer frozen and with its cable pulled.
- Expected: both circuits open within some tens of milliseconds. The brake grips after 24 to 32 ms. The bus is under 2 V after about 3 s with 470 ohm.
- Would change our minds: the coil stays on in any case.
- Load: hardware. Priority: highest.

**C. Can drive settings hold a 24 V bus without a clamp?**
- Why: it could make the first bench simpler.
- Method: run the maker's code in the virtual joint with a supply that takes nothing back, `servo.max_voltage` 32 V, the 70 degree stroke, once with and once without `servo.max_regen_power_W` 0. Then add a fault in the middle of braking.
- Expected: about 29.9 V in the healthy run without the regen limit. After the fault the voltage depends on current still in the windings.
- Would change our minds: over 32 V in a healthy stroke, or no rise even after faults.
- Load: heavy. Priority: medium.

**D. What supply limit is enough, and what happens just below it?**
- Why: too low drops the arm, too high feeds a runaway.
- Method: virtual joint, limits of 1, 2, 3 and 5 A at 24 V, all bench-day steps.
- Expected: slow strokes pass at 2 to 3 A. At 1 A (24 W) the bus sags in lifts faster than about 24 / 17.28 = 1.4 rad/s, less losses.
- Would change our minds: the bus sags at 3 A in slow strokes.
- Load: heavy. Priority: high.

**E. How far does the arm run away before the brake holds it?**
- Why: it sets the hard stops and panel.
- Method: virtual joint, full-torque runaway from hanging at 24 V, limits of 1 and 5 A, stop after 0.53 s and 1.42 s. Use 0.18 and 0.70 kg m2.
- Expected: at 1 A at most 13 J is added in 0.53 s, less than the 17.3 J needed to reach level. At 5 A, 64 J is available and the arm can go over the top.
- Would change our minds: it reaches level at 1 A.
- Load: heavy. Priority: high.

## Sources opened

| Source | What we read |
|---|---|
| moteus docs and firmware, in `vendor/moteus` | Electrical setup, over-voltage page, hardware table, calibration page, configuration page, the code lines named above |
| Thurlby Thandar EX354 manual | Pages 2, 8 and the series/parallel section, by text search |
| Rigol DP800A User's Guide, 2013 | Output steps, protection, factory settings, specifications, by text search |
| Rigol DP832 manual, page 5 | The back-feeding warning, through a page reader |
| Magna-Power blog on blocking diodes | Whole article, through a page reader |
| Etherton, Helander and Karwan, 1987 | Introduction, results and discussion, from the scan's text |
| Collins, 1989, stop buttons on hand-held robot pendants ([CDC archive](https://stacks.cdc.gov/view/cdc/204720)) | Results. Thumb or hand reach alone was 0.11 to 0.17 s. Not used above, because it leaves out noticing and deciding |
| WorkSafe NZ, *Safe use of machinery*, 2026 | Guard, gap, emergency-stop and isolation sections |
| OSHA 1910.212, 1910.217, 1910.333 | The paragraphs named above, through a page reader |
| OSHA Technical Manual, robot chapter | About the first three quarters, through a page reader |
| Svatý et al., 2022, from PubMed Central | Whole text |
| Schneider ZBE102 datasheet | Ratings, both pages |

**Could not be opened:** HSE (UK) web pages, and the HSE L22 file gave only cover and contents. The European guide to the Machinery Directive. TDK-Lambda's article on supplies and DC motors, refused or blocked in two places. Keithley 2260B manual, refused. Keysight E361xA manual and a Keysight datasheet, timed out. US range-safety report ADA413022, refused. University lithium guides (Washington, MIT, Pennsylvania), blocked by a limit on our tool. ASTM F3389 page, timed out. Search extracts from these are not used as evidence.
