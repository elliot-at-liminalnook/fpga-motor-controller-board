# Citation audit, wiring: the figures hold, four citations need new wording

*Reading only, 2026-12-23. Nothing was run or measured. Audited: [REPORT](../wiring/REPORT.md) and [SOURCES](../wiring/SOURCES.md).*

**Every published figure in the report that I could open is in its source.** Four citations are wrong in wording or place: a table name with a radius left unnamed, a time the cited patch does not give, a "half-pulled" plug the paper does not describe, and a fuse that was advised but not tested. Twelve more are right but leave out a condition.

## Score

| Checked | Right | of which need a condition | Wrong | Could not open |
|---:|---:|---:|---:|---:|
| 79 | 74 | 12 | 4 | 1 |

One table row is one citation. "Wrong" means the source does not support the sentence as written.

**How each was read.** *Text*: I read or searched the document's own text or code. *Extract*: a tool answered questions about the web page, so check the figure by eye before building on it.

**Other checks**
- **Confidential:** no "confidential" or "not for distribution" mark in the 12 local data sheets or the patent. I searched the text only, not pictures.
- **Privacy:** no home paths or owner names in the `wiring/` folder.
- **Quotes:** the report and source list contain no long quotes.
- **Links:** all local links work. All web links opened except row 79.
- **Versions:** the online ST, TI, JST and igus sheets match the revisions named.

**What this does not cover.** I did not audit noise.md, wear.md and grounds.md line by line. For sources used only there, I checked that the source supports the subject SOURCES gives it. I repeated the report's main sums by hand, but no simulation. "Right" means the source says it, not that it is true for our joint.

## Replace these (wrong)

**W1. Finding 6 and the patent row in SOURCES.** The results are in "Table 1". "Table 1.0" holds only the test settings. The 0.8 mm is a **radius**: the rod is 0.0625 inch (1.59 mm) across. The patent counts cycles, with a 0.88 lb (0.4 kg) weight on the wire.
> *Value:* 28 AWG, ±60° round a 0.8 mm **radius** with a 0.4 kg pull: 20 to 21 **cycles** for soft copper, 74 to 99 for alloy 135, 400 to 413 for CS95 and HS95. *Source:* US 7,700,872, **Table 1** (results) and Table 1.0 (test settings).

In SOURCES, change "Table 1.0" to "Table 1; settings in Table 1.0".

**W2. Finding 8, "at latest 0.14 ms".** The patch shows two high readings in a row, so about one step, 0.067 ms. It does not give 0.14 ms. That is in `topics/FAULTWIRE.md:70`. It is not a firm limit either: `nuisance.json` has an x1 step of 0.103 ms, so by hand 0.103 + 0.067 = 0.17 ms.
> *Value:* an x1 can let go after about 0.067 ms. Our firmware runs gave 0.14 ms at most; by hand it can reach about 0.17 ms on a busy bus. *Source:* `0003-stop-input.patch` (two readings); `topics/FAULTWIRE.md:70` (0.14 ms); `faultwire/results/nuisance.json` (0.103 ms step).

**W3. Finding 8, "half-pulled plug".** The paper sets a "demating displacement" of 1 mm. It does not say how far the plug was engaged, or how long the test ran.
> On another maker's high-speed board connector, set 1 mm out and shaken 1 mm at 20 Hz, 3 of 8 gaps lasted 0.6 to 1.3 ms. A gap means over 7 Ω. The test length is not given.

**W4. Still unknown, Vertiq, and its row in SOURCES.** In the test (figures 8 and 9) the motor bodies were joined to ground by a circuit board mounting screw. The fuse belongs to the advice in figures 10 to 15, with no test shown.
> Vertiq removed the noise in its bench test by joining each motor body directly to power ground. It advises a fuse in that path, but shows no test with one.

In SOURCES, change the place to "Figures 4 to 9 (test); 10 to 15 (fuse, advice only)".

## Add these conditions (right, but incomplete)

**C1. Finding 1, 0.50 V (row 4).** 77 A in `topics/SHORT.md:113` is the peak while **driving**, for a branch of two joints. The low-side squeeze needs **braking** current. The report states this assumption, but its Answer does not. [SECOND](../wiring/SECOND.md) now puts the room at 0.16 to 0.26 V.
> Add to the Answer: "if braking current were as large as the driving peak. A later check makes it smaller, with 0.16 to 0.26 V left."

**C2. Finding 3, who advises what (rows 8, 10, 12).**
> ODrive gives the two-wire advice for a **Pro whose isolation was removed**. For the S1 and Micro it wants the bus ground joined to battery minus at the star point. TI is on both sides: two wires work while the shift stays in range, and a third wire is best practice in noisy systems. Its question is about isolated nodes. The 3.5 A assumes the CAN ground wire runs back to the star point.

**C3. Finding 4, r4.11 (row 13).** Both r4.11 schematics also name a TCAN334G. The same sheet covers it.
> Add: "TCAN337G or TCAN334G, same sheet and same limits."

**C4. Finding 5 (rows 15, 16, 17).**
> Our limit is for 2 m of cable with all three motor leads switching together. TI's range is for "standard ribbon cables and wires". The forum user's capacitors did little, but a two-stage filter near 1 kHz helped noticeably, though not enough. No voltage or capacitor value is given.

**C5. Finding 7 (row 20).** 25 kΩ is the lowest pull-up in the ST sheet; typical is 40 kΩ.
> Add: "At the typical 40 kΩ the hidden range is 17.1 to 27.6 kΩ. This is the check while running. The reset test at every start should still find a lead that cannot reset."

**C6. Finding 9 (row 26).** 0.0587 ms is the longest gap in **normal running**. The same file shows gaps of 90 to 100 ms when the switching rate or port settings are changed while holding. Only today's pulse rate was run, so the half-rate figure is an estimate.
> *Value:* longest gap in normal running 0.0587 + 0.0333 = 0.092 ms. Changing settings while holding stops the pulses for about 0.1 s at any rate. *Type:* executed firmware for 0.0587 ms, estimate for half rate.

**C7. Contradictions table, STOPBOARD:205 (row 30).** The line is quoted correctly. "Health fails first" was later overturned in [SECOND](../wiring/SECOND.md).
> Replace with: "Ground limit for reset only. Health needs its own limit."

**C8. SOURCES, Sevcon p. 32 (row 40).** Page 31 joins the **CAN** screen to battery minus. Page 32 joins **battery and motor cable** screens to the chassis.
> 300 mm spacing (p. 30); common CAN ground, CAN screen to battery minus (p. 31); power cable screens to chassis (p. 32)

**Links to add in SOURCES.** Both opened today and match the local copies:
- ST DS12288: https://www.st.com/resource/en/datasheet/stm32g474re.pdf
- JST PH, on a parts seller's server: https://cdn.sparkfun.com/assets/0/e/f/7/2/ePH.pdf

## Every citation

### Used in the report

| # | Where | Citation | Checked | Read | Verdict |
|---:|---|---|---|---|---|
| 1 | F1 | `circuits.json`, pulse heights | 2.54 V (x1), 2.18 V (c1) | Text | Right |
| 2 | F1 | `circuits.json`, broken wire | 0.439 V, three leads | Text | Right |
| 3 | F1 | TI SN74LVC1G17 SCES351Y, Table 5-1 | Rise at most 1.92 V at 3.0 V, 2.74 V at 4.5 V. By hand 2.08 V at 3.3 V | Text | Right |
| 4 | F1 | grounds.md sum A; SHORT.md:113 | 77 A, 0.50 V | Text | Right, C1 |
| 5 | F1 | `circuits.py:111,121` | 125 Ω into 1 kΩ, so 1000 ÷ 1125 | Text | Right |
| 6 | F2 | part 10, test 6 | 12 W gives 0.32 A and 3.2 V | Text | Right |
| 7 | F2 | grounds.md sums D, E | 0.124 Ω; 1.3 V at 5 W. 1.0 to 1.4 V gives 8 to 11 A | Text | Right |
| 8 | F3 | ODrive CAN guide | CAN high and low only | Extract | Right, C2 |
| 9 | F3 | Sevcon p. 31 | Common ground for all nodes | Extract | Right |
| 10 | F3 | TI SLLA486C, section 7 | Third wire in noisy systems | Text | Right, C2 |
| 11 | F3 | ST DS12288 Rev 6, p. 83 | −5 mA per pin | Text | Right |
| 12 | F3 | JST PH, p. 1 | 2 A with 24 AWG, 10 mΩ new | Text | Right, C2 |
| 13 | F4 | TI SLLSEQ7F, p. 5, 8 | ±14 V limit, ±12 V working | Text | Right, C3 |
| 14 | F4 | TI SLLSFM8C, p. 5, 8 | ±58 V limit, ±12 V working. x1 and n1 files name the part | Text | Right |
| 15 | F5 | `circuits.json`, limit | 183.2 pF/m; 151 at 45.8 V by hand | Text | Right, C4 |
| 16 | F5 | TI cable article | 10 to 50 pF per foot = 33 to 164 pF/m | Extract | Right, C4 |
| 17 | F5 | ODrive thread 10495 | 2.5 ft, no shield, every pulse seen | Extract | Right, C4 |
| 18 | F5 | Sevcon p. 30 | At least 300 mm | Extract | Right |
| 19 | F6 | US 7,700,872 | Counts right; table and radius not | Extract | **Wrong, W1** |
| 20 | F7 | `limits.py`, 0.83 to 0.955 | 10.7 and 42.6 kΩ by hand | Text | Right, C5 |
| 21 | F7 | `walk.py`, rules after a reset | Cut at 4 ms, or 9 ms if still moving | Text | Right |
| 22 | F7 | DS12288 Table 58, p. 133 | Low below 0.3 × supply; 25 to 55 kΩ | Text | Right |
| 23 | F8 | `0003-stop-input.patch` | Two high readings in a row | Text | Right |
| 24 | F8 | Same patch, for 0.14 ms | Not there | Text | **Wrong, W2** |
| 25 | F8 | Inventions 11(3) 64 | 0.61, 1.23, 1.30 ms of 8; "half-pulled" not stated | Extract | **Wrong, W3** |
| 26 | F9 | `nuisance.json` | c1, 58.69 µs | Text | Right, C6 |
| 27 | F9 | STOPBOARD.md:280 (not named in F9) | Acts from 0.17 ms | Text | Right. Name it as source |
| 28 | Table | STOPBOARD.md:98, `walk.py:165` | Open minus = not powered | Text | Right |
| 29 | Table | STOPBOARD.md:204 | Sees a broken lead | Text | Right |
| 30 | Table | STOPBOARD.md:205 | 0.98 V, reset only | Text | Right, C7 |
| 31 | Table | STOPBOARD.md:220 | 1.92 V | Text | Right |
| 32 | Table | GUARDPACK.md:289 | Pauses after 3 ms | Text | Right |
| 33 | Table | FAULTWIRE.md:152 | Receiver that checks the rate | Text | Right |
| 34 | Text | FALSESTOP.md | No contact gaps found by search | Text | Right |
| 35 | Unknown | Vertiq tutorial | Bonding right; fuse not tested | Extract | **Wrong, W4** |
| 36 | Unknown | 2026 FRC checklist, R611 | Over 120 Ω, battery post to frame | Text | Right |
| 37 | Review | Figure report | Forearm named; no cable failure stated | Extract | Right |
| 38 | Review | ODrive thread 9043, posts 2, 4 | Post 2: leave open. Post 4: join logic grounds at one point | Extract | Right |
| 39 | Review | TI SLLS665M, 8.3.4, Figure 8-2 | 140 mV peak to peak | Text | Right |

### In the source list

| # | Citation | Checked | Read | Verdict |
|---:|---|---|---|---|
| 40 | Sevcon p. 32 | Screens go to chassis | Extract | Right, C8 |
| 41 | Amass XT60W-M | At most 1.2 mΩ | Text | Right |
| 42 | Amass XT90PW-M | At most 1.2 mΩ | Text | Right |
| 43 | moteus `hall-effects.md` | 1 nF starting point | Text | Right |
| 44 | moteus `pinouts.md` | SPH-002T-P0.5L | Text | Right |
| 45 | moteus `hw/` | CAN chip and SN65HVD35 | Text | Right |
| 46 | IEEE 802.3dg, 2022 | Under 10 V, 200 ns, 90 m, 9.375 Mbit/s | Text | Right |
| 47 | IEEE 802.3dg, 2024 01 | 3 m, 50 ns, motor holding is worst | Text | Right |
| 48 | IEEE 802.3dg, 2024 02a | 565 V, 5.5 kV/µs, about 100 ns | Text | Right |
| 49 | Choksi and others | Twist helps; levels off near 30 cm | Text | Right |
| 50 | TI ISO1211, SLLSEY7G | 2.2 mA typical; 8.7 and 10.95 V with 1 kΩ | Text | Right |
| 51 | Microchip burst note | 50 ns, 5 kHz, 15 ms, 300 ms | Extract | Right |
| 52 | onsemi FDMT80080DC | 36 nC typical | Text | Right |
| 53 | ODrive thread 1047 | 3.3 kΩ; 22 and 47 nF | Extract | Right |
| 54 | ODrive thread 7747 | 1 kΩ cured an index input | Extract | Right |
| 55 | ODrive thread 11732 | 100 nF was not enough | Extract | Right |
| 56 | ODrive thread 7134 | Ferrite ring did not cure it | Extract | Right |
| 57 | ODrive thread 5606 | 2 V, 50 ms, every 5 s | Extract | Right |
| 58 | Pololu | Spikes up to 20 V | Extract | Right |
| 59 | JST GH | Lock; 1.0 A with 26 AWG; 30 mΩ | Text | Right |
| 60 | JST ZH or ZM | 0.7 A with 28 AWG; 20 mΩ | Text | Right |
| 61 | Park and others, 2006 | 0.5 N, 0.1 A; ±5 µm fails sooner | Text | Right. Times are off a chart, not re-read |
| 62 | The Open Ant, 10.2 | Dropouts match supply dips | Text | Right |
| 63 | XT30U manual, 1.2 | 100 matings, 20 A | Text | Right |
| 64 | igus CFROBOT9 | 5, 7.5 and 10 million cycles | Text | Right |
| 65 | igus test 3698 | 12.75 million, ±180° | Text | Right |
| 66 | NASA-STD-8739.4A | 10 and 3 diameters; 22 and 36 N | Text | Right |
| 67 | ABB IRB 6640 p. 122 | 40,000 and 20,000 h, table garbled | Extract | Right |
| 68 | Biped note | XT30 came loose; fault 33 | Extract | Right |
| 69 | G1 repair note | Five of six joints; tight bend at hip | Extract | Right. Cause not confirmed |
| 70 | Two school-robotics guides | XT30 pins compress | Extract | Right. SOURCES needs their links, given in wear.md |
| 71 | TI bus failure table | Rows 1 and 2 | Text | Right |
| 72 | ST AN6590 Rev 1 | Bus rises to 48 V; 12 s with 10,000 µF | Text | Right |
| 73 | TI TCAN1042HGV-Q1, SLLSES9D | ±30 V working, ±70 V limit | Text | Right |
| 74 | TI ISO1042, SLLSF09F | 215 ns, ±30 V, 5 Mbit/s | Text | Right |
| 75 | Du and others | Normal under 1 Ω, silent near 10 kΩ | Text | Right |
| 76 | VESC node 80 | Chips lost; one minus came loose | Extract | Right |
| 77 | ODrive thread 7959 | Over 20 lost; user blamed the adapter | Extract | Right |
| 78 | ODrive thread 10795 | Melted USB plug | Extract | Right. Ground path was a suggestion |
| 79 | mjcanfd-usb-1x page | – | – | **Could not open:** refused four times (too many requests) |
