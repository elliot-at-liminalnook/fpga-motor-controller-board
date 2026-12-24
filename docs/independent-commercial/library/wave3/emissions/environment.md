# Dust, oil, sweat, condensation and heat: what the makers allow, and a limit of use for our robot

**Use the robot indoors, dry and clean, at 5 to 35 °C and 30 to 70 % humidity, and never switch it on while it may be wet.** The brake sets this limit more than the electronics do. Its maker says the torque is lost once oil, grease or water reaches the lining. It also bans outdoor use and warns that a damp brake can seize or freeze shut. A coated circuit board would not lift any of these limits.

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured by this project.*

> **Read the [report](REPORT.md) first.** It holds the corrected wording after three second reviews and a citation audit. This page is the first draft behind it. Changed since: 24 kΩ with 10 nF, not 20 kΩ; the brake should stay ventilated, so only dusty or drive-exhaust air is kept off it; mayr asks for storage below 50 % humidity (p. 22).

## The limit-of-use statement

This is a proposal, not an owner's decision. It can go into the robot's manual as it stands.

> **Indoor use only.** Keep the robot out of rain, spray, wet floors, dusty rooms, workshops with metal chips, and direct sun.
> **Air:** 5 to 35 °C and 30 to 70 % relative humidity, below 2,000 m.
> **After coming in from the cold:** leave it off until every part is within 3 °C of the room. If you cannot measure that, wait overnight.
> **If it got wet:** do not switch it on.
> **If oil or grease reached a brake:** stop using that joint. Replace the brake.
> **After a week or more unused, or after damp storage:** support the arms, then check that every brake opens and holds before normal use.
> **Handling:** clean, dry hands. Do not touch plug contacts or brake surfaces.
> **Cleaning:** power off, dry soft cloth. No liquids. No compressed air near a brake.

**Where each number comes from**

| Limit | Reason | Kind |
|---|---|---|
| 5 °C, lower end | mayr states its torque from 0 °C up and warns of ice around 0 °C. Franka's arm stops at 5 °C | Maker's limits, 5 °C of room |
| 35 °C, upper end | [THERMAL](../../../topics/THERMAL.md) sizes the drive in 40 °C air. This leaves 5 °C | Our choice |
| 30 %, lower end | Kendrion allows its servo brake 30 to 80 %. Dry air also makes more static ([static](static.md)) | Maker's limit, another brake |
| 70 %, upper end | Below the 80 % where one common solder residue turned wet (F6), and equal to the lowest running limit we found (RLS encoder, 70 %) | Measured plus maker's limit; the 10 points are our choice |
| 3 °C of the room | At 70 % humidity, surfaces about 5 to 6 °C colder than the air get wet, by hand | Estimate |
| "A week" | No maker gives a time. They say "longer downtimes" | Our choice |

**It is stricter than some products.** Universal Robots' UR5e sheet lists up to 90 % humidity without condensation. The same sheet prints IP54. Our housing is not drawn yet.

## Words

- **IP code:** two digits for how well a housing keeps things out. The first is for solids, the second for water. IP20 keeps out fingers and no water. IP54 keeps out most dust and splashes.
- **Relative humidity:** how full of water vapour the air is, in percent.
- **Dew point:** the temperature at which that vapour turns to water on a surface.
- **Condensation:** water that forms on anything colder than the dew point.
- **Lining:** the brake's friction material.
- **Fretting:** tiny rubbing movements between two contacts.
- **Conformal coating:** a thin plastic film over a finished circuit board.
- **Flux residue:** what soldering leaves behind on a board.

## What it would change in our design

| # | Change | Why | Cost |
|---:|---|---|---|
| 1 | Put the statement above in the manual and in RECOMMENDATION | F1, F2, F10 | Text |
| 2 | Keep fan air away from the brake. Give the brake its own space, with a wall to the gear and to the drive | A fan moves room dust in, and brake dust out. The lining dust carries hazard code H372 (F3) | A wall in a housing not yet drawn |
| 3 | Do not seal the brake space airtight. Leave a low drain path | mayr's own remedies are moving air, heat, or a drain screw (F2) | A hole |
| 4 | On the stop board, lower the health timer's resistor from 200 kΩ to about 20 kΩ and raise its capacitor to match | A damp film then has to be ten times more conductive to upset it (F7) | Two part values; recheck the pulse length |
| 5 | Clean flux from the stop board. Coat it only after it works, and coat thickly around chip legs | F6 | A cleaning step, harder repair |
| 6 | Do not use a small tin-plated plug for the brake coil unless its contact is held still or greased for contacts | F8 | A better plug |
| 7 | Wear clean gloves for plugs, brakes and magnets | F9, F11 | None |

**None of this calls for a custom drive.** Moisture is an argument about housings, plugs and our own small boards.

## Findings

**F1. The brake is an indoor part for clean, dry air.**
- *Value:* no outdoor use and no direct weather. Enclosed buildings only. In tropical humidity with long downtimes, or in sea air, only after special measures. Oily or heavily contaminated places are listed as prohibited use. The mechanics are IP20: no protection against water. The coil is IP54, which does not help the lining.
- *Source:* mayr ROBA-servostop [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), 23/11/2023, pp. 13 and 19.
- *Type:* maker's specification. *Confidence:* high, read in full text.
- *Affects:* the housing (not drawn), [HOLDARM](../../../topics/HOLDARM.md), RECOMMENDATION.

**F2. Water does two opposite things to a brake: it slips, or it sticks.**
- *Slips:* condensation can cut the torque. The maker names two causes: fast temperature changes, and temperatures around or under freezing.
- *Sticks:* ice can hold the brake shut. High temperature with high humidity can seize the disc to the steel after longer downtimes.
- *Remedies named:* moving air, heating, a drain screw.
- *Source:* B.8981.EN p. 13. Kendrion INTORQ says the same for the BFK458 and asks for ventilation so that the friction parts dry quickly ([BA 14.0168](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), 06/2021, pp. 19 and 59). Kendrion's Servo Slim manual warns of freezing below −5 °C or after long unpowered periods (BA SL 500..A00, 29/06/2023, p. 10).
- *Type:* makers' specifications, two companies. *Confidence:* high that it happens. No maker gives a torque figure for a damp brake.
- *Trap for our start test:* a brake seized by rust or ice **passes** a holding test. Only the "small motion" step of [STOPBOARD](../../../topics/STOPBOARD.md) line 255 finds it. Keep both steps.
- *Affects:* STOPBOARD start test, BENCHDAY.

**F3. The brake makes its own dust, and that dust should not be breathed.**
- *Value:* fine dust can escape from open brakes during run-in and emergency stops. It is classed H372. Cleaning is by suction or a wet towel. Compressed air and brushes are banned. An FFP2 mask is recommended. The maker adds that the lining is not a dangerous product under the EU directive.
- *Source:* B.8981.EN p. 26. *Type:* maker's specification. *Confidence:* high.
- *Our inference:* a fan that blows across an open brake spreads this dust into the room and over the drive. No maker's page we read discusses it.
- *Affects:* [THERMAL](../../../topics/THERMAL.md) and [PACKAGE](../../../topics/PACKAGE.md), which rely on a fan.

**F4. Grease leaving a joint is normal enough that arm makers warn about it.**
- *Value:* Universal Robots states that its joint grease leaks and can also leave as vapour. Franka tells users to stop the machine if grease or oil leaks from the arm.
- *Source:* UR e-Series joint manual 738-379-00, p. 9; Franka Research 3 hardware manual [R02210/1.3/EN](https://franka.de/hubfs/Hardware%20Manual%20Franka%20Research%203_Arm%20v2.1_R02210_1.3_EN.pdf), p. 18.
- *Also:* a FANUC patent gives grease or oil on the friction plate as a cause of falling brake torque. It gives no numbers ([US9021873B2](https://patents.google.com/patent/US9021873B2/en)).
- *Type:* makers' statements and a vendor claim. *Confidence:* high for the leak, medium that ours would leak towards the brake.
- *Meaning:* this strengthens the change already voted in [brakes/SECOND](../../brakes/SECOND.md): no grease path from gear to brake.
- *Our gear:* REV's build guide says only that each cartridge comes assembled and lubricated ([guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly)). We found no IP code for it. The Neugart PLE is IP54 with lifetime grease (2026-05 catalogue).
- *Affects:* the housing.

**F5. Bringing a cold robot into a warm room is the likeliest way to wet it.**
- *Maker's warning:* Franka marks this as a danger of short circuit and electric shock. It says to let the device acclimatise and not to switch on wet devices (R02210/1.3/EN p. 78).
- *By hand,* with the usual dew-point formula. γ = ln(RH) + 17.62 T / (243.12 + T), and dew point = 243.12 γ / (17.62 − γ). For 22 °C and 50 %: γ = −0.693 + 1.462 = 0.769, so 186.98 / 16.851 = **11.1 °C**.

| Room at 22 °C | 30 % | 50 % | 60 % | 80 % |
|---|---:|---:|---:|---:|
| Anything colder than this gets wet | 3.6 °C | 11.1 °C | 13.9 °C | 18.4 °C |

- *Check:* for 40 °C and 85 % the formula gives 37.0 °C. NPL prints 36.8 °C.
- *How long to wait:* a robot from a 5 °C car must pass 11.1 + 3 = 14.1 °C. Time = τ × ln(17 / 7.9) = 0.77 τ. If τ, the warming time constant, is 1 to 3 h, that is 0.8 to 2.3 h, plus drying. We have not measured τ, so "overnight" is the safe instruction.
- *Type:* maker's warning, and our estimate. *Confidence:* high for the dew point, low for the time.
- *Affects:* COMMISSIONING, the manual.

**F6. Dirt decides when a circuit board becomes wet. Clean boards tolerate much more.**
- *Value 1:* in 25 °C air at 80 % humidity, a clean test pattern showed no significant change when cooled by 0.5 to 3 °C. With glutaric acid, a flux residue, currents first rose to the mA level, although the surface was still above the dew point. With adipic acid they stayed at the nA level.
- *Source 1:* Piotrowska and Ambat, [IEEE TCPMT 2020](https://backend.orbit.dtu.dk/ws/files/254203002/piotrowska2020.pdf), section on non-isothermal conditions above the dew point, and conclusion 2.
- *Value 2:* a calculated amplifier error of 2.5 % below 80 % humidity rose to 25 % at 99 %, with 75 µg/cm² of malic acid on one resistor.
- *Source 2:* Joshy et al., [Microelectronics Reliability 93, 2019](https://backend.orbit.dtu.dk/ws/files/200989954/postprint.pdf), section 4. The leakage was measured; the circuit was simulated.
- *Value 3:* with real condensation, failures can come within a few minutes. How completely a coating covers matters more than its material. Failures began at sharp chip legs and part corners.
- *Source 3:* NPL [condensation webinar](https://www.npl.co.uk/getmedia/bc9d22e1-468b-47cd-9985-b2b85ba825f8/20181120-condensation-webinar.pdf), 2018, slides 4, 28, 36 and 37.
- *Type:* measured, by others. *Confidence:* high for the direction, low for our boards. Test patterns are more sensitive than most real circuits.
- *Affects:* STOPBOARD, [ownboards](../../ownboards/).

**F7. On our stop board, the health timer is the spot to protect from moisture.**
- *Why:* it uses 200 kΩ and 1 nF to time 0.23 ms, allowed 0.17 to 0.29 ms (STOPBOARD line 280).
- *Leak across the resistor:* the time shortens. It reaches 0.17 ms when the resistance falls to 200 × 0.17 / 0.23 = 148 kΩ. That needs a leak of 1 / (1/148 − 1/200) = **about 570 kΩ**. Result: a false stop.
- *Leak across the capacitor:* the voltage may never reach the trip level, so the timer **never notices that the pulses stopped**. If the capacitor charges from 0 V, our factor of 1.15 puts the trip level at 1 − e^−1.15 = 68 % of the supply. The leak that prevents this is 200 × 0.68 / 0.32 = **about 430 kΩ**.
- *With 20 kΩ and about 10 nF* both leaks must be ten times stronger: about 57 and 43 kΩ. The chip allows resistors down to 1 kΩ at 3 V and above (TI SN74LVC1G123, section 5.3, PDF p. 5).
- *Is 430 kΩ plausible?* Under a dissolved residue, the DTU pattern fell to roughly 5 to 10 kΩ at its test frequency. That pattern is much larger than two chip legs, so this shows a possibility, not a rate.
- *What still helps:* the processor times the same pulses separately. But one wet board can upset both, and STOPBOARD line 413 says such common causes were not studied.
- *Compare the reset lead:* it has 25 to 55 kΩ to 3.3 V. A leak would have to be below about 55 × 0.3 / 0.7 = 24 kΩ to pull it low, and that stops the drive.
- *Type:* estimate; the trip level is our assumption, because the sheet does not print it. *Confidence:* medium for the resistor sum, low for the capacitor one.
- *Affects:* STOPBOARD lines 280 and 413.

**F8. Small tin plugs dislike movement more than damp.**
- *Value:* clean tin contacts went from 1 mΩ to over 1 Ω in under 20 minutes at 10 small movements a minute, so within 200 movements. The same contacts with a suitable lubricant did not change. The guide asks for contacts that cannot move, at least 100 g of contact force, and no tin against gold.
- *Source:* AMP, [The Tin Commandments](https://www.mikrocontroller.net/attachment/388232/Amp_-_Zinnkontakte_sncomrep.pdf), 1996, pp. 2, 4, 5 and 7.
- *Ours:* JST's PH, ZH and GH contacts are tin-plated (JST catalogue sheets). The XT30 is gold-plated, IP40 and rated for 48 h of salt spray, says an importer's manual. Amass's own XT60W sheet says not to use the plug in hot, humid places.
- *By hand, 1 Ω in each kind of wire:* CAN bus, about 2 V across 60 Ω = 33 mA, so 33 mV lost: harmless. Brake coil at 2.5 A while opening: 2.5 V lost and 6.3 W in the plug: **not harmless**. At the 0.84 A holding current: 0.84 V and 0.7 W.
- *Type:* measured by the maker, and our estimate. *Confidence:* high for the effect, medium for our plugs. Contact force of the JST plugs was not found.
- *Affects:* the brake plug (not chosen), [wiring](../../wiring/SECOND.md) change 5, cable clamps.

**F9. Sweat is a handling problem. We found no measured limit.**
- *Value:* Franka's advice against rust is to work only with clean, dry hands, also when guiding the arm by hand, and to store it in moisture-reducing bags (R02210/1.3/EN p. 78). Amass says to avoid bare hands on contacts, in its note on silver-plated parts.
- *Type:* makers' advice. *Confidence:* high for the advice, low for how fast damage comes.
- *Nobody has published this, as far as we found:* contact resistance of small tin or gold robot plugs after human sweat. One general search returned recipes for artificial sweat and jewellery tests only.
- *Affects:* the manual.

**F10. Robots and drives on sale set similar limits, and several are not sealed either.**

| Product | Air | Humidity | Water and dust | Source |
|---|---|---|---|---|
| Franka Research 3 arm | 15 to 25 °C normal, 5 to 45 °C reduced | 20 to 80 %, no condensation. Elsewhere on the page: 60 % normal, 90 % extended | IP20, indoors, no spray, up to 2,000 m | R02210/1.3/EN pp. 53–54 |
| Unitree G1 | 0 to 40 °C | None stated | "Not dustproof or waterproof" | [Manual p. 9](https://www.manualslib.com/manual/3693046/Unitree-G1.html?page=9), [p. 23](https://www.manualslib.com/manual/3693046/Unitree-G1.html?page=23), read through a condensing reader |
| Unitree Go1 | 5 to 35 °C | Not in humid conditions | Neither waterproof nor dustproof | [Manual p. 37](https://www.manualslib.com/manual/2596669/Unitree-Go-I.html?page=37), same reader |
| Beckhoff AX8000 drive | 0 to 40 °C | 5 to 95 %, no condensation | IP20 | [Maker's page](https://infosys.beckhoff.com/content/1033/ax8000_ba/7918316683.html) |

- *Type:* makers' specifications. *Confidence:* high for Franka and Beckhoff, medium for Unitree.
- *Meaning:* "indoor, dry, clean" is ordinary for this class. It is not a sign of a weak design.

**F11. Magnets corrode when their coating is broken. A dry room is enough protection.**
- *Value:* a magnet supplier says neodymium magnets do not corrode in dry conditions, that rust weakens them for good, and that scratched plating is a weak point. Its table gives nickel over 500 h at 85 °C and 85 % humidity. The column headings were garbled when we read it, so treat the figure as uncertain.
- *Source:* [e-magnets UK](https://e-magnetsuk.com/?p=16129). A second seller prints the same numbers, so this counts as one source.
- *Also measured:* intact nickel-copper-nickel plating survived 120 h of salt spray. Magnets that had lost their epoxy corroded badly ([Materials 17, 5927](https://www.mdpi.com/1996-1944/17/23/5927), 2024).
- *Type:* vendor claim, and measured by others. *Confidence:* medium.
- *Ours:* the coating of the M8325s magnets and of the drive's sense magnet is **unverified**.
- *Metal dust:* the RLS AksIM-2 encoder reports a pattern error if metal particles sit between ring and reader (sheet MBD01_10, p. 37). Its CPE rubber ring also does not withstand most mineral oils and greases (p. 23). For the MA600 we found no statement on metal dust.
- *Affects:* PARTS.md, [angle](../../angle/SECOND.md).

**F12. Heat limits: the cells and the brake come before the chips.**

| Part | Limit | Source |
|---|---|---|
| mayr brake | Full torque 0 to 60 °C, then 10, 20 and 30 % less up to 120 °C. Above that it may not open | B.8981.EN pp. 15, 19 |
| Kendrion INTORQ BFK458 | −20 to 40 °C air | BA 14.0168 p. 21 |
| Molicel P42A cell | Charge 0 to 45 °C, discharge −40 to 60 °C | Public data sheet, p. 1 |
| Molicel P45B cell | Charge 0 to 60 °C, discharge −40 to 60 °C | Public sheet 1.2, p. 1 |
| JST PH and ZH plugs | −25 to 85 °C, own heating included for PH | JST sheets |
| MA600 angle chip | −40 to 125 °C | MPS Rev. 1.0, p. 7 |

- *Watch:* braking charges the battery. Below 0 °C that is outside both cells' charging range. This is one more reason for the 5 °C floor.
- *Type:* makers' specifications. *Confidence:* high.
- *Affects:* PACKAGE, [battery](../../battery/REPORT.md).

## Contradictions with our pages

| File, line | It says | The source says | Proposed |
|---|---|---|---|
| `library/brakes/torque.md` 77 (F2) | Condensation cuts torque "around or below freezing" | mayr p. 13 also names **fast temperature changes**, as a separate cause | Add it. A warm house in winter is enough |
| `library/MISSED.md` 14 | State "dry, indoor, clean" | Agreed, but it has no numbers and no rule for a cold robot | Use the statement above |
| `library/PARAMETERS.md` 34 | Brake range starts at "less 10 % above 60 °C" | The stated torque holds from 0 °C. From −20 to 0 °C the maker refers to the ice and condensation warning (p. 15) | Add "0 to 60 °C" |
| `topics/STOPBOARD.md` 280, 413 | The timer's error is 25 %; water was not studied | By hand, about 430 to 570 kΩ of leakage exceeds that error | Change 4 above, then restate |
| `topics/THERMAL.md`, `topics/PACKAGE.md` 22 | A fan on the drive | The brake must stay free of dust and its own dust must not be blown about | Add "fan air must not cross the brake" |

**Makers contradict each other.**
- *Cleaning a brake:* mayr bans compressed air and brushes (p. 26). Kendrion's Servo Slim manual allows both, with oil-free air (p. 33). For our brake, follow mayr.
- *Oil on a brake:* INTORQ allows brake cleaner or replacement (p. 67). KEB says a contaminated lining should be replaced, not cleaned (COMBISTOP 38 manual, PDF p. 47). mayr gives no cleaning method, so we say replace.

## Evidence against our advice

- **The humidity limit may be too strict.** Franka allows 80 % and Universal Robots 90 %. A home in summer can pass 70 %. The cost of ignoring it for a day is probably small if nothing condenses. We found no failure data between 70 and 90 %.
- **Coating may not be worth it.** A thin or patchy coat still failed at chip legs in the NPL tests, and it makes a prototype hard to repair. Cleaning and larger currents come first.
- **An open brake may be the wrong type for a robot that ever goes outside.** The INTORQ BFK458 is designed for IP54 conditions (p. 21), but only up to 40 °C air. mayr's ROBA-stop-M is IP54 once mounted, and one version is IP66 (B.8.1.EN, 2021-11, p. 5). We did not compare its size, weight or speed.

## What remains unknown

- Torque of a small spring brake when damp, oily or after months idle. No maker or paper we found gives a figure. Two searches, on brake contamination and on frozen or corroded brakes, returned car and lift brakes.
- Any humidity, dust or coating statement for the moteus boards. The vendor documents in our copy contain none by text search, and mjbots' shop page refused our requests. The maker's [x1 post](https://blog.mjbots.com/2025/05/01/moteus-x1/) gives a 100 °C board limit but no air or humidity limit.
- Any IP code, magnet coating or bearing seal for the ODrive M8325s. The shop page refused our requests.
- How long our joint takes to warm up after a cold trip.
- Whether metal dust disturbs the MA600.
- What ISO 13482 asks. Its contents list has a clause 5.15 on hazardous environmental conditions, page 35. The text is not free.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Damp brake.**
- *Question:* how much torque does our brake lose after condensation, and does it stick after drying?
- *Why:* nobody publishes it, and both failures are plausible.
- *Method:* brake alone on a guarded bench fixture, no hanging load. Measure slip torque dry. Cool it to 5 °C, bring it into a 50 % room, measure at once. Close it damp for a week, then measure the torque to break it free with the coil on.
- *Expected by hand:* it gets wet, since 5 °C is below 11.1 °C. No basis for a torque figure.
- *Would change our minds:* under 1.5 N·m when damp (1.3 times the 1.15 N·m load at the motor) means a sealed or heated brake. Over 3.6 N·m and no sticking means the cold rule can be relaxed.
- *Load:* hardware. *Priority:* medium, once a brake is owned.

**Card 2. Leaky health timer.**
- *Question:* does leakage across the timing capacitor blind the health timer?
- *Method:* breadboard the timer chip. Put 1 MΩ, 430 kΩ, 220 kΩ and 100 kΩ first across the capacitor, then across the resistor. Repeat with 20 kΩ and 10 nF.
- *Expected by hand:* at 200 kΩ and 1 nF, no time-out at about 430 kΩ or less across the capacitor. At 20 kΩ, normal down to about 43 kΩ.
- *Would change our minds:* a time-out at 100 kΩ across the capacitor means the first values can stay.
- *Load:* hardware, small and unpowered by the robot. *Priority:* high, because it is cheap and precedes the layout.

**Card 3. Same leak in the circuit model.**
- *Question:* what else on the stop board fails with 100 kΩ to 1 MΩ between neighbouring pins?
- *Method:* add one leak at a time to the existing circuit study, and then the same leak in two places at once.
- *Expected by hand:* only the timers with resistors of 100 kΩ or more react. The reset lead needs under about 24 kΩ.
- *Would change our minds:* any single leak that both blinds the health timer and hides from the processor.
- *Load:* light. *Priority:* medium.

**Card 4. Warm-up time.**
- *Question:* how long until a cold joint is dry-safe?
- *Method:* log surface temperature of one unpowered joint moved from about 5 °C to a room.
- *Expected by hand:* 0.8 to 2.3 h to 14.1 °C for a time constant of 1 to 3 h.
- *Would change our minds:* over 6 h would make "overnight" necessary, not just cautious.
- *Load:* hardware, no power. *Priority:* low.

## Sources opened

| Source | What I read |
|---|---|
| mayr B.8981.EN, 23/11/2023 (saved PDF) | pp. 13, 15, 19, 22, 23, 25, 26, 28 |
| mayr B.8.1.EN, ROBA-stop-M, 2021-11 (saved PDF) | pp. 4, 5, 19, 20 |
| Kendrion INTORQ BFK458, BA 14.0168, 06/2021 (saved PDF) | pp. 15, 19, 20, 21, 59, 67, by search within the page |
| Kendrion Servo Slim, BA SL 500..A00, 29/06/2023 (saved PDF) | pp. 10, 11, 33, 43 |
| KEB COMBISTOP 38 manual (saved PDF) | Search hits only, PDF pp. 22, 24, 25, 47, 51 |
| Franka Research 3 hardware manual R02210/1.3/EN (saved PDF) | pp. 18, 53, 54, 78; search hits on p. 89 |
| UR e-Series joint manual 738-379-00 (saved PDF) | p. 9 |
| UR5e data sheet | Humidity line only; the table layout was partly lost |
| Unitree G1 and Go1 manuals on ManualsLib | G1 pp. 9 and 23, Go1 p. 37, through a condensing reader |
| Beckhoff AX8000 operating conditions | The page, through a condensing reader |
| Piotrowska and Ambat 2020; Joshy et al. 2019 | Abstracts, the result sections cited, conclusions |
| NPL condensation webinar 2018 | Text of the slides, not the graphs |
| AMP, The Tin Commandments, 1996 | pp. 2 to 7 |
| Amass XT30U importer's manual; Amass XT60W-M sheet; JST PH, ZH and GH sheets | Ratings, materials and storage notes |
| RLS AksIM-2 sheet; MPS MA600 Rev. 1.0; ams AS5047P | Environment lines, error table |
| Molicel P42A and public P45B 1.2 sheets | p. 1 temperatures |
| TI SN74LVC1G123 | PDF pp. 5 and 12 |
| Neugart PLE catalogue 2026-05 | Protection class and grease lines |
| FANUC US9021873B2; e-magnets UK; Materials 17, 5927; mjbots x1 post; REV build guide | Whole pages, through a condensing reader |
| ISO 13482:2014 free sample | Contents list only |

**Could not open:** ODrive's M8325s page and mjbots' x1 shop page (too many requests); K&J Magnetics (refused); two supermagnete pages (not found); a thesis on magnet corrosion (refused); JST's storage guide (no answer); the full UR5e user manual (too large). A brochure page from Vacuumschmelze opened but says nothing on corrosion.

**Not used:** Molicel specification sheets marked confidential that a search returned.
