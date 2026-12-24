# First joint, mechanics: specification

**Proposal, not an owner decision.** 2026-12-23, corrected the same day after a [review](joint-mechanics-REVIEW.md). Reading and hand sums only. Joint torques and distances are simulation or estimates. Nothing was drawn, built or measured.

**The main result: with a real weight at the hand, this bench may brake from 2.0 rad/s at most.** Start at 1.0. At 4.7 rad/s neither the 100 N·m force flange nor the steel shaft has margin. The locked prediction is made at 4.7, so this bench cannot check that row with this arm.

**Three things must exist before the arm is raised:** a board that brakes on too much speed, end stops with a long soft pad, and a way to lower the arm when the drive is dead.

## Purpose

This page fixes the parts between the motor and the hand for one bench joint. It makes the joint strong enough for its own brake, and known well enough to compare with a new prediction. It keeps an arm that comes loose from falling far, but it does not make the space near the arm safe for people.

**Nobody within reach of the arm while it has power or can fall.**

## Words

- **Play**: free movement before gear teeth touch. **Twist**: bending under load. **mrad**: a thousandth of a radian, 0.057°.
- **Yield**: the stress at which metal stays bent. **Inertia** (kg·m²): how hard a body is to speed up or stop.
- **Flange**: the torque sensor between gear and arm. **Stub**: the short steel output shaft.
- **Frozen stop**: the drive hangs, the motor lets go, and the brake grips 24 to 32 ms later.
- **Movable stop**: a padded block under the arm, set for each test. **Outer stops**: two fixed ones at the ends of the swing.
- **Ladder**: brake stops at rising speeds, one step at a time.

## Order of parts

Motor → adapter shaft with brake rotor → 5:1 stage → 3:1 stage → half-inch socket → steel stub → flange → arm hub on its own two bearings → arm.

The joint angle magnet sits on the arm hub. The end stops act on the arm itself.

## Requirements

"Design decision" means that no source sets the number.

### Drive train

| # | Requirement | Value and tolerance | Reason | Source | How checked |
|---|---|---|---|---|---|
| 1 | Motor | One ODrive M8325s, on test, spun bare first | Its drag is unknown. By scaling it could add 0.8 N·m or more at the joint, which would look like gear friction | [Motor choice](../followup/motor-choice.md); [reality](../reality/SECOND.md) row 2 | Current at steady speeds, no gear |
| 2 | Gear order | Motor, 5:1, 3:1, output. 15:1 in all | The 5:1 stage then carries a third of the joint torque | [Gears](../gears/SECOND.md) change 6 | **Look before closing.** The ratio check, 14.4 to 15.6, cannot find swapped stages |
| 3 | Gear mounting | Output block bolted to a plate on the frame. The motor does not carry the gear | Users broke the output block at its bolts. At 118 N·m, four screws on a 50.8 mm square take about 820 N each | [Kit](../gears/kit.md) finding 10; drawing REV-21-2104; sum 6 | Mark the screws; look after each set of stops |
| 4 | Adapter shaft | One steel piece: motor flange (M3 screws, 31 mm circle), brake seat, 8 mm keyed end | The motor's centre pin must not carry torque | [PARTS](../../../../independent/commercial/joint/outside/PARTS.md); [shaft page](../followup/steel-shaft-or-other-gear.md) finding 4 | Drawing check; screw count and depth are **unverified** |
| 5 | Input key | Hard, tight fit. No set screw | About 270 MPa on its side at 105 N·m, 303 at 118. REV states neither material nor rating | Shaft page, finding 5 | Repeat card A after each step; growing play means trouble. Open it once, after the last step |
| 6 | Stub material | Alloy or 1144 steel with a certificate: yield at least 690 MPa (100 ksi) | 1018 and soft 4140 start to yield below 105 N·m. 690 allows for an undersize bar and its end hole | Gears change 1; shaft page, sum 1 | **The certificate.** Card D only finds steel under about 600 MPa |
| 7 | Stub size | Half-inch hexagon in the socket. Corners full there if they fit. As short as the frame allows | Short means stiff. **40 mm is not a limit**: that proposal fell 0 to 3 | Gears, "Changes that fell" | Measure all three pairs of flats and the socket |
| 8 | Stub and flange | First build: plain hexagon bar and a clamped hub on the flange. One piece only if that joint shows more than 5 mrad | A one-piece part needs a wide blank and is lost with every bent stub. The 5 mrad is a design decision | One vote for one piece: gears, "Undecided"; review 11 | Card A: play before and after the stub |
| 9 | Working torque on the stub | At most **118 N·m** measured peak | First yield is 147 N·m with losses; 147 ÷ 1.25. The 1.25 is a design decision | Sum 1 | Row 11, in every stop |
| 10 | Flange | The 200 N·m size of the same series | Hand peaks reach 165 N·m. The 100 N·m size is safe to 120, last limit 150 | [True arm](../followup/true-arm.md) finding 7; [guesses](../guesses/SECOND.md) change 7 | Zero and hung weights before power |
| 11 | Peak reading | At least 500 readings a second. Amplifier delay under 2 ms | The ring lasts 0.157 s. The common HX711 board needs 50 ms to settle and would read low, the dangerous direction. Both numbers are design decisions | [TORQUECELL](../../topics/TORQUECELL.md), line 119; sum 9 | Tap the unpowered flange and look at the trace |
| 12 | Play and stiffness | Accept what is measured. Plan for up to 35 mrad and 640 to 1,170 N·m/rad | One user reports 35 mrad. The gear's own 1,614 is borrowed from a cable drive | Gears changes 2, 3, 5 | Card A. Outside today's marks (32 mrad, 650 N·m/rad): enter the value and predict again |

### Bearings and arm

| # | Requirement | Value and tolerance | Reason | Source | How checked |
|---|---|---|---|---|---|
| 13 | Arm bearings | Two, on the arm hub. The gear carries no sideways load | The gear's maker warns that sideways load weakens it and gives no number | Gears change 1 | Hub turns freely with the stub pulled out |
| 14 | Bearing strength | Static rating at least **5 kN** each | An outer-stop hit puts about 2.3 kN on the nearer bearing, times 2. Factor is a design decision | Sum 4 | Maker's sheet; no bearing is chosen |
| 15 | Alignment | Hub and gear socket within 0.05 mm. Never clamp the stub sideways at both ends | A clamped 65 mm stub would push the gear with about 170 N for 0.05 mm | Sum 5; design decision | Dial gauge, unpowered |
| 16 | Bearing drag | Under 0.18 N·m | The flange cannot see it | TORQUECELL, bearing test | Stub pulled out, arm off: 90 g on a thread at 200 mm must turn the hub. The 200 N·m flange repeats only to 0.2 N·m, so it cannot do this check |
| 17 | Arm mass | 4.65 kg ± 0.05: even lever 0.50 kg, 0.40 m; plates 4.154 kg centred at 0.40 m | Replaces "17.3 N·m, hand at 0.4 m", which no arm with its weight at the hand can match | True arm, bench A; guesses change 1 | Scale |
| 18 | Weight moment | 1.762 kg·m ± 2 % (17.28 N·m level), balance point 0.38 m | Every torque check compares with it | Same | Scale and knife edge |
| 19 | Inertia | 0.70 kg·m² ± 5 % | It sets the stopping distance | Same | Swing on a free pivot: 20 small swings in 25.3 s ± 0.6 |
| 20 | Lever | Room for the plate bolt: about 25 mm beyond the plate centre. Yield at least 230 MPa, with certificate | An outer-stop hit bends it with about 115 MPa before holes. Factor 2 is a design decision | Sum 8 | Weigh again: the extra 0.03 kg stays inside rows 17 to 19 |
| 21 | Weight fixing | Two retainers. **Each alone holds 4.2 kN** | 1.5 times the peak pull of 2.8 kN in the worst planned hit. Factor is a design decision | Sum 3; [bench safety](../bench/safety.md) | Pull test before mounting |

### Brake and magnets

| # | Requirement | Value and tolerance | Reason | Source | How checked |
|---|---|---|---|---|---|
| 22 | Brake | mayr 8981 size 80 on the **adapter shaft**, between motor and gear | It then still holds if the motor's screw ring slips. It holds nothing if key, gear, stub or flange breaks | [Failure](../gears/failure.md), last note on slipping; [brake places](../brakes/places.md) | Drawing check |
| 23 | Brake seat | Rotor bore 33 mm (+0.1), shaft tolerance f9, undercut where the rotor seats. Six M3 on a 40 mm circle at 1.1 N·m. Eccentricity at most 0.2 mm, thread positions within 0.2 mm, face run-out at most 0.08 mm. Wall strength at least 300 N/mm² | Larger errors cost torque or make the rotor rub | mayr B.8981.EN, pp. 16, 17, 23 | Dial gauge |
| 24 | Brake position along the shaft | Installation dimension *l2* = **15.65 ± 0.2 mm** | Too far off, the rotor grinds. The maker checks it first; shim rings correct it | Same, pp. 17, 24 | Depth gauge before mounting; then a 0.4 mm feeler on both sides of the rotor (p. 15) |
| 25 | Brake screws | Choose the version before drawing: 8981.29101 is screwed from the coil carrier's front, 8981.29001 from its back. At the back, screws enter at most 8 mm. **No liquid threadlocker on the rotor** | Screws that are too long can stop the brake from opening. Threadlocker can reach the lining | Same, pp. 17, 23, 24 | Screw length on the drawing |
| 26 | Steel near the brake | At least 1.5 mm radial gap from coil carrier and armature disk | Magnetic parts too close disturb the brake | Same, pp. 15, 23 | Drawing check |
| 27 | Grease shield | No path for grease from gear to brake. **No rubbing seal.** A disc and a drip gap | The maker says torque is lost if the lining meets oil or grease. A leak here is unproven | Same, p. 13; [brakes](../brakes/SECOND.md) finding 5 | White paper beside the brake during card A; then the push test |
| 28 | Brake test, routine | 1.5 N·m net at the brake, slow rise, hold 1 to 5 s. Arm hanging: push 1.5. **Arm near level: push down with 0.65, never up** | 1.3 times the load. Pushing up at level leaves only 0.35 on the brake, so a nearly dead one passes | Brakes finding 1; guesses change 4; sum 10 | Motor against closed brake, movable stop at 5° |
| 29 | Brake test before the ladder | About 2.8 N·m net, brake below 60 °C. Near level: push down with 1.85. **No ladder step without it** | A brake that just passes 1.5 needs about 21° from 2.0 rad/s and hits the 15° stop | Guesses change 4; sum 10 | Same |
| 30 | Joint magnet | On the arm hub, after the last coupling | There it sees twist, play and a slipped stub. A slipped magnet stays invisible to itself | [Angle](../angle/SECOND.md) changes 5, 8 | Turn the motor shaft by hand; compare both sensors |
| 31 | Magnet mounts | Lock magnet to holder, holder to shaft, and sensor board to housing. Pin, flat or screws, not glue alone | One robot log shows a magnet that was never glued: 17.6° of slip | Angle change 5; [field reports](../field/reports.md) finding 2 | Paint line across each seam; light hand twist |
| 32 | Brake field at the sensors | Reading moves less than 2 mrad when the coil switches | No figure for this brake was found. 2 mrad is a design decision, a third of the 5.5 mrad sensor share | [Sensors](../angle/sensors.md) finding 5, card B | Card B, **before** the housing is drawn |
| 33 | Zero | Midway between readings loaded both ways | Healthy worst case is then about 50 mrad, under the 65 limit | Angle change 3; sum 7 | Load the arm both ways, brake closed |
| 34 | Angle rule after a brake order | From the moment the brake is ordered closed, judge the 65 mrad only after 0.5 s of standing still | A healthy brake stop twists the joint past 65 mrad. The log would then call every good stop a broken gear | Sum 7; review 6. Not tried in the model | Card E |

### Stops, limits and panel

| # | Requirement | Value and tolerance | Reason | Source | How checked |
|---|---|---|---|---|---|
| 35 | Speed limit | Orders at most the released step, 2.0 rad/s at the top. **Board brakes and resets at 2.3 rad/s.** Drive stops pushing from 3 rad/s | A drive can freeze at any moment, not only in a planned test. From 2.3, with 4 ms to notice, the peak is 117 N·m | Sum 2. Today's values are 10 rad/s in the board model and 18 in the drive | Read back before each start. Arm removed: order 2.6, the board must trip |
| 36 | Movable stop | Slow tests: at most 5° below the working range. Brake tests: 15° below the point of the order. Same pad as row 37 | A dead brake then means 1.5 J, or about 6.7 J from 2.3 rad/s | [Stand](../support/stand.md) (its review is unfinished); sum 3 | See "Lowering" |
| 37 | Outer stops | 15° above level and 25° past hanging. **Contact 0.27 m from the axis. Pad for 73 J at 3.6 m/s**, such as ACE TR93-57 | At 0.35 to 0.40 m the plates are in the way: they cover 0.33 to 0.47 m | ACE TR sheet, p. 101: 92 J a cycle, 57 mm, at most 5 m/s; sum 3 | ACE asks to approve the choice. Then card F |
| 38 | Supply | 24 V, **1 A** while the arm can be raised. Series diode, clamp at 28 V. Lifts at most 0.5 rad/s | The pad is sized for it. More current means more energy at the stop | [Bench](../bench/SECOND.md) 4 to 6; bench safety; sum 3 | Read the supply's setting before each start |
| 39 | Panel | 6 mm polycarbonate, not acrylic, clamped in a frame about 25 mm deep on every side. Needs a tool to open | In one published series such sheets stopped 0.625 kg at 50 m/s, 781 J. Our weight at the pad's limit has 58 J | Stand, findings 5 and 6. I did not reopen the paper | Look before each session. Sharp corners and larger sheets are untested |
| 40 | Service pin | Locks arm to frame, 0.15 m from the axis, rated for 118 N·m (790 N) | The arm rests on the movable stop, so moving that stop needs another support | Stand, layout | Fit it with the supply off, before a hand goes in |
| 41 | Lowering button | Hold-to-run, outside the panel. Feeds only the brake coil. Works only while the motor supply is off | A closed brake cannot be opened without power, and the manual's text mentions no hand release | B.8981.EN, text search; review 3 | Card F's first drop. Release the button: the brake must close |
| 42 | Angle mark | Painted mark or scale on arm and frame | A person must confirm the angle by a mark, not by a key press | Angle change 4 | Reading trial, unpowered |

## Hand sums

**1. Stub.** First yield = 387 mm³ × 0.577 × 690 MPa = 154 N·m. An undersize bar (× 0.976) and the end hole (× 0.979) leave **147 N·m**. The whole section yields at about 1.53 times that, 225. Repeated load is not included.

| Frozen stop, bench arm, 4.7 rad/s | Peak | 147 (stub) ÷ peak | 200 (flange) ÷ peak |
|---|---:|---:|---:|
| Weakest likely brake, 60 N·m at the joint | 116 N·m | 1.27 | 1.7 |
| Middling, 78 | 150 | **0.98** | 1.3 |
| Strongest the maker allows, 105 | 165 | **0.89** | 1.2 |

The peaks come from [true arm](../followup/true-arm.md) finding 7. The shaft page's "1.20" used the old, light load.

**2. Which speed is safe for any brake?** Assume the rotor locks at once, the worst case. The arm gains 19.6 rad/s² × 0.028 s = 0.55 rad/s before the grip. Peak = 17.3 + √(13.8² + 0.702 × 1,614 × speed²).

| Speed at the fault | At the grip | Upper peak | Stub margin on 147 |
|---:|---:|---:|---:|
| 1.0 rad/s | 1.55 | 71 N·m | 2.1 |
| 1.5 | 2.05 | 88 | 1.7 |
| 2.0 | 2.55 | 104 | 1.4 |
| 2.3, noticed 4 ms late | 2.93 | 117 | 1.26 |
| 2.5 | 3.05 | 121 | 1.2 |
| 3.0, as in BENCHDAY step 8 | 3.55 | **138** | 1.07 |
| 4.7 | 5.25 | 194, but a real brake slips first | – |

- **So 2.0 is the top step.** 2.5 is over the 118 limit by this sum. 104 also stays under the 105 N·m at which the key was judged.
- With the stiffest steel-stub joint, 1,172 N·m/rad, 2.5 rad/s gives 106. Measurement may therefore release 2.5 later. Condition: peaks of at most 118 ÷ 1.25 = **94 N·m** at 2.0.
- Damping is left out. A motor that keeps pushing while the brake closes is not covered.
- The arm turns about 0.15 rad (9°) from 2.5 rad/s with the weakest likely brake, plus some swing. That fits inside the 15° of row 36.
- Planned stops are not free either: true arm gives about 110 to 130 N·m from 4.7 rad/s.

**3. End stops.**
- Slow test, 5° gap: 17.28 × 0.087 = 1.5 J.
- Brake test, dead brake, 2.3 rad/s, 15°: ½ × 0.83 × 2.3² + 17.28 × 0.262 = 2.2 + 4.5 = 6.7 J.
- Outer stops, fall from 15° above level to 25° past hanging: 17.28 × (0.259 + 0.906) = 20.1 J.
- Add what 24 V and 1 A deliver until somebody presses stop. 1.42 s is the published mean plus two standard deviations: 34 J. With a margin of 1.35 (design decision): (20.1 + 34) × 1.35 = **73 J**. A slower person or a higher current goes beyond that.
- 73 J is √(2 × 73 ÷ 0.83) = 13.3 rad/s, or 3.6 m/s at 0.27 m. The pad's limit is 5 m/s.
- **A pad peaks at twice its average force.** ACE's curve for TR93-57 shows about 3.3 kN at 50 J and 31 mm, where the average is 50 ÷ 0.031 = 1.6 kN. Read off the same graph: about 3.1 kN at 45 J, 4.3 kN at 73 J and 38 mm.
- The arm then slows at 4,300 × 0.27 ÷ 0.702 = 1,650 rad/s². The plates pull with 4.154 × 0.40 × 1,650 = **2.8 kN**. The rotor's push is left out, so this is an upper value.
- The rotor runs on into the gear: √(0.128 × 1,614) × 13.3 = **up to 190 N·m**. That can bend the stub. Replace the stub and repeat card A after a hard outer-stop hit.
- **These pads give back 55 to 75 % of the energy.** Expect a bounce; that is why there are two stops.
- **Not covered:** a runaway on the 37.8 V battery can hold 107 to 289 J.

**4. Bearings.** Stop force 4.3 kN at 0.27 m. The hub feels 1 − 1.762 × 0.27 ÷ 0.702 = 32 % of it, 1.4 kN. With bearings 60 mm apart and the arm 40 mm outside: 1.4 × 100 ÷ 60 = 2.3 kN. Both distances are assumptions. In a brake stop at 118 N·m the same sum gives only 0.5 kN.

**5. Misaligned stub.** 3 × 200,000 MPa × 1,565 mm⁴ ÷ 65³ mm³ = 3,400 N/mm. Times 0.05 mm = 170 N. The steel stiffness is a handbook value.

**6. Gear screws.** 118 ÷ (4 × 0.0359 m) = 820 N each, if four corner screws share evenly.

**7. Angle room.**
- Softest accepted joint, zero midway: 17.28 ÷ 650 = 27 mrad, plus 17.5 half play, plus 5.5 sensor = 50.
- A quick lift puts about 61 N·m on the gear: 61 ÷ 1,120 = 54, plus 23 = **77 mrad, over 65**. So the running rule must subtract expected twist (guesses 3b), with its torque capped near 35 N·m (gears change 4): (61 − 35) ÷ 1,120 = 23, plus 23 = 46. The start check does not subtract.
- **In a brake stop** that rule trips above 35 + 0.042 × 1,120 = 82 N·m. The ladder expects 88 from its second step. A frozen drive reports no torque, so even 71 N·m may trip: 63 + 23 = 86 mrad.
- At rest afterwards a healthy joint shows 17.28 ÷ 1,120 = 15, plus 23 = 38 mrad. So judging at rest works.
- What this costs: a gear that breaks during the stop is named only after the arm lies on its stop. The brake could not have helped.

**8. Lever.** An aluminium bar 12 × 40 mm has 3,200 mm³ of bending strength. Brake stop: 118 N·m gives 37 MPa. Outer-stop hit: the plates pull 2.8 kN, 0.13 m beyond the pad, so 360 N·m and about **115 MPa**, before holes. Twist from plates hung on one side is not included.

**9. Amplifier.** The ring is 40 rad/s. A simple 2 ms delay lowers the peak by 0.3 %. Readings 2 ms apart miss at most another 0.1 %.

**10. Brake test near level.** The weight alone puts 17.28 ÷ 15 = 1.15 N·m on the brake. Gear friction may hide about 0.2 of it, up to 0.3 in a poor gear.
- Routine: 1.15 + 0.65 − 0.3 = 1.5 at least.
- Before the ladder: 1.15 + 1.85 − 0.2 = 2.8, and at most 3.0. mayr wants the brake's lowest torque above 1.25 times the test: 3.75. The brake is rated 4.0 up to 60 °C and only 3.6 above.
- Current: 1.85 ÷ 0.083 = 22 A in the winding, 20 W, so 1 A at 24 V just suffices.
- A brake that just passes 1.5 gives 22.5 N·m at the joint. It slows the arm at (22.5 + 0.6 − 15.2) ÷ 0.746 = 10.6 rad/s². From 2.0 rad/s: 2.55² ÷ 21.2 + 0.064 = 0.37 rad, 21°. At 2.8 it is 9°.

## States and timing

| State | Brake | What carries the arm | Leaves when | Time |
|---|---|---|---|---|
| Work on it | closed, lead unplugged | movable stop **and service pin** | person clear, pin out, panel closed | – |
| Parked | closed | brake through gear, stub, flange | both angle checks pass | store the angle after about 0.5 s of standing still |
| Releasing | opening | brake, then drive | brake open | 70 ms by the maker's table. Push 200 ms, inside the 140 to 210 allowed (p. 18), as in the [start sequence](start-sequence.md) |
| Moving | open | drive | order or fault | at most 2.0 rad/s, lifts 0.5 |
| Planned stop | closes after the drive has slowed the arm | drive, then brake | arm still | at most 60 rad/s², as in [virtual joint two](virtual-joint-two.md) row 13. No margin in its worst corner |
| Frozen stop | closing | **nothing** for 24 to 32 ms, then brake | arm still | rings with a period of about 0.16 s on the steel stub |
| **Lowering**, after a dead drive | opened by the held button | nothing, then the movable stop | arm rests on the stop, button released | falls at most 15°, 4.5 J |
| Loose arm | any | end stop only | never by itself | falls at once |

Ringing: 2π√(0.702 ÷ 1,120) = 0.157 s, with the rotor held.

**Lowering, step by step.** Motor supply off, bus near 0 V, panel closed, nobody in reach. Hold the button. The arm drops onto the movable stop. Release the button, unplug, open the panel, fit the pin. **Never push the arm down by hand:** slipping the brake takes 107 to 220 N at the hand, next to a raised weight.

**Speed ladder for brake stops:** 1.0, 1.5, 2.0 rad/s, three stops each. Read the flange peak, look at stub line and screws, and repeat card A after each step. Go on only if the peak, scaled by speed, stays at or under 118 N·m. That scaling is slightly too strict, on purpose.

## Failures

| What fails | Who notices | What happens |
|---|---|---|
| Motor screw ring slips | Drive and board: motor and joint angle part | Brake still holds, because it sits on the adapter shaft |
| Input key shears or loosens | Same; slow growth is seen only by repeating card A | Arm falls to the stop. The brake holds nothing |
| Gear teeth, stub or flange break | Board, once the angles part by 65 mrad. During a brake stop: only at rest | Same |
| Gear jams | Drive: high current, no motion | Arm is held. Do not free it by hand under load |
| Drive dies with the arm raised | Board | Brake holds. Use "Lowering" |
| Arm runs faster than 2.3 rad/s | Board | Brake and reset |
| Stub twists a little and stays bent | Pointer of card D; zero has moved | Nothing at once. Replace the stub |
| Brake weak from grease or heat | Push test. **A stop is the first sign otherwise** | Long stop, then the movable stop |
| Lowering button sticks | Release check in row 41 | Brake stays open with the motor supply off. Arm lies on the stop |
| Joint magnet slips, power on | Angle rule above 65 mrad | Stop. Slips under about 107 mrad can stay hidden |
| Joint magnet slips, power off | Fit check, then memory check | Start refused. A person uses the mark |
| Brake field disturbs a sensor | Card B only | May look like a slip, or hide one |
| Flange overloaded | Zero has moved; weighed arm disagrees | Torque readings wrong. Replace |
| Arm bearing sticks | Card A; thread test | Flange and motor current disagree |
| End-stop pad missing or hard | Look before each session | Higher shock on lever, plates and gear |

## What it costs

| Item | Money | Note |
|---|---|---|
| Motor, gear kit, flange | $149 + $100 + $135 = $384 | Listed prices, before tax. The flange price is the listing's "up to 200 N·m" |
| Flange amplifier | $110 for the seller's 0 to 5 V option | Its speed is **unverified**. Ask before ordering, because of row 11 |
| Brake | ask | No public price found |
| Steel bar, bearings, three pads, plates, panel, pin, button | not priced | One pad type is proposed, nothing else is chosen |
| Parts to make | quote needed | Adapter shaft, clamped stub hub, arm hub, frame with gear plate, two magnet holders, shield, lever, stops |

- **Hours:** no measured basis, so no number is given. Eight kinds of made part and six unpowered checks come before the first motion.
- **Accuracy lost:** the flange's 0.3 % bend is 0.6 N·m on the 200 N·m size, 3.5 % of the level load. On the 100 N·m size it is 1.7 %. Correct it with hung weights.
- **Speed lost:** 1 A allows only slow lifts. BENCHDAY's quick strokes need about 9.6 A with a heavy arm, so they do not fit this bench as specified.
- **Failure modes added:** sticking arm bearings, misalignment, a shield that rubs, a movable stop left in the wrong place, a button that opens the brake, and a key that sees more shock because the stub no longer gives way first.

## Left out on purpose

- **A second brake or gear on the arm side.** This bench has nobody under it. See [HOLDARM](../../topics/HOLDARM.md).
- **A second joint sensor or turn counter.** Fell in review.
- **Life and fatigue.** The gear reviews found no published figure for this gear.
- **Leg use.** A landing is another load.
- **A hydraulic end stop.** ACE's MC600 absorber takes 136 J but only 2° of side angle and 9 kg or more ([absorbers](../landing/absorbers.md) finding 8). At 0.27 m this arm acts like 0.83 ÷ 0.27² = 11 kg, so the mass would fit. The angle does not: 25.4 mm of travel there is 5.4° of arm swing. ACE offers a side-load adaptor, not studied here.
- **The rest of the supply, clamp and wiring.** See [bench](../bench/SECOND.md).

## Open questions and the cheapest test

| Question | Cheapest test |
|---|---|
| Real play, stiffness, and where the play sits | Card A |
| Does the brake disturb the angle sensors? | Card B |
| True peak against speed. **May the bench ever run at 4.7 rad/s?** | Card C, then the simulation in true arm, card 7 |
| Can BENCHDAY's faster steps run at all on 1 A? | Run them with a light arm, or find a pad for more energy. Undecided |
| Is the stub loose in the socket? The bar may be 0.1 mm undersize, worth 28 mrad | Gauge pins and a feeler, unpowered |
| Do the motor's screw heads fit inside the 33 mm brake seat? The circle is 31 mm, so they probably need their own step | Sketch with the motor maker's drawing |
| Does the maker offer a hand release for the brake? | Ask mayr |
| Side-load and bending limit, and drive end, of the 200 N·m flange. The published 50 kg belongs to the 50 N·m size | Ask the seller before ordering |
| Which arm should the second prediction use at 4.7 rad/s, if not this one? | Decide after card C. A lighter arm is one way |

## Experiment cards

| | A. Play and twist | B. Brake field | C. Peak against speed | D. Bar proof |
|---|---|---|---|---|
| Question | How loose and soft is the joint, and where? | Does switching the coil move an angle reading? | Does the flange peak follow sum 2? | Does the stub stay straight? |
| Why | Every angle limit rests on it | It decides sensor places and shield | It releases or forbids higher speed | A soft steel looks the same |
| Method | No motor power. Brake closed, load ±17 N·m by lever, read before and after the stub | Brake alone on a table, sensor and magnet fixed at the planned distance, coil on and off | Guarded, nobody in reach. Speed ladder above, to 2.0 rad/s | Unpowered, shielded. 0.5 m pointer on the bar. Load to 128 N·m, unload |
| By hand | 35 mrad in all, half at the stub; 1,060 to 1,170 N·m/rad with 65 mm of steel | No basis | At most 71, 88 and 104 N·m | Pointer tip back within 1 mm (2 mrad) |
| Would change our minds | Over 45 mrad, or under 650 N·m/rad | Over 2 mrad: more distance or another sensor type | Over 118 N·m at any step: stop. At most 94 at 2.0: 2.5 may be tried | More than 1 mm at the tip |
| Load, priority | hardware, 1 | hardware, 1 | hardware, 2 | hardware, 1 |

| | E. Angle rule in a good stop | F. Do the stops catch the arm? |
|---|---|---|
| Question | Does a healthy brake stop trip 65 mrad? | What are the pad's real travel and force? |
| Why | It would hide real breaks | It sizes the weight's retainers |
| Method | Virtual joint with this arm, frozen at 1, 1.5 and 2 rad/s. Log motor and joint angle, with and without row 34 | No motor or gear fitted. Release the arm from outside the panel: 5°, 15°, then 90°. Putty shows the travel |
| By hand | Old rule trips from 1.5 rad/s, perhaps from 1.0. New rule: 38 mrad at rest | 1.5, 4.5 and 17.3 J. The TR93-57 stays well under the 31 mm it needs for 50 J |
| Would change our minds | Difference under 65 mrad at 2.0 rad/s | Travel over 31 mm, or anything that moved or bent |
| Load, priority | heavy, 1 | hardware, 1, before any motor is fitted |

## Confidence

- **High:** brake dimensions and limits (maker's sheet, reopened), pad ratings (maker's sheet), arm mass sums, order of steel strengths, need for own bearings.
- **Medium:** peaks, stub margin, stop energies. They are hand sums on two masses and one spring. One simulated case agrees: 83 against 84 N·m. Pad forces are read off a small graph whose stroke axis is labelled unevenly, so ± 10 %.
- **Low:** play (one user), gear stiffness (borrowed), key stress, bearing load (distances assumed).

**Pages this affects:** `joint/outside/PARTS.md` 13, 18 and 20, `joint/outside/data.py` (load, `MUST_MAKE`), `joint/outside/boards.py` (`over` 10 → 2.3 rad/s on this bench, `cross` after a brake order), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), [BENCHDAY](../../topics/BENCHDAY.md) step 7 (current), step 8 (3 rad/s, too fast for this arm) and step 9, [start sequence](start-sequence.md) row 11 (push down when the arm cannot hang).

## Changed after review

The [review](joint-mechanics-REVIEW.md) had twelve findings. All were checked at the source. Row numbers there are the old ones.

| Finding | Outcome |
|---|---|
| 1. Retainers sized from an average force | **Accepted, numbers replaced.** The maker's own curve shows a peak of twice the average. The review's 3.3 kN assumed 20 mm of travel, and its repair guessed 40 mm for the TR100-60. This page now uses TR93-57, whose curve is published: 2.8 kN pull at 73 J, 4.2 kN each |
| 2. No speed limit | **Accepted, one point corrected.** The board must do it. moteus `max_velocity` only fades out pushing current and never brakes (`bldc_servo_control.h`, `limit_q_velocity`) |
| 3. No way down after a dead drive | Accepted. New state, button and pin |
| 4. Ladder forbids its top step | Accepted. Top step now 2.0 rad/s |
| 5. Brake test needs a hanging arm | Accepted for tests near level. Hanging stays right where the arm can hang. Friction allowance and the 60 °C limit added |
| 6. Good stops look like broken gears | Accepted by sum. Not simulated (card E) |
| 7. Stop energy assumes an unstated supply | Accepted: 73 J, and 1 A is now a row. The worry about 5.04 m/s ends with the contact at 0.27 m |
| 8. Stops and plates collide | Accepted. Contact moved to 0.27 m. **No new arm is needed:** 25 mm more lever stays inside the tolerances |
| 9. Flange cannot check bearing drag | Accepted |
| 10. No sampling speed | Accepted |
| 11. One-piece stub | Accepted. Plain bar first |
| 12. Missing *l2* | Accepted, with undercut, thread positions, screw side and threadlocker |
| Smaller clashes | 60 rad/s² and a 200 ms coil push taken over from the neighbouring pages |

**Found while repairing:** moving the pad inward raises the bearing load (2 → 5 kN rating) and the lever's stress (37 → 115 MPa). The old reason for leaving out the MC600, too little mass, no longer holds at 0.27 m; its side angle still rules it out. BENCHDAY's quick strokes do not fit a 1 A supply with this arm.

**Still open:** no second reader has checked these corrections.
