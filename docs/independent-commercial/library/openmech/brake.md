# Home-made brakes, ratchets and pin locks: none is ready to replace the bought brake

> **Superseded in part; [REPORT](REPORT.md) counts.** One of the three strong locks, the running-knee clutch, does publish a closing time: 26 ms, as a design specification. Its 190 N·m is a specification too, not a measurement. The 156 mm hand drop is not a prediction. The 229 N·m of the ratchet is a calculated bending limit with a safety factor of 2. Card B must add about 20 ms to notice the fall, and its priority is now low.

Written 2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured by us. Project numbers are simulation or estimates.

## The answer

1. **Keep the bought spring brake as the part that catches the arm.** We found no open or home-made design that publishes a holding torque, a closing time and repeated moving stops together.
2. **Holding is the easy half.** Three home-made devices report 63, 90 and 190 N·m at a joint. Our load is 17.3 N·m.
3. **Closing is the unproven half.** None of those three publishes a closing time. The one pin lock with a maker's data sheet states a switching time of 118 ms. Our bought brake needs 24 to 32 ms (our estimate).
4. **A pin or ratchet hits hard.** On our motor shaft the rotor alone would overload that pin, unless something gives way by about 3 mm or more (sum 2). Robot makers put a slipping ring or springs there.
5. **A home-made lock can still be useful in two other jobs:**
   - *Parking pin:* it locks an arm that already stands still. It is an addition to the brake.
   - *Second brake after the gears:* a spring-pressed disc on the joint itself. One hobby builder reports about 90 N·m. It would still hold if the gear broke, which the motor brake cannot do.
6. **Replacing the brake saves little money.** One home-made joint lock cost about $180 in parts. A slow bought 6 N·m brake is listed at $132.87 ([holding-stop](../followup/holding-stop.md)).

**Words used**

- **Fail-safe** here means: it locks when power is lost.
- **Ratchet and pawl:** a toothed wheel and a hook that falls into it. It blocks one direction.
- **Pin lock:** a pin drops between the arms of a star wheel or into a hole.
- **Wrap spring:** a coil spring around a shaft. The load winds it tighter, so it grips harder. It works in one direction.
- **Belleville washer:** a cone-shaped washer that acts as a short, strong spring.
- **Switching time:** a maker's word for how long a solenoid takes. Always ask which movement is meant.

## What it would change in our design

These are proposals, not decisions.

| Part | Now | Suggested |
|---|---|---|
| Motor brake | Bought, spring-pressed, mayr size 80 | **No change** |
| Pin or ratchet on the motor | Rejected for our 15:1 gear | **Still rejected.** The 118 ms and the pin-load sum are two new reasons |
| Parking pin at the joint | Not planned | Optional. Pin and hole carry the load only after the arm has stopped. Two position switches tell the robot "in" or "out" |
| Second holder after the gears | A second gear with its own small brake | Keep. Add a home-made disc brake on the joint as a design study. **Drop it if it needs more than about 60 ms to grip** (sum 3) |
| Printed plastic in the load path | Not stated | None. Plastic for covers and brackets only |
| Any home-made lock | No rule | It counts as "no brake" until it has passed the proof list below |

## Hand sums

Inputs are from [places](../brakes/places.md): load 17.28 N·m, arm 0.18 kg·m², arm plus motor seen at the joint 0.308 kg·m² (motor share 0.128), gear stiffness 1614 N·m/rad, hand at 0.4 m. Friction is left out. Distances are arcs.

**1. What if a lock on the motor needs 118 ms to fall?**

- Acceleration: 17.28 / 0.308 = 56 rad/s².
- Angle: ½ × 56 × 0.118² = 0.39 rad, or 22°. **The hand drops about 156 mm.**
- Speed at the joint: 56 × 0.118 = 6.6 rad/s.
- With a rigid pin, the gear then sees 17.3 + √(299 + 290.5 × 6.6²) = **about 131 N·m**. The formula is in [places](../brakes/places.md), sum 2.
- For comparison, [our brake report](../brakes/REPORT.md) finds 16 mm for 32 ms.
- *Limit:* the maker does not say whether 118 ms means falling in or pulling out. If it is pulling out, falling in may be faster.

**2. Can the pin survive the motor's own spin?**

- Motor energy at that speed: ½ × 0.128 × 6.6² = 2.8 J.
- The pin's limit is 1,670 N, for a load that stands still.
- To stay under it, something must give by 2 × 2.8 / 1,670 = **3.4 mm** at the pin, if force rises evenly.
- From 12 rad/s: 9.2 J, so 11 mm.
- *Reading:* a pin needs a slipping ring or a spring. This fits what robot makers do (findings 7 and 8).

**3. How fast must a disc brake on the joint be?** The coupling breaks, so only the arm falls: 17.28 / 0.18 = 96 rad/s². The brake holds 90 N·m, so it slows the arm at (90 − 17.28) / 0.18 = 404 rad/s².

| Grips after | Angle while falling | Angle while braking | Hand drops |
|---:|---:|---:|---:|
| 30 ms | 0.043 rad | 0.010 rad | 21 mm |
| 50 ms | 0.120 | 0.029 | 59 mm |
| 60 ms | 0.173 | 0.041 | 86 mm |
| 100 ms | 0.480 | 0.114 | 238 mm |

- Our pages count more than 100 mm as "fell". That is reached at about 65 ms.
- Time to notice the fault comes on top. So 60 ms is a generous limit.

**4. Is the hobby builder's 90 N·m believable?** The builder does not say how it was measured, so we tested the idea.

- Guess: friction 0.3, two rubbing faces, mean radius 45 mm. Needed force: 90 / (2 × 0.3 × 0.045) = 3,330 N, or 417 N for each of eight spring stacks. That is ordinary.
- Coil: 700 turns × 2.4 A = 1,680 ampere-turns across a 0.2 mm gap. That is enough to fill the steel with magnetism (about 1.5 T).
- Pole area needed: 3,330 × 4π×10⁻⁷ / 1.5² = 19 cm² per pole. A 120 mm housing has 113 cm².
- *Result:* nothing rules it out. This does not confirm it.

**5. How long might that coil hold on?**

- Stored magnetism: 700 × 1.5 T × 0.0019 m² = about 2 volt-seconds.
- With a 68 V clamp, as in our circuit: 2 / 68 = up to about 29 ms, plus the plate's travel.
- With a plain diode the opposing voltage is mostly the coil's own, about 11 V at 1.2 A and 9 ohms (guessed wire length). That gives 0.2 s or more.
- *Result:* sum 3 can be met only with a fast switch-off, and perhaps not even then. Solid steel slows it further.

**6. What does a number of good stops prove?**

- *n* stops without a failure show, with 95 % confidence, a failure rate below about 3 / n. A thousand good stops: below 0.3 %.
- That speaks for one unit only. Three good units still allow 63 % bad ones (0.05 to the power 1/3 = 0.37).

## Findings

### Home-made devices that hold enough

**1. A home-made spring-pressed disc brake: about 90 N·m reported.**
- *Value:* 90 N·m "at the optimal preload". Eight stacks of Belleville washers press a steel plate and an aluminium disc onto the housing. A 700-turn coil opens it with 2.4 A, then holds with 1.2 A. Gap 0.2 mm, housing 120 mm.
- *Conditions:* for the rotary axis of a machining centre, mostly for indexing. The author built it to lock, not to stop motion. Rubbing faces are aluminium, and he names wear and galling (metal tearing onto metal) as a possible problem.
- *Missing:* test method, closing time, mass, coil voltage, number of units, drawings and licence.
- *Source:* [hackaday.io project 169807](https://hackaday.io/project/169807), and the [same author's build thread](https://www.mycncuk.com/archive/index.php/t-13376.html). Two pages, one source.
- *Type:* user report. *Confidence:* high that it was built, low for the 90 N·m.
- *Affects:* `topics/HOLDARM.md`, brakes on the joint.

**2. A home-made wrap-spring knee lock: held 48, 50, 50 and 63 N·m on four days.**
- *Value:* 711 g without its solenoid. About $180 of parts, without the cost of making them. The angle crept by 0.75° over the four-day test.
- *Failure sign:* after repeated peak loads the locking point had moved by about 4°. At our hand that is 28 mm.
- *Conditions:* slow loading on a test rig. It holds one direction. A push of 2.5 kgf (25 N) on the spring's end releases it, so the spring grips when the solenoid lets go. That last step is our reading of the drawings and text.
- *Missing:* closing time, moving stops, more than one unit.
- *Source:* [WPI master's thesis, 2020](https://digital.wpi.edu/downloads/g732dc43p?locale=en), section 7.1, pp. 65 to 69.
- *Type:* measured. *Confidence:* medium: one unit, one student's rig.
- *Affects:* `topics/HOLDARM.md`, as a one-way holder not listed there.

**3. A toothed clutch for a running knee: up to 190 N·m, 710 g, steps of 1.8°.**
- *Value:* a small planetary gear in front of the clutch cuts the load on the teeth and makes the steps finer.
- *Against us:* a solenoid must be switched **on** to lock it. It opens when power is lost, so it is not fail-safe.
- *Second warning:* runners whose knee did not straighten enough to free the clutch were excluded for safety. Teeth do not let go under load.
- *Source:* [conference paper, 2013](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf), section on the exoskeleton. The 710 g is from the abstract of the 2014 design paper, seen in search results only.
- *Type:* measured according to the abstract; test details not read. *Confidence:* medium.
- *Affects:* the parking-pin idea: unload before unlocking.

### Home-made devices that hold too little, or need power

**4. A designed magnet brake reached 1.39 N·m, 10 % below its own sum.**
- *Value:* theory 1.55 N·m. The magnet pulled with 248 N at zero gap, where theory said 326 N (24 % less) and computer simulation 410 N (40 % less).
- *Use for us:* 1.39 × 15 = 21 N·m at the joint. We ask for 28 N·m ([places](../brakes/places.md), sum 3), so it is too weak.
- *Lesson:* a home-made brake must be measured. Computed magnet force can be far too high.
- *Missing:* closing time and mass. The paper's closing section calls 1.55 the experimental value, against its own section 5.3.
- *Source:* [Tan and others, Mechanical Sciences 13, 2022](https://ms.copernicus.org/articles/13/687/2022/ms-13-687-2022.pdf), sections 5.2, 5.3 and 6.
- *Type:* measured. *Confidence:* high for 1.39.
- *Affects:* any brake we might draw.

**5. Cheap builds often fail in the wrong direction.**
- *Door magnet on a milling machine:* needs power to hold, so it drops the tool when power fails. With 4 lb (1.8 kg) added it sank about an inch. [Forum thread](https://community.carbide3d.com/t/5-pro-spindle-table-crash-at-cnc-power-down-diy-z-brake/59792).
- *Coil acting on a disc by eddy currents:* the builder felt no force at all. [Project page](https://hackaday.io/project/171924-braker-one-robot).
- *Shorting the motor when power goes:* slows the fall, but gives no force at standstill. One maker built prototypes, then changed to motors with real brakes. [Forum thread](https://forum.duet3d.com/post/300541).
- *Type:* user reports. *Confidence:* high for the principle, low for the numbers.
- *Affects:* nothing now. They are cases to avoid.

**6. Electrostatic brakes are light, but need voltage to hold.**
- *Value:* about 2.4 g and $0.61 per layer, tested at 1,000 V. The force model covers only the time when voltage is on. Closing time and life were not measured.
- *Source:* [arXiv 2204.02460v2](https://arxiv.org/html/2204.02460v2).
- *Type:* measured, torque values only in a figure. *Confidence:* high that it is not a fail-safe brake as built.
- *Affects:* nothing.

### Pin locks

**7. One maker does publish numbers for a pin lock.**
- *Value:* Kendrion LLV0150006: 118 ms switching time, 2.8 mm stroke, 24 W, **3 % duty cycle**, 1,670 N sideways on the pin, 35.5 × 15 × 23 mm. The star wheel is the customer's job.
- *Conditions:* the 1,670 N is for a load that stands still, close to the pin's root, with no safety factors. After pulling in, a lower holding voltage must be used. That voltage is not given.
- *Missing:* which movement the 118 ms describes, mass, number of stops, any load for a moving stop.
- *Source:* [data sheet](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Electromagnets_Actuators/Datasheet-Pinbrake-EN_.pdf), page 1. Its footer says "[Internal]", but the maker offers it on its public site.
- *Type:* maker's specification. *Confidence:* high for the text.
- *Affects:* `library/brakes/places.md` 274.

**8. Researchers did test a solenoid latch in repeated power-off stops.**
- *Value:* a solenoid with a latch on coil springs, tested in repeated stops of category 0 (power is cut at once). The abstract gives no torque, time or angle. A [guide site](https://humanoid.guide/humanoid-robot-joint-brakes/) says "over 1,000" stops. We could not check that in the paper.
- *Follow-up, 2024:* the same university lets a rubber washer slip at a set torque, to protect the gear.
- *Source:* [record of Lee and others, Mechatronics 56, 2018](https://scholar.korea.ac.kr/handle/2021.sw.korea/71413?mode=full); [the 2024 paper](https://doi.org/10.23919/iccas63016.2024.10773161), abstract read through the Semantic Scholar index.
- *Type:* measured by the authors; we read abstracts only. *Confidence:* high that such a lock can work, unverified for every number.
- *Affects:* **the best evidence against our "no".** A pin with a spring or slipping ring may be good enough. We cannot show it for our gear.

**9. A robot maker says that rigid pin locks damage gears.**
- *Value:* the patent says that a bolt lock allows no slip and so easily harms the gear. Its answer is a cone that slides at a set force. No numbers.
- *Source:* [US 11,945,105](https://patents.google.com/patent/US11945105B2/en), background. First owner: Rethink Robotics.
- *Type:* maker's patent, arguing for its own design. *Confidence:* medium. Sum 2 agrees.
- *Affects:* supports `library/followup/holding-stop.md` 40.

**10. A wrap spring alone also stops too hard.**
- *Value:* the patent puts a rubbing disc behind the wrap spring, so that the disc limits the torque. It says that the spring alone gives sudden loads and early failure. Freeing it under load may need a small backward move of the motor.
- *Source:* [US 11,732,768](https://patents.google.com/patent/US11732768B2/en), SRI International. First 60 % of the text read.
- *Type:* patent. *Confidence:* medium.
- *Affects:* finding 2 is not a finished answer.

### Ratchets

**11. The ratchet's 229 N·m is a calculated bending limit.**
- *Value:* KHK SRT3-50, 50 teeth: 229 N·m allowable. It is calculated from tooth bending with an assumed stress and a safety factor of 2. The formula has no term for impact.
- *Why it matters:* our model puts a middle peak of 165 N·m on it, as a blow.
- *Source:* [KHK catalogue 2025](https://khkgears.us/media/mbuiflxn/catalog-2025-other-products.pdf), pp. 474 and 475.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* `topics/HOLDARM.md` 145.

**12. A pawl can miss because the next tooth arrives before it has fallen in.**
- *Value:* a hoist maker's patent describes exactly this. The pawl rests on a tooth tip, the load turns the wheel, the next tooth strikes the pawl, it bounces, and the wheel is not stopped.
- *Our sum:* the 50-tooth wheel has a tooth every 7.2° (0.126 rad). At 12 rad/s one passes every 10 ms. An 8-arm star on the motor turns at 180 rad/s, so an arm passes every 4.4 ms. The pawl or pin must enter within part of that time.
- *Other causes:* a lever-hoist manual names dirt and a damaged pawl spring when the pawl does not engage.
- *Source:* [US 12,479,703](https://patents.google.com/patent/US12479703B2/en), Kito, background. [Jet lever hoist manual, p. 13](https://www.manualslib.com/manual/522865/Jet-Jlh-Series.html?page=13).
- *Type:* maker's patent, maker's service text, our estimate. *Confidence:* high that it can happen. No failure rate was found.
- *Affects:* `topics/HOLDARM.md` 145, and the proof list: test every tooth position, at speed, dirty and with a weak spring.

**13. The review of locks agrees: strong, small and cheap, but hard to release.**
- *Value:* toothed locks get the worst mark for unlocking under load. The authors also name shocks when a joint is blocked.
- *Source:* [Plooij and others, 2015](https://filelist.tudelft.nl/me/Organisatie/Afdelingen/BmechE/DBL/PlooijLocking.pdf), table I and the comparison section. Already used in [places](../brakes/places.md) 14.
- *Type:* literature review, authors' marks. *Confidence:* high.
- *Affects:* the parking pin.

### Plastic, and rules for proof

**14. Printed plastic is weak where a small part must carry torque.**
- *Value:* 13 mm printed wrenches broke at up to about 4.3 N·m, for the best of 18 materials.
- *Limit:* one shape, not designed for printing, no repeat tests. It shows the order of size only. We found no measured torque for a printed ratchet.
- *Source:* [Hackaday, January 2026](https://hackaday.com/2026/01/30/do-expensive-filaments-make-3d-printed-wrenches-better), reporting another person's test.
- *Type:* user report. *Confidence:* low as a design value.
- *Affects:* any printed tooth, pin or pawl.

**15. Safety guidance already tells us most of the proof.**
- *Value:* load-carrying parts must stand **twice** the weight, also in motion. A brake test uses 1.3 times the load, at the latest every 8 hours or shift. A locking device used for repair work needs clear "locked / unlocked" marks, and position signals that block the drive.
- *Source:* [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), pp. 8 and 9, items 1.1, 2.2, 2.3 and row W2.
- *Type:* guidance of German accident insurers, for machines with vertical axes. *Confidence:* high for the text. Whether a robot joint falls under it is our assumption.
- *Affects:* `topics/STOPBOARD.md`, if a parking pin is added.

## How a home-made lock would have to be proved

All tests use a guarded rig, nobody within reach, and a mechanical stop under the load. The limits are ours, unless a finding is named.

| Step | Pass |
|---|---|
| 1. Drawing review | It locks when a wire breaks, a coil burns out or the program stops. No plastic in the load path |
| 2. Resting load, both directions if needed | 34.6 N·m at the joint for 10 minutes (twice the load, finding 15). A limit for creep is written down before the test |
| 3. Closing time, with the real switch and clamp | Every stop under 32 ms on the motor, or under 60 ms after the gears. Cold, warm and hot |
| 4. Release while loaded | Opens every time, or the robot can unload it first |
| 5. Moving stops from low to top speed | Peak torque stays below the shaft and gear limits. Nothing cracks. For teeth: start at every tooth position |
| 6. Repeats | 1,000 stops without a miss, on **each** of at least three units. Even this shows only "below 0.3 % for these units" (sum 6) |
| 7. Planted faults | Dirt, grease, weak or broken spring, low voltage, worn face, half-inserted pin. The start test must find each one |
| 8. Outside review | Somebody qualified judges it before any person stands near |

**Our judgement:** this is more work than buying a brake and testing that one. A bought brake needs steps 3 and 7 as well, but its maker has done much of 2, 5 and 6.

## Contradictions with our pages

| File, line | It says | What the source says |
|---|---|---|
| `library/brakes/places.md` 274 | No maker publishes torque, drop time or mass of pin brakes | **Partly wrong.** Kendrion publishes 118 ms and a sideways load of 1,670 N (finding 7). Mass is still missing. Torque depends on the star wheel |
| `independent/commercial/studies/holdarm/parts.py` 37 | The pawl falls in 10 to 25 ms | No source is given there. The only published time for a similar solenoid part is 118 ms, 5 to 12 times longer. At 118 ms a broken coupling gives ½ × 96 × 0.118² = 0.67 rad, or 267 mm at the hand, before the next tooth |
| `topics/HOLDARM.md` 145 | Ratchet: middle drop 59 mm, 297 of 300 held | This depends on that fall time. A pawl thrown by a strong spring may be fast enough, but nobody has shown it. Mark the row "assumes 10 to 25 ms" |
| `topics/HOLDARM.md` 145 | Torque 229 N·m beside a peak of 165 | 229 is a calculated bending limit without a shock factor (finding 11). The two numbers cannot be compared directly |
| `library/brakes/places.md` 35 and 76 | Brake on the joint: rejected as slow and heavy | True for the bought sizes. One home-made disc claims three times the torque in a 120 mm housing (finding 1). Mass and time are unknown, so the rejection stands but is not final |

**Confirmed:** `library/followup/holding-stop.md` 40 rejects pins and ratchets on the knee. Findings 3, 9 and 13 agree.

## What remains unknown

- **An open brake design with files and tests.** We searched in English, Chinese and Japanese for home-made, printed, solenoid, ratchet and power-off joint brakes, and on hobby sites. We found none with drawings, licence, torque and time together. We did not search inside each open robot's file store.
- **Closing time** of all three strong home-made devices.
- **Torque, angle and wear** in the 2018 latch paper. Its full text was closed to us. It is the first paper to get.
- **What the 118 ms means**, and how many moving stops the pin survives.
- **Printed ratchet teeth:** no measured breaking torque or life found.
- **How often pawls or pins miss.** Causes are published, rates are not.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. How fast does the pin really fall?**
- *Why:* it decides whether our ratchet row and any pin idea are realistic.
- *Method:* one bought pin solenoid on a bench, no load, no joint. Time the pin with a light gate, using a diode and then a 68 V clamp, at 20 and 60 °C, 100 drops each.
- *Expected by hand:* the free fall is short. With 5 N on a guessed 10 g pin, 2.8 mm takes √(2 × 0.0028 / 500) = 3.3 ms. The coil adds an unknown part. If 118 ms is the pull-in time, we expect 10 to 40 ms.
- *Would change our minds:* always under 20 ms makes a pin with a slipping ring worth a drawing. Over 60 ms ends the idea.
- *Load:* hardware, small. *Priority:* medium.

**B. Repeat the ratchet study with slow pawls.**
- *Why:* the page's best-looking row rests on an unsourced time.
- *Method:* run the existing `holdarm/compare.py` with fall times of 10, 25, 60 and 118 ms.
- *Expected by hand:* falling part at the hand 2, 12, 69 and 267 mm, plus up to one tooth (7.2°, or 50 mm).
- *Would change our minds:* more than 270 of 300 still held at 60 ms.
- *Load:* light. *Priority:* **high**, because it corrects a published table.

**C. Paper design of a disc brake on the joint.**
- *Why:* it is the one place where a home-made brake could do something our motor brake cannot.
- *Method:* draw a spring-pressed steel disc with bought friction lining. Calculate springs, coil, heat, mass and closing time by hand. No parts are ordered.
- *Expected by hand:* 60 to 90 N·m, about 3,300 N of spring force, 10 to 15 W to hold open. Grip in 40 to 80 ms with a 68 V clamp.
- *Would change our minds:* under 50 ms and under 1.7 kg (the second gear's mass) makes it a rival to the second gear. Over 60 ms or over 2.7 kg ends it.
- *Load:* light. *Priority:* medium.

**D. Moving stops of a home-made lock.**
- *Why:* nobody publishes them with numbers.
- *Method:* a flywheel of 0.31 kg·m² behind a shield, no arm, no person near. Steps 3, 5 and 6 of the proof list. Compare with the bought brake on the same rig.
- *Expected by hand:* 22 J per stop from 12 rad/s. With our gear in the path, a rigid lock should give peaks near 220 N·m. A slipping one stays near its slip torque.
- *Would change our minds:* 3,000 stops on three units without a miss, all under the time limit.
- *Load:* hardware. *Priority:* low, only after C and the bought brake's own test.

## Sources opened

| Source | What we read |
|---|---|
| [Hackaday.io 169807](https://hackaday.io/project/169807) and [build thread](https://www.mycncuk.com/archive/index.php/t-13376.html) | Brake description. The photos were not studied |
| [WPI thesis](https://digital.wpi.edu/downloads/g732dc43p?locale=en) | Design, test set-up, results and mass table |
| [Running-knee paper 2013](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf) | Clutch description and exclusion rule |
| [Magnet brake paper 2022](https://ms.copernicus.org/articles/13/687/2022/ms-13-687-2022.pdf) | Introduction, tests, conclusions |
| [Kendrion pin brake sheet](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Electromagnets_Actuators/Datasheet-Pinbrake-EN_.pdf) | The technical data page |
| [KHK catalogue](https://khkgears.us/media/mbuiflxn/catalog-2025-other-products.pdf) | Ratchet table and strength formula |
| [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | Tables 1 and 2. Table 3's tick marks were not used |
| [Plooij review](https://filelist.tudelft.nl/me/Organisatie/Afdelingen/BmechE/DBL/PlooijLocking.pdf) | Table I, comparison |
| [Electrostatic brake](https://arxiv.org/html/2204.02460v2) | Web version, through a reading tool |
| [US 11,945,105](https://patents.google.com/patent/US11945105B2/en), [US 12,479,703](https://patents.google.com/patent/US12479703B2/en), [US 11,732,768](https://patents.google.com/patent/US11732768B2/en), [US 12,011,824](https://patents.google.com/patent/US12011824B2/en) | Descriptions, through a reading tool. The last two only in part. The last one (Universal Robots) says that more arms on the star shorten the travel and that a friction ring softens the stop, without torque or time |
| [Jet hoist manual, p. 13](https://www.manualslib.com/manual/522865/Jet-Jlh-Series.html?page=13) | Fault table |
| [Latch paper record](https://scholar.korea.ac.kr/handle/2021.sw.korea/71413?mode=full), [guide site](https://humanoid.guide/humanoid-robot-joint-brakes/), 2024 abstract | Abstracts and one table row |
| [NASA fail-safe brake note](https://www.techbriefs.com/component/content/article/29344-msc23067) | A design for 0.68 N·m. Only a model magnet was tested, so not used above |
| [Hip device with solenoid ratchet](https://arxiv.org/pdf/2304.12649) | Locks when powered, 40 teeth, no holding torque. Not used above |
| Forum threads and Hackaday pages in findings 5 and 14 | The pages, through a reading tool |

**Could not open**

- [University of Minnesota thesis, 2023](https://conservancy.umn.edu/items/1610e7b2-6653-4447-9210-b38cd5e22a17), which compares ratchet, wrap-spring and particle brakes at 50 N·m. The site refused access. Search extracts say that ratchets hold about ten times more per weight, and that the author still chose a particle brake with a gear.
- The 2018 latch paper at the publisher (refused), and the full 2024 paper (not tried beyond its abstract).
- The 2014 running-knee design paper (no answer) and the 2012 thesis behind it, which has a chapter on failures (refused, then not found).
- Two Chalmers theses on an elbow joint with a bicycle brake (too large, or refused).
- IFA report 2/2017 on safety controls (too large), and a draft of ISO 13849-2 (login). Its rules for "well-tried" springs and brakes stay **unverified** here.
