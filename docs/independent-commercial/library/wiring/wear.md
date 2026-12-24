# Wires and plugs that wear out: which fail silent, which fail dangerous

> **Later checks changed some proposals on this page.** Where they differ, [SECOND](SECOND.md) and [REPORT](REPORT.md) win. Alloy wire fell as a rule. The stored reset-lead value may warn but never stop.

*2026-12-23. Reading and hand arithmetic only. Nothing was run, built or measured by us. Joint figures are our simulation or hand sums.*

## Answer

**On paper, no single clean break in our joint wiring leaves the motor pushing with nobody able to stop it.** The [stop board study](../../topics/STOPBOARD.md) already shows that. Wear adds three problems it does not cover.

1. **The reset lead can be worn out and still look healthy.** The board checks the lead's voltage. By hand, a contact of about 11 to 43 kΩ passes that check, but a reset is no longer guaranteed (finding 1). This needs a very bad contact, but the fix costs only software.
2. **The stop wire is "safe" and still drops the load.** One opening of about 0.07 to 0.17 ms makes an x1 let go, and the brake grips 24 to 32 ms later. In a shaken-plug test by others, 3 of 8 openings lasted 0.6 to 1.3 ms (findings 2 and 10).
3. **The message-plug contact that moteus lists is not the best one for a shaking joint.** JST, which makes it, says it resists vibration less than the standard contact (finding 3). How much less is unpublished.

**How often this happens is unknown.** We found no published failure rate per hour for small crimp plugs in robot joints. One humanoid maker removed moving cables from the forearm after a factory trial, but does not say they failed (finding 11).

## Terms

- **Crimp contact:** a metal sleeve squeezed onto a wire, then pushed into a plastic plug.
- **Latch:** a plastic hook that must be pressed to unplug.
- **Fretting:** tiny rubbing in a mated plug. It makes insulating dust and raises resistance.
- **Flicker:** a contact that opens for a moment and closes again.
- **Strain relief:** holding the cable so that its movement never reaches the plug.
- **Torsion:** twisting along the cable's length, in degrees per metre.

## Every wire: silent, safe or dangerous

"Break" and "when noticed" come from [STOPBOARD](../../topics/STOPBOARD.md). The flicker column is ours, by hand, from times in our pages.

| Wire | Plug on the x1 | Clean break | Flicker that matters | Class |
|---|---|---|---|---|
| Reset lead | 6-pin, 1.5 mm, no latch listed | No effect until needed. Board sees 0 V | None while running. During a held reset, about 3 ms | **Silent if only partly worn** |
| Ground of that lead | Same | Never noticed. Harmless alone | None known | **Silent** |
| Drive 3.3 V lead | Same | Seen at once | Not worked out | Safe, false stop |
| Stop wire | 8-pin JST GH, latched | Motor lets go at once, before the brake grips | About 0.07 to 0.17 ms | **Safe for a runaway, drops the load** |
| Stop wire touching ground | Same | Reads "run" for ever. Found at next start | – | **Silent.** Reset lead still works |
| Health wire | Same | Brake closes at once, drive still holds | About 0.2 ms | Safe, false stop |
| Output angle signal | Not chosen | Noticed in 3 ms. Weaker stop | About 3 ms | Safe, false stop |
| Message wires (CAN) | 3-pin JST PH, no latch listed | Stop | Lost messages | One wire open may still half work: **can be silent** (finding 9) |
| Brake wires | Not chosen | Brake closes | Brake may drag afterwards | Safe. A drag is not worked out |
| Drive plus | XT30, no latch listed | Drive dies, brake closes | About 1.6 ms at 300 W ([part 10](../failures/part-10.md)) | Safe on a break, **damaging on flicker** |
| Drive minus | Same | Current looks for a thin way home | – | **Dangerous for the drive.** See [grounds](grounds.md) |
| Any signal wire rubbed onto battery plus | Shared cable | Assumed to kill the drive while it pushes | – | **Dangerous.** Only the supply cut ends it |

**Takeaway:** breaks are mostly safe. The dangerous cases are rubbed-through insulation, a flickering power plug, and a worn safety wire that nobody tests.

## What it would change in our design

| Change | Why | Cost |
|---|---|---|
| Store each reset lead's voltage share at every start. Warn if it moves by more than 1.5 points, about 6 kΩ | Finding 1 | Software. Drift with temperature is unknown |
| Keep the real reset test at every start | It is the only check that proves the whole lead | None, already planned |
| Order CAN cables with the standard contact SPH-002T-P0.5S, not the "L" type. Ask JST about gold plating | Finding 3 | Stiffer to plug. The ready-made cables may not suit |
| Clamp every cable to the drive's own mounting, a few centimetres from the plug, with slack on the plug side | Findings 5, 7 and 12 | One printed clamp per drive |
| Hold the debug plug down with a bracket. It has no latch we can point to | Finding 4 | One small part |
| Do not run a JST-crimped wire through a joint. Use robot cable, with a fixed junction on each side | Finding 8 | Two more contacts per wire |
| Bend the cable in a loop round the joint. Do not twist a short length | Finding 8 | Space |
| Keep the stop wire and battery wires out of the same moving cable | Table above | A second cable |
| Count flickers per wire and log the joint angle at each one | A fault that returns at one angle points to the cable | Software |

**Not recommended yet:** making the stop wire slower, so that it ignores flicker. A filter of 1 ms would forgive short openings, but delays a real stop by 1 ms. Openings up to 1.3 ms have been measured on another plug, so 1 ms might not be enough. Decide after card B.

**Against our current advice:** a bought drive forces its plugs on us. An own board could put reset, stop and health on one latched plug and make an open reset wire mean "stop". SOLO drives already do that ([open drives](../open/drives.md)). It is a real but modest advantage, because a clamp and a start test cover most of it.

## Findings

**1. A worn reset lead can pass the board's check and still fail to reset.**
- **Value:** hidden between about 10.6 and 42.6 kΩ of contact resistance, if the drive's internal pull-up is 25 kΩ. Between about 17 and 28 kΩ if it is 40 kΩ. No hidden range above about 47 kΩ.
- **By hand, can it reset?** The pin must fall below 0.3 of the supply. So R ≤ 0.3/0.7 × pull-up: 10.7 kΩ at 25 kΩ, 17.1 kΩ at 40 kΩ. The board's own 100 Ω is part of R.
- **By hand, does it look healthy?** The board reads 330/(330 + pull-up + R), all in kΩ. It accepts 0.83 to 0.955. At 25 + 10.7 kΩ it reads 0.90. The reading only falls to 0.83 when pull-up + R = 67.6 kΩ, so R = 42.6 kΩ or 27.6 kΩ.
- **In proportion:** a contact of 100 Ω is harmless here. The pin still falls in about 1.2 × 200 Ω × 0.1 µF = 24 µs. Only a nearly open contact hides.
- **Can contacts get that bad?** Yes in one test: worn gold miniature contacts passed 100 kΩ ([part 10, finding 3](../failures/part-10.md)). Whether one stays at 10 to 40 kΩ is unknown.
- **Better limit:** at 25 kΩ, 3.9 kΩ of wear moves the share from 0.930 to 0.919. A stored start value would show that well before the danger.
- **Source:** `studies/stopspec/circuits.py:62-66` and `limits.py:45-46` for the check; STOPBOARD wire table for the levels.
- **Type:** code reading and estimate. **Confidence:** high for the sums, low for how likely it is. **Affects:** [STOPBOARD](../../topics/STOPBOARD.md), [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md).

**2. The stop wire turns a tiny flicker into a dropped load.**
- **Value:** the x1 can let go after about 0.067 ms and stays off. Our firmware runs gave 0.14 ms at most; by hand it can reach about 0.17 ms on a busy bus. The brake needs 24 to 32 ms. In 16 simulated machines the hand moved up to 14 mm further than in a healthy stop.
- **By contrast:** a broken health wire closes the brake while the drive still holds.
- **Source:** [FAULTWIRE](../../topics/FAULTWIRE.md) lines 47 and 70, [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) line 134.
- **Type:** our simulation and executed firmware. **Confidence:** medium. A flicker was never run, only a lasting break. **Affects:** FAULTWIRE, [ROBOTSTOP](../../topics/ROBOTSTOP.md): on a standing leg a sudden release matters more than 14 mm on an arm.

**3. The drive maker lists the CAN contact that resists vibration less.**
- **Value:** moteus lists contact SPH-002T-P0.5L for its 3-pin JST PH plug. JST notes that this low-force type "would be less resistant to the vibration". The standard type is SPH-002T-P0.5S. Both are tin plated; JST offers gold on request.
- **Source:** [JST PH sheet](https://cdn.sparkfun.com/assets/0/e/f/7/2/ePH.pdf), page 2, notes 1 and 2. moteus `docs/reference/pinouts.md:42`.
- **Type:** maker's specification. **Confidence:** high that both say so. How much worse it is: unpublished. The type used in the maker's ready-made cables is unverified. **Affects:** cable orders, [FALSESTOP](../../topics/FALSESTOP.md).

**4. Of the small plugs on the x1, only the GH type claims a latch.**
- **Value:** the GH sheet lists a "secure lock mechanism", 1.0 A with 26 AWG, 30 mΩ new and 50 mΩ after tests. The PH sheet lists no lock: 2 A with 24 AWG, 10 and 20 mΩ. The sheet we could read for the debug plug's family lists a lock between contact and housing only, 0.7 A with 28 AWG, 20 and 30 mΩ.
- **Which plug is where:** x1 board files: GH for AUX1 and AUX2, PH for CAN, S6B-ZR-SM4A for debug, XT30PW-M for power.
- **Source:** JST GH and PH sheets, page 1. JST ZM sheet, page 1, covers the matching ZH and ZR plugs. `vendor/moteus/hw/x1/`.
- **Type:** maker's specification and design file. **Confidence:** high for GH and PH. Medium for debug: we did not read the ZR header's own sheet, and "not listed" is not proof. No sheet gives a pull-out force or a vibration result. **Affects:** STOPBOARD (reset lead), [RESETSTOP](../../topics/RESETSTOP.md).

**5. Tin contacts can wear out within minutes of tiny motion.**
- **Value:** tin on tin, 0.5 N, 0.1 A, 22 °C. Resistance first passed 0.1 Ω after about 440, 290 and 140 s at 3, 10 and 20 Hz with ±5 µm of motion. With ±25 µm: about 1,030, 880 and 440 s. Read off a bar chart. By hand that is 1,300 to 8,900 rubs.
- **Then:** resistance jumped between under 1 Ω and the chart's top, 100 Ω, often within the same test.
- **Surprise:** the smaller motion failed sooner.
- **Source:** [Park and others, 2006](https://eprints.nmlindia.org/338/1/Effect_of_fretting_amplitude_and_frequency_-_SCT_paper.pdf), table 1, figures 2 to 4.
- **Type:** measured. **Confidence:** high for that rig, low for our plugs. It was one bare contact forced to slide. A clamped cable may not slide at all.
- **What it means for us:** 100 Ω barely changes the reset or stop wires. The health wire is closer to its limit. By hand, a pulse at the c1's rate arrives at 2.18 V and needs 1.92 V, so about 150 Ω of contact stops it. At a 3.3 V supply it needs 2.08 V, so 54 Ω is enough. (Corrected.) **Affects:** STOPBOARD (health wire), FALSESTOP.

**6. A learning robot lost messages because a power plug shook loose for moments.**
- **Value:** each message dropout matched a short dip in supply voltage. Wiring past the round power plug removed the dips. The authors only suspect vibration as the cause.
- **Source:** [The Open Ant](https://arxiv.org/pdf/2607.18488), section 10.2, figure 10.
- **Type:** measured with an oscilloscope. **Confidence:** high for that robot. No duration or count is given in the text. **Lesson:** a "bus fault" can be a power plug. Log both together. **Affects:** [FALSESTOP](../../topics/FALSESTOP.md), [part 10](../failures/part-10.md).

**7. XT30 power plugs loosen, and the sources disagree about their life.**
- **Reports:** a builder of a two-legged robot with these drives traced looseness to leg motion without strain relief, and saw drive fault 33 ([note](https://lupusorina.github.io/blog/2024/connectors/)). Two school-robotics guides say XT30 pins compress with time and lose contact ([wiring guide](https://ftc-docs.firstinspires.org/robot_building/wiring_guide/wiring-guide.html), [Game Manual 0](https://gm0-es.readthedocs.io/es/latest/_sources/docs/power-and-electronics/connectors-and-wires.rst.txt)). They describe the same control hub, so count them once.
- **Life:** an importer's manual for the XT30U says **100** matings and at most 20 A with 16 AWG wire. moteus says genuine ones last **1,000** insertions.
- **For scale:** 956 W at 37.8 V is 25 A for one heavy drive, above 20 A. That is a short peak in our estimates, not a steady load.
- **Source:** [importer's manual](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf), section 1.2; moteus `docs/guides/electrical-setup.md`, "Power Connectorization".
- **Type:** user reports and vendor claims. **Confidence:** medium that they loosen, low on either life figure. The board's own XT30PW may differ. **Affects:** [PACKAGE](../../topics/PACKAGE.md).

**8. Robot cable survives millions of joint movements, but it does not fit our plugs.**
- **Value:** igus guarantees its CFROBOT9 cable for 5 million twists at ±180°/m, 7.5 million at ±120°/m and 10 million at ±60°/m, from −15 to +70 °C. Bend radius when moving: at least 8 outside diameters, or 10 when also twisted. In a lab test, a different cable (CFROBOT7, 10.4 mm) was intact after 12.75 million twists of ±180°/m.
- **By hand, our need:** one movement every 2 s for 500 h is 0.9 million. A leg stepping once a second makes 1.8 million.
- **By hand, twisting:** a joint turning ±90° needs 0.5 m of free cable to stay at ±180°/m. With 0.15 m it is ±600°/m, over three times the guarantee.
- **The catch:** its thinnest cores are 0.25 mm², and JST GH takes 26 AWG at most, about 0.13 mm². So the joint cable and the plug wire must be two different wires. Its smallest listed cable with such thin cores is 10.5 mm thick and needs a bend radius of 84 to 105 mm. That is large for an elbow. A thinner robot cable must be found.
- **Harness life elsewhere:** ABB lists 40,000 h for an IRB 6640 arm harness in normal use and 20,000 h in extreme use ([manual page](https://www.manualslib.com/manual/2072466/Abb-Irb-6640.html?page=122), garbled text, so medium confidence).
- **Workmanship rule:** NASA asks for 10 outside diameters of bend, 3 at least for small harnesses without coaxial cable, and strain relief where wires leave a connector. It covers installed bends, not constant flexing. It also asks a 28 AWG copper crimp to hold 22 N, and 26 AWG 36 N.
- **Source:** [igus CFROBOT9 sheet](https://www.igus.com/ContentData/Products/Downloads/2_EU_Data_sheet_chainflex_CFROBOT9.pdf), page 2 and product table; [igus test 3698](https://www.igus.ca/contentData/wpck/pdf/global/3698_KVH_Entwicklung_CFROBOT7_LD_10fachTorsion.pdf), pages 2 and 5; [NASA-STD-8739.4A](https://nepp.nasa.gov/files/27631/nstd87394a.pdf), 7.2.20, tables 7-1 and 12-1.
- **Type:** maker's guarantee, maker's test, standard. **Confidence:** high for those cables, none for the 28 AWG wire sold for moteus: its bending life is unpublished as far as we found. **Affects:** [PACKAGE](../../topics/PACKAGE.md), [FIRSTJOINT](../../topics/FIRSTJOINT.md).

**9. A bus with one broken wire may go on half working.**
- **Value:** with one of the two CAN wires open, the cut-off node may still understand messages if signal size and timing stay good enough. If one end resistor is lost, only very low data rates may work.
- **Source:** [TI, TCAN10xx bus failure behaviours](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/908/TCAN10xx-Bus-Failure-Behaviors.pdf), rows 1, 2 and 9.
- **Type:** maker's description, no test data. **Confidence:** medium. It does not mention our 5 Mbit/s rate. **Affects:** STOPBOARD, which counts a broken bus wire as "noticed at once". Count message errors per drive and warn on a rise.

**10. Real flickers can last over a millisecond.**
- **Value:** four contacts of one plug, shaken 1 mm at 20 Hz along the plugging direction while pulled 1 mm out. Eight openings above 7 Ω were logged: 0.09, 0.40, 3.4, 7.4, 9.4, 610, 1,230 and 1,300 µs. One contact had none.
- **Against our limits:** three of the eight would trip the stop wire (at most about 170 µs) and the health wire (about 200 µs). None reaches the angle signal's 3 ms or the reset's 3 ms. The two longest are close to the power plug's 1.6 ms.
- **Source:** [Inventions 11(3) 64](https://www.mdpi.com/2411-5134/11/3/64), figure 9 and table 4, read through a page summary.
- **Type:** measured. **Confidence:** medium for the numbers, low for our plugs: a high-speed data connector, set 1 mm out, and the test length is not given. **Affects:** [FAULTWIRE](../../topics/FAULTWIRE.md), [FALSESTOP](../../topics/FALSESTOP.md), which does not count flicker at all.

**11. Moving cables are a suspect on real humanoids, but no failure count is published.**
- **Figure 02:** over 1,250 h at a car plant. The maker calls the forearm its top hardware failure point. The next model drops the wrist's signal board and its moving cables. No count is given, and heat and tight space are named too. Source: [maker's report](https://figure.ai/news/production-at-bmw).
- **Unitree G1:** five of the six joints of one leg fell silent at some power-ups. Unplugging and refitting the hip message plug cured it. The owner found the cable bent tightly over an unprotected metal edge at the hip. Source: [owner's repair note](https://bootoshi.ai/field-notes/how-i-fixed-my-humanoid-robot).
- **Type:** maker's claim without data, and one user report. **Confidence:** medium that it happens, none on the rate.
- **Lesson:** one cable took five joints with it. Its place was where the cable enters the moving part, not mid-span. **Affects:** [ROBOTSTOP](../../topics/ROBOTSTOP.md), [RECOVER](../../topics/RECOVER.md).

**12. Thin copper wire bent sharply breaks after about 20 cycles.**
- **Value:** 28 AWG silver-plated copper, bent ±60° round a 0.79 mm radius with a 0.4 kg pull: 21 cycles with 7 strands, 20 with 19 strands. 22 AWG lasted 141 at a 1.6 mm radius.
- **Source:** [US patent 7,700,872](https://patents.google.com/patent/US7700872B2/en), Table 1 (results) and Table 1.0 (settings), read through a page summary.
- **Type:** measured by the patent's owner, averages of single constructions. **Confidence:** medium. This is far sharper and more loaded than a good joint loop.
- **Lesson:** it is what happens at the back of an unclamped plug that is tugged sideways. More strands did not help there. Stronger alloys lasted 74 to 413 cycles, but a clamp prevents the bend. (Corrected.) **Affects:** wiring of every drive.

**13. Connectors mostly fail open, says a table we could not check.**
- **Value:** open 61%, poor contact or flicker 23%, short 16%.
- **Source:** a search summary of a US Navy page. The page itself refused us, as it did an earlier study.
- **Type:** published estimate, second-hand. **Confidence:** low. If right, about 4 in 10 connector failures are not the clean breaks our fault list plants. **Affects:** `studies/faulttree/params.py:39`.

## Contradictions with our pages

| Where | It says | What we found |
|---|---|---|
| `topics/STOPBOARD.md:204` | The board can see a broken lead while running | True for a clean break. Not for the partly worn range in finding 1 |
| `topics/RESETSTOP.md:128` | A lost lead is silent. Test at every start | Older than STOPBOARD's voltage check. The two pages should be brought into line. `VETO.md:81` has the same gap |
| `topics/STOPBOARD.md`, "Not on the list" | Plugs are left out | Plugs are where wear happens. The 128 breaks do not cover it |
| `topics/STOPBOARD.md`, wire table, bus wire | Broken: noticed at once | One wire of the pair may stay half alive (finding 9) |
| `topics/FAULTWIRE.md:47` | A broken wire therefore stops the motor | Correct, but it should add that a loaded joint drops until the brake grips |
| `failures/part-10.md`, last section | How many bends our cables survive stays unknown | Still true for hook-up wire at normal bends. Sharp bends: about 20 (finding 12). Robot cable has a guarantee (finding 8) |
| moteus `electrical-setup.md` | 1,000 insertions for XT30 | An importer's manual says 100 for the XT30U |

## What remains unknown

- **Any failure rate per hour** for JST GH, PH or ZR plugs in moving joints. We searched for robots, drones, JST vibration specifications and moteus issues.
- **How long flickers last on our plugs.** We have eight measured openings from one other connector (finding 10).
- **Whether a reset contact can rest at 10 to 40 kΩ.**
- **How the internal pull-up drifts with heat.** That sets how tight the new limit can be.
- **What a brake does after its wire flickers.** The 8 V holding level may not lift it again.
- **Which contact type sits in the maker's ready-made CAN cables.**

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. Can a worn reset lead hide?**
- *Question:* at which added resistance does the reset fail, and what does the board read?
- *Why:* finding 1. The supply cut still follows, so this is a weaker stop, not a lost one.
- *Method:* one unloaded drive, no motor. Put 0, 1, 3, 10, 15, 22, 33 and 47 kΩ in the lead. Read the voltage share, order a reset, see whether the drive leaves the bus. Repeat warm.
- *By hand:* reset fails above 10.6 to 23.5 kΩ, for pull-ups of 25 to 55 kΩ. The share at failure is 0.90, 0.85 and 0.81 for 25, 40 and 55 kΩ.
- *Would change our minds:* the share is always below 0.83 before the reset fails. Then today's limit is enough.
- *Load:* hardware, small. The circuit alone can be simulated: light. *Priority:* high.

**B. Flicker on each signal wire**
- *Question:* which opening times stop, drop or confuse the joint?
- *Why:* finding 2. The fault list has no flicker.
- *Method:* in the virtual joint, open the stop, health, angle and bus wires one at a time for 0.05, 0.1, 0.2, 0.5, 1, 3 and 10 ms, 1 to 20 times, at rest and at speed.
- *By hand:* stop wire, x1: no effect at 0.05 ms, may drop from about 0.067 ms, always from about 0.17 ms. Health: brake from about 0.2 ms. Angle: from about 3 ms. Finding 10 suggests 0.6 and 1.3 ms as realistic cases.
- *Would change our minds:* any case where the motor keeps pushing, or a drop of more than 14 mm.
- *Load:* light per case. *Priority:* first.

**C. Shake the real plugs**
- *Question:* do clamped and unclamped plugs differ?
- *Why:* findings 3 to 5.
- *Method:* mated GH, PH (both contact types), debug and XT30 plugs on a small shaker, no motor or battery. Watch 10 mA through each contact and log openings over 10 µs. Half have a clamp 30 mm from the plug.
- *By hand:* if a contact slides as in finding 5, 0.1 Ω comes within 1,300 to 8,900 rubs, or 2 to 7 min at 20 Hz. If the clamp stops the sliding, no change.
- *Would change our minds:* unclamped plugs show no change after 1 million cycles, 14 h at 20 Hz.
- *Load:* hardware. *Priority:* medium.

**D. Bend the joint cable:** already written as [card D in open robots](../open/robots.md). Add two things: include the 28 AWG GH wire as well as robot cable, and raise the goal from 100,000 to 1.8 million bends, 500 h at one a second.

## Sources opened

| Source | What we read |
|---|---|
| JST GH, PH and ZM sheets | Ratings, features, contact notes. The PH copy is on a parts seller's server |
| Park and others 2006 | Abstract, method, table 1, figures 2 to 5 |
| The Open Ant | Section 10.2 and all mentions of cables |
| NASA-STD-8739.4A | 7.2.18 to 7.2.36, tables 7-1, 12-1, 19-1 |
| igus CFROBOT9 sheet, igus test report 3698 | Page 2, product table. All five test pages |
| TI bus failure table | All rows |
| XT30U importer's manual | Sections 1 and 2 |
| Biped builder's note, two school-robotics guides, ABB page, Figure and G1 reports, flicker paper, flex-life patent | Through page summaries, not the full text |
| moteus manual and x1 board files | `pinouts.md`, `electrical-setup.md`, `gate-driver-faults.md`, plug part numbers |
| Our own pages | FALSESTOP, WATCHER (opening part), STOPBOARD, RESETSTOP, parts 1, 8 and 10 |

**Not a data sheet:** `docs/datasheets/library/jst_vh_spec.pdf` is a failed download and can be deleted.

**Could not open:** the US Navy connector page, the 2004 thesis on robot field failures (abstract only), the Southampton flicker papers, a 1967 US report on hook-up wire fatigue, 3M's bending chart, a NASA wire test of 1966 (file too large), a cable maker's bending test (refused), a patent on half-broken robot cables (scanned pictures), JST's own site and the ZR header sheet. None of these is used as evidence, except the Navy figures marked second-hand.
