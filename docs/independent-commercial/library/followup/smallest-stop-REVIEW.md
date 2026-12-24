# Review: circuit S is a good idea with four holes, and it does not handle three faults alone

Attack on [smallest-stop.md](smallest-stop.md). Written 2026-12-23. Reading and hand sums only. Joint numbers are our simulation or estimates. Nothing was built, simulated or measured for this review.

## Verdict

- **The core stands.** When pulses stop, close the brake and cut the supply at once. When the enable wire falls, brake first and cut later. Remember the stop. I found no error in that order.
- **"Handles three of the four faults alone" is refuted.** By the page's own table, S catches a deaf stage only if the drive notices it or the computer drops enable. S alone handles two: a frozen drive, and a health wire stuck at one level.
- **Four holes in the circuit as drawn:**
  1. A short dip of the enable wire is not remembered. The brake opens again without the start button.
  2. While the start button is held, the supply cannot be cut.
  3. In about the first 0.6 s after the brake opens, the 45 ms delay can be too short.
  4. The brake maker says its module must not be the only safety disconnection. The page does not mention this.
- **The supply switch looks better than the page says.** By hand it opens in roughly 0.2 to 0.5 ms, and its transistors appear to point one way. But "one small transistor" on its switch pins needs care: those pins sit at battery voltage.
- **The relay is slower, but 460 mm is an unfair figure.** With the same timer chip as S, it is about 110 to 220 mm against 37 mm.

**Do not draw S before holes 1 to 3 are repaired.** Experiment card B (logic simulation) would not find them as written, because it lists neither an enable dip nor a stop just after start.

## The four holes

### 1. An enable dip is not remembered

**Claim attacked:** a latch keeps the joint stopped until a person presses start.

| Time | What the drawn logic does |
|---|---|
| 0 | Enable falls. U7 clears U1 and U2, the brake starts to close. U3 starts its 45 ms pulse, so U4 stays high and U5 stays "run" |
| 5 ms | Enable returns. U7 releases U1 and U2. The healthy drive still sends pulses, so Q1 and Q2 go high. **The module is told to open the brake** |
| 45 ms | Q3 ends. Q1 AND Q2 is already high, so U4 never goes low. **U5 never clears. The supply stays on** |

- If enable flickers faster than 42 ms, each fall restarts U3. The supply is then never cut.
- The module also asks for 100 ms before it is switched on again (B.0181002.EN p. 4, "Recovery Time 100 ms"). This sequence breaks that rule. The page does not mention the rule.
- Source: the page's own drawing; SCES586E p. 13, table 7-1 (restart by a new edge, or by the clear pin rising). Type: logic reasoning, maker's specification. Confidence: high for the drawn logic.
- **Repair:** one more memory chip, set when enable falls, which holds U7 low until start is pressed. That makes eight logic chips, not seven.

### 2. The start button overrides the cut

- U5 obeys "preset" even while "clear" is low (SN74LVC1G74 p. 10, table 8-1: both low gives Q high). The page uses this on purpose, so that the drive can boot.
- So from the press until the release, U4 cannot switch the supply off. The brake opens inside that time.
- A deaf stage at 60 A in that time meets the brake alone: 92 N·m against 60 N·m (page, finding 3). **The brake loses.**
- The page lists only a *stuck* button. A normal start has the same gap, and a start is when a new fault is likely to show.
- Type: logic reasoning and our estimate. Confidence: high for the logic.
- **Repair:** end the override when the first good pulses arrive, not when the finger lifts.

### 3. The 45 ms delay is too short just after opening

- The page uses 24.3 to 31.9 ms for the brake. That holds only after the coil current has settled at the 8 V level.
- Our own file gives another range for a stop during opening: **32.8 to 64.2 ms** (`independent/commercial/studies/stopspec/circuits.json`, "size 80, SMCJ58A clamp", `grips_if_stopped_while_opening_ms`). [STOPBOARD](../../topics/STOPBOARD.md) line 197 warns about the first 0.6 s.
- S cuts at 42 to 57 ms. Worst gap: 64.2 + 0.6 − 42 = **23 ms without support**.
- By hand, from rest: 56 × 0.023 = 1.3 rad/s and 0.015 rad. Stopping adds 1.3² / (2 × 139) = 0.006 rad. Total 0.021 rad × 0.4 m = **8 mm**. So this is a small drop, not a disaster.
- The same slow brake applies when pulses stop in that window. All rows of the travel table then get worse.
- Type: our simulation. Confidence: medium. The coil's inductance is estimated.

**The margin is also thinner in normal use.** The page gives the 1 µF capacitor 10 %. A common X7R part may change another 15 % with temperature (its class limit; no data sheet was opened, so treat it as unverified). Then 47 kΩ × 0.99 × 1 µF × 0.9 × 0.85 = 35.6 ms. That leaves 3 ms for the module's unknown delay, not 9.

### 4. The maker's warning is missing

- mayr writes that the module is "not suitable for being the only safety disconnection" (B.0181002.EN p. 2).
- S has a second path, Q5. The page itself expects that path to need over 100 ms, so it is no equal backup.
- Type: maker's specification. Confidence: high.
- **Effect:** S may still serve a bench joint. The page must say that a single module is outside the maker's advice for a safety function. Two brake switches of our own, as in STOPBOARD, do not have this problem.

## Verdict per finding

| Finding | Verdict | My evidence |
|---|---|---|
| **1.** Supply cut can be the only path, reset cannot | **Upheld in part** | See "The gate driver's supply" below. A drive that lowers a load can stay awake, so the cut is not a sure path either. FAULTTREE line 102 and RESETSTOP line 136 both say so |
| **2.** A cut drive that stays awake only brakes | **Plausible, untested** | The energy argument is sound: with no supply it cannot add energy. FAULTTREE line 133 says only that the gates stay alive. Nobody has run it |
| **3.** One delay for everything is wrong | **Upheld** | 60 × 0.083 × 15 + 17.3 = 92 N·m; brake 4 × 15 = 60 N·m. Sums right |
| **4.** A latch chip is needed | **Upheld, but the drawn latch leaks** | Holes 1 and 2 |
| **5.** Bought switch looks right, opening unproven | **Upheld and improved** | Below. Price, 10–54 V, 4,000 µF, 100 A and 34 g confirmed at the maker's pages |
| **6.** Plain relay fails on time | **Direction upheld, number refuted** | Below. SR4 sheet: 3 A DC-13 for 6,050 cycles, no release time. Both confirmed |
| **7.** "Stuck health wire" is two faults | **Upheld** | Table 7-1 agrees: a steady level never restarts the timer |
| **8.** Backup path has no spare current; feed cut is the slow way | **Half right** | 24 / 9.55 = 2.51 A against 2.5 A nominal: right. The "slow way" is a misreading, see below |
| **9.** One supply switch per joint | **Upheld** | ROBOTSTOP: 22 of 76 against 2 of 76, confirmed. 24 × 34 g = 0.82 kg, right |

### The gate driver's supply (finding 1)

- The page compares the battery voltage with the chip's 8.0 to 8.8 V limit. On the x1 that limit does not watch the battery.
- The limit belongs to pin VM (DRV8353 p. 15). On the x1, VM is fed from the drive's own +12 V rail. Only pin VDRAIN sees the battery side. Its limit is **6.1 to 6.8 V**.
- Source: `vendor/moteus/hw/x1/r1/gate_driver.kicad_sch`, net labels +12V and V+ followed along the wires. The rail comes from a MAX17760 (`power_input.kicad_sch`). Type: code reading. Confidence: high.
- Effect is small. Energy down to 6.1 V: 0.5 × 0.0012 × (37.8² − 6.1²) = 0.835 J, against 0.811 J. The 12 V capacitors may hold the driver up a little longer. Correct the reason; keep the number.
- "A broken gate driver need not obey" has no failure example behind it. The page says so.

### The bought switch (finding 5)

**Opening time, by hand.** The missing step was the gate charge.

- One PSMN3R7-100BSE needs 176 nC typical, 246 nC at most, at 10 V ([Nexperia sheet at Mouser](https://www.mouser.lt/datasheet/2/916/PSMN3R7_100BSE-1545573.pdf), read through a search summary; the file did not open).
- Three in parallel: 528 nC typical, 738 nC at most.
- The TPS2490 pulls 2.4 mA typical, 1.8 mA at least (SLVS503F p. 6). So 528 / 2.4 = **220 µs**, and 738 / 1.8 = **410 µs**. The gate is driven to 12 to 16 V, not 10 V, so allow somewhat more.
- Confidence: medium. It is still not a measurement.

**Direction.** All three transistors have the drain at the input and the source at the output. That blocks battery to drive and lets current return. This is what S needs.

**The switch pins are not logic pins.**

- One pin goes to the battery through 3.3 kΩ. The other goes to EN through 499 kΩ, with 140 kΩ from EN to ground. No capacitor was seen at EN.
- So "run" must drive a **high-side** switch rated for the battery. A plain low-side transistor will not work.
- **Leakage can hold it on.** EN must fall below 1.22 V: 1.22 V / 140 kΩ = **8.7 µA**. A leaky switch or wet connector above that keeps the drive powered.
- **Cable slows it.** The switch node empties through 639 kΩ, from 37.6 V to about 5.7 V: ln(6.6) = 1.89. So 639 kΩ × 100 pF × 1.89 = 120 µs. With 1 nF it is 1.2 ms.
- Source: [drawing](https://github.com/mjbots/power_dist/blob/main/hw/mjpower-ss/mjpower_ss.kicad_sch), read through a page reader that saw all but its last 5 %. Confidence: medium. Check in KiCad before buying.

This answers most of experiment card C.

### The relay comparison (finding 6)

**Two unfair steps.** The page gives the relay a 13 ms charge pump and the longest contact time. A relay can use the same timer chip as S. The page also keeps the capacitors feeding the motor for 5.1 ms in every row. That counts only heat in the windings. A fast joint also takes mechanical power, so the capacitors empty sooner.

**Energy again, row S.** Heat 159 W × t, plus push 74.7 N·m × angle. At 4.4 ms: 159 × 0.00375 + 74.7 × 0.0029 = 0.60 + 0.21 = 0.81 J. So the push ends at **4.4 ms**, not 5.8.

| Circuit | Push ends | Brake grips | Speed then | Hand travel | Page said |
|---|---:|---:|---:|---:|---:|
| S | 4.4 ms | 32.5 ms | 2.9 rad/s | **37 mm** | 43 mm |
| Relay with S's timer, contact 10 ms | 12.6 ms | 42.5 ms | 5.5 rad/s | **107 mm** | – |
| Relay with S's timer, contact 20 ms | 21.9 ms | 52.5 ms | 8.3 rad/s | **218 mm** | – |
| Relay with charge pump, contact 20 ms | 33.9 ms | 65 ms | 11.9 rad/s | **410 mm** | 460 mm |

*Worked row, 10 ms contact:* cut at 10.6 ms, speed 3.17 rad/s, power 159 + 75 × 3.3 = 406 W, so 0.81 / 406 = 2.0 ms more. At 12.6 ms: 3.77 rad/s and 0.024 rad. Then 29.9 ms of fall: +1.68 rad/s and 0.138 rad. Stop: 5.45² / 277 = 0.107 rad. Total 0.269 rad × 0.4 m = 107 mm.

- The page's other rows redo correctly with its own method.
- **The decision holds:** S is still three to six times better. But the 10 and 20 ms come from a Pilz safety relay, not the SR4. The SR4 figure stays unknown.

### The module's feed (finding 8)

- mayr's slow wiring example shows **two bridges**, on terminals 4–5 and 7–8 (p. 3 drawing). Page 2 says that the 7–8 bridge switches off the fast path.
- So the slowness comes from the bridge. S has no bridge. What the module does when it only loses its feed is **unknown**. It may be fast or slow.
- The fault table's "slow brake, over 100 ms" for a stuck U1 is therefore a cautious guess, not mayr's statement.

## Other sums and claims

| Claim | Result |
|---|---|
| Timer 0.44 to 0.55 ms | Right (SCES586E: 100 to 110 µs at 10 kΩ, 10 nF) |
| 1 kΩ, 100 pF is enough to avoid the race | Right by hand: 0.1 µs against 12.5 ns at 3.3 V |
| 0.027 J in the windings, 38.4 V | Right |
| 212 h | Subtraction right. It leaves out the order check that S depends on, and the brake module's trials. **Do not set 212 beside 607 as like for like:** the 607 also covers the branch board with its clamp |
| "No single part takes away both brake and cut when pulses stop" | Holds for the parts listed. But for a deaf stage at 60 A, losing the cut alone is enough, because the brake loses 60 to 92 N·m |
| Planned stop "without dropping the load: Yes" for both boards | Too kind to S. STOPBOARD's written rule keeps the drive holding if the joint sinks. S cuts at 45 ms without looking, so a brake that does not grip drops the load |

## Contrary evidence searched

- **Module delay:** one search for the type number with "response delay" and "switch-off time". Only mayr's own pages and copies came up. No figure. The page's "not published" stands. mayr does tell users to check the "response delay time" after a fault (p. 4), so the quantity exists: ask mayr.
- **mjpower-ss opening time or returned current:** the maker's post, README and reference say nothing on either. The shop page refused access (429), so today's price is unverified.
- **Not searched:** failure rates of gate drivers.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **B2.** Do the repairs close holes 1 and 2? Both are silent | Add to card B: enable low for 0.1, 1, 5, 40 and 50 ms; enable flicker at 100 Hz; pulses lost while start is held | Drawn circuit: supply stays on for every dip under about 45 ms | The drawn circuit latches after all | light, 1 |
| **A2.** How bad is a stop just after start? | Add to card A: planned stop and deaf stage 0.1 to 0.6 s after opening | 8 mm drop from rest | Over 30 mm | heavy, 2 |
| **E2.** Do cable and leakage keep the bought switch on? | Add to card E, resistor load, no motor: 0.1 and 1 nF across the switch pins, then 5 and 10 µA of leakage | 0.12 ms and 1.2 ms more; 10 µA keeps it on | Switch opens at 10 µA | hardware, 2 |

## What to change in the page

1. Say "two of four alone; a deaf stage too, if something else notices it".
2. Add the enable memory and a start override that ends by itself. Count eight logic chips.
3. State mayr's two rules: not the only safety disconnection, and 100 ms before switching on again.
4. Use 37 mm for S. For a relay write "about 110 to 410 mm, depending on timer and contact".
5. Replace "nobody has shown" for the supply switch by "0.2 to 0.5 ms by hand, not measured", and add the high-side warning.
6. Make the delay longer than 65 ms, or forbid planned stops in the first 0.6 s. A longer delay lets a deaf stage push longer, so the second choice is better.

## Sources opened

- **Data sheets in our folder:** SCES586E, SCES606E, SN74LVC1G74, SN74LVC1G17, SLVS503F, SLVSEE0E, DRV8353 (SLVSDY6A), mayr B.0181002.EN (all 6 pages), mayr B.8981.EN p. 18, TE SR4.
- **Vendor drawings:** moteus x1 r1 gate driver and power input.
- **Web:** mjbots post, README, reference and drawing, all through a page reader.
- **Project:** `circuits.py`, `circuits.json`, `hours.csv`, `level1.py`, `data.py`; STOPBOARD, RESETSTOP, FAULTTREE, ROBOTSTOP, relay, against.
- **Failed:** Nexperia (403 and a timeout), mjbots shop (429).
