# Holding a load with no program running: a spring closes the brake, current opens it

2026-12-23, corrected after [review](holding-stop-REVIEW.md) the same day. Reading and hand sums only. Nothing was built, bought, simulated or measured here. Project numbers are simulation or estimates.

## The answer

- **Other industries solve this with one idea.** A spring or magnet closes the holder. Current only opens it. A dead program, a dead drive and a cut cable then all end in "held".
- **A walking-type knee can have it.** The Ekso and Indego exoskeletons lock the knees and free the hips when power fails. Pepper, a wheeled humanoid that was sold, has brakes at hip and knee.
- **Not everybody holds.** ReWalk lowers its wearer slowly instead. That is an alternative if a brake fails its tests, but the joints must be checked before standing up again.
- **For our knee, keep the brake on the motor but plan a stronger one.** The best reason is stopping distance: a warm 4 N·m brake lets a knee that is already sinking travel about twice as far as a 5.5 N·m one (sum 4). The 4 N·m brake also has no reliable margin in a deep crouch (sum 1).
- **Ask about two spring brakes first:** mayr Lean 80 and KEB S1 size 05. The Kendrion magnet brake comes third, because it probably needs a narrow supply voltage and repeated breaking-in.
- **No brake here is proven for one leg carrying the whole robot in a deep crouch** (sum 2). Forbid that pose.

**Holding torque:** the twist a closed brake resists before it slips. **Motor side:** before the gear, where a small brake is multiplied by 15. **Breaking-in:** rubbing the brake surfaces together under set conditions until they reach their full torque.

## The candidates for a knee

| | 1. Spring brake | 2. Spring brake | 3. Magnet brake | Study only: hydraulic lock |
|---|---|---|---|---|
| Part | mayr ROBA-servostop Lean, size 80 | KEB COMBISTOP S1, size 05 | Kendrion Slim PM, size 06 | Copy of a published orthosis: small cylinder, valve that closes without current, reservoir |
| Place | Motor side | Motor side | Motor side | After the gear |
| Torque the maker states | 5.5 N·m, "very likely" lower limit | At least 4.5 or 5 N·m at 120 °C (two versions, finding 15) | At least 5 N·m, once broken in | 71 N·m tested |
| At the knee, 15:1 | 82 N·m | 67 or 75 N·m | 75 N·m | 70 N·m when straight, **zero at 77° of bend** |
| Mass | 0.57 kg | **Not found** | 0.4 kg | 0.85 kg, plus about 2.5 kg of brace |
| Closing time | 20 ms mean in our notes, 24 to 32 ms in our circuit (estimate) | **Not found** | 25 ms with a surge absorber. May leave out the last rise of torque | 43 ms for the valve alone, without load |
| Power to hold open | 6.7 W at 8 V, after 60.6 W at 24 V to open | 9.4 or 15.3 W (two versions) | 12 W | 7 W |
| Price | Not published, ask | Not published, ask | Not published, ask | Not published. Parts were off the shelf |
| Best point | Same family as our present choice. Takes 650 J in one stop | Minimum torque is stated hot | Lightest | Still holds if the gear breaks |
| Worst point | Not guaranteed. Can reach +75 % | A lead, not a choice, until mass and time are known | Likely needs 24 V ±10 % all the time, and breaking-in that a knee cannot do (finding 7) | Laboratory device. Fails in our deep crouch as built |

**Order:** ask mayr and KEB first, Kendrion third. Bench-test the two that answer best. Keep the hydraulic lock for the day a broken gear must also be survived.

**For a cheap first bench test only:** ATO sells a 6 N·m power-off brake for $132.87. It weighs 0.89 kg and its two times are 80 and 40 (finding 8). It is too heavy and probably too slow for the robot.

**Rejected for the knee**

| Way | Why not |
|---|---|
| Kendrion High Torque, size 06 | Strong enough for one leg on paper: at least 9 × 15 = 135 N·m. But a new one gives 13 N·m or more, which is 195 N·m at the knee. That passes the force flange's last limit (150) and nears the gear's breaking point (240) |
| Pin or ratchet | Hits hard at 15:1, and is hard to release under load ([places](../brakes/places.md)) |
| Worm gear or plain screw | Can creep loose when shaken, and wastes motor work ([places](../brakes/places.md), findings 22 to 24) |
| No-back clutch (load cannot turn the motor) | Needs no wire at all, but the leg can no longer give way when it lands |
| Friction strut from aircraft seats | Interesting for parking. Mass, price and what it does without a hand on the lever are not published |
| Locking gas spring | Also pushes all the time, and we could not confirm its locking force |

## Hand sums

**1. Which motor brake is strong enough?** Two project pages give two loads for a deep crouch on two legs: 35 N·m at each knee ([ROBOTPACK](../../topics/ROBOTPACK.md)) and 32 N·m ([WHOLELEG](../../topics/WHOLELEG.md)).

- The test push is up to 1.3 times the load, and the brake must hold at least 1.25 times the test push. Both factors are in mayr's leaflet on the static brake test. 1.3 is the top of its range of 1 to 1.3.
- 35 × 1.3 × 1.25 / 15 = **3.79 N·m** at the motor. 32 × 1.3 × 1.25 / 15 = **3.47 N·m**. Gear friction is left out.

| Brake | State | N·m | Against 3.79 (35 N·m load) | Against 3.47 (32 N·m load) |
|---|---|---:|---|---|
| mayr Cobot 80 (present) | up to 60 °C | 4.0 | passes by 5 % | passes by 15 % |
| | 60 to 80 °C | 3.6 | short by 5 % | passes by 4 % |
| | 80 to 100 °C | 3.2 | short by 16 % | short by 8 % |
| mayr Lean 80 | 80 to 100 °C | 4.4 | passes by 16 % | passes by 27 % |
| | 100 to 120 °C | 3.85 | passes by 2 % | passes by 11 % |
| KEB S1 05 | 120 °C, lower version | 4.5 | passes by 19 % | passes by 30 % |
| Kendrion Slim PM 06 | −40 to +120 °C, broken in | 5.0 | passes by 32 % | passes by 44 % |

- **The Cobot 80 has no reliable margin.** Its few per cent are smaller than our knowledge of the load.
- It still *holds* when warm: 3.6 × 15 = 54 N·m against 35. What is thin is the safety factor.

**2. One leg, whole robot.** Lever 0.212 m in the deepest crouch (WHOLELEG).

- Mass above the knee, by parts: 43.5 − 2.6 − 1.3 = 39.6 kg. We round to 40 kg.
- 40 × 9.81 × 0.212 = **83 N·m**, with no factor at all. The review adds the parts one by one and gets 80.
- Lean 80 gives 82, Slim PM 06 gives 75, KEB S1 05 gives 67 or 75. None has a margin.
- With the test factors it takes 83 × 1.625 = 135 N·m. A brake that strong threatens the gear and the flange (table above).
- **A bigger brake would not save the robot anyway.** Locked on one foot it creeps over forwards and falls sideways ([ROBOTSTOP](../../topics/ROBOTSTOP.md), hand sums). So forbid deep crouches on one leg.
- The 73 N·m knee peak in our walking simulation is not a brake load. It came at 12:1, and includes gear friction that helps to hold, plus rotor inertia ([STEPPING](../../topics/STEPPING.md)).

**3. Does a stronger brake break something?** Lean at +75 %: 5.5 × 1.75 × 15 = 144 N·m. The gear's weakest part broke at 240 N·m standing. The 100 N·m force flange has its last limit at 150, so that margin is thin. Rotor inertia comes on top.

**4. How far does the body sink?** Two parts add up: the fall before the brake grips, and the travel while it brakes. All values are estimates with one fixed lever.

*Before the grip, from rest, with a limp drive:* ½ × 9.81 × t².

| Time to grip | Sink before the grip |
|---:|---:|
| 25 ms | 3 mm |
| 32 ms | 5 mm |
| 45 ms | 10 mm |
| 80 ms | 31 mm |

*After the grip, with 32 ms to grip.* Load per knee is 35 / 0.212 = 165 N, or 16.8 kg. The speed gained is 9.81 × 0.032 = 0.31 m/s. The slowing is (brake torque − 35) / 0.212 / 16.8, and the travel is speed² / (2 × slowing).

| Brake at the knee | Slows at | Travel, from rest | Travel, if already sinking at 0.5 m/s |
|---|---:|---:|---:|
| Cobot 80 warm, 54 N·m | 5.3 m/s² | 9 mm | 62 mm |
| Cobot 80 cold, 60 N·m | 7.0 m/s² | 7 mm | 47 mm |
| KEB S1 05, 67.5 N·m | 9.1 m/s² | 5 mm | 36 mm |
| Slim PM 06, 75 N·m | 11.2 m/s² | 4 mm | 30 mm |
| Lean 80, 82.5 N·m | 13.3 m/s² | 4 mm | 25 mm |

- **From rest** the body sinks 9 to 14 mm in all, not 5.
- **Already sinking at 0.5 m/s** (our assumption, for comparison) add 21 mm before the grip: 46 mm with the Lean, 83 mm with the warm Cobot.
- **Not an upper limit.** A drive that pushes the wrong way, for example after an angle sensor slips, beats free fall. With 54 N·m downwards: 9.81 + 54 / 0.212 / 16.8 = 25 m/s², or 13 mm in 32 ms.
- *Left out:* time to notice the fault, gear play, gear friction (which helps) and rotor inertia. The rotor is an estimated 0.00053 kg·m² × 15² = 0.12 kg·m², which acts like 2.7 kg more. It changes the after-grip travel by about 3 mm at most.

**5. Check of the hydraulic lock.** Bore 9/16 in = 14.3 mm, area 160 mm². At 2,000 psi (13.8 MPa) the force is 2,210 N. 70 N·m / 2,210 N = 32 mm of lever. That is plausible for a knee.

**6. Power for four brakes** (both knees, both hip rolls): Lean 4 × 6.7 = 27 W. KEB S1 05 4 × 9.4 = 38 W, or 4 × 15.3 = 61 W by the older table. Slim PM 4 × 12 = 48 W. The mayr value needs a supply that gives 24 V to open and then drops to 8 V.

## Findings

**1. Ekso and Indego lock the knees and free the hips when power fails.**
- *Value:* stated for EksoNR and Ekso GT, and for Indego. No torque or time given. Indego weighs 26 lb (11.8 kg) in all.
- *Source:* FDA clearance summaries on a public index: [K200574](https://fda.innolitics.com/device/K200574), [K173530](https://fda.innolitics.com/device/K173530), device description and comparison.
- *Type:* maker's statement to a regulator. *Confidence:* high for the behaviour. We read the index, not the FDA PDF.
- *Affects:* `topics/ROBOTSTOP.md`.

**2. Ekso's patent uses a brake that is normally closed, in each knee.**
- *Value:* it closes if the controller fails or power goes. The person can open it with a mechanical release, or with a separate battery and button. The release sits low, so that only somebody seated reaches it. No torque given.
- *Source:* [US 9,662,261](https://patents.google.com/patent/US9662261B2/en), description.
- *Type:* maker's patent. *Confidence:* high for the principle, **unverified** for the sold device.
- *Affects:* `topics/STOPBOARD.md`: we need a way to open a brake by hand on a dead robot.

**3. ReWalk sinks instead of locking, and the danger came when standing up again.**
- *Value:* without power the wearer's weight folds the legs, and the motor's magnetic drag slows it. In one case a helper pressed the power button by mistake and the ReWalk lowered its user as planned. Her shin broke when she then stood up again. The authors suspect that the sink had moved her leg out of line with the joints. The maker found no defect. A second fracture had no shutdown at all.
- *Source:* [DEN130034](https://fda.innolitics.com/device/DEN130034). According to PubMed: "Description of two fractures during the use of a powered exoskeleton", [DOI 10.1038/s41394-019-0244-2](https://doi.org/10.1038/s41394-019-0244-2), full text [PMC6906330](https://pmc.ncbi.nlm.nih.gov/articles/PMC6906330/).
- *Type:* maker's statement, clinical report. *Confidence:* high for the behaviour, medium for the cause: the authors call it a hypothesis.
- *Affects:* `topics/ROBOTSTOP.md`, as the alternative to a brake. After any sink, check the joints before standing up. It says little about a robot with nobody inside.

**4. Pepper has knee and hip brakes that lock with the power off.**
- *Value:* two keys release them for packing. The knee and hip are locked when the keys are out. The manual says the brakes always guard against tipping.
- *Source:* [user guide copy](https://doc.nao6.maxtronics.com/family/pepper_user_guide/repair/brake_release_keys.html), [support page](https://maxtronics.com/support/kb/pepper/dailyuse/pins-of-pepper).
- *Type:* maker's manual. *Confidence:* high. That they need no program follows from finding 5, not from the manual. Pepper rolls and does not walk (general knowledge, not looked up today).
- *Affects:* `topics/ROBOTS.md`. It is not open, so the [open robot report](../open/REPORT.md) stands.

**5. The Pepper maker's patent shows a brake we could build.**
- *Value:* a spring presses a rubber shoe, about 15 × 15 mm, on a metal bell on the motor shaft. A small actuator pulls it off by 2.5 mm. It slips above a set force. A key can release it. The joint is blocked in a power cut. Example robot 25 to 30 kg. No torque.
- *Source:* [US 10,406,699](https://patents.google.com/patent/US10406699B2/en), description.
- *Type:* maker's patent. *Confidence:* high for the principle, low for how well it holds.
- *Affects:* none now. It is the fallback if no maker sells single brakes.

**6. A stronger spring brake exists in the family we chose.**

| mayr size 80 | Cobot (present) | Lean |
|---|---:|---:|
| Torque, tolerance +75 % | 4 N·m | 5.5 N·m |
| Mass | 0.52 kg | 0.57 kg |
| Rotor inertia, 10⁻⁶ kg·m² | 25.6 | 44.1 |
| Friction work in one stop | 200 J | 650 J |

- *Value, both:* minus 10 % at 60 to 80 °C, 20 % to 100 °C and 30 % to 120 °C. Opens with 24 V and 60.6 W, holds with 8 V and 6.7 W. Size 90 Lean: 7.9 N·m, 0.76 kg.
- *Source:* mayr brochure P.898000.V06.EN, pp. 6, 8 and 10 (local copy `brake_mayr_cobot_brochure.pdf`).
- *Type:* maker's specification. *Confidence:* high. No price found in one search.
- *Limit:* mayr's torque also depends on breaking-in (same pages, note 3).
- *Affects:* `RECOMMENDATION.md`, `joint/outside/PARTS.md`.

**7. Kendrion's magnet brake is lighter and has a guaranteed minimum, with conditions.**
- *Value:* size 06: at least 5 N·m over its life and temperature range, 7 N·m nominal, 12 W, closes in 25 ms and opens in 70 ms, 0.4 kg, 300 J per stop. Size 07: 6.5 N·m, 14 W, 30 ms, 0.5 kg.
- *Source:* [Slim PM brochure 2025-11](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/202511_kendrion_ib_broschuere_slim_pm_line_englisch_low.pdf), p. 12 and its notes 1 and 4. The time is with a varistor (a part that absorbs the coil's voltage spike). As the [brake review](../brakes/REVIEW.md) notes, it may leave out the last rise of torque.
- *Type:* maker's specification. *Confidence:* high for the text.
- **Condition 1, breaking-in.** The guarantee holds only for a broken-in brake. The manual of the sister High Torque line asks for breaking-in after mounting, even for brakes prepared at the factory, and again at regular intervals if the brake only holds (BA 86 611..P00, pp. 13 and 47). Size 06 there needs 120 rpm for 30 s. That is 60 motor turns, or **4 full turns of the knee**. A knee cannot do that. Ways out, not checked: break in before the gear is fitted, or a to-and-fro method from the maker.
- **Condition 2, voltage.** The PM line and High Torque manuals both allow 24 V ±10 %, so 21.6 to 26.4 V (BA 86 611..H00 Table 37/2, BA 86 611..P00 Table 46/2). mayr's trick of holding at 8 V is outside that range.
- *Limit:* we found no manual for the Slim PM itself (type SP 611). Kendrion's product page for size 07 gives 24 V but no tolerance. That the Slim PM follows its sisters is likely, not proven.
- *Persons:* Beckhoff writes of its own magnet holding brakes that they are alone "not approved for the protection of persons" ([page](https://infosys.beckhoff.com/content/1033/am8100/1333496971.html)). Another maker, same principle.
- *Affects:* `RECOMMENDATION.md`, stop board brake output.

**8. Brakes with a public price are cheap, heavy and slow.**

| ATO brake | Torque | Mass | Price | Power | "Closing" / "disconnection" |
|---|---:|---:|---:|---:|---|
| [S080](https://www.ato.com/3-nm-electromagnetic-power-off-brake) | 3.2 N·m | 0.51 kg | $132.87 | 12 W | 60 / 40 |
| [S100](https://www.ato.com/6-nm-electromagnetic-power-off-brake) | 6 N·m | 0.89 kg | $132.87 | 23 W | 80 / 40 |
| [S110](https://www.ato.com/8-nm-electromagnetic-power-off-brake) | 8 N·m | 1.2 kg | $148.76 | 15 W | 80 / 40 |

- The shop prints the times in "m/s". We read ms. It does not say which one is the grip.
- *Type:* vendor claim, read today. *Confidence:* medium. The S080 and S100 show the same price, so check before ordering.
- *Affects:* `studies/holdarm/parts.py`, which already uses $133 for the S080.

**9. A hydraulic lock has held 71 N·m across a knee without current.**
- *Value:* a valve closed by its spring blocks a small cylinder. 71 N·m applied, 2.5 to 4.5° of give at 50 N·m. It opened under 49 N·m in about 0.2 s, and under load never faster than 0.18 s. Hydraulics 0.85 kg, whole brace 3.3 kg. It locks folding only, not straightening.
- *Limit:* its linkage loses all torque at 77° of bend. Our deep crouch bends 80°. The authors suggest a rack and pinion instead.
- *Limit 2:* if the knee straightens while the valve is shut, the lock works poorly until the oil returns.
- *Source:* according to PubMed: "Stance control knee mechanism for lower-limb support in hybrid neuroprosthesis", J. Rehabil. Res. Dev., [DOI 10.1682/JRRD.2010.07.0135](https://doi.org/10.1682/jrrd.2010.07.0135), [PMC4030381](https://pmc.ncbi.nlm.nih.gov/articles/PMC4030381), component table, "Dynamic Parameters" and Discussion.
- *Type:* measured on a test machine and on people. *Confidence:* high. One prototype.
- *Affects:* `topics/HOLDARM.md`, as a new way to hold after the gear.

**10. An aircraft-seat strut locks at any length by friction.**
- *Value:* Crane Mechlok: 200 lb nominal working load, 25,000 cycles at 600 lb, about 6 lb to release. The front page claims 2,000 lb of rigid locking. On a 60 mm lever the working load gives 890 N × 0.06 = 53 N·m, and the claimed lock 8,900 N × 0.06 = 534 N·m (our sums).
- *Source:* [Crane brochure 2019](https://www.craneae.com/sites/default/files/documents/Mechlock_LinearPositioner_Brochure.pdf), front page and specification tables.
- *Type:* maker's specification, and a vendor claim for the 2,000 lb. *Confidence:* high for the text. Mass, price and locking time are not published there.
- *Affects:* none now.

**11. No-back clutches need no electricity at all, but are heavy.**
- *Value:* the load cannot turn the input in either direction. Carlyle Johnson MTL0350 holds 15 lb·ft (20 N·m), MTL0450 60 lb·ft (81 N·m). The smaller one is already 5.25 in (133 mm) across. Mass not given.
- *Source:* [MTL leaflet, 2014](https://hvhindustrial.com/pdfs/Torque-Lock-One-Way-Bi-Directional-Clutch-MTL.pdf), p. 2.
- *Type:* maker's specification. *Confidence:* high for the numbers. "Heavy" is our guess from the size.
- *Affects:* none. It would suit a lifting column, not a leg.

**12. Stage and lift equipment uses two brakes when people stand below.**
- *Value:* chain hoists of class D8+ (parked load over people) and C1 (moving load over people) have double brakes. A brake maker says the European lift code asks for two separate brakes against unintended movement.
- *Source:* [Columbus McKinnon](https://cmco.com/en-us/resources/blog/breaking-down-sqp22018-requirements), [KEB](https://www.kebamerica.com/?p=1955).
- *Type:* makers' summaries. *Confidence:* medium. We did not open the standards.
- *Affects:* `topics/HOLDARM.md`: supports a second holder for the heavy arm over people.

**13. A maker of surgical arms found weak holding brakes in its own tests.**
- *Value:* the brakes in da Vinci S and Si instrument arms close when power is off. In February 2012 Intuitive wrote that a small share of them may not grip hard enough to hold the arm. The case is a restart during an operation, in certain arm positions. It knew of no injury or complaint. It announced an inspection of all instrument arm brakes and a swap of arms that fall short.
- A later patent opens brakes one after another and gradually, so the arm does not jump.
- *Source:* [BfArM notice 00845/12](https://www.bfarm.de/SharedDocs/Kundeninfos/EN/12/2012/00845-12_kundeninfo_en.pdf?__blob=publicationFile), pp. 1 and 3, read as text. [EP 3212107](https://patents.google.com/patent/EP3212107B1/en) (first part read).
- *Type:* maker's notice on a regulator's site, maker's patent. *Confidence:* high. The notice does not say why the brakes were weak.
- *Affects:* `topics/STOPBOARD.md`: test the brake before relying on it, and open a loaded brake only with the motor already carrying.

**14. Ready-made actuators with a brake cost far more, or are too weak.**
- *Value:* Robotis YM070-210-B001: spring brake, 530 g, listed at $1,862.89, but only 0.32 N·m continuous without a gear. Its controller waits 100 ms after the brake closes before removing motor power, and holds the coil at 30 % voltage.
- *Source:* [Robotis manual](https://emanual.robotis.com/docs/en/dxl/y/ym070-210-b001-rh). The price is from a search excerpt of the [shop](https://robotis.us/ym070-210-b001-rh), page not opened.
- *Type:* maker's specification, vendor price. *Confidence:* high for the manual, medium for the price. Brake torque is not stated.
- *Affects:* none.

**15. KEB sells a spring brake whose minimum torque is stated hot, but its two tables disagree.**

| COMBISTOP S1, size 05 | Catalogue 01.2025, p. 15 | Product page, read today |
|---|---:|---:|
| Rated torque | 7.5 N·m | 6.9 N·m |
| "M4min120" | 4.5 N·m | 5 N·m |
| Power | 15.3 W | 37.5 W switching, 9.4 W holding |
| Outside diameter | 66 mm | 56 mm |

- The product page spells the label out: smallest static torque at 120 °C. So no further deduction for heat is needed.
- Both say the rated torque comes only after breaking-in. Neither gives a procedure, mass, closing time or energy per stop.
- KEB says its brakes can be held at a lower, tested voltage ([KEB America](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/)). 9.4 W against 37.5 W means about half voltage, 12 V (our inference: power falls with voltage squared).
- *Source:* catalogue 00000005MAG 01.2025 (local copy `KEB_COMBISTOP_magnet_technology_catalogue.pdf`), [product page](https://www.keb-automation.com/products/brakes-clutches/spring-applied-brakes/high-perfomance-holding-brake-combistop-s1).
- *Type:* maker's specification. *Confidence:* high for the label, medium for the values until KEB says which table is current.
- *Affects:* `RECOMMENDATION.md`, stop board brake output.

## What it would change in our design

1. **Knee and other heavily loaded joints:** plan space and coil power for a Lean 80 or KEB S1 05, not only the 4 N·m Cobot 80. The virtual joint with 17.3 N·m may keep the Cobot.
2. **Give every brake a hand release** or a small service battery lead. Ekso and Pepper both provide a way to open a dead joint.
3. **Lock the knees, but do not assume that all joints should lock.** Two exoskeletons free the hips. A person balances there; our robot cannot, so this is a question, not a rule.
4. **Open loaded brakes one at a time,** after the motor carries the load.
5. **Plan the breaking-in before the gear is fitted,** for any brake. No maker's text we read promises full torque without it.

## What would change our mind

- A knee load well under 32 N·m on the real robot, and slow sinking only: the 4 N·m brake is then enough.
- A brake that heats above 100 °C beside the motor.
- Bench closing times above 45 ms for all candidates.
- A KEB S1 05 above 0.7 kg: the Lean 80 then stands alone.
- A written to-and-fro breaking-in from Kendrion that fits inside the knee's range: the Slim PM then moves up.
- A gear that breaks and spins free in tests: the hydraulic lock, or a second brake after the gear, then moves up.
- Falling tests that show a sinking leg does less harm than a locked one.

## Experiment cards

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. What are KEB S1 05's mass, closing time and current table?** It may be the best spring brake | Ask KEB for the data sheet | 67 to 75 N·m at the knee | Over 0.7 kg, or over 45 ms | Light, high |
| **B. Can a magnet brake be broken in inside a knee?** If not, its guaranteed torque is not ours | Ask Kendrion about SP 611: to-and-fro breaking-in, interval, voltage window, lowest holding voltage | 60 motor turns = 4 knee turns. 24 V ±10 %, so 48 W for four | A written procedure within the knee's range, or a lower holding voltage | Light, high |
| **C. Which brake holds the knee warm?** Sum 1 rests on paper | Bench without a leg: the best two brakes, slow push at 20 and 90 °C, behind a shield | Lean at least 4.4, KEB at least 4.5, Slim PM at least 5.0 N·m at 90 °C | Any under 3.8 N·m | Hardware, high |
| **D. How fast does each grip in our 68 V circuit?** Sink depends on it | Same bench, 30 stops each, torque and coil current recorded | 25 to 32 ms each | Any over 45 ms | Hardware, high |
| **E. How far does a moving knee travel after the grip?** This decides 4 against 5.5 N·m | Existing whole-leg model, from rest and sinking at 0.5 m/s, brakes of 3.6, 4, 4.5, 5 and 5.5 N·m with their rotor inertias | From 0.5 m/s: 62, 47, 36, 30 and 25 mm | Less than 10 mm between weakest and strongest, or more falls from harder stops | Heavy, high |
| **F. Lock, or sink slowly?** ReWalk and Ekso chose differently | Same model: knee locked, against motor windings shorted | Shorted windings give no torque at standstill, so the leg always sinks | Sinking ends upright or softer more often | Heavy, medium |
| **G. Can a locking strut work at every knee angle?** Zero at 77° is unusable | Draw a rack-and-pinion version, calculate force and mass | 57 N·m on a 30 mm gear = 1,900 N | Under 0.6 kg with fittings | Light, low |

## What we could not find

- A price for mayr, KEB, Kendrion or Mechlok parts.
- Mass, closing time and energy per stop of the KEB S1 05. Two searches, the catalogue and the product page.
- Operating instructions for the Kendrion Slim PM (SP 611). One search and one product page.
- The knee brake type, torque or weight inside Ekso, Indego or Pepper.
- Any walking humanoid whose maker states which joints have brakes. We made three short web searches. One [trade survey](https://humanoid.guide/humanoid-robot-joint-brakes/) also found none.
- Whether the Ottobock E-MAG Active, a brace that locks by magnet, stays locked with an empty battery. Search excerpts of its manual suggest so, but the pages were gone.
- A University of Minnesota thesis compares releasable brakes for legs at a 50 N·m target. The library refused access, so nothing from it is used.

## Sources opened

- **Exoskeletons:** K200574, K173530, DEN130034 (index pages); US 9,662,261; the two papers above.
- **Robots and surgery:** Pepper brake key guide and support page; US 10,406,699; EP 3212107 (part); BfArM 00845/12.
- **Parts:** mayr P.898000.V06.EN and static brake test leaflet; KEB 00000005MAG and S1 product page; Kendrion Slim PM and High Torque brochures, manuals BA 86 611..H00 and ..P00; Kendrion Servo Line pages [06](https://www.kendrion.com/en/productfinder/group/product/brakes/ks-10006a00-0001) (3.3 N·m, 0.5 kg) and [07](https://www.kendrion.com/en/productfinder/group/product/brakes/ks-10007a00-0001) (4.5 N·m, 0.75 kg), weaker for their weight; Beckhoff brake page; three ATO pages; Mechlok and MTL leaflets; Robotis manual.
- **Lifting:** Columbus McKinnon and KEB articles.
- **Project pages:** open robot report, brake report, brake places and times, ROBOTPACK, ROBOTSTOP, STEPPING, WHOLELEG, LEGRATIO, HOLDARM, PARTS.
- Most web pages, including the KEB product page, were read through a summarising reader. The mayr, KEB and Kendrion PDFs, the Mechlok and MTL leaflets, and the BfArM notice were read as text.

## Changed after review

| Point | What changed | Settled by |
|---|---|---|
| Candidates and order | KEB S1 05 added. mayr and KEB are asked first, Kendrion third. High Torque 06 added as rejected | KEB catalogue p. 15, Kendrion brochure and manual |
| KEB label "M4min120" | The review was unsure. It means the smallest static torque at 120 °C | KEB's product page. That page also gives other values than the catalogue, which the review did not see |
| Slim PM conditions | Breaking-in and ±10 % voltage added, both marked likely, not proven, for this type | Both sister manuals opened |
| Sum 1 | 32 and 35 N·m side by side. "Fails warm" became "no reliable margin" | ROBOTPACK, WHOLELEG, mayr p. 8 |
| Sum 2 | "Or choose a larger brake" removed. 73 N·m is no longer used as a brake load | ROBOTSTOP, STEPPING |
| Sum 4 | "At most" removed. Travel after the grip and a wrong-way drive added. Rotor inertia estimated | Review's sums checked by hand. The KEB row is new |
| Finding 3 | ReWalk named. The fracture came on standing up again | Full paper opened |
| Finding 6 | Energy per stop and rotor inertia added | mayr pp. 6, 8 and 10 |
| Finding 8 | Sentence about $100 removed. That was the gear's price | `parts.py` |
| Finding 9 | Unlocking time and brace mass added | Paper opened |
| Finding 10 | 2,000 lb claim added | Brochure text |
| Finding 13 | Heading changed. **The review is not followed fully:** it said the notice reports no brake failure. The notice does say that a small share of brakes may not grip hard enough, found in the maker's own tests | Notice read as text |
| Cards | Old C merged into E. Old E answered in part and merged into B. Two questions to makers added | Review cards R1 to R3 |

**Not checked again here:** the exoskeleton index pages, the patents, the Pepper pages, the ATO pages, the clutch leaflet, the lifting articles and the Robotis manual. The review opened them and upheld those findings, apart from the Robotis price.
