# Fuses, contactors, connectors and cable for a battery that can give 840 A or more

**Fit one main fuse at the battery's plus terminal, before the contactor and before any connector. Our pages have no such fuse.** Choose it for the current it must break, not only for the current it must carry. Eaton class T (JJN) is a sound family: 160 V and 20 kA of direct current for 15 to 600 A sizes. The size cannot be fixed until a pack is chosen.

**840 A is not a worst case.** It comes from a guessed 45 mΩ. By hand, two or three high-power 21700 cells in parallel already reach it. Two published tests gave peaks about 1.1 times, and 1.4 to 1.6 times, what the cells' stated resistance predicts.

**A fuse does not stop an arc.** At 37.8 V a drawn arc can continue across a gap of several millimetres while the current stays below normal load. Neither our fuses nor our 140 A switch trip would see it.

Written 2026-12-23, Eastern time. Reading and hand arithmetic only. We built and measured nothing. Web search ran out part-way and several sites refused us, so the [gaps](#what-remains-unknown) matter.

## Terms

- **Prospective current:** what a short would draw if no fuse were there. Battery voltage divided by the total resistance of the loop.
- **Breaking (interrupt) rating:** the largest current a fuse or contactor is tested to stop, at a stated voltage. Above it, the part may burst or keep conducting.
- **Minimum breaking capacity:** the smallest overcurrent a fuse is tested to stop. Some fuses have a gap between "rated" and "can safely clear".
- **I²t:** current squared times time, in A²s. It measures melting energy per ohm.
- **Time constant, L/R:** loop inductance divided by loop resistance. A larger one makes direct current harder to stop.
- **Contactor:** a large relay for the main supply.
- **DC and AC resistance of a cell:** the DC figure is taken over seconds, the AC figure at 1 kHz. A sudden short starts nearer the AC figure, which is lower.

## What it would change in our design

1. **Add a main fuse at the pack terminal.** Order: battery, main fuse, contactor, branch fuses, branch switches. Today a short in the contactor, its cable or the pack plug has no fuse in front of it.
2. **Do not order the main fuse yet.** No size is supported. JJN-200 was sized from 358 A, a sum of all peaks, and the second reviews dropped it. See finding 6.
3. **Set a pack resistance window.** A stiff pack can exceed the contactor. A weak, cold or nearly empty pack can leave a big fuse unmelted for seconds. Both ends need checking.
4. **Keep the GV24 as the contactor candidate, with two conditions:** it sits behind the main fuse, and its maker confirms breaking current in *both* directions. Braking joints reverse the current.
5. **Do not use one XT90PW for a heavy branch.** Its 45 A rating is below our 77 A peak. We have no published rating for a 77 A burst.
6. **Never use a plug as the switch.** Open the electronic switch or contactor first, check that current is zero, then unplug.
7. **Check slow overloads of the wire,** not only shorts. Our wire sum stops being valid after roughly 10 to 15 s.

## Findings

### 1. The 840 A figure is reached by an ordinary small pack

- **Value:** nine cells in series at 37.8 V, before any wiring:

| Cells in parallel | P42A, DC 16 mΩ | P42A, AC 10 mΩ | P45B, AC 7 mΩ typical |
|---:|---:|---:|---:|
| 1 | 263 A | 420 A | 600 A |
| 2 | 525 A | 840 A | 1,200 A |
| 3 | 788 A | 1,260 A | 1,800 A |
| 4 | 1,050 A | 1,680 A | 2,400 A |
| 6 | 1,575 A | 2,520 A | 3,600 A |

- **Arithmetic:** 37.8 V ÷ (9 × 16 mΩ) = 37.8 ÷ 0.144 = 263 A per string. 37.8 ÷ 0.090 = 420 A. 37.8 ÷ 0.063 = 600 A. The AC figures are typical values, not limits.
- **Wiring helps:** four P45B in parallel with 5 mΩ of wiring gives 37.8 ÷ (0.01575 + 0.005) = 1,822 A.
- **Source:** Molicel INR-21700-P42A data sheet p. 1, typical impedance (10 mΩ at 1 kHz, 16 mΩ at 10 A for 1 s). Molicel P45B public product sheet 1.2, p. 1 (7 mΩ typical, alternating current, 30% charge). Stored as `docs/datasheets/library/molicel_inr21700-p42a.pdf` and `cells_molicel_p45b.pdf`.
- **Evidence:** cell resistance is maker's specification. Pack current is our estimate.
- **Confidence:** medium. The sum is simple. Cell links, temperature and charge change it.
- **Affects:** `topics/SHORT.md`, `topics/REGEN.md`, `RECOMMENDATION.md`.

### 2. Measured peaks can beat the "voltage over resistance" sum

- **Claim:** externally shorted cylindrical cells peaked at 61 to 70 A into a 50 mΩ load.
- **Conditions:** full charge, 4.2 V, sampled at 1 kHz for the first 3 s. Fresh cells averaged 44 mΩ inside, measured at half charge.
- **Our comparison:** 4.2 V ÷ (0.044 + 0.050) = 44.7 A. The measured peaks are 1.37 to 1.57 times that.
- **Aged cells did not give less.** The 70 A peak came from an aged cell. The paper saw no trend with capacity loss.
- **Source:** Juarez-Robles and others, *J. Electrochem. Soc.* 168, 050535 (2021), "External short test", PDF pp. 3 and 9. [Open paper](https://iopscience.iop.org/article/10.1149/1945-7111/ac001f/pdf).
- **Evidence:** measured by the authors. The ratio is ours.
- **Confidence:** medium. These cells have far more resistance than ours and a built-in protective element (PTC). The ratio may differ for ours.
- **Affects:** `topics/SHORT.md`. Allow 1.6 times the DC sum when choosing a breaking rating. That is a rough allowance: the peaks came from aged cells and the 44 mΩ from fresh ones. Finding 13 is evidence that this may be too cautious.

### 3. Single cells have been measured near 1,000 A and far above

- **Claim A:** shorted commercial cells peaked "at around 1000 A". **Source:** Larsson and Mellander, *J. Electrochem. Soc.* (2014), abstract only, [DOI](https://doi.org/10.1149/2.0311410jes).
- **Claim B:** 10 Ah pouch cells and tiny coin cells first gave a current of 274 C, then 50 to 60 C. "C" is current divided by capacity. For a 10 Ah cell 274 C would be 2,740 A, and 50 to 60 C would be 500 to 600 A. **Source:** Kriston and others, *J. Power Sources* (2017), abstract only, [DOI](https://doi.org/10.1016/j.jpowsour.2017.06.056).
- **Evidence:** measured by the authors. The conversion to amperes is ours. The abstract does not say which of the two cell sizes gave 274 C.
- **Confidence:** medium for A, low for the 2,740 A figure.
- **Meaning:** the first peak is much larger than the current a second later. A meter that samples slowly will miss it.
- **Affects:** `topics/SHORT.md`. The 7.6 kA stiff-pack case is a reasonable design case, not an exaggeration.

### 4. Class T fuses fit the voltage and current. The sheet leaves one hole

- **Value:** JJN 15 to 600 A: 160 V DC, 20 kA DC. JJN 700 to 1,200 A: 170 V DC, 100 kA DC.
- **Margin:** 20 kA covers a 37.8 V loop down to 37.8 ÷ 20,000 = 1.9 mΩ.
- **Source:** Eaton Technical Data 1025, December 2016, p. 1 (`independent/commercial/data/raw/short/jjn16.pdf`).
- **The hole:** the sheet gives no DC time constant and no minimum breaking capacity. It prints average melting time, not total clearing time.
- **Why it matters:** Mersen says the minimum depends on voltage and time constant, and is 3 to 15 times the rated current for its storage fuses (Application Guide for Energy Storage, PDF p. 11). We do not know the DC figure for a JJN.
- **An older sheet reads differently.** The 2004 edition has a footnote ending in 10 kAIC, which most naturally belongs to the 601 to 1,200 A sizes (`docs/datasheets/bussmann_jjn.pdf`, p. 1 of data sheet 1025). Confirm the current edition before buying. We could not download it.
- **Evidence:** maker's specification. **Confidence:** high for the printed ratings, low for behaviour at small overloads.
- **Affects:** `topics/SHORT.md`, `topics/STOPBOARD.md`.

### 5. Common bolt-down and board fuses are weaker, and voltage is the trap

| Fuse | DC voltage | Breaks | Enough for 840 A at 37.8 V? | Read where |
|---|---:|---:|---|---|
| Littelfuse MIDI 498 | 32 V | 1,000 A | **No.** Voltage too low | Old data sheet, stored |
| Bel 0ACH | 32 to 80 V, by size | 1,000 A | **Barely.** 160 A of room. Tested only below 50 µs time constant | Data sheet p. 1 |
| Blue Sea MRBF | 58 V | 2,000 A at 58 V, 5,000 A at 32 V | Yes, but not for a stiff pack | Search index text of the maker's page. Page refused us |
| Littelfuse MIDI 70 V | 70 V | 2,500 A | Yes, but not for a stiff pack | Search index text of the maker's page. Certificate expired |
| Eaton JJN, 15 to 600 A | 160 V | 20,000 A | Yes | Data sheet 1025 p. 1 |

- **The trap:** one MRBF fuse loses 60% of its breaking rating between 32 V and 58 V. A 12 V boat rating says nothing about 37.8 V.
- **A second reason to reject the Bel fuse:** 1 µH in a 5 mΩ loop has a time constant of 200 µs, four times its test condition. 1 µH in 45 mΩ has 22 µs, which is inside it. The 1 µH is an estimate.
- **Evidence:** maker's specification. **Confidence:** high for MIDI 498, Bel and JJN. Low for the two we could not open.
- **Affects:** `topics/SHORT.md` "Rejected".

### 6. A main fuse has a window, and a weak pack can fall below it

Melting times are read by eye from the average curve in Eaton 1025, p. 3, about ±15% in current. Below 10 ms we hold I²t constant.

| Fault current | JJN-60 | JJN-100 | JJN-200 |
|---:|---:|---:|---:|
| 300 A | about 40 ms | about 2 s | about 200 s |
| 525 A | 6 ms | about 24 ms | about 4 s |
| 840 A | 2.3 ms | 5.4 ms | about 70 ms |
| 1,050 A | 1.5 ms | 3.5 ms | about 22 ms |
| 2,100 A | 0.4 ms | 0.9 ms | 3.4 ms |

- **Arithmetic at 840 A:** JJN-60 melts at 400 A in 10 ms, so I²t = 400² × 0.01 = 1,600 A²s, and 1,600 ÷ 840² = 2.3 ms. JJN-100: 620² × 0.01 = 3,844 A²s, giving 5.4 ms. JJN-200: between 780 A at 0.1 s and 1,230 A at 0.01 s, read on log paper, about 70 ms.
- **Load it must carry:** 4 heavy branches × 77 A + 2 arm branches × 23 A + 4.2 A = 358 A, if everything peaks together. JJN-100 melts in under 1 s there. JJN-200 lasts some tens of seconds.
- **358 A is an upper estimate.** Our stored robot runs draw at most 41.6 A (`studies/robotpack/results/`). They cover no running or stumbling. The true figure could allow a smaller fuse, which is safer.
- **Selectivity,** meaning only the nearest fuse opens: JJN-200 needs 1,230² × 0.01 = 15,100 A²s to melt, 9.5 times a JJN-60. That looks comfortable. It compares melting only, not clearing.
- **Weak pack:** a single string of P42A gives 263 A by the DC figure. A JJN-200 may take minutes to melt, or not melt at all. The cells would overheat first. A large main fuse therefore needs a pack that can melt it, or a protection circuit that opens sooner.
- **Evidence:** maker's curve plus our estimate. **Confidence:** medium for times, low for the final size.
- **Affects:** `topics/SHORT.md` item 5, `topics/STOPBOARD.md`.

### 7. The contactor is safe only inside limits, and one direction is unproven

- **Values, Sensata GV24:** breaks 3,000 A at 400 V, once. Withstands 4,000 A for 20 ms. Lets go in at most 12 ms.
- **Direction:** the life and best breaking apply to current from A1(+) to A2(−). For the other direction the maker asks to be consulted.
- **Our case:** braking joints push current back into the battery. A contactor that opens during braking may have to break in the unproven direction.
- **Inductance:** the life rating assumes at most 27 µH in the circuit. We have not calculated ours.
- **Do not add a diode across the coil.** The sheet warns that extra coil suppression can slow release and spoil breaking ability.
- **Source:** Sensata GV24 sheet, 2022, pp. 1, 2, 5 and 6 (`independent/commercial/data/raw/short/gvrs.pdf`).
- **Stiff pack:** with 5 mΩ and 1 µH, current rises as 7,560 A × (1 − e^(−t/200 µs)). A JJN-60 would melt after about 185 µs at about 4.6 kA. A JJN-200 would let about 7 kA through. Both pass the 4,000 A withstand figure, though for far less than 20 ms.
- **Why peak matters:** large currents push contacts apart. Mersen's guide shows this repulsion and contact welding as limits a fuse must stay under (PDF p. 12).
- **Evidence:** maker's specification, plus our estimate for the rising current. **Confidence:** high for ratings, low for the stiff-pack outcome.
- **Affects:** `topics/SHORT.md`, `topics/STOPBOARD.md`, `ARCHITECTURE.md`.

### 8. Fuse and contactor must cover each other's gaps

- **Claim:** no single device covers everything from no load to a dead short. The contactor must break every overcurrent below the fuse's minimum. The fuse must act before the contactor is damaged.
- **Rules it gives:** breaking rating above the available fault current. Fuse rated at least 1.25 times the RMS current. Fuse fitted at the storage end of the circuit, next to it.
- **Source:** Mersen, Application Guide for Energy Storage, PDF pp. 6, 11, 12, and the American code summary on p. 13 ([maker's file](https://mersen.com/sites/default/files/medias/PIM/files/BR-Guide-EES-Mersen-EN.pdf), SHA-256 starts `9881f382b611ce6e`).
- **Scope:** written for large stationary storage up to 1,500 V class systems. The logic carries over. The code clauses may not apply to a robot.
- **For us:** at 840 A the contactor opens in 12 ms, sooner than a JJN-200 melts. So the contactor really may have to break 840 A. The GV24's 3,000 A covers that. The GV21 is not shown to.
- **Evidence:** maker's guidance. **Confidence:** high for the principle.
- **Affects:** `topics/STOPBOARD.md`, `topics/SHORT.md`.

### 9. At 37.8 V an arc can hold across millimetres

- **Measured:** a university group pulled automotive plug contacts apart at 188 mm/s. At 48 V with a 0.3 Ω load the arc started at 13 V and reached 18 mm before it went out.
- **Their fitted formula:** arc volts = 11 + 8.52 × ln(1.3 × d + 1) + 2 × d ÷ i, with gap d in mm and current i in A. They checked it at 30, 48 and 60 V.
- **Source:** TU Dortmund, 2018 (ESARS), 48 V arc model paper, equation 2, table 1, figures 8, 13 and 14 ([paper](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2018/2018_ESARS_State_Transition_Based.pdf)).
- **Our use of it,** for a plain resistor load, largest gap that still holds an arc:

| Case | Load | Gap, by formula | Most power in the arc |
|---|---:|---:|---:|
| 9 cells, 37.8 V, 25 A | 1.51 Ω | about 6 mm | 236 W |
| 8 cells, 33.6 V, 25 A | 1.34 Ω | about 4 mm | 210 W |
| 9 cells, 77 A heavy branch | 0.49 Ω | about 8 mm | 727 W |

- **Arithmetic:** the current-dependent part costs at least 2 × √(2 d R) volts. At d = 5.8 mm and R = 1.51 Ω: 11 + 8.52 × ln(8.54) + 2 × √17.5 = 11 + 18.3 + 8.4 = 37.7 V, just under 37.8 V. Peak arc power is V² ÷ 4R.
- **The formula flatters the arc.** For their 48 V, 0.3 Ω case it gives about 24 mm, against 18 mm measured. Read our gaps as upper values.
- **Why no fuse helps:** a series arc adds voltage drop, so current falls *below* normal.
- **A short through an arc is different.** With 45 mΩ in the loop the arc could take up to 37.8² ÷ (4 × 0.045) = 7.9 kW. This is a calculated upper limit.
- **Evidence:** measured at 48 V. Our cases are estimates. **Confidence:** medium.
- **Affects:** `topics/PACKAGE.md` (9 against 8 cells), `topics/STOPBOARD.md`, `topics/REGEN.md`.

### 10. Evidence against finding 9: big capacitors help put series arcs out

- **Claim A:** the same group showed that the ringing between wire and load capacitor can drive arc current through zero, which ends the arc. With 28 µH and 2.65 Ω at 48 V, 80 µF let the arc go on. 320 µF ended it. A companion test died within 50 µs. **Source:** TU Dortmund, 2018, model-based analysis, figures 13 to 16 ([paper](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2018/2018_ESARS_Model-based_analysis.pdf)).
- **Claim B:** NASA found series arcs hard to sustain at 28 V with large load capacitance. Copper against copper did not arc repeatably. **Source:** Malone, NASA 20250003153 (2025), arc test section ([paper](https://ntrs.nasa.gov/api/citations/20250003153/downloads/Malone_Ppr_SAFDI_ITECEATS2025_20250003153.pdf)).
- **For us:** we assume about 1 to 2 mF at the drives of a branch, more than either test value. That should help when a branch plug opens. It does not help on the 24 V brake wires, or when the arc is a short to ground.
- **It is not proof.** A drive under torque control draws constant power, not a constant resistance. We did not work that case out.
- **Evidence:** measured. **Confidence:** medium for the mechanism, low for our robot.
- **Affects:** `topics/STOPBOARD.md`.

### 11. One XT90PW is too small for a heavy branch, and must not be pulled live

- **Value:** 45 A with up to 85 K of heating. 150 V DC. Contact resistance at most 1.2 mΩ. 100 matings. The sheet forbids mating or unmating under power.
- **Source:** Amass XT90PW-M specification, version 2026V0E, p. 1 (`docs/datasheets/amass_xt90pw-m.pdf`).
- **Heat at our 77 A peak:** 77² × 0.0012 = 7.1 W per contact at the resistance limit, about 14 W per plug. At 45 A it is 2.4 W per contact.
- **In a short:** 840 A for 2.3 ms puts 840² × 0.0012 × 0.0023 = 1.9 J in each contact. Behind a JJN-200 for 70 ms it is 59 J. The sheet gives no short-time rating, so we cannot say if contacts weld.
- **This is the circuit-board version.** The cable version may differ. Shops commonly quote 40 A continuous and 90 A for a moment. We did not open a maker's sheet for that.
- **XT90-S,** the anti-spark version: the drive maker says it protects against the connection surge only if it is mated last (`independent/commercial/vendor/moteus/docs/guides/electrical-setup.md:75-77`). It is not a disconnect switch.
- **Evidence:** maker's specification, plus our estimate. **Confidence:** high for the ratings.
- **Affects:** `topics/SHORT.md`, `topics/STOPBOARD.md`.

### 12. The wire is covered in a short, but not proven in a slow overload

- **Method:** if no heat escapes, copper with ordinary plastic insulation takes about (115 × area in mm²)² A²s. The same factor is in our `studies/short/branch.py`.
- **By hand, the factor checks:** √[(3.45×10⁻³ × 254.5 ÷ 17.24×10⁻⁶) × ln(394.5 ÷ 304.5)] = √(50,930 × 0.259) = 115, for 70 to 160 °C.

| Wire and fuse | Wire limit | Fuse needs, fast | Fuse needs, slow |
|---|---:|---:|---:|
| 5.26 mm² (10 AWG), JJN-60 | 366,000 A²s | 1,600 A²s | about 270,000 at 10 s; 590,000 at 30 s |
| 2.08 mm² (14 AWG), JJN-30 | 57,200 A²s | 580 A²s | about 10,000 at 1 s; 61,000 at 10 s |

- **Meaning:** shorts have a margin of about 100 to 230 times. Beyond about 10 to 15 s the simple sum no longer protects us. The wire then survives only if it sheds heat, and a bundle in a leg sheds little.
- **Steady heat:** 5.26 mm² has 17.24 ÷ 5.26 = 3.3 mΩ per metre at 20 °C. A JJN-60 can carry 90 A for about 5 minutes, which heats the wire by 90² × 0.0033 = 27 W per metre.
- **Evidence:** estimate, using the maker's fuse curve. The copper constants are standard textbook values and we opened no source for them. **Confidence:** medium.
- **Affects:** `topics/SHORT.md:122`.

### 13. A measured 16-cell module agrees with the simple sum, and shows how slow cell protection is

- **Measured:** 16 cells in parallel (Moli ICR18650J), 25 °C, 10 mΩ external short. Current peaked near 280 A and was still near 220 A after 10 s. The cells' own PTC elements cut in at about 12 s. Peak and 10 s values are read by eye from the graph.
- **The authors' view:** peak current was readily predicted from cell and short resistance.
- **Our check:** their fit gives 92 mΩ per cell at 25 °C, and we read about 20 mΩ for the PTC. (92 + 20) ÷ 16 = 7.0 mΩ, plus 10 mΩ = 17 mΩ. 4.2 V ÷ 17 mΩ = 247 A. Measured is about 1.13 times that.
- **Evidence against finding 2:** here the simple sum was nearly right. Finding 2 gave 1.4 to 1.6. We keep 1.6 for choosing breaking ratings only, because the JJN has room for it. It is not a law.
- **Do not count on cell protection.** Twelve seconds is thousands of times slower than a fuse at high current. The same slides say PTC elements proved ineffective in high-voltage batteries, and link a 2004 cargo fire to a shorted 66-parallel, 2-series battery. Our cells' sheets do not mention a PTC in the parts we read.
- **Source:** NREL slides 44617 (2009), pp. 2, 7, 14, 17 and 18 ([file](https://docs.nlr.gov/docs/fy09osti/44617.pdf)).
- **Evidence:** measured by a test company, published by NREL. The ratio is ours. **Confidence:** medium. Old, higher-resistance cells.
- **Affects:** `topics/SHORT.md`.

### 14. A half-hearted short can be worse than a dead one

- **Claim:** for a short *inside* an 80-cell pack, NREL's model gave about 150 °C at 10 mΩ, but 525 °C at 20 mΩ and 595 °C at 30 mΩ. The last two mean thermal runaway, a self-heating cell fire.
- **Reason:** the dead short trips the PTC elements quickly. The weaker one keeps heating.
- **The outside case was mild:** the same 10 mΩ short outside the pack reached 97 °C in the model, which agreed well with an experiment.
- **For us:** this supports finding 6. A main fuse that melts at once in a dead short may sit idle during a weaker, hotter fault. No outside fuse sees a short inside the pack.
- **Source:** NREL slides 49864, pp. 24, 30 and 36 ([file](https://docs.nlr.gov/docs/fy11osti/49864.pdf)).
- **Evidence:** the authors' simulation, checked by them against one outside-short experiment. **Confidence:** medium for the direction, low for transfer to our cells.
- **Affects:** `topics/SHORT.md`, `library/battery/fire.md`.

## Contradictions with our existing pages

| File and line | What it says | What we found |
|---|---|---|
| `topics/STOPBOARD.md:34` | Order is battery, contactor, fuse | The fuse belongs at the source, before the contactor (finding 8). As drawn, a short at the contactor or its cable has no fuse |
| `topics/SHORT.md:109` | 45 mΩ gives 840 A; 5 mΩ gives 7.6 kA | The sums are right. 45 mΩ is a guess, and it is not cautious. Two P42A in parallel reach 840 A by their AC resistance (finding 1), and measured peaks ran 1.1 to 1.6 times the DC sum (findings 2 and 13) |
| `topics/SHORT.md:124` | GV24 is enough if battery and wiring exceed 12.6 mΩ | True for breaking in the rated direction. It leaves out reverse current while braking, the 27 µH condition, and the 4,000 A withstand (finding 7) |
| `topics/SHORT.md:122` | The fuse protects the wire if it is thick enough, checked for short circuits only | Agrees. We add where the check ends: about 10 to 15 s (finding 12) |
| `topics/SHORT.md:121` | JJN breaks 20 kA DC | Agrees with the 2016 sheet. The sheet states no DC time constant and no minimum breaking capacity (finding 4) |
| `RECOMMENDATION.md:73` | Every branch gets a fuse, diodes and a clamp | Right, but no main fuse is listed. `topics/SHORT.md:151` already lists it as open work |

**Evidence for our current advice:** JJN fuses hold up. Rejecting MIDI 498 and Bel 0ACH holds up. "Do not buy the battery yet" holds up more strongly than before.

## What remains unknown

- **A measured short of a pack like ours.** We found none for 8 to 10 cells in series with a stated peak, resistance and time. The nearest is one 16-parallel module (finding 13). We made about two dozen web searches and 3 scholarly-index queries before the shared search limit ran out. This is "not found", not "does not exist".
- **The most relevant paper we know of is unread:** an Enatel paper on shorting lithium batteries in telecom circuits. The page check was refused twice.
- **JJN at low DC overcurrent:** minimum breaking capacity, total clearing time, and the test time constant.
- **GV24 in reverse,** and what happens to it at 5 to 7 kA for under 1 ms.
- **Loop inductance** of the pack, cable and contactor. We used 1 µH as an estimate.
- **The whole robot's heating (RMS) battery current,** and its peak in harder motions than the stored runs. Without them the main fuse cannot be sized.
- **What a pack's own protection board does.** It may open first, at a current and time we do not know, and it may not survive a hard short.
- **Safe steady current of the cable** in a warm bundle inside a limb. We opened no table for it.
- **Prices and stock.** Not checked.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. Whole-robot battery current.**
- Question: what are the peak, 0.1 s, 1 s, 10 s and RMS battery currents?
- Why: it sets the smallest main fuse that does not open by mistake.
- Method: read the stored peaks in `studies/robotpack/results/`. Then log current over time, with one harder motion. Compare with the fuse curves.
- Expected by hand: a peak near the stored 41.6 A, far below 358 A.
- Would change our minds: an RMS above 160 A, since 1.25 × 160 = 200 A rules out a JJN-200.
- Load: light if the runs stored currents, otherwise heavy. Priority: high.

**Card 2. Fuse, contactor and pack window.**
- Question: over which pack resistances do main fuse, branch fuse and contactor all stay inside their ratings?
- Why: a stiff pack endangers the contactor, a weak one leaves the fuse unmelted.
- Method: calculate shorts at the pack, the contactor output and the branch end. Use 3 to 150 mΩ and 0.5 to 10 µH. Add the 1.6 factor of finding 2.
- Expected by hand: trouble below about 12.6 mΩ (contactor) and above about 70 mΩ (JJN-200 slower than about 4 s).
- Would change our minds: no window left at all. Then use a protection circuit that opens on current, or a smaller fuse with limited motion.
- Load: light. Priority: high.

**Card 3. Real loop resistance and inductance, without a short.**
- Question: what are R and L of the chosen pack and cable?
- Why: every number here depends on the guessed 45 mΩ and 1 µH.
- Method: on a bench with no motor or joint, use a fused, current-limited load step within the cell's rating. Record voltage and current at 1 MHz or faster. Never short the pack.
- Expected by hand: for four cells in parallel, about 18 to 36 mΩ plus wiring.
- Would change our minds: under 12.6 mΩ in total.
- Load: hardware. Priority: medium, after a pack is chosen.

**Card 4. A real short, by a battery test laboratory.**
- Question: what are the true peak and the clearing time with the chosen fuse?
- Why: findings 2 and 3 show that sums can be low.
- Method: a professional laboratory with a blast enclosure. Not a home test. Sample at 100 kHz or faster.
- Expected by hand: between 1.0 and 1.6 times the DC sum. Clearing longer than the melting time, by an unknown amount.
- Would change our minds: a peak above 3,000 A, or a fuse that opens but keeps arcing.
- Load: hardware, external cost. Priority: medium. Ask the pack and fuse makers for existing reports first.

**Card 5. Arc when a branch plug opens.**
- Question: does our capacitor bank put out a series arc at 37.8 V while drives draw constant power?
- Why: findings 9 and 10 point in opposite directions.
- Method: simulate the Dortmund arc formula with 1 to 50 µH of wire, 0.1 to 2 mF, capacitor resistance, and a constant-power load.
- Expected by hand: the arc starts at 11 to 13 V. It goes out quickly with 1 mF or more and low capacitor resistance.
- Would change our minds: a stable arc at normal load. Then arc detection or 8 cells gains weight.
- Load: light. Priority: medium.

**Card 6. Questions for the makers.** This needs the owner's decision, since it means writing to people.
- Eaton: JJN minimum DC breaking capacity and clearing I²t at 38 V, with 0.02 to 1 ms time constant.
- Sensata: GV24 breaking current from A2 to A1, and withstand at 7 kA for 0.5 ms.
- Load: none. Priority: high before any purchase.

## Sources

**Opened and read**

| Source | What we read |
|---|---|
| Eaton Technical Data 1025, December 2016 | p. 1 ratings, p. 3 melting curves, p. 4 current-limiting curves (given for alternating current only) |
| Cooper Bussmann data sheet 1025, 2004 | p. 1 ratings footnote |
| Sensata GV24, 2022 | pp. 1, 2, 5, 6: ratings, coil table, notes, direction of current |
| GIGAVAC GV200 and GV120 | Application notes on direction, inductance and coil suppression. Same wording as the GV24 |
| Mersen, Application Guide for Energy Storage | Selection rules, breaking ratings, contactor coordination, code summary |
| Molicel P42A data sheet and P45B public product sheet 1.2 | Cell resistance |
| Amass XT90PW-M specification, 2026V0E | p. 1 ratings and warnings |
| Bel 0ACH and Littelfuse MIDI 498 | p. 1 ratings of each |
| Juarez-Robles and others, 2021 | External short method and results |
| TU Dortmund, two papers, 2018 | Arc formula, measurements, extinction by capacitors |
| Malone, NASA, 2025 | Arc test section |
| NREL slides 44617 and 49864 | Measured 16-cell short, model, pack short cases |
| moteus electrical setup guide | Anti-spark connectors, braking, battery advice |
| `studies/short/branch.py` and `sources.tsv` | Our earlier assumptions |

**Abstract only, through the OpenAlex index**

- Larsson and Mellander, 2014. The publisher's page showed no more than the abstract.
- Kriston and others, 2017. The publisher's page was not reachable.

**Known only from search index text. Treat as unverified**

- Blue Sea MRBF product pages: connection timed out, then refused.
- Littelfuse MIDI 70 V product page: expired certificate.
- TE EV200 data sheet: the index says it breaks 2,000 A at 320 V, once. The TE file we could open does not contain that figure, so we do not use it.

**Could not open**

- Enatel, "Practical Results from Short Circuit Testing of Lithium Batteries in Telecom Circuits": page check refused twice.
- Kriston and others, full text: refused.
- Mersen technical note on fuses under DC: connection failed.
- Eaton's own current copies of 1025 and application note 10507: the links returned a web page, not a PDF.
- Vertiv paper comparing calculated and measured short-circuit currents of lead-acid batteries: timed out.
- mjbots power distribution board page: refused as too many requests. Its ratings are therefore not quoted.
