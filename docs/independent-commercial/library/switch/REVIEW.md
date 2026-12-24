# Review of the four "supply switch per joint" files

**First review, kept as a record.** [SECOND](SECOND.md) later dropped its objection C remedy (readback plus pulses) and its first next step. Its 13.8 µs per nF is the retry equation; the latch gives about 14 to 15 µs.

**The main advice survives: do not fit 24 switches because of our fall counts.** The code confirms it. In that simulation a joint's own supply cut does nothing, because the joint was already reset (failures F1).

**Five things must be corrected before anyone designs from these files:**

1. **The first-choice chip was compared without its latch.** The TPS4800's 4 µs holds only with its timer pin left open. The data sheet's way to make it stay off after a short needs a part on that pin, and a capacitor there slows the trip. [silicon.md](silicon.md) gives the first fact and leaves out the second.
2. **"No slew limit problem" for the integrated eFuses is wrong.** They have a printed limit, and our own simulated jumps exceed it.
3. **"Cut only when current still flows into that drive" would miss real faults.** A stuck drive that only holds a load draws about 0.2 A. That is below the current-reading error of our present switch chip.
4. **The "best argument for fast switches" does not follow from its sum.** By our own wiring values the shared supply may stay near 16 V during a short.
5. **A ready-made switch was missed.** MAB sells a 10–54 V, 50 A power stage with an adjustable trip and inrush limiting. One of the four files cites its neighbour page.

The hand sums are otherwise good. Nearly all that I repeated came out the same. Most data sheet values that I opened are on the stated pages.

Written 2026-12-23. This is reading and hand calculation. Nothing was run, built or measured. "Our simulation" means the project's own earlier runs.

## Terms

- **Latch off:** stay off after a fault until somebody resets the switch. The opposite is **retry**.
- **Slew:** how fast a voltage changes, in V/µs.
- **Shared node:** the point where the cables of several drives meet.

## Objections that would change what is built

### A. The TPS4800's speed and its latch have not been shown together (silicon F3, F4, cards 1 and 2)

- The 4 µs limit is specified with "C(TMR) = Open" (TI SLUSEZ1B p. 7). TI says the trip is fastest with no capacitor there (p. 17). silicon.md does state "no timer capacitor".
- The same pin sets retry or latch. TI's latch circuit is a 100 kΩ resistor **across the timer capacitor** (p. 18).
- By hand from TI's equation 6: delay = 1.1 V × C / 80 µA, so **13.8 µs for each nF**. If this adds to the 4 µs (our assumption), 1 nF makes about 18 µs. The page's own formula then gives about 1,150 A at 0.5 µH, above the 800 A for two transistors.
- A very small capacitor may work. 100 pF adds about 1.4 µs. The page's 0.25 µH rule then gives about 790 A, with no margin left.
- Without a latch the chip retries. TI's formula is 22.7 million × C, or 2.3 ms at 100 pF (p. 18). TI gives no retry time for an open pin.
- **The present TPS48111 does not have this conflict.** Its short-circuit delay is fixed inside the chip. Its timer capacitor sets only the slower overload delay and the retry (SLUSEE5E pp. 22–25). This is an advantage that silicon.md does not mention.
- failures.md F8 warns about retry for the TPS4811 only. The same warning applies to the TPS4800.
- **Correction:** keep the TPS4800 as a candidate, not as "start from". Specify the latch first, then redo the wire rule. Card 1 must include the latch parts.

### B. The eFuses do have a slew problem on our numbers (silicon F6)

- silicon.md says 500 V/µs is allowed, so there is "no slew limit problem". The 500 V/µs is on p. 6 of the TPS1685 sheet, as an absolute maximum for hot plugging.
- Page 7 recommends at most 100 V/µs for hot plugging and 500 V/µs after a hard-short turn-off.
- The TPS1689 sheet recommends only **100 V/µs**.
- Our own simulation of the present switch gives 196–381 V/µs with ideal capacitors. It gives **1,500–2,500 V/µs** with 10 µF of ceramic, and about 10,500 without ([SHORT](../../topics/SHORT.md), "The branch switch may damage its own driver").
- An eFuse opens sooner, so its own figure may be lower. Nobody has calculated it. The claim should read "unknown, and possibly over the limit".
- Two parts carry 40 A continuously. The corrected peak in objection D is 41 to 43 A, so two are marginal.

### C. The proposed new stop rule is blind at low power (failures, change 2 and card 4)

- failures.md would replace "still moving" with "current into that drive". The old rule is indeed poor. The new one also has holes.
- **Holding.** 17.3 N·m needs 13.9 A in the motor. The winding heat is 1.5 × 13.9² × 0.0271 = 7.9 W. From 37.8 V that is **0.21 A**, plus the board's own use.
- The TPS4811's current output has an offset of up to ±200 µV (SLUSEE5E p. 9). Across 0.5 mΩ that is **±0.4 A**. Across the heavy branch's 0.25 mΩ it is ±0.8 A.
- **Braking.** A drive that wrongly brakes a falling load sends current *out*. A rule that looks for current *into* the drive never fires.
- **Correction:** do not adopt the rule on current alone. Compare it with the reset lead's own readback and with the health pulses, which must stop after a reset. The rule needs a test at holding torque and while lowering.
- failures.md calls the change "free". Dropping the leg cut costs no parts. The replacement test does need a sensor and a study.
- **Limit of finding 1:** the simulated reset always works. So the runs cannot show what a cut is worth when the reset fails. failures.md should say this beside its headline.

### D. The supply peak is for the old gear (silicon and mechanical)

- `branch.py` calculates 38.55 A per heavy joint with **gear = 14**, 56.9 A of motor current and an empty 24.8 V battery.
- regen.md found this same 14:1 error in PACKAGE and corrected it there. silicon.md ("38.6 A") and mechanical.md ("39 A") still use the old value.
- By hand at 15:1: (4.504 × 15 × 12 + 151.5) / 0.95 / 24.8 = **40.9 A**. With the full 60 A motor limit it is about 43 A.
- The lowest trip of 62 A is then 1.4 to 1.5 times the peak, not 1.6. The choice of about 40 A still stands, with less room.

### E. Fuse collapse is not shown (failures F5)

- The page compares 1.7 C of short-circuit charge with 1.09 C in the capacitors. The battery supplies most of that charge, so the comparison proves nothing.
- What matters is how the resistance is split. `data.py` uses 30 mΩ, split 20 shared + 10 to the drive.
- By hand, with 4 mΩ for the short itself: 37.8 V × 14 / 34 = **15.6 V** at the shared node, at about 1,100 A. That is above moteus's 10 V minimum and far above the 4 V fault.
- With less resistance in the drive's lead, or a weaker shared cable, the node falls lower. The result can go either way.
- **Correction:** call it an open question. It is the page's own card 3, which says that staying above 10 V removes the main argument. That card is light and should come before any joint switch is designed.

### F. A bought switch was missed (all four files)

- MAB's [PDS power stage](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/power_stage.html): 10–54 V, up to 50 A continuous, 1.35 mΩ. It has an adjustable overcurrent level and delay. It limits inrush for up to 10 mF.
- Its [brake resistor module](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/brake_resistor.html) fits on the output, 420 W. regen.md cites that page but not the switch.
- Evidence: vendor claim, read through a page reader. The page states no opening time and no default trip. It does not say whether braking current can return.
- It covers the mjpower-ss's biggest limit, 4 mF. It belongs in the bench comparison, together with the question about returned current.

## Contradictions between the files

| Topic | Files | Which is right |
|---|---|---|
| Trip level of the mjpower-ss | mechanical F9: "not found". silicon F9: 100 A | silicon. The maker's [launch post](https://blog.mjbots.com/2024/09/19/mjpower-ss/) says 100 A |
| How its switch input is wired | mechanical: unknown | The [drawing](https://github.com/mjbots/power_dist/blob/main/hw/mjpower-ss/mjpower_ss.kicad_sch) shows a 499 kΩ / 140 kΩ divider from the switch to the chip's enable pin (net trace by a page reader). So the switch does drive the enable pin |
| Gate pull-down of the TPS2490 | silicon: 75–250 mA. mechanical: 1.8–2.8 mA | Both, for different events. The strong one is for a hard overcurrent, the weak one for a commanded stop (SLVS503F p. 6). Each page should name both |
| "Reset first, cut 3 ms later" with a joint switch | regen change 3 against regen option A | The 63 V case needs **no** path back. Option A has one. The delay is still sensible for a contactor, fuse or plug. For a single-transistor switch it is unproven, as failures.md says |
| Winding heat of a bent knee at 32 N·m | mechanical 24 W, regen 27 W, failures 30 W | All near 26 A with different resistances. State the winding temperature. Capacitor life of 26 to 30 ms does not change the conclusion |
| What to test first | silicon: own board with a TPS4800. mechanical: buy an mjpower-ss. failures: neither yet | failures, then mechanical. Its cards 1 and 3 decide whether any switch is needed |

## Claims checked

| File, finding | Verdict | My evidence |
|---|---|---|
| silicon F1, 60 V/µs limit added in rev. E | **Upheld** | SLUSEE5E p. 7, history p. 42 |
| silicon F2, newer family prints no slew limit; ±pins | **Upheld** | SLUSEZ1B p. 5, SLUSEW1C p. 6, SLUSFM0 p. 7. A text search of the TPS4800, 4810 and 4816 sheets found no supply-pin slew limit |
| silicon F3, 4 µs against 1.6 µs | **Upheld, but incomplete** | Pages 7 and 10. See objection A |
| silicon F4, drawn before a motor bridge at 48 V | **Upheld with a limit** | Figure 7-8, p. 17, senses in the *return* wire. We plan to sense in the plus wire. In TI's version the chip does not watch the gate voltage |
| silicon F5, TPS4816 shows current direction | **Upheld** | SLUSFM0 pp. 1, 11. Direction takes 6.5 µs typical, 10 µs max |
| silicon F6, eFuse speed and output limit | **Part refuted** | Speed and "input + 0.3 V" are right (pp. 6, 11). Slew claim is wrong, objection B |
| silicon F7, 45 V part | **Upheld** | SLUSEQ9E p. 5 |
| silicon F8, weak gate pull-down | **Upheld** | SNVS452G pp. 5–6, SLVS503F p. 6 |
| silicon F9, mjpower-ss | **Upheld** | README, launch post and drawing agree. Three transistors, all turned the same way |
| silicon F10, 9 FIT, 10% / 45% | **Upheld** | SFFS638 tables 2-1 and 3-1 |
| silicon F11, other controllers | **Upheld** | LM74930: 16.5 V limit on p. 5, trip 3.5 µs typical and 5.5 max in its timing table. VNF1048F pp. 7, 10 |
| silicon F13, forum failures | **Could not check** | The forum refused me too. "Low confidence" is honest. Do not repeat these as facts |
| silicon hand sums: currents, losses, charging, price | **Upheld** | Repeated. The 800 and 1,600 A pulse limits assume a 25 °C start, up to 100 µs and perfect sharing (SLPS414B p. 1). The page leaves this out |
| regen F1, no return current below 26 rad/s | **Upheld** | 37.8 V / 0.096 V·s / 15 = 26 rad/s. Roboteq says the same for the body diode |
| regen F2, 54 V after 1.34 ms, 20 J | **Upheld** | Repeated: 0.94 J of room, 704 W |
| regen F3, body diode carries it | **Upheld** | SLPS414B p. 3: 0.8 V typical, 1 V max at 17 A. The same page allows up to 50 °C/W, so steady heating can be worse than the 160 °C given |
| regen F4, Roboteq's diode | **Upheld** | HDC24xx sheet v1.5, note 3 |
| regen F6, 80 to 84 V at the x1 | **Arithmetic upheld** | The quadratic gives 83.8 V. The x1 drawing names the SMBJ51D. I could not open that diode's sheet |
| regen F7 and F8, moteus trip and motor heating | **Upheld** | Code at commit dfd74db: raw voltage at the trip, 1 ms filter for heating, 256 − 64 = 192 steps. The 130 W assumes the 60 A setting in PACKAGE |
| regen F9, ODrive and MAB clamps | **Upheld** | Both pages. 80 A is a peak for at most 3 s |
| regen F10, one fuse per drive | **Upheld** | AN0127 text on fuses, switches and precharge |
| regen F11, brake can take 40 J | **Upheld** | B.8981.EN p. 16: 200 J, 2,500 rpm. Sum repeated |
| regen, 704 W and 1.13 / 0.58 Ω | **Upheld. A real contradiction with PACKAGE** | 647 W is the 14:1 value: 4.72 × 168 − 146 |
| mechanical F1 to F3, relay weight, power, time | **Upheld** | Omron sheet pp. 1–2. I did not re-read the 1.5 ms chart |
| mechanical F6, F7, F11 to F13, hand sums | **Upheld** | Repeated: 190 V, 1,260 A, 9.6 W, 43 N·m per rad/s, 48 Hz |
| mechanical F7, relay welding study | **Upheld from the abstract** | 250 V, 10–80 µF. A much higher voltage than ours |
| mechanical F8, relay shock | **Corrected** | 98 m/s² is right. The same page also lists a **vibration** malfunction limit of 44.1 m/s², about 4.5 g. That is lower and matters more for a walking robot |
| mechanical F9, mjpower-ss | **Corrected** | Trip and wiring are known, see above. Price at launch was $84 |
| mechanical F10, phase switches | **Method upheld, one reason weak** | TI SLLA397 p. 1 supports it. My page reader found *no* statement in US 8,169,174 about braking from a **shorted** bridge. It names friction, generating and currents in delta-wound coils |
| mechanical F14, pyro cutter | **Upheld** | Autoliv sheet p. 1 |
| mechanical F15, 73% dangerous failures | **Upheld** | ABB p. 17, with its half-load note |
| mechanical F16, relay sheet and 42 V | **Upheld** | One HCR 200 edition says it suits 42 V loads, "please ask" the maker |
| failures F1, the joint cut does nothing | **Upheld** | `plant.cpp`: the failed joint is off at 3.5 or 12 ms, before the cut at 13 or 21 ms. `cutbranch` skips it |
| failures F4, a fuse per drive is too slow | **Upheld** | JJN-60 at 840 A: about 2.3 ms from the points in `branch.py` |
| failures F5, starved neighbours | **Not shown** | Objection E |
| failures F6, precharge fills six drives to 64% | **Upheld. A real gap** | Table repeated, also the 320 A peak. STOPBOARD's 110 ms was stated for 2.4 mF |
| failures F7, 24 W through a stuck precharge | **Upheld** | 37.8² / 60 Ω. SLUSEE5E p. 23 confirms the precharge trap |
| failures F8, F9, retry and FIT shares | **Upheld** | SLUSEE5E pp. 23–25, SFFS364 pp. 4–5 |
| failures F10, damaged-transistor flag | **Upheld** | LM5066I section 8.3.9, 4 mV |
| failures F11, joint against leg false cuts | **Arithmetic upheld, ranking not** | The page admits it. "17 to 1" is not a result either: it comes from 0 or 1 falls in 36 |
| failures F13, locked beats limp | **Upheld** | TOLEBI Table II: 0.8127 and 0.5267 on average. For the ankle pitch the two are nearly equal, 0.64 and 0.62 |
| failures F14, patents | **Upheld as descriptions** | Honda 10–20 and 100–200 ms. Sony sums the joint currents. Kawasaki shares one resistor |
| failures F15, Switch quadruped | **Upheld** | One gate driver per leg. Fault monitoring is not implemented |
| failures F16, "hours or, at most, days" | **Upheld** | Atkeson et al. The text blames hardware in general |
| Contradiction: ROBOTSTOP's 0.2 s | **Real** | 6 × ½ × 1.2 mF × (37.8² − 8²) / 60 W = 0.08 s |

## One more contradiction with our pages

- STOPBOARD's stop table says a **shorted transistor** stops pushing at 13 ms "by supply cut".
- failures F3 and FAULTTREE say the drag stays after the cut: 24 N·m before, 26 N·m after.
- STOPBOARD should say what ends at 13 ms. The drag does not.

## Contrary evidence and gaps

- **Web search was not available to me.** The shared limit was used up. So I could not look for robots with a tested switch per joint, for field failures of these chips, or for false-trip rates. The "nobody has published this" claims rest on the first authors' searches alone.
- **No file compares the cost of a wrong cut on an arm that holds a load.** failures.md calls a false joint cut mild, from walking falls. regen.md calls it dangerous on a loaded joint. Both can be true, for different joints.
- **Sharing between parallel transistors during a short** is assumed perfect in every file.

## What I did not check

- The three TI forum threads (refused), Infineon and Analog Devices parts, and all prices.
- Values read by eye from charts: hot resistance, relay release time, contactor life.
- The GV120 life chart, TE's notes on arcs and coils, the Panasonic page, and the second phase-relay patent.
- The TPS4813 and TPS1214 limits beyond the trip time, and the TPS1689 trip tables.
- Aerotech, Basicmicro, Barkour, RB-Y1, and the Samsung patents.
- Patents and the mjbots drawing were read through a page reader, and long ones not to the end.
- No simulation was rerun. The fall counts were compared with the pages, not with the stored runs.

## What to do next, in order

1. Run failures card 3 (shared supply during a short) with the 20 + 10 mΩ split. Light.
2. Run failures card 1 (no cut at all). Heavy, but it settles the main claim.
3. Correct the 38.6 A to about 41 A in both files, and the eFuse slew sentence.
4. Only if a switch is still wanted: compare mjpower-ss, the MAB power stage and a TPS4800 **with its latch parts** on a bench. Hardware, so it needs the owner's approval.
