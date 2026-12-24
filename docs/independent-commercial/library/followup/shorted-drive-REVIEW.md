# Review: one drive shorts the battery, what its neighbours see

*2026-12-23. Review of [shorted-drive.md](shorted-drive.md). Reading and hand sums only. Nothing was built, simulated or measured. Wire and short resistances are still guesses.*

**The advice mostly survives: a fuse for the wire, firmware for the dip, no 24 switches yet.** The resistance ratio of 0.36, the three voltage limits and the latched fault all check out.

**Four points need changing:**

1. **"Neighbours should keep running" holds only for slow or still joints.** At 15.6 V a neighbour at full job speed can no longer drive its motor. It may also get a large current jolt when the supply returns.
2. **The fuse melts sooner than stated when many drives share one point.** The neighbours' capacitors help to melt it. With 24 drives the dip may be shallow.
3. **The 47 V kick is not an upper limit.** With 2 µH of shared cable, one neighbour could see about 60 V, above the board's 54 V.
4. **"You cannot slow the branch switch" is not proven.** The transistor's own chart seems to allow about 0.5 ms.

**A published source also warns against fuses alone.** Danfoss says slow fuses on a shared supply can end in a total blackout. The page missed it.

**Words.** *I²t*: current squared times time, in A²s; the melting dose of a fuse. *Generated voltage*: what a turning motor produces by itself. *Series resistance*: the resistance inside a real capacitor.

## Verdict per finding

| Finding | Verdict | Why |
|---|---|---|
| 1. Three voltage limits | **Holds** | Data sheet, schematic parts and code match |
| 2. Chip recovers, moteus does not | **Holds** | Data sheet and code match |
| 3. Neighbours stay on in the base case | **Too strong** | On, but not in control at speed (A) |
| 4. Published car-network study | **Numbers hold, summary leans** | The authors prefer electronic fuses for voltage (D) |
| 5. 30 A class T fuse fits | **Holds on paper** | Curve re-read; selectivity still open (E) |
| 6. 80 V blade fuses too weak | **Likely right** | Still only distributor text (F) |
| 7. Switch far faster, unproven | **Sums hold** | 2.1 mC ÷ 1.2 mF = 1.75 V. Source page agrees |
| 8. Cannot slow the branch switch | **Not proven** | The chart was not checked by the page. We checked it (G) |
| 9. Diode across the fuse | **Holds** | Article read; direction is right |
| 10. Nobody has published this | **Too narrow** | True for robots. Industrial guidance exists (D) |

## What we re-did and agree with

- All five divider cases, the ratios 0.36, 0.68 and 0.22, and all ten melting times.
- The Eaton curve on p. 3, read again by eye: about 240 A and 400 A at 10 ms. At 300 s the 30 A fuse is near 45 A.
- The joint drop: 56 rad/s², 0.00025 rad in 3 ms, 4.5 mm at the hand in 20 ms.
- The kick of 47 V, for the page's own inputs. We get 37.8 + 9.55 V at 72 µs.
- A neighbour's own fuse should survive. Its capacitor holds 0.86 J. Over a 10 mΩ lead that is at most 86 A²s, against 576 to melt.

## Findings

### A. A fast neighbour loses control at 15.6 V, and may be jolted afterwards

- **Claim:** "stays on" is not "stays in control".
- **Speed limit, by hand:** a joint at 12 rad/s turns the motor at 180 rad/s. Generated voltage is 0.083 ÷ 1.5 × 180 = **10.0 V** peak per phase. A 15.6 V supply can make at most 15.6 ÷ √3 = **9.0 V**. So above about 163 rad/s (10.9 rad/s at the joint) the motor drives current back towards the short.
- **Jolt, by hand:** the drive scales its output by a supply reading filtered at 2 Hz. In the dip its current loop raises the command to compensate. When 37.8 V returns, 9.0 V becomes 21.8 V, which is 12.8 V too much.
- The loop is set to 600 Hz, on 9.9 µH and 27 mΩ. A sudden step then gives a peak of about 11.5 A per volt, so roughly **150 A**. As torque that is 150 × 0.083 × 15 = 180 N·m at the joint for a few tenths of a millisecond.
- **Limits:** this ignores saturation, output limits and the time the supply takes to rise. All of these lower it.
- **Still joint:** 14 A × 27 mΩ = 0.4 V, so the jolt is only about 6 A. The page is right there.
- **Source:** `fw/bldc_servo_control.h` 589, 871–875 and 1901 (moteus `dfd74db`); motor and loop values in `joint/outside/data.py`.
- **Type:** code reading, estimate. **Confidence:** high for the 2 Hz filter, medium for the speed limit, low for 150 A.
- **Affects:** finding 3; cards 1 and 2.

### B. Neighbours' capacitors help to melt the fuse

- **Claim:** the page counts only battery current through the fuse. The capacitors' current goes through the same fuse.

| Neighbours at the shared point | First current from their capacitors | JJN-30 melts after | Page, with its 0.1 ms rise |
|---:|---:|---:|---:|
| 1 | 37.8 V ÷ 24 mΩ = 1,575 A, for about 20 µs | about 0.5 ms | 0.56 ms |
| 5 | 37.8 V ÷ 16 mΩ = 2,360 A | **about 0.3 ms** | 0.56 ms |
| 23 | 37.8 V ÷ 14.4 mΩ = 2,620 A | **about 0.1 to 0.2 ms** | 0.56 ms |

- **Working for 5:** the current falls from 2,360 A to 1,112 A with a time constant of about 61 µs. The extra dose is 2 × 1,112 × 1,250 × 61 µs + 1,250² × 30 µs = 170 + 48 = 218 A²s. The rest is (576 − 218) ÷ 1,112² = 0.29 ms.
- **Working for 23, capacitors alone:** 27.6 mF × 14.4 mΩ = 0.40 ms. The dose is 2,620² × 0.20 ms × (1 − e^(−2t ÷ 0.40 ms)). It reaches 576 A²s at t = 0.11 ms. The capacitors are then still at 37.8 × e^(−0.27) = **about 29 V**.
- **What this means:** "1.2 mF per drive gives almost no hold-up" is fair for one or a few neighbours. It is wrong for a whole robot on one point, until the arc time is added.
- **A bonus:** a branch fuse further up does not carry the capacitor current. That widens its gap to the joint fuse.
- **Limits:** no series resistance in the capacitors and no inductance in the bad drive's lead. Both slow the melting. The low end, 0.1 ms, is therefore optimistic.
- **Type:** estimate. **Confidence:** high for the direction, low for the times.
- **Affects:** sums 2 and 3; "It is too slow to hide the dip"; card 1.

### C. The kick could pass 54 V

- **Claim:** 47 V depends on 1 µH, one 1.2 mF capacitor and no series resistance.

| Case A, one neighbour, instant opening | Peak on its capacitor |
|---|---:|
| 1 µH shared (the page) | 47 V |
| 1 µH shared and 1 µH in the neighbour's lead | about 49 V |
| 2 µH shared | **about 60 V** |
| 2 µH shared, five neighbours, 22 mΩ | about 42 V |

- **Working for 60 V:** √(2 µH ÷ 1.2 mF) = 40.8 mΩ; damping 30 ÷ 81.6 = 0.37; peak at 90 µs is 0.51 × 42.6 = 21.8 V above 37.8 V.
- **Why 2 µH is fair:** `data.py` gives 2 µH of cable. The study it cites (`studies/regen/bus.py` 78–79) uses 1 µH twice. Where the shared point sits decides how much counts.
- **A second latch:** moteus compares one *unfiltered* reading with its 47.8 V limit. A brief kick above it sets the overvoltage fault. Ride-through firmware must handle this too, not only fault 33.
- **Bare drives are worse.** The 1.2 mF is an added part. The x1 schematic lists 36 ceramic parts of 4.7 µF, so roughly 0.17 mF by label.
- **Limits:** a real fuse opens over some time, and the x1's 51 V suppressor diode was not counted. Both lower the peak.
- **Source:** `fw/bldc_servo_control.h` 1786–1789; `hw/x1/bulk_capacitance.kicad_sch`; `power_input.kicad_sch` (SMBJ51D).
- **Type:** estimate, code reading. **Confidence:** high for the latch, low for the voltages.
- **Affects:** sum 5; card 2; card 3's "over 54 V" line.

### D. Published guidance leans further towards fast switches than the page says

- **Danfoss:** when one part of a shared direct-current supply shorts, its fuses take time to clear. The healthy inverters fall below their undervoltage trip, and everything stops. Fuses of healthy equipment often blow as well. Its remedy is to split the supply with a cutter it lists at under 5 µs.
- **Source:** [Danfoss DKDD.PB.102.B2.22](https://assets.danfoss.com/documents/241100/BE445847900037en-US0101.pdf), sections 3.1 and 3.2. **Type:** vendor claim, from a company that sells the cutter, for much larger machines. **Confidence:** medium.
- **Gerten and others:** we re-read the [authors' copy](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2023/FINAL_VERSION_Website.pdf). The figures of 5 V, 150 ms, 5.5 ms, 34 V, 26 V and 20 V are all there.
- **What the page leaves out (pp. 5–7):**
  - The authors conclude that electronic fuses are preferable for voltage stability.
  - Electronic fuses also kick: slightly over 29 V, against about 34 V.
  - Even with them, one network dipped to about 5 V for up to 100 µs.
  - One electronic fuse tripping another was *measured*, not only simulated.
- **Affects:** findings 4 and 10; STATUS.

### E. The arc is probably short, and selectivity is still open

- **Claim:** "the arc lasts several milliseconds" is unlikely in our circuit.
- **Value:** Mersen says UL 248 tests fuses with a circuit time constant of 10 ms or more at high current. At low current it is 0.5 × (current)^0.3 ms, or about 4 ms at 1,112 A. Ours is 0.06 ms, at least 60 times gentler.
- **By hand:** if the arc holds 75 V (a guess), 2 µH × 1,112 A ÷ (75 − 37.8) V = 60 µs.
- **Source:** [Mersen CPN1](https://www.mersen.com/sites/mersen_ca/files/2018-11/TT-CPN1-Fuse-Operation-Under-DC-Conditions-EN.pdf), section 4. **Type:** maker's guidance, estimate. **Confidence:** medium. Eaton's sheet prints no time constant for the JJN.
- **Selectivity,** meaning only the nearest fuse opens: 60 A over 30 A is a ratio of 2:1. Search text from an Eaton handbook asks for at least 3:1 with a fast-acting fuse downstream, but for a different fuse upstream. Eaton refused us the ratio table, so the JJN-to-JJN figure is **unverified**. Read it before trusting 60 A over 30 A.
- **Affects:** finding 5, sum 3, "What would change our mind".

### F. The blade fuse numbers still rest on distributors

- Our search text gave the same 1,000 A at 80 V and 1,500 A²s, plus 1.79 mΩ cold resistance.
- Distributors list it as a slow (time-delay) type, and two say it is being discontinued.
- The file `docs/datasheets/library/littelfuse_fks_ato_80v.pdf` is a saved "access denied" page, not a data sheet. Do not cite it.
- **Type:** vendor claim. **Confidence:** low.

### G. The branch switch might survive waiting for a joint fuse

- **Claim:** the 100 µs limit belongs to the 400 A pulse rating. Our case is 278 A per transistor.
- **By hand:** Figure 2 shows 1.2 V at 200 A. We guess 2 V at 278 A, so 556 W. Figure 1 gives about 0.1 of 0.8 °C/W at 0.5 ms. The rise is 556 × 0.08 = **about 45 °C**.
- Figure 10's 1 ms line also seems to pass near 300 A at that voltage.
- **What still speaks against it:** unequal sharing, a hot start, and switching off 1,112 A into cable inductance. The 0.25 mΩ sense resistor would see 0.278 V, close to the driver's 0.3 V limit.
- **Source:** [TI SLPS414B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf) pp. 1, 4–6; 0.3 V from SHORT line 120. **Type:** maker's specification, estimate. **Confidence:** medium that it is not ruled out; low that it works.
- **Affects:** finding 8, WHOLELEG 217. Say "not shown to be safe", not "cannot".

## Smaller points

- **Cell resistance.** The table uses 7 mΩ, a typical alternating-current value. That suits a dip under 1 ms. A dip of many milliseconds needs the higher direct-current value, and the supply then falls further.
- **The 12 V rail.** 22 µF × 3.2 V ÷ 75 mA = 0.94 ms is right, but 75 mA is a guess. This limit does not matter at 15.6 V.
- **"Neighbours should keep running through that"** in the opening is stronger than finding 3's own "low" confidence.

## Suggested wording for the page's opening

> In our base case the neighbours stay switched on. Joints that stand still or move slowly should not notice. A fast joint may lose control for the length of the dip and be jolted when the supply returns.

## Changes to the experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Card | Add | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| 1. Dip map | Neighbours' capacitor current through the fuse; 0, 20 and 50 mΩ series resistance; 1 and 2 µH shared; 1, 5 and 23 neighbours | Melts at 0.5, 0.3 and 0.1 to 0.2 ms | Under 10 V with 23 neighbours, or a kick over 54 V | light, 1 |
| 2. Ride-through | A neighbour at 12 rad/s; supply 37.8 to 15.6 V and back; an overvoltage reading at the end | Up to about 150 A when supply returns; 6 A for a still joint | Over 100 A, or fault 34 | heavy, 1 |
| 3. Fuse on the bench | Record arc time apart from melting time | Arc about 0.06 ms | Arc over 1 ms | hardware, 3 |

A cheap thing to test in card 2: use moteus's existing 1 ms supply reading (`filt_1ms_bus_V`) for scaling instead of the 2 Hz one.

## Not checked

- Eaton's fuse ratio table and Littelfuse's sheet: refused or not found.
- Ravyts and others (2020), on fuses in direct-current grids: the open copy came back empty.
- MAX17760: we confirmed the 88, 93 and 97% limits, not the drive's real 12 V current.
- TPS48111 limits, taken from SHORT as cited there.
