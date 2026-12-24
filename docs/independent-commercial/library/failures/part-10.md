# Battery, connectors and cables: our list breaks wires cleanly, real ones flicker, heat up and take the whole robot with them

Written 2026-12-23. Reading and hand arithmetic only. Nothing was run, built or measured. Robot and joint numbers are our simulation or estimates unless a line says otherwise.

## Verdict

- **The 97 faults cover the clean breaks:** battery gone, voltage step, short on a branch, one drive's supply wire cut, single signal wires cut.
- **They miss how these parts usually fail.** A contact flickers, or its resistance creeps up, or several wires go together. No supply or wire fault in the list comes and goes. The only timed one is neighbours braking for 150 ms.
- **"Battery lost" is too kind.** In our model the stop board and the brake coil keep their power when the battery goes. On the robot both are fed from that battery.
- **Worst gap: a loose power plug.** By hand, an opening of about 1.6 ms at 300 W is enough for the plug to trip the branch switch when it closes again. Healthy joints on that branch then lose power too.
- **Cheapest improvement:** compare the voltage each drive reports with the voltage at the board, under load. That shows a bad contact before it opens. The rule exists on paper only, and for one direction.

## Terms

- **Contact resistance:** the resistance where two metal parts touch.
- **Fretting:** tiny rubbing in a mated plug that wears the contact and raises its resistance.
- **BMS:** the electronics in a pack that watch the cells and disconnect them.
- **Sag:** the voltage drop of a battery or wire while current flows.
- **Branch, clamp, health wire, stop wire:** as in [ROBOTSTOP](../../topics/ROBOTSTOP.md) and [STOPBOARD](../../topics/STOPBOARD.md).

## How this part fails

"Seen today" is the middle / worst time over 16 simulated machines, from [level1-confirmation](../../../../independent/commercial/joint/cases/results/level1-confirmation.md). "By hand" means no run exists.

| Failure | How it starts | Who notices today, how fast | What happens next | In the 97? |
|---|---|---|---|---|
| Pack drops out for good | Latch not home, worn latch, BMS opens, contactor coil wire | Watcher, 27 / 331 ms | One joint: 16 of 16 stopped, worst hand travel 312 mm beyond a healthy stop. Robot: every brake closes | **Partly:** "battery lost". Board and brake stay powered in the model |
| Pack drops out and returns | Loose latch, or a BMS that recovers by itself | Nobody checks for a return | Drives restart without their turn count. The run latch should keep brakes closed | **No** |
| Power plug flickers | Cable pull, vibration, worn or off-brand plug | By hand: branch switch, when the plug recloses | Whole branch cut, or a damaged drive | **No** |
| Contact resistance creeps up | Fretting, bad crimp or solder, fewer pins touching | Nobody | Plug overheats. Weak joint at peak load, overvoltage while braking | **No** |
| Weak cell group | Age, cold, a broken cell link | Nobody, until the BMS opens | Whole pack gone at the hardest moment | **No.** "Battery sags" is a fixed step |
| Pack voltage steps down | Large load | Watcher, 0.4 / 0.5 ms, in 8 of 16. No effect in the other 8 | Stops within 2.1 mm | Yes, 12 to 28 V |
| Drive's plus wire breaks | Bending, solder | Health timer, 106 / 364 ms | 14 of 16 stopped, worst 244 mm | Yes |
| Drive's minus wire breaks | Same | By hand: health timer, under about 10 ms | Current looks for a way home through signal grounds | **No** |
| Short on a branch | Chafed cable, pinched in a joint | Watcher or branch board, 2.3 / 20 ms | 16 of 16 stopped, worst 19 mm | Yes, 0.02 to 0.5 Ω |
| Short before the branch switch | Chafed pack lead, crash | Nobody. No main fuse is drawn | All drives die, wires burn | **No** |
| One signal wire breaks | Bending, crimp, tugged plug | Health timer 0.2 ms, silent drive 9.5 ms, reset lead only at the next start | Stopped, or no effect until needed | Yes, one at a time |
| A cable with several wires breaks | Cable wears at a joint, or snags | By hand: health timer, 0.2 ms | Drive lets go before the brake grips | **No** |
| Battery wire touches a signal wire | Shared cable, chafing | Paper study only | Assumed to kill the drive while it pushes. Only the supply cut ends it | Close: "frozen at full voltage, watchdog dead, reset lead broken" |
| Battery refuses braking energy | Full, cold or hot pack | Nobody needs to | No effect alone. With a dead clamp, 13 of 16 stopped | Yes |
| A cell burns | Overcharge, damage, defect | Nobody. No cell data reaches the robot | Smoke, then fire. See [fire](../battery/fire.md) | **No** |
| Plug joined live, or plus and minus swapped | A person | Nobody | Drive damaged before the first move. No reverse protection | **No.** Belongs in the assembly checklist |

A message bus that dies for a whole limb is in [part 11](part-11.md) and [RECOVER](../../topics/RECOVER.md). A broken motor wire is in [part 1](part-01.md) and [part 6](part-06.md).

## What others have seen

**1. Batteries work loose in motion, even after a check.**
- Three UK accident reports on small drones describe it. One pilot had checked that the battery was secure.
- Warning signs: lights flickered three times before one fell. In another, battery voltage fluctuated for the last 4 s, and the pilot got no warning. A half-latched battery still powered that model up without a warning.
- Sources: AAIB reports on the [Yuneec H520](https://assets.publishing.service.gov.uk/media/5f3cf8b4e90e0732e5efe3ab/Yuneec_H520__reg_na__09-20.pdf), [DJI Mavic 2](https://assets.publishing.service.gov.uk/media/6464dcb90b72d3000c34467a/DJI_Mavic_2_Enterprise_n-a_06-23.pdf) and [DJI M210](https://assets.publishing.service.gov.uk/media/623c504ee90e0779a18d3fc0/DJI_Matrice_M210_V1_n-a_05-22.pdf) (one of its two batteries).
- Type: official investigations. Loosening is the probable cause, not proven. Confidence: high that it happens, none on the rate. Affects: `cases/faults.py`, [STOPBOARD](../../topics/STOPBOARD.md).

**2. One bad pin overloads the others until all fail.**
- A 7.5 kg drone lost all power 13 min 27 s into a flight, with 75% charge left. Twelve connector pins had collapsed from heat.
- Voltage and current fluctuated rapidly in the last minute. Batteries from the two earlier flights already showed scorching.
- Source: [AAIB, Sky Mantis](https://assets.publishing.service.gov.uk/media/63905c528fa8f569fa5f6ea6/Evolve_Dynamics_Sky_Mantis_reg_n-a_01-23.pdf), aircraft examination. Type: official investigation. Confidence: high. **It means a robot could see this coming.** Affects: a new rule in [STOPBOARD](../../topics/STOPBOARD.md).

**3. Fretting can ruin a contact in minutes of shaking.**
- Unlubricated gold-plated miniature contacts first passed 0.5 Ω after 2,341 to 45,238 rubs of 50 µm at 30 Hz. By hand that is 78 s to 25 min. Later they passed 100,000 Ω.
- Source: [Sandia report](https://www.osti.gov/servlets/purl/13968), abstract, experiment section and table 1. Type: measured.
- Confidence: high for those connectors, low for ours. They are tiny signal contacts. The authors warn that field failures need not follow, and 66 of them survived a missile flight.
- Affects: health, stop and reset plugs in [FAULTWIRE](../../topics/FAULTWIRE.md).

**4. The drive maker warns about exactly this plug.**
- The XT30 is not rated for significant mechanical force. A flickering contact causes voltage spikes that destroy parts. For more than three drives the maker advises spliced power, not a chain.
- Source: `independent/commercial/vendor/moteus/docs/guides/electrical-setup.md`, sections "Power Connectorization" and "Long daisy chains". Type: maker's advice, no failure counts.
- A builder of a legged robot with these drives saw the plugs [work loose](https://lupusorina.github.io/blog/2024/connectors) from leg motion. Type: user report. Confidence: medium.
- Affects: [PACKAGE](../../topics/PACKAGE.md), [ROBOTSTOP](../../topics/ROBOTSTOP.md), which suggests a shared cable with a switch at each drive.

**5. Hard moves pull the voltage far down.**
- A jumping robot with a 58.8 V pack sagged by up to 20 V at 4.5 kW for about 0.25 s. Its makers raised the BMS limit from 4,640 W for 23 ms to 7,356 W for 80 ms.
- Source: [arXiv 2602.22118](https://arxiv.org/html/2602.22118), "Electronics". Type: measured by the authors, read through a page summary. Confidence: medium.
- On a small humanoid with six leg motors in a chain, the last one saw up to 4 V less than the first. Source: [arXiv 1910.11744](https://arxiv.org/pdf/1910.11744), section 3.2. Type: measured. Confidence: high.
- Affects: [LATEST](../../topics/LATEST.md), battery budget.

**6. A BMS can cut off in 10 to 160 ms, and may come back alone.**
- TI's example: a cell under 2.5 V for 20 ms, or 68 A for 10 ms, 56 A for 80 ms, 28 A for 160 ms. The example recovers autonomously.
- Source: BQ76952 data sheet SLUSE13B, table 16-1. Type: maker's example for a 20 A pack, not a pack we chose. Confidence: high for the numbers.
- One open humanoid states a [50 A limit](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/mechanical.md) for its pack. The same page calls the wiring the robot's least reliable part.
- For scale: one of our heavy branches peaks at 77 A. The whole robot stays under 358 A ([fuses](../battery/fuses.md)).
- Affects: battery specification in [REPORT](../battery/REPORT.md).

**No published failure rate fits a robot like ours.** We found no count of connector or pack failures per hour. An older project file holds a split of connector failures, 61% open, 23% intermittent, 16% short (`studies/faulttree/params.py:39`). It came from a search summary, so treat it as unverified.

## What our model leaves out

Code reading, confidence high:

- **The brake coil has no supply.** The brake sees only an on/off order (`joint/core.py:73`).
- **The board's 24 V is a constant** (`joint/outside/boards.py`, `rail_24_V=24.`).
- **"Battery sags" sets a new fixed voltage** (`joint/cases/play.py`, class `Supply`). It does not depend on load.
- **A drive's supply wire has no inductance** (`joint/outside/supply.py`, header). So the model cannot show the spikes that kill drives.
- **The rule for a drive that reports 2.5 V more than the board** is marked "not simulated on a joint" in [STOPBOARD](../../topics/STOPBOARD.md).

## The missing failures, ranked

Harm and likelihood are our judgement, 1 to 5. They only set the order.

| Rank | Failure | Harm | Likelihood | Product |
|---:|---|---:|---:|---:|
| 1 | Power plug flickers | 4 | 4 | 16 |
| 2 | Whole pack drops out, brake supply too, perhaps returns | 4 | 3 | 12 |
| 3 | Weak cell group makes the BMS open under load | 4 | 3 | 12 |
| 4 | Contact resistance creeps up | 3 | 4 | 12 |
| 5 | Several wires of one cable break | 3 | 3 | 9 |
| 6 | Drive's minus wire breaks | 4 | 2 | 8 |
| 7 | Short before the branch switch | 5 | 1 | 5 |
| 8 | A cell burns | 5 | 1 | 5 |

Numbers used below: heavy joint inertia 0.18 + 5.69×10⁻⁴ × 15² = 0.308 kg·m². Load 17.3 N·m, friction about 2.7. A free arm then speeds up at 14.6 / 0.308 = 47 rad/s². The 4 N·m brake gives 60 N·m at the joint and slows it at (60 + 2.7 − 17.3) / 0.308 = 147 rad/s².

### 1. Power plug flickers

- **Question:** which openings trip the branch switch or stop the drive?
- **Why:** it is the most likely fault here, and one bad plug can take healthy joints down.
- **Fault:** the drive's supply wire opens for 0.1, 0.3, 1, 3 and 10 ms, then closes for 5 to 50 ms, 1 to 20 times. Strike at rest, at 300 W and at 956 W. Do the same at the pack plug.
- **By hand, falling voltage:** V² = 37.8² − 2 P t / C, with C = 1.2 mF. At 300 W, 1.6 ms brings it to 25.1 V. At 956 W, 0.5 ms does.
- **By hand, reclosing:** the neighbour's equal capacitor shares first, so half the gap is left for the battery. With 2 µH, 20 mΩ and 2.4 mF the peak is about 22 A per volt of that half. A gap of 12.7 V gives 22 × 6.35 = 140 A, the lowest trip of the switch.
- **Expected:** under 0.3 ms no effect. Above about 1.6 ms at 300 W, or 0.5 ms at 956 W, the branch switch trips. At rest, 12 W, even 10 ms costs only 2.8 V.
- **Would change our minds:** no trip at 3 ms and 300 W, or a trip at rest.
- **Limit:** without wire inductance the run cannot show damaging spikes. Add about 1 µH first.
- **Load:** light. **Priority:** first.

### 2. The whole pack drops out, and the brake supply with it

- **Question:** does the brake still close fast when its own supply is dying?
- **Why:** the brake needs 24 to 32 ms when both coil switches open, but 90 to 108 ms when the current dies slowly.
- **Fault:** "battery lost" on every branch at once. Feed the 24 V rail and the board from the same capacitors. Let the power watcher act at 20, 24 and 28 V, or never. Return the battery after 0.05, 0.5, 2 s, or never.
- **By hand, time left:** two drives hold ½ × 2.4 mF × (37.8² − 10²) = 1.6 J. Lifting at about 60 W, that lasts 27 ms. A joint moving down feeds itself for longer. Both fit the simulated 27 / 331 ms.
- **By hand, distance from rest:** gripping 32 ms after the drive lets go gives 9.7 + 3.1 = 13 mm at the hand. Gripping after 108 ms gives 111 + 36 = 147 mm.
- **Expected for the robot:** as "everything brakes at once" in ROBOTSTOP: 45 of 76 fell while stepping, 0 of 80 standing. The robot computer may be dead too, so no foot can be put down.
- **Expected on return:** 0 mm. The run latch stays open until a person restarts it.
- **Would change our minds:** over 25 mm with the power watcher working, or any motion on return.
- **Load:** light for one joint, heavy for the robot. **Priority:** first.

### 3. A weak cell group makes the BMS open under load

- **Question:** can the robot see it coming?
- **Fault:** pack rest voltage 27 to 32.4 V, resistance 20 to 90 mΩ, one group with 2 to 4 times the resistance of the others. When that group stays under 2.5 V for 20 ms, all branches lose the battery.
- **By hand:** four P42A cells side by side give 16 / 4 = 4 mΩ. With two of them disconnected, 8 mΩ. At 3.2 V rest the weak group reaches 2.5 V at 0.7 / 0.008 = 88 A. A good group allows 175 A.
- **Expected:** at 88 A the pack still shows 28.8 − 88 × 0.040 = 25.3 V. That is above the 24.8 V our design accepts as empty. So **pack voltage alone gives no warning**. After 20 ms it becomes failure 2.
- **Would change our minds:** real peaks too short for the 20 ms delay. Then only the current limits matter.
- **Method first:** use the whole-robot current card in [fuses](../battery/fuses.md).
- **Load:** light. **Priority:** high, before writing the battery specification.

### 4. Contact resistance creeps up

- **Question:** at what resistance does somebody notice, and is the plug already too hot?
- **Fault:** add 0.02, 0.05, 0.1, 0.2 and 0.5 Ω to one drive's supply wire, stepped or rising over the job. The model has this value already: `lead_ohm`, now 0.01 Ω.
- **By hand, heat:** at 956 W and 0.1 Ω the current is 27 A and the contact burns 27² × 0.1 = 74 W. Holding still at about 0.5 A it burns 0.02 W. So it hides until the arm works hard. An XT90PW allows 1.2 mΩ when new (maker's sheet, p. 1).
- **By hand, driving:** a wire passes at most V² / 4R. For 956 W that needs under 0.37 Ω with a full pack, and under 0.18 Ω at 26.1 V.
- **By hand, braking:** at 650 W the drive reaches its own 47.8 V limit when R = (47.8 − 40.8) / 13.6 = 0.5 Ω, with the branch held at 40.8 V. **The clamp cannot help, because it sits on the other side of the bad contact.**
- **Expected:** nobody notices up to 0.1 Ω. At 0.5 Ω the drive faults and lets go in a hard stop, then the health timer closes the brake.
- **Better rule to try:** (board voltage − drive voltage) / current. At 25 A, 20 mΩ shows as 0.5 V. Our board's own error is about 0.1 V. The drive's error is unverified.
- **Would change our minds:** the drive's voltage reading is worse than about 0.3 V.
- **Load:** light. **Priority:** high.

### 5. Several wires of one cable break together

- **Question:** do our rules still work when they lose several signals at once?
- **Fault:** existing kinds in one case: supply wire cut, drive silent, health wire broken, stop wire broken, reset lead broken. Also the signal wires without the supply wire. No new code is needed.
- **By hand:** the stop wire makes the drive let go within 0.14 ms. The health timer closes the brake after 0.2 ms. It grips by 32 ms.
- **Expected:** from rest, 13 mm at the hand. Moving down at 4.7 rad/s: free for 32 ms (0.174 rad), then braked from 6.2 rad/s (0.131 rad). That is 0.305 rad or 122 mm, against 65 mm for a planned stop.
- **Would change our minds:** any machine not stopped, or more than 80 mm beyond a planned stop.
- **Lesson to test:** the stop wire should not share a cable with the wires that report its loss.
- **Load:** light. **Priority:** high, because it is nearly free.

### 6. A drive's minus wire breaks

- **Question:** where does the current go, and does the reset still work?
- **Why:** the drive is still tied to the board by thin signal grounds.
- **Fault, version A:** the return path becomes the 10 Ω in the debug lead's ground. Shift the health, stop and reset levels by current × 10 Ω.
- **By hand, A:** 12 W is 0.32 A, so the drive's ground rises 3.2 V. Above about 1.9 V the health wire never looks low, its pulses vanish and the brake closes. The drive's capacitor delays that by 1.2 mF × 1.9 V / 0.32 A = 7 ms at rest, and about 0.3 ms at 300 W.
- **Danger in A:** when the drive brakes, the current reverses. Above 0.98 V / 10 Ω = 0.1 A the reset is no longer sure ([STOPBOARD](../../topics/STOPBOARD.md)).
- **Fault, version B:** the bus cable also carries a ground of 0.1 to 0.2 Ω. By hand, 300 W is 8 A and burns 8² × 0.15 = 10 W in a thin wire. **The joint works on and nobody notices.** For scale, JST GH contacts are rated 1.0 A (maker's sheet, p. 1). Whether our bus cable has such a wire is not decided.
- **Expected:** A stops like "health wire broken", within a few millimetres. B is missed on 16 of 16 machines.
- **Would change our minds:** pulses that go on in A.
- **Load:** light, some new code. **Priority:** medium.

### 7. A short before the branch switch

- **Fault:** 5, 20 and 50 mΩ across the pack side, for the whole robot.
- **By hand:** with 45 mΩ in the loop, 840 A and 32 kW of heat. The drives' capacitors empty backwards through their switches in about 0.1 ms (30 mΩ × 2.4 mF = 72 µs).
- **Expected:** every joint behaves as in failure 2. The branch switches cannot help. If the short sits before the contactor, nothing in today's drawing ends it.
- **Would change our minds:** nothing in simulation. **Add the main fuse** at the pack terminal, as [fuses](../battery/fuses.md) already says.
- **Load:** light. **Priority:** low as a run, high as a drawing change. Never test it on hardware ourselves.

### 8. A cell burns

- **Fault:** a warning at time zero, then "battery lost" everywhere after 10 s. Ten seconds is the short end in [fire](../battery/fire.md).
- **By hand:** the crouch in ROBOTSTOP takes 2 s, so there is time to get low if the robot gets the warning at all.
- **Expected:** healthy robots get down. With no cell temperature or voltage reaching the robot, there is no warning, and it is failure 2 with a fire.
- **Would change our minds:** a chosen pack that reports nothing. Then do not use it.
- **People leave the room. Nobody walks the robot to safety.**
- **Load:** heavy. **Priority:** low as a run. Make cell data part of the battery specification now.

## What to change on paper now

1. **Hold every power plug by its cable clamp,** so that no force reaches the contacts.
2. **Give the pack a latch that reports "closed",** and refuse to start without it. A half-latched pack can power up normally.
3. **Log each drive's voltage against the board's.** Warn on fluctuation. In finding 2 there was a minute to react, in finding 1 only 4 s.
4. **Put the power watcher's trip voltage in the limits table.** STOPBOARD names the part but gives no voltage.
5. **Keep the stop wire apart from the health and bus wires.**
6. **Look for scorched or loose contacts** before each session.

## What this does not cover

- **No failure rates.** The ranking is judgement.
- **Damage by voltage spikes** is not calculated, because the wire inductance is unknown.
- **Water, salt and cold plugs** were not studied.
- **Not opened:** the full thesis on how mobile robots fail in the field (refused), Southampton's work on contact flicker (refused), MIT's thesis on packs for legged robots (refused), a robotics league's wiring checklist (timed out), a cable maker's bending tests (page gone). So how many bends our cables survive stays unknown.
