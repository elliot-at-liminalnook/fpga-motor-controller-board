# Brake on the motor shaft or after the gear: what real robots do

> **Corrected on 2026-12-23.** Where this page and the [report](REPORT.md) differ, use the report.

**Written 2026-12-23. Paper research. Nothing here was built or measured by us. Project numbers are simulation or hand estimates.**

## The answer first

1. **Robots put the brake on the motor side.** Every design we opened that states a place has a brake there: Universal Robots, Flexiv, Agile Robots, Kassow, ABB's motors and a Unitree walking-robot patent. The DLR arm appears to do the same. The reason is mass: the gear multiplies a small brake.
2. **One robot maker describes a second brake after the gear for exactly our worry.** Kassow Robots' patents add a toothed brake on the output because a broken gear leaves a motor brake useless. We found no proof that the sold robots contain it.
3. **Many cobots do not use a friction brake disc to catch the arm. They use a small pin that drops into a star on the motor shaft.** It is small, but the arm drops a little before the pin meets the star, and it needs a slipping ring to survive a moving stop.
4. **A pin brake suits 100:1 gears better than our 15:1.** The drop at the arm is the star's free angle divided by the ratio. By hand it is up to 21 to 37 mm at our hand. At high ratios Universal Robots allows 1 to 2 degrees at the joint, which is 7 to 14 mm at 0.4 m (finding 2).
5. **Self-locking gears are not a brake.** SEW forbids relying on them alone in hoists.
6. **Our advice survives, with two changes to consider.** Keep the friction brake on the motor. Keep the second path after the gears for the heavy arm with somebody underneath. Add a gear that jams instead of spinning free as a third option, and look again at the rule that a fault stop never checks the brake.

**The strongest evidence against our second gear:** nobody we found sells a robot joint that way. The German accident insurers accept a second brake, a counterweight or a clamping device for people under a load. For the parts between brake and load they ask for strength (twice the load), not for a second path.

## Words

- **Motor side:** on the motor's own shaft, before the gears.
- **Output side:** after the gears, on the part that carries the arm.
- **Friction brake:** springs press a disc. It holds at any angle and can slip.
- **Pin brake:** a small electromagnet holds a pin back. Without current the pin drops between the arms of a star wheel and blocks it.
- **Slipping ring:** the star sits on the shaft with friction, so a hard stop turns the shaft inside the star instead of breaking the gear.
- **Strain wave gear** (often "harmonic drive"): a gear with a thin flexing cup, the flexspline. If the cup tears, the motor and the arm are no longer joined.
- **Self-locking:** the load cannot turn the gear backwards, because friction inside it is too high.

## What it would change in our design

| Decision | Before | Suggested |
|---|---|---|
| Main brake | Friction, motor side, mayr size 80 | **Keep.** This is what most makers do |
| Pin brake instead | Not discussed for the motor side | **No, at 15:1.** Reconsider only for a joint with 50:1 or more |
| Second brake for a heavy arm over people | Second gear with its own brake | **Keep as the choice, but call it our own idea.** No maker of robots was found doing it. The belt brake is close behind in our model and is not a second copy of the same gear |
| Brake directly on the joint | Rejected as slow and heavy | **Still rejected.** The numbers below confirm it |
| Gear | Chosen for torque and price | **Ask how it fails:** does it jam or spin free? Load the parts between brake and arm for at least twice the load |
| Fault stop | Brake, then reset. No look at whether it holds | **Study an exception:** see finding 3 |
| Worm gear or screw as the holder | Not discussed | **Do not count on it** as the only holder |

## Hand sums

**All are ours, for the virtual joint:** 17.28 N·m load, arm 0.18 kg·m², rotor and brake 5.69e-4 kg·m², 15:1, gear stiffness 1614 N·m/rad, hand at 0.4 m. No gear friction. The arm starts at rest.

**1. How far does the arm drop before a pin meets the star?**

- Inertia seen at the joint: 0.18 + 5.69e-4 × 15² = 0.18 + 0.128 = 0.308 kg·m².
- Acceleration: 17.28 / 0.308 = 56 rad/s².

| Star | Free angle at the motor, worst case | At the joint, 15:1 | At the hand | Same star, 100:1 |
|---|---:|---:|---:|---:|
| 8 lugs (the count in a Universal Robots patent) | 360 / 8 = 45° | 3.0° | 21 mm | 0.45°, 3 mm |
| 3 arms, each 40° wide (Franka patent) | 120 − 40 = 80° | 5.3° | 37 mm | 0.8°, 6 mm |

Lug width for the first star and pin width for both are left out, so real drops are smaller. The time the pin needs to fall is also left out, which makes them larger. The gear's own play comes on top.

**2. How hard is the hit?**

- 8 lugs: speed = √(2 × 56 × 0.0524) = 2.42 rad/s at the joint, or 36 rad/s (350 rpm) at the motor.
- If the pin holds the rotor rigidly, the arm winds up the gear. Peak = G + √(G² + k·J·v²) = 17.3 + √(299 + 1614 × 0.18 × 5.86) = 17.3 + 44.7 = **62 N·m**.
- 3 arms: v = 3.23 rad/s, peak = 17.3 + 57.7 = **75 N·m**.
- At the joint's 12 rad/s with no slipping ring: 17.3 + √(299 + 290.5 × 144) = 17.3 + 205 = **about 222 N·m**. The 5:1 stage broke at 240 N·m in a standing test ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)).

So a pin without a slipping ring is not acceptable here.

**3. What does the place cost in mass?**

| Place | Brake | Torque at the joint | Mass | N·m per kg |
|---|---|---:|---:|---:|
| Motor side | mayr 8981 size 80, 4 N·m | 4 × 15 = 60 N·m | 0.52 kg | 115 |
| Output side | mayr 8980 size 120, 30 N·m | 30 N·m | 2.66 kg | 11 |

- mayr asks for a brake of at least 1.25 times the test torque, and the test torque is up to 1.3 times the load.
- That needs 1.25 × 1.3 × 17.28 = 28.1 N·m at the joint.
- Size 100 (15.5 N·m) is too weak on the output. Size 120 (30 N·m) just passes.
- On the motor it needs 28.1 / 15 = 1.9 N·m. Size 80 has twice that.
- **The output brake is 5 times heavier for half the torque.**

**4. What does the motor brake leave loose?** Gear play of 2 to 30 mrad (our estimate) lets the hand move 0.8 to 12 mm with the brake shut. An output brake takes that away. mayr also allows 5° of rotor turn before a brake reaches full friction in a test. That is 0.33° at the joint, or 2.3 mm at the hand.

## Findings

Each has: value and conditions, source, type of evidence, confidence, and the file it affects. Patents say what a maker thought of. They do not prove what is inside a sold robot.

### Where makers put the brake

**1. Universal Robots: a pin on the motor axle, with a slipping ring.**
- *Value:* a solenoid pushes a catch into a ring on the motor axle. O-rings press between ring and axle, so the joint halts under control. A later patent draws the older ring with 8 lugs. No torque, angle or time is given.
- *Source:* [US 8,410,732](https://patents.google.com/patent/US8410732B2/en), description of figure 28. [US 12,011,824](https://patents.google.com/patent/US12011824B2/en), figure 1.
- *Type:* maker's patent. *Confidence:* high for the principle, low for any one model.
- *Affects:* `topics/HOLDARM.md`.

**2. Universal Robots: a healthy brake still lets the joint move 1 to 2 degrees.**
- *Value:* 1 to 2° at the joint, by hand in both directions, before the pin is felt. At 0.4 m that is 7 to 14 mm (our sum).
- *Source:* [UR-Series service handbook](https://www.universal-robots.com/manuals/EN/PDF/SW5_22/service-manual_ur-series/Service_Manual_UR-Series_en.pdf), section 6.6.2, p. 49. The section is about the brake system of UR20 and UR30.
- *Type:* maker's service instruction. *Confidence:* high.
- *Affects:* `topics/HOLDARM.md`.

**3. UR20 and UR30 keep the motors on if a brake did not engage, also after an emergency stop.**
- *Value:* before power goes off "during shutdown, violation or E-stop", the robot checks each brake. If one did not engage, the motors hold the arm until a person powers it off. The robot then refuses to run until it is inspected.
- *Source:* same handbook, section 6.6, pp. 47 to 49. Also as a [web page](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/UR20/serv-man-safe-brake.htm).
- *Type:* maker's service instruction. *Confidence:* high for the behaviour. How it is done safely is not published there.
- *Affects:* `topics/HOLDARM.md`, `topics/STOPBOARD.md`. It supports our handover, and goes further than ours.

**4. The failed part UR expects first is the solenoid.**
- *Value:* replace the solenoid first. If that does not help, the friction part is suspected. A solenoid that binds and engages slowly is named as a fault that comes and goes.
- *Source:* same handbook, pp. 49 and following.
- *Type:* maker's service instruction. *Confidence:* high that it happens, no rate given.
- *Affects:* `topics/STOPBOARD.md`: a slow brake can pass one test and fail the next.

**5. Franka: locking bolts in all seven joints. The arm sinks "a few centimeters".**
- *Value:* the arm lowers a few centimetres when power goes, mostly in joints that carry weight. Each axis also moves slightly at unlocking. Each joint is watched during unlocking so it cannot move too far.
- *Source:* [Franka Production 3 manual 1.5](https://download.franka.de/documents/110010_Product%20Manual%20Franka%20Production%203_1.5_EN.pdf), section 4.8 p. 22, the SLD entry in the safety function table, pp. 95 and 127.
- *Type:* maker's manual. *Confidence:* high. The distance is not given per joint.
- *Affects:* `topics/HOLDARM.md`: a respected 7-joint arm accepts more sink than the 1 to 2 cm we worried about.

**6. Franka's star: three arms of 40° each, meant to bend.**
- *Value:* three arms 120° apart, steel of at most 2 mm, with holes so that they bend. The patent says a stiffer older design can break its prongs after repeated stops.
- *Source:* [US 11,999,056](https://patents.google.com/patent/US11999056B2/en). The brake sits around the rotor, on its drive side or output side. The patent does not say which side of the gear.
- *Type:* maker's patent. *Confidence:* medium: which robot has it is not stated.
- *Affects:* any pin brake we might draw.

**7. An older Kbee patent application waits before it drops the lock, can short the motor meanwhile, and wants a gear that jams.**
- *Value:* a *planned wait* before the lock is released: at least 10 ms, typically 50 to 200 ms (description only). It is not a pin's falling time. In some variants the motor is short-circuited meanwhile. If a power loss goes unnoticed there is no wait (claim 1). The gear is meant to block when it fails, not spin freely.
- *Source:* [DE 10 2015 116 609 A1](https://patents.google.com/patent/DE102015116609A1/en), Kbee AG, 2017, later withdrawn. Read in German.
- *Type:* patent application. *Confidence:* medium. The numbers are typical values, not measurements.
- *Affects:* `topics/STOPBOARD.md` (the free 28 ms between reset and grip) and the choice of gear.

**8. A field failure of the Franka lock: the pin does not stay up, so the joint cannot open.**
- *Value:* the arm unlocks up to the bad joint and reports that opening the brakes failed. The repairer swaps the solenoid.
- *Source:* [iFixit guide 168145](https://ts.ifixit.com/Guide/Franka+Emika+Panda+Robot+Electromagnetic+Locking+System+(Brake)+Replacement/168145?lang=en).
- *Type:* user report, one author. *Confidence:* medium. This failure is safe for people, but it stops the robot.
- *Affects:* `topics/STOPBOARD.md`, start test.

**9. Flexiv moved from a needle and toothed ring to a friction disc.**
- *Value:* the 2021 patent faults the striker type for uneven weight, wear where parts hit, and short life. It uses a friction plate with six bending blades, between motor and encoder.
- *Source:* [US 12,179,345](https://patents.google.com/patent/US12179345B2/en). Older needle type: [US 11,346,410](https://patents.google.com/patent/US11346410B2/en).
- *Type:* maker's patent, which argues for its own product. *Confidence:* medium.
- *Affects:* supports our friction brake.

**10. Others on the motor side.**

| Maker | What the source says | Source |
|---|---|---|
| Agile Robots | The brake is on the motor side, on a square hub on the motor shaft | [US 12,246,445](https://patents.google.com/patent/US12246445B2/en) |
| DLR LWR III | Electromagnetic safety brake with the motor, run from the motor's power board. Gears 160:1, one joint 100:1 | [DLR page](https://www.dlr.de/en/rm/research/robotic-systems/arms/lwr-iii/mechatronic-design-of-the-lwr-iii) |
| ABB CRB 1100 | Holding brakes are "normally one in each motor" | [manual p. 687](https://www.manualslib.com/manual/3127656/Abb-Crb-1100.html?page=687) |
| Rainbow Robotics | A solenoid wing blocks a ring on the drive shaft, both ways | [manual appendix](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/brake_system) |

- *Type:* maker's statement. *Confidence:* high for the first and third, medium for DLR and Rainbow, because their pages do not say "before the gear" in so many words.
- *Affects:* `PROTECTION.md`, `topics/HOLDARM.md`.

**11. Medical arms: brake the gear's input to its own output.**
- *Value:* locking the input to the flexing cup needs far less torque than locking the output to the housing. No numbers.
- *Source:* [US 11,696,806](https://patents.google.com/patent/US11696806B2/en), Verb Surgical.
- *Type:* patent. *Confidence:* medium. It still relies on the cup, so it does not help when the cup tears.
- *Affects:* none now.

### After the gear

**12. Kassow: a brake on the output, because a torn cup frees the arm.**
- *Value:* the patent calls a motor-side brake plus a gear that can lose all connection a safety risk. Its answer is a spring-driven pin in a toothed ring on the output, closing with the motor brake or slightly later. The ring may turn a little, so the stop is less abrupt. Teeth, angle and torque are not given.
- *Source:* [US 11,850,736](https://patents.google.com/patent/US11850736B2/en), summary, figures 3, 5 and 6, claims 20 and 21. Parent: [US 10,919,159](https://patents.google.com/patent/US10919159B2/en).
- *Type:* maker's patent. *Confidence:* high that the maker saw the problem. **Unverified** whether any sold robot has it.
- *Affects:* `PROTECTION.md` line 198, `topics/HOLDARM.md`. It is the best outside support for a holder after the gears.

**13. A toothed output brake jams under load.**
- *Value:* with a heavy load on the pin it cannot come out. The patent winds up a spring and moves the motor slightly until the pin jumps free. It also avoids using this brake where possible, because the forces are large.
- *Source:* US 11,850,736, figure 6 and summary.
- *Type:* maker's patent. *Confidence:* high: it follows from how teeth work, and finding 14 says the same.
- *Affects:* `topics/HOLDARM.md`, the ratchet row.

**14. A review of 2015 agrees about locks with teeth.**
- *Value:* latches, ratchets and dog clutches get the worst mark for unlocking under load and good marks for size, weight and price. Electromagnetic friction brakes get the best mark for number of holding positions and the worst for power while held open.
- *Source:* [Plooij and others, IEEE Robotics and Automation Magazine 22(1), 2015](https://filelist.tudelft.nl/me/Organisatie/Afdelingen/BmechE/DBL/PlooijLocking.pdf), table I and section VI.
- *Type:* literature review with the authors' own marks, not measurements. *Confidence:* high for the ranking.
- *Affects:* `topics/HOLDARM.md`.

**15. For machines: a brake between motor and load.**
- *Value:* mayr's ROBA-topstop sits on the output face of a servo motor and still holds the load with the motor removed. 6 to 200 N·m, or 12 to 400 N·m in a stronger setting. Weight not on the page.
- *Source:* [mayr product page](https://www.mayr.com/en/products/safety-brakes/industrial-brakes/roba-topstop~57).
- *Type:* maker's specification. *Confidence:* high. It protects against a loose motor or coupling. If a gearbox follows it, a broken gear still drops the load.
- *Affects:* `topics/HOLDARM.md`, as a known pattern for the second path.

**16. What the German accident insurers accept with a person under a load.**
- *Value:* a holding device in two copies (category 3). Listed combinations include holding brake plus second brake, plus mechanical counterweight, or plus safe clamping device. If only arms and hands can get under it, one brake with an automatic test will do.
- *Value 2:* the parts that carry the load must stand twice the weight.
- *Source:* [DGUV FBHM-005, English version of 17.08.2021](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 1 p. 6, table 2 pp. 9 and 10, table 3 pp. 11 and 12.
- *Type:* guidance of a safety body for industrial machines. *Confidence:* high for the text. It does not discuss a broken gear, or say on which side the second brake must sit. We read table 3 as plain text, so check its tick marks by eye.
- *Affects:* `topics/HOLDARM.md` line 13. Twice our load is 34.6 N·m.

**17. How a strain wave gear parts.**
- *Value:* a crack where the cup meets its boss can grow slowly and then end in complete loss of function. Early signs may be weak.
- *Source:* [Guida and others, Machines 12(11) 776, 2024](https://iris.polito.it/retrieve/handle/11583/2994933/a2e0ae28-44ce-45b3-a4b0-5d855b7ec51b/machines-12-00776_compressed.pdf), section 4.4 and table 1. The authors say that field data are lacking.
- *Type:* review and expert scoring. *Confidence:* medium. **It is about strain wave gears, not our planetary gear.**
- *Affects:* the case for a second path. We have no such study for the REV gear.

**18. Compare motor angle and output angle to find a broken joint.**
- *Value:* Flexiv compares both sensors, using the ratio, and locks the joint above a threshold. Speeds can be compared too.
- *Source:* [US 12,318,920](https://patents.google.com/patent/US12318920B2/en).
- *Type:* maker's patent. *Confidence:* high for the principle. Its brake cannot hold the arm if it sits before the break.
- *Affects:* supports the second angle sensor in `RECOMMENDATION.md` line 71.

### Arms and legs without brakes

**19. Kinova Gen3 has no brakes and falls slowly.**
- *Value:* the guide says there are no mechanical brakes and that the robot will fall when power is cut. The actuators slow the fall. No speed is given.
- *Source:* [Gen3 user guide R07](https://www.kinovarobotics.com/uploads/User-Guide-Gen3-R07.pdf), PDF p. 13.
- *Contrast:* the later [Kinova Link 6](https://www.manualslib.com/manual/2859719/Kinova-Link-6.html) has a mechanical brake in each actuator (p. 25). Which side is not stated.
- *Type:* maker's manual. *Confidence:* high.
- *Affects:* a sold arm without brakes exists, but its maker moved to brakes for its industrial arm.

**20. Actuator makers sell the brake as an option.**
- *Value:* HEBI's H-series, 90 to 280 N·m peak, 2.9 kg, lists an optional brake that locks without power. Its torque, place and added weight are not given.
- *Source:* [HEBI H-series datasheet](https://docs.hebi.us/resources/datasheets/H-SeriesDatasheet.pdf), specification table.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* none directly.

**21. Legged robots: brakes were tried, mostly to save power while standing.**
- *Value:* the review in finding 14 cites a two-legged robot whose joint brakes hold the pose while it stands, so the motors can rest.
- *Value 2:* a Unitree patent filed in 2018 puts a wire-released pad brake on the rotor of all twelve motors of a four-legged robot.
- *Source:* Plooij, section IV-A, on Sugahara and others. [US 10,940,582](https://patents.google.com/patent/US10940582B2/en).
- *Type:* review of a paper we did not open, and a patent. *Confidence:* medium. **Unverified** which sold robots have it.
- *Affects:* `topics/ROBOTSTOP.md`: brakes are for a robot that already stands, which agrees with our rule.

### Self-locking

**22. SEW does not allow self-locking as the only safety function in hoists.**
- *Value:* its worm units lock at rest when forward efficiency is 0.5 or less. The company wants to be asked before anybody uses the effect as a brake.
- *Source:* [SEW helical-worm gear notes](https://download.sew-eurodrive.com/download/html/33346739/en-EN/891277837948168607755.html).
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* any lead screw or worm idea.

**23. Shaking can set a locked worm gear free.**
- *Value:* worked example: 5° thread angle. Friction 0.13 holds (7.4°). Shaken down to 0.08 it does not (4.6°). The author investigated two lift accidents with worm gears.
- *Source:* [A. Karvelis, Machine Design, 1 March 2000](https://www.machinedesign.com/mechanical-drives/self-locking-worm-gears-fact-or-fiction).
- *Type:* expert's estimate. *Confidence:* medium. The sum checks: arctan 0.13 = 7.4°, arctan 0.08 = 4.6°.
- *Affects:* walking robots shake, so this matters more for us than for a crane.

**24. The price of self-locking is efficiency.** At 0.5 or less, at least half of the motor's work becomes heat (follows from finding 22). It also hides outside forces from the motor current, which our advice uses. *Type:* our reasoning. *Confidence:* high.

### Our own model of the ways after the gears

**25. The stored results behind HOLDARM.** 300 machines, a coupling that breaks, our simulation of the arm alone:

| Way | Hand stays within 100 mm | Middle drop | Peak at the holder | Mass |
|---|---:|---:|---:|---:|
| Second gear, mayr 80 | 279 of 300 | 51 mm | 88 N·m | 1.10 kg |
| 5:1 belt, mayr Lean 80 | 273 | 66 mm | 47 N·m | 1.02 kg |
| Ratchet, KHK SRT3-50 | 297 | 59 mm | 165 N·m | 3.07 kg |
| Brake on the joint, mayr Classic 120 | 12 | 406 mm | 51 N·m | 2.66 kg |
| Spring for 80 % of the load | 9 | 985 mm | – | 0.6 kg |

- *Source:* `independent/commercial/studies/holdarm/results/compare.json`.
- *Type:* our simulation, with estimated fittings and stiffness. *Confidence:* medium for the order, low for the numbers.
- *Reading:* the belt loses 15 mm to the second gear, and puts about half the peak torque on the holder.

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| `topics/HOLDARM.md`, tables | Empty when this page was written | **Fallen.** The tables are filled now |
| `topics/HOLDARM.md` 40 | A reported fault ends the handover at once, and the drive is reset | UR20 and UR30 check the brake also after a violation or emergency stop, and hold the arm if it failed (finding 3). Both can be right: their drive is still trusted, ours may be the broken part. Our page should say that this is a choice and name the price: a fault stop with a dead brake drops the arm |
| `topics/HOLDARM.md` 85 | A ratchet holds one way only | True for a hook. The toothed locks in real robot joints hold both ways (findings 1, 10, 12). The real objections are the hit and unlocking under load |
| `topics/HOLDARM.md` 83 | The second gear is "our choice" | Nothing wrong, but the page does not say that no robot maker was found doing it, or that the only outside design is a toothed ring |
| `topics/STOPBOARD.md` 182 | The joint is free for about 28 ms between reset and grip | The Kbee patent shorts the motor during such a gap (finding 7). Our reset lets go of the motor, so this help is lost |
| `PROTECTION.md` 198 | A slipped gear needs end stops, a counterweight or a brake after the gears | Kassow agrees about the brake. **Our own model shows that a counterweight or spring does not stop an arm that has come loose** (finding 25: 9 of 300 stay). The line should separate a slipping gear from a broken coupling |
| `RECOMMENDATION.md` 71 | Every loaded joint: a brake and a second sensor | Confirmed. It does not mention the second holder for an arm over people, which HOLDARM asks for |

## What remains unknown

- **Whether any sold robot has a brake after the gear.** We searched for output-side brakes, gear failure and robot joints, in general and in patents. We found patents only.
- **How often gears fail so that the arm comes free.** The 2024 review says field data stay with the makers. Our two searches for an arm that dropped after a gear failure found none. That is weak evidence, because the search budget then ended.
- **How the REV planetary gear fails:** jam, slip or spin free. No source found.
- **Torque, drop time and mass of the pin brakes.** No maker publishes them. Kendrion names a solenoid for this job, but [its page](https://www.kendrion.com/en/industries/robotics/brake-technology) gives no torque.
- **Brakes in today's walking robots.** We found no maker's statement for Digit, Atlas, ANYmal or the Unitree G1.
- **Open arms.** The OpenArm site did not answer. Hello Robot's Stretch 4 has a brake release button for moving the arm when the robot is off, but its page does not say which brake or where.
- **How UR's check decides that a brake engaged,** and which part keeps the motors safe meanwhile.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**A. Does the REV gear jam or spin free?**
- *Why:* it decides whether the heavy joint needs a second holder at all.
- *Method:* gear on a bench, input locked, output twisted with a long lever behind a shield until it fails. Three samples. Note whether the output still holds 17.3 N·m afterwards.
- *Expected by hand:* the makers' standing tests broke the 5:1 stage at 240 N·m and the socket at 250. We expect sheared teeth or a rounded socket, so mostly free turning.
- *Would change our minds:* three of three still hold 34.6 N·m (twice the load) after failure.
- *Load:* hardware. *Priority:* high, before a person may stand under the arm.

**B. Fault stop with a brake check.**
- *Why:* today a reported fault plus a dead brake drops the arm. UR holds it.
- *Method:* in the joined joint, add one rule: if the fault is one where the drive still controls torque (bus lost, too warm, off its path), look at the brake before the reset. Never for a wrong angle, a stuck transistor or a frozen program.
- *Expected by hand:* nothing changes with a good brake, apart from up to 0.28 s more drive time. With a dead brake, the arm stays up in the listed faults.
- *Would change our minds:* any drive fault where the hand goes further than today.
- *Load:* heavy. *Priority:* high.

**C. Short the motor while the brake falls.**
- *Why:* the free 28 ms sets much of the fall.
- *Method:* model reset with the three lower transistors held on for 30 ms, against today's open bridge.
- *Expected by hand:* free fall for 28 ms is ½ × 56 × 0.028² = 0.022 rad, or 9 mm at the hand. From rest a short helps little, because it brakes only a turning motor. It should help most when the load is already going down fast.
- *Would change our minds:* less than 5 mm gained from 12 rad/s downwards, or a current above the drive's limit.
- *Load:* light for the model, hardware to prove. *Priority:* medium. moteus would need a way to do this while its processor is held in reset, which may not exist.

**D. Belt brake against second gear, in the full joint.**
- *Why:* they are close in the small model. The belt adds no gear friction and is a different kind of part.
- *Method:* the same fault list as the second gear, with belt stiffness halved and doubled. Check the belt's teeth on paper first: 47 N·m peak / 0.0716 m = 656 N.
- *Expected by hand:* about 15 mm more drop and fewer false stops.
- *Would change our minds:* more than 10 of 300 falls beyond the second gear's, or teeth not rated for 656 N.
- *Load:* heavy. *Priority:* medium.

**E. Pin brake with a slipping ring for small, high-ratio joints.**
- *Why:* it could save mass and power on wrists.
- *Method:* paper design for a 50:1 joint: number of lugs, ring torque, pin time.
- *Expected by hand:* 8 lugs at 50:1 give at most 0.9°, or 6 mm at 0.4 m.
- *Would change our minds:* a light friction brake of the same mass, for example mayr 8981 size 40 with 0.11 kg and 0.23 N·m, which gives 11.5 N·m at 50:1.
- *Load:* light. *Priority:* low.

## Sources

**Text read by us from the file:**
- Universal Robots, UR-Series service handbook, software 5.22: section 6.6.
- Franka Production 3 manual 1.5: sections 4.8 and 4.9 in part, safety function table, faults.
- DGUV FBHM-005, English: whole text.
- Plooij and others 2015: categories, brake sections, comparison, table I.
- Guida and others 2024: section 4.4, table 1 and the start of the scoring part.
- Kinova Gen3 guide R07: the safety table only.
- mayr B.8981.EN p. 15 (mass, torque), B.8980.EN p. 15 and catalogue P.898000 p. 4 (size 120), and mayr's leaflet on the static brake test.
- HEBI H-series datasheet: whole. Saved in the local datasheet folder.
- Our own `compare.json`, `data.py` and `parts.py`.

**Pages read through a web tool that returns an extract, so check the wording before quoting:**
- Patents US 8,410,732 (first half), US 12,011,824, US 11,850,736, US 10,919,159 (first two thirds), US 11,999,056, US 12,179,345, US 11,346,410, US 12,246,445, US 12,318,920, US 11,696,806, US 10,940,582 (most), DE 10 2015 116 609 A1, EP 3 045 273 (first half: same family as US 8,410,732, no new numbers).
- US 11,945,105 (Rethink Robotics): a cone friction brake with a toothed ring. It says bolt brakes that cannot slip easily damage the gear. Its place on the shaft is unclear, so it is not counted above.
- [A 2022 paper on a hollow magnet brake](https://ms.copernicus.org/articles/13/687/2022/): brake tied to the motor rotor, 1.39 N·m measured. No mass or time, so not used.
- DLR, Rainbow Robotics, ABB, Kinova Link 6 (first part), SEW, Machine Design, mayr ROBA-topstop, Kendrion, iFixit, UR web pages, Hello Robot Stretch 4 guides.
- [KEB blog](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/) and a [humanoid parts guide](https://humanoid.guide/humanoid-robot-joint-brakes/): the guide also says that brakes sit before the gear. It is a secondary source and not counted as evidence.

**Could not open:**
- Elastic latch brake, Mechatronics 2018 (Korea): refused. Its abstract appears in search results only.
- Kollmorgen RGM manual and MyActuator X-series manual: refused.
- Franka Research 3 hardware manual: too large for the tool. The Production 3 manual was used.
- Harmonic Drive brochures: links dead. UR forum thread on arms that drop at power-off, and the OpenArm site: no connection.
- EN 81-20 (lifts) and EN 14492-2 (hoists): sold standards, not read. **Unverified** what they ask of a brake when a gear breaks.
- The web search budget ran out, so incident reports got two searches and self-locking robot actuators none.
