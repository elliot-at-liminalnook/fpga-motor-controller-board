# Bench procedure: how hard the brake holds, and how far it turns first

**Not yet approved for use: desk study, never carried out.**

**The brake is clamped flat on a table. No motor, no arm, no hanging load.** First the brake is opened once with 24 V, to prove that nothing in the fixture rubs. Then the power is unplugged, and a hand screw pulls a 200 mm lever through two scales. If the brake slips, the lever moves a few millimetres and the pull fades.

**Pull to 3.05 N·m. Stop at 3.20 N·m on either scale, always.** With our worst reading error both stay under the maker's 4 N·m.

Written 2026-12-23, corrected the same day after a [safety review](brake-torque-REVIEW.md). Nothing here has been built, bought or run. Expected values are hand sums. Buying needs the owner's written yes. mayr allows only trained specialists to work on its brakes (p. 4) and to make the electrical connection (p. 25). Such a person checks the fixture and makes or checks every wiring change.

## What it decides

| Question | Decision it settles |
|---|---|
| Does this brake hold 3.05 N·m both ways? | Whether this one brake may go on to the next bench test |
| How far does it turn at 1.15 N·m, our load? | Whether the handover limit of 3.4° (0.004 rad × 15, `studies/holdarm/hold.py` line 25) would reject a healthy brake |

**It does not show:**

- whether the brake reaches its stated 4 N·m, or its true maximum, which may be 7 N·m;
- the spread between brakes, because one brake is one sample;
- stopping a moving arm, closing time, or holding when hot, damp or greasy.

**A pass here is not an approval for the joint.** Moving the brake can soil or misplace it. The maker wants the function checked again after fitting (p. 5). The push test on the joint is still needed.

## Words

- **Holding torque:** the twist a closed brake resists while standing still.
- **Rotor disk:** the part with the friction lining. It is screwed to the shaft. Springs clamp it when the coil has no current.
- **Turn:** how far the rotor moves while friction builds up. It then stops.
- **Slip:** the rotor keeps moving and the pull no longer rises.
- **Hub:** the part you make to join rotor and lever.
- **Drag:** the twist needed to turn the hub with no brake holding it.
- **SELV / PELV:** the two standard types of safe extra-low-voltage supply.

## The maker's limits (mayr ROBA-servostop 8981, size 80)

Page numbers without a name are from [B.8981.EN], issue 2023-11.

| Item | Value | Source |
|---|---|---|
| Stated torque | 4 N·m, tolerance +75 %; a "very likely" lower limit, not a guarantee | p. 15, notes 1 and 3 |
| When hot | 10 % less over 60 °C, 20 % over 80 °C, 30 % over 100 °C | p. 15, note 2 |
| Highest test torque, manual | Raise slowly, up to the lower torque limit: 4 N·m | p. 25, 10.4 |
| Highest test torque, leaflet | Lowest brake torque ÷ 1.25 = **3.2 N·m** | [leaflet] p. 1 |
| Lowest useful test | Up to 1.3 × load = 1.3 × 1.153 = 1.50 N·m | leaflet p. 1 |
| Hold | For example 1 to 5 s, smooth rise | leaflet p. 1 |
| Turn to allow | 5° of rotor, plus play, plus twist of the parts | leaflet p. 1 |
| After a pull-through | The lining needs treatment. Contact mayr | p. 25 |
| Lining | No oil, grease or water. No compressed air, no brush. Do not breathe the dust | pp. 13, 26 |
| Opening pulse at 24 V | 2 to 3 × 70 ms = 140 to 210 ms, then 8 V | pp. 15, 18 |

**The two documents differ.** The manual allows 4 N·m, the leaflet 3.2. We stay under the lower one, because it costs us nothing: 3.05 N·m is still 2.6 times our load.

**mayr does not say at which torque the 5° occurs.** Our angle table assumes that turn grows evenly with torque. That is a guess, and the test checks it.

**Why there is no pull near 4 N·m.** The stated torque is measured on a slowly slipping brake at 1 m/s. A lever measures the breakaway from standstill (leaflet p. 2). So a pull to 4 N·m would risk the lining and still not prove the rating.

[B.8981.EN]: https://www.mayr.com/en/service/product-configurator/safety-brakes/roba-servostop-cobot~40645
[leaflet]: https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf

Read from the project copies `docs/datasheets/revc/mayr-8981.pdf` (2023-11) and `docs/datasheets/library/brake_mayr_statictest_en.pdf` (2022-04-26). The first link is the maker's product page.

## Parts and instruments

| Item | Needed | Price seen |
|---|---|---|
| Brake, size 80, 24 V | One, new, dry | None published; ask |
| Scales A1 and A2: hanging scales, 50 kg, **two different makes** | 10 g steps. **They must show the pull live and stay on** (preparation, step 5) | $5 to $21 each, search listings, claims not checked |
| Scale B: kitchen scale | 1 g steps, 2 kg or more. Checks A1 and A2 | Not looked up |
| Test weight, 1 kg | With a stated tolerance. Checks scale B | Not looked up |
| Steel ruler, 300 mm | 0.5 mm marks | Not looked up |
| Depth gauge or caliper | 0.05 mm, for the rotor height | Not looked up |
| Feeler gauge | 0.4 mm blade | Not looked up |
| Small torque screwdriver | 1.1 N·m (and 2.6 for the M4 version) | Not looked up |
| Screws | **Property class 8.8** (p. 12). Lengths follow from the fixture drawing, which does not exist yet | Not looked up |
| Thermometer, multimeter | ±2 °C; ohms and volts | Not looked up |
| Base plate, hub, two ball bearings, lever, knob, pulling screw, two stop posts, smooth strip | See below. **Not drawn yet** | Unknown |
| Safety glasses, gloves, FFP2 mask, ear protection | Switching noise can approach 90 dB(A), p. 14 | Not looked up |
| ROBA-switch 24 V, type 018.100.2 (the **module**) | Gives 24 V to open, then 8 V to hold | None on the maker's page or one distributor's page |
| 24 V supply, **SELV or PELV type** | 3 A limit, shows its current. Both makers ask for this type (p. 5; [module manual] p. 3) | Not looked up |
| 4 A fast fuse and holder | Our choice. **It protects the wires, not the coil** | Not looked up |
| **Spring-return push button** | Opens when released. Rated for at least 3 A DC into a coil | Not looked up |

[module manual]: https://www.mayr.com/en/products/safety-brakes/supply-and-monitoring-components/roba-switch-24v~2119

The module manual (B.0181002.EN) was read from `docs/datasheets/library/mayr_roba-switch-24.pdf`.

### The fixture, in words

- **Base plate**, bolted or clamped flat to a heavy table, so the brake's axis points straight up. Any mounting position is allowed (p. 14). The lever then swings level and its weight does not count.
- The plate's strength must be at least 300 N/mm² (p. 23). Ask for the certificate.
- **Hub**, turning in two ball bearings in the plate. It rises through the brake's 48.5 mm bore. The rotor screws to its shoulder, six holes on a 40 mm circle (p. 17). The shoulder needs an undercut, because the rotor has no chamfer (p. 23).
- Rotor seat 15.65 ± 0.2 mm above the brake's mounting face (p. 17). Hub off centre by at most 0.2 mm, face run-out at most 0.08 mm (p. 23).
- Keep magnetic metal at least 1.5 mm away from the coil carrier and the armature disk (p. 15). A steel hub is then at most 45.5 mm wide inside the 48.5 mm bore.
- A narrower neck passes through the rotor's 33 mm bore and ends in a **hexagon**. The hexagon gives six lever positions.
- **Lever**: steel flat, 20 mm wide in the pulling direction, 10 mm thick, **clamped** tight on the hexagon. No bolts in loose holes: 0.2 mm of play at 15 mm radius looks like 0.8° of brake turn.
- Hook hole **200 ± 0.5 mm** from the axis. **Do not use another length:** the kg marks on this page would be wrong. At 250 mm, 1.632 kg is already 4.0 N·m.
- **Knob**: plastic, round, 40 mm diameter, fits the same hexagon. A cord wound on it measures drag.
- **Pulling screw**: M6 rod, 1 mm per turn, through a fixed post. Chain: rod, scale A1, scale A2, short non-stretch cord, lever. The rod must not twist the scales.
- Both scales lie on a **smooth strip**, bodies towards the rod, hooks towards the lever, so they neither sag nor rub on the table.
- The pull is level and square to the lever at mid-travel.
- **Two stop posts**, 25 mm either side of the lever tip. They catch it if the cord breaks. Set them again before each pull.
- A clear screen between you and the cord. You turn the nut from its far end.

**No weight ever hangs from the brake or the lever.** Stored energy at 3.05 N·m is about 0.18 J: 0.08 J in cord and scales (10 mm of give, a guess) and 0.10 J in the brake's own turn.

## Preparation, no electricity

1. Clean the bench of oil and grease. Wear clean gloves. Never touch the lining.
2. Photograph the type tag. Write down type, serial number, voltage and torque. **Stop if it does not say size 80, 4 N·m.**
3. Look for damage, oil or dirt (p. 5). If there is any, do not use the brake.
4. **Check the scales, in kg.** Scale B must show the 1 kg test weight within 5 g. Weigh closed water bottles of about 0.6, 1.0 and 1.6 kg on scale B, then hang each from A1 and from A2. Do this 20 mm above a soft pad, feet clear. Each must agree with B within 2 %.
5. **Check that the scales stay awake.** Leave 1.0 kg on each for 10 minutes, then add 0.6 kg. The display must follow. If it goes dark, freezes, or returns to zero, do not use that scale.
   - Why: a scale that restarts under load may call that load zero. If 1.0 kg is lost, a reading of 1.6 kg is really 2.6 kg, or 5.1 N·m.
6. Lay the scales in the pulling position with a slack cord. Zero them. Tilt and re-lay them three times. The zero should stay within 20 g.
7. **Drag before the brake is fitted (D0).** Wind a cord on the knob and pull it slowly with one scale, one full turn of the hub. Drag in N·m = kg × 9.807 × 0.020. Expect less than 0.05 N·m, or 0.25 kg.
8. **Measure the rotor seat before tightening anything:** 15.65 ± 0.2 mm (p. 17). The maker puts this first (p. 24). Tightening six screws over a gap bends the rotor.
9. Screw the brake body to the plate.
   - Type 8981.29101: three M3 screws, 1.1 N·m.
   - Type 8981.29001: three M4 screws, 2.6 N·m, at most 8 mm into the thread. Longer screws can stop the brake from opening (pp. 16, 17, 23).
10. Turn the hub until its holes meet the rotor's. Fit six M3 screws, 1.1 N·m (pp. 16, 24).
    - **No thread glue on the rotor screws.** It can reach the lining (p. 23). The maker suggests screws with a ready-made locking coat.
    - **Never loosen a screw that came fitted in the brake.** The maker prohibits it (p. 19).
11. The 0.4 mm feeler must pass on both sides of the rotor disk (pp. 15, 24). If not, correct the height with shims under the brake or the rotor, nowhere else.
12. Draw **three** thin lines: rotor to hub, brake body to plate, and (once the lever is on) **lever to hub**. A broken line means that a joint moved, not the brake.
13. Fix the ruler to the **base plate**. Mark a line on the lever **200 mm from the axis** and read the ruler there, not at the tip. Measure hook hole to axis twice, to 0.5 mm.

**Go only if** all thirteen are done and the brake is at 15 to 30 °C.

## Part A: release check, 24 V. Required

**Why it is required.** A hub that rubs, a screw head that touches, or a lining stuck after damp storage (p. 13) also holds 3 N·m. It would look like a good brake. The maker wants the open brake turned after fitting, to see that the rotor does not grind (p. 24, step 6), and wants the release checked with power (p. 25, 10.3).

**Wiring, everything unplugged**

1. **Prove the module first** with a resistor in place of the coil: the "module alone" part of [brake-time](brake-time.md). Its 0.15 s setting is ±20 %, so 120 to 180 ms (module manual p. 4). The brake wants 140 to 210 ms. **120 is too short**, and too short is listed as misuse (pp. 18, 19). Outside 140 to 210 ms, do not connect the brake.
2. Set the small switches: S3 to 0.15 s, S2 to ⅓, which is 8 V. The factory setting is 0.45 s and 12 V. At 12 V the coil takes 12² ÷ 9.5 = 15 W, and it is rated for 6.7 W.
3. Coil resistance about 24² ÷ 60.6 = 9.5 Ω cold. **Stop below 9.0 or above 10.1 Ω** (our limits). Each coil wire to the metal body must read open.
4. Fit **both bridges**: terminals **4 to 5** and **7 to 8**, as in the maker's right-hand drawing (module manual p. 3).
   - 4 to 5 ties the control input to plus. Without it the brake will probably not open.
   - 7 to 8 makes the brake close slowly and avoids the module's 70 V spike (p. 4). Remove it before any timing test.
   - **Check both by meter before every session.**
5. Supply plus → 4 A fuse → push button → terminal 6. Supply minus → terminal 2. Coil red (+) → 9, coil black → 10 (brake manual p. 25; module manual pp. 2, 3).
6. Supply 24 V, limit 3 A. Cover all terminals. **Lever off, cord away.** Nothing can then turn the hub. Knob on.

**Nothing trips by itself if the module stays at 24 V.** The coil would then draw 2.5 A and take 60 W, nine times its rating. That is under the 3 A limit and under the fuse. Only your eyes, the button and the 10 s rule stop it.

**Steps**

1. Glasses and ear protection on, hands clear of the hub. Press and hold the button. Expect one click.
2. **Look at the supply current before touching anything.** About 2.5 A for a moment, then about 6.7 ÷ 24 = 0.3 A. **Over 0.5 A after one second: let go.** Do not try again.
3. Turn the knob slowly **one full turn**. It must turn freely, without grinding.
4. Let go of the button within 10 s. Wait 1 minute before the next opening.
5. **Drag with the brake open (D1).** Open again. Pull the cord on the knob through one full turn, as in preparation step 7. Let go within 10 s. If one turn does not fit in 10 s, do it in parts, 1 minute apart.
6. **Supply off and unplugged. The meter reads below 0.5 V at the coil.** Tape the two coil wires apart. Only now fit the lever and draw the third line.

**Go on only if** D1 is at most 0.05 N·m and at most 0.02 N·m above D0 (our marks). Otherwise find what rubs. Never change wiring while the supply is plugged in.

## Part B: hold test, no electricity

Pull in kg = torque ÷ 0.200 m ÷ 9.807. **Always act on the higher of the two scales.**

1. Glasses on, screen in place. Cord slack. Zero both scales. **Both must show kg.** Read the ruler: this is the zero mark.
2. Turn the nut slowly to the first row below. Take at least 10 s per row. Never jerk.
3. **Slip check on the way up, never at the top.** From 0.10 kg on, watch the pull after each full turn of the nut (1 mm). Expect 0.07 to 0.20 kg per turn. **If a full turn adds less than 0.03 kg, unwind at once.**
4. At each row wait 5 s. Write down both pulls and the ruler at the start and end. **Do not add turns to "see if it still rises".**
5. From 1.40 kg on, use quarter turns. One adds at most about 0.05 kg.
6. At 3.05 N·m hold 5 s, not longer.
7. Unwind until the cord is slack. Read the ruler again: this is the turn that stayed.
8. Repeat twice in the same direction. The first pull may turn further than the later ones.
9. Move screw and scales to the other side. Zero again. Repeat steps 1 to 8.
10. **Check both scales against the bottles again,** and look at all three lines. Without this check there is no pass.

**If a display goes dark, freezes, changes unit, or the scales differ by more than 0.10 kg:** unwind to a slack cord and start that pull again. Never carry on from where you were.

**Expected by hand.** Turn = 5° × torque ÷ brake torque. Travel = 200 mm × angle in radians.

| Torque, N·m | Pull, N | Pull, kg | Turn and travel, 4 N·m brake | Turn and travel, 7 N·m brake |
|---:|---:|---:|---:|---:|
| 0.20 (play check) | 0.98 | 0.100 | 0.2°, 0.9 mm | 0.1°, 0.5 mm |
| 0.50 | 2.50 | 0.255 | 0.6°, 2.2 mm | 0.4°, 1.2 mm |
| **1.15** (our load) | 5.75 | 0.586 | 1.4°, 5.0 mm | 0.8°, 2.9 mm |
| 1.50 (1.3 × load) | 7.50 | 0.765 | 1.9°, 6.5 mm | 1.1°, 3.7 mm |
| 2.00 | 10.0 | 1.020 | 2.5°, 8.7 mm | 1.4°, 5.0 mm |
| 2.50 | 12.5 | 1.275 | 3.1°, 10.9 mm | 1.8°, 6.2 mm |
| **3.05** (top row) | 15.25 | 1.555 | 3.8°, 13.3 mm | 2.2°, 7.6 mm |
| *3.20 (stop mark)* | *16.0* | *1.632* | – | – |

- **More than 2 mm at 0.10 kg means play** in the lever joint. Correct it before going on.
- **Much less turn than the table is not good news.** Under 1.5° at 3.05 N·m, suspect a jammed fixture.

**Fill in** (one table per direction and pull; add date, serial number, brake °C, room °C, humidity, D0 and D1)

| Torque | Target, kg | A1 / A2 start, kg | A1 / A2 after 5 s, kg | Ruler start, mm | Ruler after 5 s, mm | Three lines whole? |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | | | | | |
| 0.20 | 0.100 | | | | | |
| 0.50 | 0.255 | | | | | |
| 1.15 | 0.586 | | | | | |
| 1.50 | 0.765 | | | | | |
| 2.00 | 1.020 | | | | | |
| 2.50 | 1.275 | | | | | |
| 3.05 | 1.555 | | | | | |
| 0 again | 0 | | | | | |

- Angle in degrees = (ruler − zero mark) ÷ 200 × 57.3. Report it from zero and from the 0.10 kg row.
- **Brake torque held = lower scale reading in kg × 9.807 × 0.200 − D1.** Drag helps the lever test, so it is subtracted, never added.

## Part C: other rotor positions. Optional

Torque may change round the turn, for example when the shaft is off centre ([torque](../brakes/torque.md), F15).

1. Unwind the screw, unhook the cord, **take the lever off.**
2. Repeat the bridge check and Part A, steps 1 to 4, but turn the knob 60° instead of a full turn.
3. Supply off, unplugged, below 0.5 V at the coil. Refit the lever on the next flat of the hexagon, in the same place as before. Draw a new lever line.
4. Repeat Part B once each way. Do six positions.

Expected: holds 3.05 N·m at all six. Our mark: the turn at 3.05 N·m differs by less than 20 % between positions.

## How sure is the result

| Source | Size at 3.05 N·m | Basis |
|---|---:|---|
| Scale steps, ±5 g of 1,555 | 0.3 % | Listing's 10 g steps |
| Scale against scale B | 2.0 % | The go limit in preparation step 4 |
| Scale B itself | 0.5 % | The 5 g limit at 1 kg. Not checked at 1.6 kg |
| Zero shift when lying down, ±20 g | 1.3 % | Limit in preparation step 6 |
| Lever, ±0.5 mm of 200 | 0.25 % | Ruler |
| **Too much pull, worst case** | **4.4 %** | Sum of the above |
| Pull up to 5° off square | 0.4 %, reading always too high | 1 − cos 5° |
| Drag after subtracting, ±0.04 N·m | 1.3 % | Our guess: drag may differ round the turn and under load |
| **Too little pull, worst case** | **6.1 %** | Sum of all |
| Combined as random errors | 2.8 %, or ±0.09 N·m | Root of the sum of squares |

- **Highest true torque:** 3.05 × 1.044 = **3.18 N·m**, under the leaflet's 3.2. At the stop mark 3.20 × 1.044 = 3.34 N·m: over the leaflet's figure, under the manual's 4.
- **Lowest true torque:** 3.05 × 0.939 = 2.86 N·m. With the largest drag we allow, 0.05 N·m, the brake itself held at least **2.8 N·m**. That is 2.4 times our load of 1.153 (simulation input, not measured).
- **Angle:** two ruler readings of ±0.5 mm give ±0.29° at worst. The lever bends 0.03 mm, or 0.01°. We use **±0.3°**. Play in the lever joint comes on top, which is why the 0.10 kg row exists.
- If a scale misses the 2 % check, these figures do not hold.

## Verdict

| Result | Marks | What follows |
|---|---|---|
| **Pass** | Release check good. 3.05 N·m held 5 s, all pulls both ways. In the 5 s the lever moves at most 0.5 mm and the pull falls at most 0.05 kg. Turn between 1.5 and 4.7°. **Three** lines whole. Both scales, in kg, still agree with the bottles | This brake may go on to [brake timing](brake-time.md). Not an approval for the joint |
| **Fail** | Slip at any row, in either direction, with all three lines whole and the scales checked | Do not fit this brake. 3.18 N·m, our highest true value, is well under the stated 4. Send mayr the numbers: friction that builds up unevenly might look the same |
| **Fail, serious** | The same at or below 1.50 N·m | It misses even 1.3 times the load. Suspect oil or wrong assembly |
| **Ask mayr** | It holds, but turns more than 5.3° | Outside the leaflet's 5° for the rotor. Not proof of a bad brake |
| **Cannot tell** | No release check; turn under 1.5° at 3.05 N·m; any line broke; over 2 mm at 0.10 kg; a scale restarted or differs by over 2 % from the bottles; the pull fell but the lever stood still (cord creep); 15–30 °C missed; turn between 4.7 and 5.3°; the two directions differ by over 20 % in turn | Correct the fixture and repeat. Do not average it away |

The 1.5° is our mark, with medium confidence. A 7 N·m brake should turn 2.2°, but the straight-line rule behind that is itself a guess.

**What the turn at 1.15 N·m says about our 3.4° limit** (12 mm at the 200 mm line):

| Largest turn | Then |
|---|---|
| Up to 2.1° | Keep 3.4° for now. With the ±0.3° error, a hot brake at 2.8 N·m would turn (2.1 + 0.3) × 4 ÷ 2.8 = 3.4° |
| 2.1 to 3.7° | Too close. Give slip its own, larger limit |
| Over 3.7° | The limit rejects this brake. Change it before any handover test |

The 2.8 N·m is the maker's 30 % loss above 100 °C (p. 15). By the straight-line rule a 4 N·m brake turns 1.4° cool and 2.1° that hot.

**After a slip, stop testing that brake.** The leaflet mentions conditioning by dynamic braking (p. 2), but we found no mayr recipe. Ask mayr. Do not copy another maker's.

## Stop at once if

- **either scale passes 1.632 kg (3.20 N·m on the 200 mm lever);**
- a full turn of the nut adds less than 0.03 kg, or the lever is over 19 mm (5.4°) from that pull's zero mark;
- a display goes dark, freezes or changes unit;
- the lever jumps, or you hear cracking or grinding;
- the plate, a post or a scale shifts;
- there is oil, dust or a burnt smell;
- with power on: no click, current at the 3 A limit, or **over 0.5 A from the supply after one second**.

## Make it safe before touching anything

1. Pulling: unwind the nut until the cord hangs slack. Both scales read zero. Then reach past the screen.
2. Power: let go of the button, switch off, unplug, and read below 0.5 V at the coil. The coil carrier may be warm.
3. If the cord broke, wait until the lever rests, then unwind the nut fully.
4. Dust: mask and gloves, **damp wipe only.** The maker marks the lining material with the hazard code H372 (p. 26). Use a vacuum only if it is a tested dust-class H type. A household one may blow fine dust out. No brush, no compressed air.
5. Store the brake dry and lying flat, at 20 to 40 °C and under 50 % humidity (p. 22).

## Findings

| Claim | Value | Source, type | Confidence | Affects |
|---|---|---|---|---|
| The leaflet's test ceiling is below the stated torque | 3.2 N·m cool | Leaflet p. 1; maker's specification | High | BENCHDAY step 4 |
| A lever test cannot prove the rated torque | Rating: slipping at 1 m/s. Test: breakaway from standstill | Leaflet p. 2; maker's specification | High for the text | BENCHDAY step 4 |
| The present program asks for more than the maker allows, and quickly | 4.3 N·m, 280-row ramp ([0.28 s](../bench/methods.md)) | `studies/benchday/steps.py`, `grip`; code reading | High | `steps.py` |
| A lever test shares no error with the drive | +4.4 / −6.1 % worst case | This page; estimate | Medium: drag is a guess | BENCHDAY, calibration |
| The module's 0.15 s setting can be too short for this brake | 120 to 180 ms against 140 to 210 ms | B.8981.EN p. 18; B.0181002.EN p. 4; maker's specification | High for the text, unknown how it matters | STOPBOARD |
| A module stuck at 24 V overheats the coil without tripping a 3 A limit | 2.5 A, 60 W against 6.7 W | B.8981.EN p. 15; hand sum | High | STOPBOARD, [brake-time](brake-time.md) |

## Still unknown

- Price of the brake and the module. One search each and one distributor's page gave none.
- The torque at which mayr's 5° applies, and its lining treatment.
- The fixture: hub, plate, screw lengths and the motor shaft are not drawn. **Until they are, play and jamming cannot be ruled out on paper.**
- How a real hanging scale behaves when it restarts under load. The switch-off after 2 to 3 minutes comes from shop listings, seen in search summaries by the reviewer.
- The M8325s's magnetic drag. This fixture avoids it. On the motor it adds to the reading.

## Experiment cards

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does one brake hold 3.05 N·m, and how far does it turn at 1.15? | Handover limit, go-ahead for further tests | Parts A and B | Holds; 0.8 to 1.4° | Any slip, or over 2.1° | Hardware, 1 |
| Is it the same all round? | One angle is one sample | Part C | Under 20 % change | Slip at one position | Hardware, 2 |
| Do three to five brakes agree? | "Very likely" is not a spread | Parts A and B on each | All hold | One slips | Hardware, 2 |
| Does a slower ramp in `grip` avoid calling a good brake bad? | 5° in 0.28 s looks like slip to the judge ([SECOND-3](../brakes/SECOND-3.md)) | Change the ramp, rerun the case | No false calls at 2 s or more | False calls remain | Light, 1 |

## What changed after the review

Checked for this correction: the maker's 2023-11 manual, the leaflet, the module manual and its drawings, and the two project programs named above.

1. **Slip check:** no extra turns at the top row. It went to 3.5 to 4.0 N·m. Slip is now judged on the way up.
2. **Release check with power is required**, with drag measured before and after fitting. The page no longer claims that the main test needs no electricity.
3. **A small turn is "cannot tell"**, not good.
4. **Two scales**, a stay-awake test, and a restart rule. The bottle check at the end is a condition for a pass.
5. **The 3.85 N·m pull is gone.** It could reach 4.07 N·m and could not answer its question. This differs from [SECOND-2](../brakes/SECOND-2.md), which keeps one push to 4 N·m on the motor in BENCHDAY. That step is not changed here.
6. **Top row lowered from 3.20 to 3.05 N·m**, so that the true torque stays under the leaflet's 3.2 even with our worst error. The stop mark fell from 3.3 to 3.20 N·m.
7. **Third line** from lever to hub, a clamped lever, and a reading at 0.10 kg to show play.
8. **Coil protection:** look at the current first, spring-return button, named fuse, and a plain warning that nothing trips by itself.
9. **Both wire bridges** and the reason for the small switches.
10. **Warnings added:** no thread glue, no loosening of fitted screws, class 8.8 screws, SELV or PELV supply, damp wipe only, rotor height measured first, one lever length only, scales supported, reading line at 200 mm.
11. **Numbers corrected:** worst error (3.75 % is now +4.4 / −6.1 %), lowest true torque, pull per turn, stored energy, and the turn that keeps the 3.4° limit (2.4° is now 2.1°).
12. **Manual issue 2023-11** replaces 2022-11. Its screw numbers on p. 24 are right, so the note about wrong numbers is gone.

New in this version and **not reviewed by anyone**: the cord-on-knob drag test, the hexagon, the 10-minute scale test, the 0.03 kg per turn slip mark, the 0.10 kg limit between scales, and the drag marks in Part A.

## What a second person must check

- [ ] The new items listed just above, first of all the slip mark. Is 0.07 to 0.20 kg per turn right for the real cord and scales?
- [ ] The sums: every kg value, the 4.4 and 6.1 %, 3.18, 3.34 and 2.8 N·m.
- [ ] The fixture drawing, once it exists: clearances, screw lengths, screw heads near the rotor, lever clamp, posts, and whether anything can rub.
- [ ] The wiring against the right-hand drawing on p. 3 of the module manual, by a person trained for electrical work: both bridges, fuse, button, polarity.
- [ ] That the push button may switch this coil's current. The brake maker asks for a contact gap of at least 3 mm when the coil side is switched (p. 5). We switch the supply side.
- [ ] That the module passed its resistor test: 140 to 210 ms, then 7.2 to 8.8 V.
- [ ] The order of the two pages. This one needs the "module alone" part of brake-time, and brake-time sends its reader here after its own pass.
- [ ] Whether the owner accepts that this bench no longer pulls close to 4 N·m.
- [ ] A dry run with no brake fitted: slack cord, posts, screen, scales awake, stop words agreed.
