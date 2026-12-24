# Relays, one-shot cutters and motor-phase switches as a cut for one joint

**Later corrections.** The mjpower-ss trips at 100 A by its maker's post, and its switch input drives the enable pin. The heavy joint peak is 41 to 43 A, not 39 A. No bought switch has a job at a joint now. See [REPORT](REPORT.md) and [SECOND](SECOND.md).

**Do not put a relay, a contactor or a pyro cutter on each joint. If one joint gets its own supply cut, make it a transistor switch.** Relays are fast enough and can break the current. They lose on four other points:

- **Holding power and weight.** 24 mid-size DC relays need about 120 W to stay closed and weigh 3.4 kg (F1).
- **They cut both ways.** A drive that is still braking then has nowhere to send its energy. Each relay needs a diode around it, plus a clamp on the drive's side (F6).
- **They need a slow-start circuit each.** Closing onto empty capacitors can weld the contacts (F7).
- **A foot landing can shake them.** One maker allows only 10 g on the open relay before it may misbehave (F8).

**Two finds matter more than that answer:**

1. **An open-source board close to a per-joint switch already exists.** The mjbots mjpower-ss takes 10 to 54 V, 45 A steady and 90 A peak, and weighs 34 g. One heavy joint peaks at 39 A in our model. It needs a bench test before we trust it as a stop (F9).
2. **Our page says nothing can remove the drag of a shorted transistor. Switches in the motor wires can.** Car steering uses them. But that drag also lowers a load gently when a brake fails, so we still advise against them (F10 to F12).

**Keep one main contactor for the whole robot.** Its job is the second cut, and there it is the right part.

Written 2026-12-23. This is reading and hand calculation. Nothing was built or measured. Project numbers are our simulation or estimates.

## Terms

- **Relay, contactor:** a coil pulls metal contacts together. Without coil current a spring opens them. A contactor is a big relay.
- **Release time:** from switching off the coil to open contacts.
- **Arc:** current that goes on through hot gas between opening contacts. Alternating current stops it by crossing zero. Direct current does not.
- **Weld:** contacts melted together. The relay then cannot open.
- **Pyro cutter:** a small charge drives a blade through a copper bar. It works once.
- **E-fuse:** a transistor switch that also watches the current. The [silicon page](silicon.md) covers the chips.
- **Phase switch:** a switch in each of the three wires between drive and motor.
- **Clamp:** a switch and resistor that burn returned braking energy.

## The options side by side

One device per joint. Masses are the maker's; totals are our multiplication.

| Device | Breaks | Opens in | Closed, it costs | Mass, one / 24 | Works again? |
|---|---|---|---|---:|---|
| Sensata GV24 contactor | 3,000 A at 400 V, one cycle | 12 ms at most | 1.7 to 2.8 W coil | 0.38–0.45 / 9.1–10.8 kg | Yes |
| Omron G9EN-1 relay | 500 A at 400 V, 3 times | 20 ms at most; chart shows about 1.5 ms | about 5 W coil | 0.14 / 3.4 kg | Yes |
| Omron G9EJ-1-E, small joints | 15 A at 400 V rated | not confirmed | not read | about 0.045 / 1.1 kg (listing) | Yes |
| Autoliv PSS-2 pyro cutter | 1,400 A at 70 V tested | 0.8 ms typical, under 3 ms | almost nothing, 0.1 mΩ at most | 0.040 / 1.0 kg | **No** |
| mjbots mjpower-ss, transistors | 90 A peak; trip level not found | under 1 ms expected, not measured (F9) | transistor heat, not found | 0.034 / 0.8 kg | Yes |

Our heavy joint needs 39 A at its peak, on a supply of at most 37.8 V. With the clamp working the supply reaches 42.3 V, and 52.9 V with a dead clamp ([STOPBOARD](../../topics/STOPBOARD.md) lines 271 and 277).

## What it would change in our design

1. **ROBOTSTOP's open question gets a first answer.** "One switch per joint" should be a transistor switch at each drive, on a shared cable. Try the mjpower-ss on the bench before drawing our own.
2. **Buy the mjpower-ss type, not the power_dist r4.5b, for this supply.** The r4.5b ends at 44 V, only 1.7 V above our clamped peak and 8.9 V below the dead-clamp peak. The other has 11.7 V and 1.1 V of room.
3. **Every joint switch must let braking current flow back,** or carry its own clamp. A transistor does this by itself through its built-in diode. A relay does not.
4. **Say "one cycle" beside the 3,000 A of the main contactor.** After it has broken a dead short, replace it.
5. **Correct "no stop path removes the drag".** Write "none of ours does, and we choose not to".
6. **A pyro cutter could replace the main contactor's emergency job, never a joint's.** Our boards cut after nearly every fault stop of a loaded joint, and false stops are common. Each would use up a cutter.

## Findings

**F1. A mid-size DC relay per joint is too heavy and too hungry.**
- Value: G9EN-1 about 140 g and about 5 W coil power. By hand: 24 × 0.14 kg = 3.4 kg; 24 × 5 W = 120 W, all the time. The simulated robot weighs 43.5 kg, so 8%. For four knee and ankle-pitch joints alone it is 0.56 kg and 20 W.
- Source: [Omron G9EN-1 sheet](https://www.farnell.com/datasheets/2341341.pdf), pp. 1–2.
- Type: maker's specification, then our arithmetic. Confidence: high for the relay. A coil can be held with less after it closes; the sheet gives no holding figure.
- Affects: topics/ROBOTSTOP.md, "Which joints should share a branch".

**F2. Breaking the current is not the problem.**
- Value: G9EN-1 breaks 500 A at 400 V three times, 250 A at least 200 times, and 60 A at least 3,000 times. The chart allows 100 A switching at 40 V. Our joint peaks at 39 A.
- Source: same sheet, p. 2, table and "Maximum Switching Capacity".
- Type: maker's specification. Confidence: high. The tests were at 400 V, harsher than ours.
- Limit: a dead short on our battery could pass 840 A in our estimate ([SHORT](../../topics/SHORT.md)). That is above 500 A, so the fuse must act first.
- Affects: topics/SHORT.md.

**F3. The real release time may be far shorter than the limit, if the coil is switched off properly.**
- Value: 20 ms maximum. The maker's chart of sample relays shows about 1.5 ms, read by eye. These tests used a Zener diode with the coil. The sheet warns that a plain diode makes switching worse.
- Source: same sheet, p. 2, note 6 and "Time Characteristic Distributions".
- Type: maker's specification and chart. Confidence: high for 20 ms; medium for 1.5 ms, because the sample is small and new.
- Why it matters: [TE's note on coil suppression](https://www.te.com/en/products/relays-and-contactors/relays/intersection/relay-coil-suppression-dc-relays.html) says a plain diode slows the contacts and can cause random welding. Its times are in a picture we could not read.
- Affects: ARCHITECTURE.md line 129, "about 10 ms". Plan with the maximum: 12 ms for GV24, 20 ms for G9EN-1.

**F4. For a runaway, the wait for empty capacitors is longer than the relay.**
- Value: our pages use 42 ms for the contactor path: 10 ms to open and 32 ms to drain. With 12 ms it is 44 ms. A relay that opened in 1.5 ms would still need 33.5 ms.
- Source: [MINCUSTOM](../../topics/MINCUSTOM.md) line 59 and its results file `studies/mincustom/spice.json`.
- Type: our simulation. Confidence: medium; the drain depends on capacitors and load.
- Meaning: a faster mechanical switch buys little. A drain resistor on the drive's side buys more. The brake needs 24 to 32 ms anyway.

**F5. Contactor life is no obstacle at our voltage.**
- Value: GV120 is rated to 100 V. Its chart gives about 45,000 cycles at 75 A and 100 V, and about 180,000 at 24 V. Ten starts a day use 3,650 cycles a year.
- Source: Gigavac GV120 sheet, Rev 6, 7/20/17 (local copy, not published), p. 2, chart "DC Power Switching Cycles". Read by eye.
- Type: maker's specification. Confidence: medium.
- Catch: its coil takes 6.8 to 8 W, against 1.7 to 2.8 W for the GV24.
- Affects: choice of main contactor in topics/SHORT.md.

**F6. A mechanical cut traps braking energy in the drive.**
- Value, by hand: a load of 17.3 N·m lowered by 1 rad gives 17.3 J, before losses. In 1 mF at 37.8 V that would end at √(37.8² + 2 × 17.3 / 0.001) = 190 V. Our pages give the x1 a 54 V limit, so it must trip or break first.
- Only a drive that is still switching does this. With its transistors off, the motor at 3 rad/s of joint speed makes only about 4 V between two wires: 1.73 × 2.77 mWb × 900 rad/s.
- Source: loads and motor data in `joint/outside/PARTS.md`; [RESETSTOP](../../topics/RESETSTOP.md) found over 200 V in a similar case.
- Type: estimate. Confidence: high for the direction, low for 190 V.
- Cure: a diode around the contact, pointing from drive to battery. It also spares the contactor from breaking reversed current. The GV24's life chart holds for one current direction only (its sheet, application notes).
- Affects: ROBOTSTOP.md line 128, and any relay version of the branch board.

**F7. A joint relay needs its own slow start.**
- Value, by hand: 1 mF charged to 37.8 V takes 0.71 J. Through 30 mΩ of wire and contacts, a guess, the first peak could near 37.8 / 0.030 = 1,260 A.
- Source for the risk: a [University of Maryland thesis](https://drum.lib.umd.edu/items/9fea5350-5ae9-4edf-8859-6acc044d8e85) welded silver tin-oxide relays with capacitor pulses of 250 V and 10 to 80 µF. That is 0.31 to 2.5 J, so our 0.71 J lies inside its range. We read the abstract only.
- Type: estimate, plus a measured study on other relays. Confidence: medium that welding is a risk, low on its probability. Our voltage is much lower.
- Affects: part count of any relay version.

**F8. Shock is a real question for a walking robot.**
- Value: G9EN-1 may misbehave from 98 m/s² (10 g) when open, and 490 m/s² (50 g) when closed. GV24: 25 g open, 50 g closed, 11 ms pulse.
- Source: Omron sheet p. 2; Sensata GV24 sheet, 2022 (local copy, not published), p. 1.
- Type: maker's specification. Confidence: high for the ratings. We have no shock figure for our own robot.
- Meaning: an open joint relay on a falling robot could close for a moment. A transistor has no such failure.

**F9. mjbots publishes open boards that nearly fit one joint.**

| | power_dist r4.5b | mjpower-ss r2 |
|---|---:|---:|
| Supply | 10–44 V | 10–54 V |
| Current, steady / peak | 45 / 90 A | 45 / 90 A |
| Largest load capacitance | 4,000 µF | 4,000 µF |
| Mass | 36 g | 34 g |
| Size | 80 × 50 mm | 70 × 50 mm |
| CAN bus and software off | yes | no |
| Input for an outside switch | yes | yes |

- Source: [mjbots/power_dist README](https://github.com/mjbots/power_dist/blob/main/README.md). The repository page gives the licence as Apache-2.0.
- **The mjpower-ss appears to have no processor.** Its [KiCad drawing](https://github.com/mjbots/power_dist/blob/main/hw/mjpower-ss/mjpower_ss.kicad_sch) uses symbols for a TI TPS2490 hot-swap chip, a 100 V Nexperia transistor and a small regulator, and none for a processor. We could read only the symbol list, not the wiring, the sense resistor or the number of transistors. We saw no braking clamp in that list.
- **If its switch input drives the chip's enable pin, it opens in well under a millisecond.** The chip reacts in 1 µs at most without a load, then pulls the gate down with 1.8 to 2.8 mA ([TI SLVS503F](https://www.ti.com/lit/ds/symlink/tps2490.pdf) pp. 6–7). By hand, each 100 nC of gate charge then takes 100 nC / 2.4 mA = 42 µs. That is far below the 12 to 20 ms limits of the relays.
- **After an overload the chip stays off** until its enable pin or supply is cycled (same sheet, "latch off"). Good for a stop. It also means one trip needs a restart.
- The README says both boards limit overcurrent. The [reference](https://github.com/mjbots/power_dist/blob/main/docs/reference.md) names that only for the power_dist. The chip can do it. Keep a fuse either way.
- Type: maker's specification and design files. Confidence: high for the ratings, medium for the rest. **Not found:** trip level, measured opening time, and any sign that a broken transistor is reported.
- Price: $149 for the r4.5b in one reseller's search listing. The maker's shop refused us. Confidence low.
- Two warnings about the power_dist only. A "lock time" can hold the output on after the switch goes off (same reference), so a stop must check that it is zero. And its [firmware](https://github.com/mjbots/power_dist/blob/main/fw/power_dist.cc) reads the switch input in software, so the cut trusts a program.
- Affects: ROBOTSTOP.md line 128 ("not designed or priced"), STOPBOARD.md hours for the branch board.

**F10. Switches in the motor wires do remove a shorted transistor's drag.**
- Claim: car power steering uses them to separate motor and power stage after a fault.
- Source: [TI SLLA397](https://www.ti.com/lit/pdf/slla397), p. 1, says isolation switches are used on the battery side or on single phases. Patent [US 8,169,174](https://patents.google.com/patent/US8169174B2/en) uses them because current circulating through the dead bridge makes the wheel hard to turn.
- Type: maker's application note and a patent. Neither gives measured torque. Confidence: high that the method exists.
- How: the patent points all its transistors the same way round, then opens each when its current is near zero. That avoids a voltage spike.
- Affects: topics/FAULTTREE.md line 84.

**F11. Transistor phase switches would cost little heat.**
- By hand, three CSD19532Q5B at 4 mΩ. At 40 A peak the effective current is 28.3 A, so 3 × 28.3² × 0.004 = 9.6 W. The motor's copper makes 1.5 × 40² × 0.024 = 58 W. So 17% more. Holding 17.3 N·m takes about 14 A, so about 1.2 W.
- Opening at 100 A must absorb 0.75 × 9.9 µH × 100² = 74 mJ, or about 120 mJ if the battery still pushes. The transistor is rated 274 mJ for one pulse at 25 °C.
- Source: TI CSD19532Q5B sheet (local copy), p. 1; motor data in `joint/outside/PARTS.md`.
- Type: estimate. Confidence: medium. Hot transistors have more resistance and stand less energy.

**F12. But motor drag is useful when a brake fails, and phase switches throw it away.**
- By hand for our motor with all three wires shorted together: braking is 1.5 × 20² × (2.77 mWb)² / 0.024 Ω = 0.19 N·m per rad/s at the motor. Times 15² that is 43 N·m per rad/s at the joint. A 17.3 N·m load then sinks at 17.3 / 43 = **0.40 rad/s, or 23° a second.** With the phase switches open it falls freely.
- Type: estimate, without friction or heating. Confidence: medium for a full short. **With one shorted transistor, current flows only part of the time, so we expect less braking.** We did not work that out for this motor.
- Our older simulation of another motor gave 24 N·m of drag at 12 rad/s, and 26 N·m after the supply was cut ([FAULTTREE](../../topics/FAULTTREE.md) line 78).
- Meaning: [WHOLELEG](../../topics/WHOLELEG.md) calls a brake that does not grip the worst single fault. Shorting the motor on purpose helps there. A phase switch does the opposite.

**F13. Relays in the motor wires must be rated for direct current.**
- A frozen drive pushes steady current, with no zero crossing. TE gives 12 V as the arc voltage of silver contacts. Current from one motor wire to another crosses two contacts, so 24 V. That is less than 37.8 V, so an arc can keep burning in a small gap.
- A turning motor helps: at 1 rad/s of joint speed the current reverses at 48 Hz, so it crosses zero about every 10 ms.
- Source: [TE, contact arc phenomenon](https://www.te.com/en/products/relays-and-contactors/relays/intersection/contact-arc-phenomenon.html). The same page says ordinary relays are usually rated for only 28 or 30 V DC.
- Type: maker's note and estimate. Confidence: medium.

**F14. A light pyro cutter for our voltage exists, but it is one-shot.**
- Value: Autoliv PSS-2, up to 70 V DC, 300 A steady at 85 °C, at most 40 g and 0.1 mΩ. Opens in 0.8 ms typically, under 3 ms by its quality limit. Tested at 70 V, 1,400 A and up to 60 µH. Fired by 1.75 A for 0.5 ms, or 1.2 A for 2 ms.
- Source: [Autoliv PSS-2 sheet, 01/2026](https://www.autoliv.com/sites/autoliv/files/2026-02/PSS-2_Tech_Sheet_2026.pdf), p. 1.
- By hand, the stored energy in that test is ½ × 60 µH × 1,400² = 59 J, inside its 120 J rating.
- Price: the maker quotes on request. Search listings for replacement cutters ran from $15 to $119. Confidence low; the types were not matched.
- Failure modes to plan for: an unnoticed broken igniter wire, and no way to test the full function. The sheet allows a check current below 100 mA, so the wire can be tested.
- A pyrotechnic part also brings transport and storage rules. We did not look them up.

**F15. When a contactor fails, it is mostly the dangerous way.**
- Value: ABB counts 73% of failures of its safety contactors under motor load as dangerous, meaning they do not open. 10% have failed that way after 1.3 million cycles, for types up to 370 A.
- Source: [ABB application note 1SBC100226M0201](https://library.e.abb.com/public/466ae44ef6574d4da08c1b6dc8e0fd9e/1SBC100226M0201%20_%20Application%20Note%20Functional%20safety%20and%20reliability%2006%202021_edited.pdf), p. 17.
- Type: maker's specification. Confidence: medium for us. These are alternating-current contactors at half load, not sealed DC types.
- Useful part: "mirror contacts", a second small contact that shows whether the main one opened. ABB allows up to 99% fault detection with them. The GV24 offers an auxiliary contact. Order it, and read it at every start.
- Affects: topics/STOPBOARD.md line 249, "Contactor drops when asked".

**F16. Cheap 48 V relays are not what their name says.**
- "48 V" in a listing is usually the coil. TE's HCR 200 page says up to 48 V and 200 A. But the [HCR sheet](https://www.farnell.com/datasheets/73847.pdf) lists switching at 12 and 24 V only, and says to ask about 42 V loads. Panasonic's 40 A type AHES4193 breaks only [5 A at 110 V DC](https://na.industrial.panasonic.com/products/relays-contactors/mechanical-power-relays/lineup/high-capacity-dc-cutoff-relays/series/1898/model/2003).
- Type: maker's specification. Confidence: high.
- Meaning: read the DC curve at 40 V or more, never the headline.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| topics/FAULTTREE.md 84 | No stop path removes the drag of a shorted transistor | True for our paths. Phase switches do (F10) |
| topics/ROBOTSTOP.md 128 | A switch per joint is not designed or priced | A close open design is published, by mjbots (F9) |
| ARCHITECTURE.md 129, 145 | A contactor needs about 10 ms | 12 ms at most for GV24, 20 ms for G9EN-1 (F3). STOPBOARD line 299 already uses 12 |
| topics/MINCUSTOM.md 59 | Contactor path 42 ms, with 10 ms to open | 44 ms with the GV24's 12 ms. Small change |
| topics/SHORT.md 124 | GV24 is rated to break 3,000 A | At 400 V and for **one cycle** (sheet p. 1) |

**Evidence against our current advice.** We want the branch cut to remain the backup. ROBOTSTOP found that a shared cut fells many more stepping robots than a joint cut. If the mjpower-ss passes its test, our own branch board may not be needed at all. That would save part of the 162 to 202 hours in STOPBOARD line 15. This is a possibility, not a result: nobody has published its opening time as far as we found, and it cannot tell us that its transistor has shorted, as far as we know.

## What remains unknown

- Measured opening time, trip level and failure behaviour of the mjbots boards, and how the mjpower-ss switch input is wired.
- Drag of our motor with exactly one shorted transistor.
- Shock at the joints of a walking robot this size.
- Prices of GV24, G9EN-1 and PSS-2 from their makers or a main distributor. For the G9EJ-1-E, search listings showed about $23 to $36. G9EN-1 may be discontinued: a search summary of Omron's page said so, and we could not open it.
- Whether any legged robot has a mechanical cut for each joint. One web search found patents on per-joint dynamic-brake relays, but no legged robot. That is too little searching to say nobody does it.
- DC failure rates of sealed contactors. One search found none published.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**E1. Does the mjpower-ss open fast enough, and in every fault?**
- Why: it could replace a board we would have to design.
- Method: bench supply with a current limit, 1 mF and a resistor as load, no motor. Measure from the switch input to falling output current. Repeat at 5, 20 and 40 A, and with one transistor bridged by a wire to imitate a short. Then feed current backwards.
- By hand: the chip should open in well under 1 ms. Then 1 mF with a 1 Ω drain falls from 37.8 to 8 V in 1 ms × ln(37.8/8) = 1.6 ms.
- Would change our minds: over 5 ms, no hint of the bridged transistor, or damage from the backward current.
- Load: hardware. Priority: high.

**E2. How hard does one shorted transistor brake our motor?**
- Why: it decides whether phase switches are worth another look.
- Method: circuit simulation of the M8325s at 0.5 to 12 rad/s of joint speed, one transistor shorted, others off, with and without supply.
- By hand: below the full short's 0.19 N·m per rad/s at the motor.
- Would change our minds: average drag above 30 N·m at the joint at walking speed, enough to fell a balancing leg.
- Load: light. Priority: medium.

**E3. Should our stop board short the motor when the brake does not grip?**
- Why: 10 of 10 simulated legs fell when a knee brake failed.
- Method: repeat that WHOLELEG fault with the three low transistors held on after the stop.
- By hand: a 17.3 N·m load sinks at 0.40 rad/s; a knee at 32 N·m sinks at 0.74 rad/s. Heat at 32 N·m: 26 A, so 1.5 × 26² × 0.024 = 24 W.
- Would change our minds: legs still fall in the same time. It also needs a working drive, so it cannot help after a reset.
- Load: heavy. Priority: high.

**E4. Do contacts stay put in a landing?**
- Why: only if a relay is ever placed in a leg.
- Method: read peak acceleration from existing landing runs, then compare with 10 g and 25 g.
- By hand: a 20 mm drop reaches √(2 × 9.81 × 0.02) = 0.63 m/s. Stopping in 5 ms, a guess, is 126 m/s² or 13 g.
- Would change our minds: under 5 g everywhere.
- Load: light. Priority: low.

## Sources opened

| Source | What we read |
|---|---|
| Omron G9EN-1 sheet (Farnell copy) | Ratings, notes, all charts |
| Sensata GV24 sheet and Gigavac GV120 sheet (copies in the project) | Ratings, coil tables, life charts, direction note |
| TE EV200AAANA product sheet | Ratings only. It has no break or release data, so we used none |
| TE HCR sheets (two editions) | Contact and coil data |
| Autoliv PSS-1 and PSS-2 sheets, 01/2026 | Full first pages |
| ABB 1SBC100226M0201 | Pages 17–18 |
| TI SLLA397 | Both technical pages |
| TI CSD19532Q5B | Resistance and pulse energy |
| US 8,169,174 and US 9,438,148 | Page-reader summaries of the patent pages. The second treats stray currents through phase relays |
| mjbots power_dist: README, reference, errata, `power_dist.cc`, mjpower-ss schematic file | Read through a page reader. The code and the schematic were cut off; of the schematic we saw the symbol list only |
| TI TPS2490 sheet, SLVS503F | Limits, gate current, delays, latch behaviour |
| TE notes on coil suppression and arcs | Text only |
| University of Maryland thesis on relay welding | Abstract only |
| Panasonic AHES4193 page | Contact, release and weight data |

**Could not open:** Omron G9EJ sheet and product page, Schurter APO page, Panasonic HE-V sheet, a US defence report on relay failures (AD0621074), mjbots shop pages. Figures marked "listing" or "search" come from search summaries, not from a page we read.
