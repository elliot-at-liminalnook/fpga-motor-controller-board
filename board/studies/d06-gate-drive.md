# Owner decision study d06: gate-drive strength (IDRIVE), VDS_LVL and CBC

Written 2026-12-10. Read-only study: no simulation or lesson script was run.
The only new figures are single-line arithmetic, and each one says what it rests on.
**DRV** is TI's DRV8353 datasheet SLVSDY6A (`docs/datasheets/drv8353.pdf`).
**FET** is Infineon's IPB027N10N5 datasheet, Rev 2.4 (`docs/datasheets/ipb027n10n5.pdf`).
Page numbers are PDF pages. For this study I re-read these pages myself: DRV p11, p13-14, p16, p36-37,
p50-51, p60-62 and p68, and FET p3-4. No datasheet was downloaded.

## The question, in one sentence

Which five setting words should the FPGA write to each DRV8353 after every ENABLE? In particular: how hard
should the driver push and pull the MOSFET gates (IDRIVEP / IDRIVEN)? Should its own short-circuit trip act at
0.6 V across a MOSFET (VDS_LVL)? And should the CBC bit be 0 (no restart on a PWM edge)?

## Why it matters (plain words)

- **IDRIVE** is the current the driver pushes into a gate to turn a MOSFET on (IDRIVEP) or pulls out of it to
  turn it off (IDRIVEN). The driver has no gate resistor, so the edge time is set by this current. TI's own
  rule is time = gate-to-drain charge / current (DRV p68, equations 13 and 14).
  - **Fast edges** waste little heat. But they make large voltage spikes on the copper's stray inductance
    (the copper's resistance to a change of current). They also lift the gate of the MOSFET that should stay
    off (the "bump"). And they can be faster than the driver is rated for.
  - **Slow edges** are gentle, but each edge makes more heat in the MOSFET.
- **Today nothing is written.** `fpga/dual/rtl/dual_top.v` holds the driver's chip select high. So the driver
  runs at its power-up ("reset") values: 1000 mA in and 2000 mA out (DRV p60 table 15, p61 table 16). It also
  forgets any written value whenever ENABLE is low long enough to sleep, at most 1 ms (tSLEEP, DRV p12; registers
  reset in sleep, DRV p53, 8.4.1.1), and that happens on every stop.
  `rtl/drv8353_cfg.v` exists and is tested, but is not wired in (`fpga/dual/DRV8353.md` section 6). It waits
  on this choice (HANDOVER B4, B5).
- **VDS_LVL** sets the voltage across a switched-on MOSFET at which the driver's own trip acts. That is
  current × the MOSFET's on-resistance. This trip is the only protection against **shoot-through**: both
  MOSFETs of one leg on at once, shorting the battery. The board's shunts sit in the motor wires, so they
  cannot see shoot-through (DRV8353.md section 3).
- **CBC** ("cycle-by-cycle") decides whether a new PWM edge clears a short-circuit trip. If it does, the
  driver can switch back into a short 20,000 times a second.

## What is not in dispute (read for this study)

| Fact | Value | Source |
|---|---|---|
| IDRIVEP codes | 50, 50, 100, 150, **300**, 350, 400, 450, **550**, **600**, 650, 700, 850, 900, 950, **1000** mA (0000b..1111b) | DRV p13; p60 table 15 |
| IDRIVEN codes | 100, 100, 200, **300**, **600**, 700, 800, 900, 1100, 1200, 1300, 1400, 1700, 1800, 1900, **2000** mA | DRV p14; p60 |
| IDRIVE tolerance | one typical figure only, no min or max | DRV p13-14 |
| Reset values | IDRIVEP and IDRIVEN 1111b (1000 / 2000 mA); TDRIVE 11b; CBC 1b; LOCK 011b | DRV p60-61 |
| Switch-node slew rate, recommended | **0 to 2 V/ns** on SHx | DRV p11, 7.3, tSH |
| Strong pull-down on the off gate | 2 A, for the TDRIVE time | DRV p14 ISTRONG; p37 |
| TI's advice on choosing | Qgd / desired rise time. TI recommends "adjusting these values in system" with the real MOSFETs and motor | DRV p68, 9.2.1.2.2 |
| MOSFET gate charge | Qgd 23 nC typ, 34 nC max; Qgs 37 nC; Qg 112 / 139 nC (all at 50 V, 100 A) | FET p4 table 6 |
| Internal gate resistance RG | 1.2 Ω typ, **1.8 Ω max** | FET p4 table 4 |
| Threshold VGS(th) | 2.2 / 3.0 / 3.8 V (cold) | FET p4 table 4 |
| On-resistance | 2.4 typ, 2.7 mΩ max at 10 V, 100 A, 25 °C | FET p4 table 4 |
| Breakdown | 100 V minimum | FET p4 table 4 |
| Pulsed current | 664 A | FET p3 |
| VDS trip levels | 1001b: 0.54 / 0.6 / 0.66 V; 1000b: 0.45 / 0.5 / 0.55 V; 1010b: 0.63 / 0.7 / 0.77 V | DRV p16 |
| Reset VDS_LVL | 1101b (1 V) in figure 60, 1001b (0.6 V) in table 17: **the datasheet contradicts itself** | DRV p62 |
| CBC | Table 16: "Active only when OCP_MODE = 01b". Section 8.3.6.3: the protection "operates in cycle-by-cycle (CBC) mode by default", with no such limit | DRV p61; p51 (8.3.6.3 starts on p50, the CBC sentence is on p51) |

A side note on lesson 08: it says the hardware-pin version's "Hi-Z" gives 300 mA. In fact it gives 300 mA in
and **600 mA out** (DRV p13 and p14). Every hardware setting TI offers pulls out twice what it pushes in.

## Part 1: IDRIVE

### The five rules every option is judged against

1. **Slew rate ≤ 2 V/ns** (DRV p11). Average slew = bus voltage × IDRIVE / Qgd. I take Qgd as about 23.4 nC
   for the 61.2 V swing at the 60.3 V trip level (60.3 V plus the diode's 0.92 V; hand-calcs review, 08 rise
   time). Using 60.3 V rather than 61.2 V in the product makes the table's slews about 1.5 % low; no verdict
   changes. The real Crss is not linear, so the top of the swing is faster than the average. The hand-calcs
   review gives the 10-90 % edge, scaled to a full swing, as about 17.5 ns at 1 A against 23.5 ns: a slew
   about 1.34 times the average. The datasheet gives no smallest Qgd, so a part with less is faster in
   proportion. The limit itself is the only one here that is a **maker's limit**, but the figures compared
   with it use the driver's typical IDRIVE and the MOSFET's typical Qgd.
2. **Bump on the off gate below the hot threshold.** The ceiling is IDRIVEP × RG max = IDRIVEP × 1.8 Ω.
   The limit is lesson 08's 1.10 V (half the 2.2 V cold minimum) or its 1.06 V estimate at 175 °C. Lesson 02
   uses its own 1.55 V estimate at 125 °C. Both hot figures scale the typical curve; they are not from the
   datasheet.
3. **Turn-off spike under 100 V** at the 60.3 V trip level and 80 A. This rests on an **assumed** 10 nH of
   stray inductance. Nobody has yet worked it out from `dual.kicad_pcb` or measured it.
4. **Dead time:** the FPGA's 417 ns should be at least twice the time to empty a full gate to its threshold,
   (149.3 − 24) nC / IDRIVEN (hand-calcs review, the corrected 08 rule). The driver's own handshake also
   protects here: DRV p36 says it watches each gate's voltage. When the handshake decides "off" is
   **unverified**.
5. **Heat** in the switching MOSFET at 76 A, 20 kHz. There are two estimates, and they disagree:
   - Lesson 02 (`sim/02_gate_drive/DUAL.md`): simulated, an upper estimate.
   - Lesson 06 (`sim/06_heat_path/DUAL.md` finding 6): a hand sum with 47 nC per edge.
   - Lessons-dual owner-decision-8 asks for them to be reconciled. That has not been done.

### The options, with numbers

Words: HS = register 0x03, LS = register 0x04 with CBC = 0 and TDRIVE = 10b (2000 ns).

| | Reset (today) | 550 / 1100 | 550 / 600 | **300 / 600** | **300 / 300** (module today) |
|---|---|---|---|---|---|
| Words HS / LS | none written (0x3FF / 0x7FF at reset) | 0x388 / 0x288 | 0x384 / 0x284 | **0x344 / 0x244** | **0x343 / 0x243** |
| Average slew, on / off, at 60.3 V (limit 2 V/ns) | **2.58 / 5.15** | 1.42 / **2.83** | 1.42 / 1.55 | 0.77 / 1.55 | 0.77 / 0.77 |
| Bump ceiling, IDRIVEP × 1.8 Ω | **1.80 V** | 0.99 V | 0.99 V | 0.54 V | 0.54 V |
| Spike at 80 A, 60.3 V, assumed 10 nH (lesson 02 sim) | **197 V** | **153 V** | **120 V** (sim at 300/600; turn-off sets it) | **120 V** | 95 V |
| Gate empty to threshold, max / typ (half of 417 ns = 208 ns) | 63 / 49 ns | 114 / 89 ns | 209 / 163 ns | 209 / 163 ns | **418 / 325 ns** |
| Switching heat at 76 A, lesson 02 basis | 1.85 W (sim) | 3.3 W (table) | 4.3 W (*my interpolation*) | 6.1 W (table) | 8.2 W (sim) |
| Same, lesson 06 basis | 3.2 W | 5.4 W* | 6.8 W* | 9.5 W* | 12.5 W |
| MOSFET at 76 A held still, lesson 06 basis | 115 °C | about 123 °C* | about 129 °C* | about 139 °C* | 150 °C (70 A: about 138 °C; 60 A: 120 °C) |

Bold breaks a rule. The slew row is the average. On the 10-90 % measure (about 1.34 times, rule 1) a
600 mA turn-off is about 2.1 V/ns, just over the 2 V/ns limit, and a 550 mA turn-on about 1.9 V/ns; 300 mA
is about 1.0 V/ns. So the two 600 mA columns pass rule 1 only on the average reading (reviewer's arithmetic).

How the starred and interpolated figures were made:
- *Lesson 06 basis:* lesson 06's own formula, 0.5 × 50.4 V × 76 A × (47 nC / IDRIVEP + 47 nC / IDRIVEN) ×
  20 kHz + 0.53 W. The temperatures are a straight line through lesson 06's two points (3.2 W → 115 °C,
  12.5 W → 150 °C, about 3.76 °C/W). Real heat is not linear, because hotter silicon conducts worse (lesson 06
  finding 5). So these are rough.
- *Lesson 02 interpolation:* I fitted E = a + b / I to lesson 02's simulated edge energies (turn-on 72.4 µJ at
  1 A, 216.3 µJ at 0.3 A; turn-off 20.3 µJ at 2 A, 194.3 µJ at 0.3 A). It gives 6.2 W for 300/600, against the
  lesson's own 6.1 W, which supports the fit. Not simulated.

Lesson 02's spike table has no 600 mA row on the inductance sweep. A rough reading of its 300 mA and reset
sweeps puts the most inductance that keeps 600 mA under 100 V at about **6 nH**. That is my reading, not
simulated.

**The bump at 1.8 Ω (lesson 02's hand review).** The hand-calcs review showed that 1.80 V is only a ceiling.
Inside lesson 02's own linear model, the gate's RC (about 15 ns) filters a 23.6 ns edge, which gives 1.43 V
at reset. But the review also notes the off MOSFET's Cgd is about 1800 pF near 0 V (FET p8 diagram 11). Early
in the swing, the current pushed into its gate can be many times IDRIVEP. So the linear 1.43 V is **not** an
upper bound either. My reading: neither figure can be trusted at reset, so use the ceiling and settle it with
a probe. The dispute matters only for the reset setting. At 300 mA the ceiling is 0.54 V and the filtered
figure is 0.54 V too. At 550 mA they are 0.99 V and 0.93 V.

### Each option: cost, area, what it blocks or unblocks

- **Board area and parts: none for any option.** Each is a pair of 11-bit constants in `drv8353_cfg.v` (W3,
  W4). Wiring the module costs the same for every option: 53 logic places and 31 flip-flops per channel, and
  about 0.2 ms more at each start (DRV8353.md section 1).
- **Reset (do nothing).** No FPGA work.
  - It breaks TI's own slew limit on both edges: turn-off at about 2.6 times the limit (DRV p11).
  - It puts the bump ceiling over the hot threshold estimate.
  - It gives a 197 V spike at the assumed 10 nH. The reviewers estimate about 110 V once the package's
    shared source lead is counted (fpga-7). Either way it is over 100 V.
  - It blocks: BRINGUP stage 8 stays capped at 30 A on a cool board. Audit 9 and 10, lessons-dual
    fpga-2/4/6/7, and the failing checks in lessons 02 and 08 (`dual.py`) stay open.
  - **Not acceptable.** This is datasheet fact, not opinion.
- **550 / 1100.** Coolest of the rows that keep the bump down. But turn-off is 2.83 V/ns, over DRV p11. Ruled
  out by the same rule that rules out reset.
- **550 / 600.**
  - For: passes slew (on the average; the 600 mA turn-off is about 2.1 V/ns on the 10-90 % measure) and
    bump, though only 7 % under lesson 08's 1.06 V hot estimate, which is itself
    assumed. Heat drops to about half of 300/300.
  - Against: 120 V spike at 10 nH. The dead-time rule sits on the boundary (209 ns against 208 ns at the
    most gate charge; 163 ns typical).
  - It blocks nothing new, but it needs the loop inductance under about 6 nH, and that is unknown.
- **300 / 600** (TI's own pairing on the hardware-pin part, DRV p13-14).
  - For: passes the bump by a wide margin. Slew passes on the average (1.55 V/ns, 22 % under), but on the
    10-90 % measure the turn-off is about 2.1 V/ns, at the limit. It halves the gate-empty time compared with 300/300, so the
    FPGA's 417 ns again almost covers twice the worst gate. Heat 6.1 / 9.5 W.
  - Against: the same 120 V at 10 nH as 550/600, because turn-off sets the spike.
- **300 / 300** (lesson 08's choice, and what `drv8353_cfg.v` holds now).
  - For: the only row under 100 V at the assumed 10 nH, with 5 V to spare (lesson 02, at 60.3 V and 80 A).
    On BRINGUP test 6.8's stricter basis (86 A, 63.1 V) the same 10 nH gives about 63.1 + 34.7 × 86 / 80 =
    100.4 V, so no spare at all (reviewer's arithmetic, overshoot scaled in proportion to current). Slew is under half of
    TI's limit, and the bump is a quarter of the cold minimum threshold. It needs no change to the module or
    its test.
  - Cost, heat: 8.2 / 12.5 W per switching MOSFET at 76 A. 76 A held still reaches 150 °C and 70 A about
    138 °C, both over the project's 125 °C. 60 A reaches 120 °C (lesson 06, owner-decision-4). So register 32's
    power-up value of 70 A (`channel_core.v` line 222) would need to drop to 60 A or less while this setting
    is in force.
  - That costs less than it looks. `features.md` line 182 already says the motor wire allows only **54 A**
    held, and the bulk capacitors about 35 A in both motors at once. 76 A held still is not a figure the
    board can rely on anyway.
  - Cost, dead time: the gate takes up to 418 ns to empty, longer than the FPGA's 417 ns. The driver's
    handshake (DRV p36) is relied on, and that is unverified (owner-decision-3; this also bears on B5's 400 vs
    100 ns).

## Part 2: VDS_LVL

| Level | Trip voltage (DRV p16) | Earliest trip at 125 / 150 / 175 °C | Latest trip, cold, typical part | Word W5 (400 ns dead / 100 ns) |
|---|---|---|---|---|
| 0.5 V (lesson 08, `decisions.md` line 793) | 0.45 to 0.55 V | 101 / 89 / **79 A** | 229 A | 0x328 / 0x128 |
| **0.6 V** (proposal) | 0.54 to 0.66 V | 121 / 107 / **95 A** | 275 A | **0x329 / 0x129** |
| 0.7 V | 0.63 to 0.77 V | 141 / 125 / 111 A | 321 A | 0x32A / 0x12A |

- **How the table is worked out.** Earliest trip = lowest trip voltage / (2.7 mΩ × 1.65, 1.87 or 2.11 at
  125, 150, 175 °C). The temperature factors are lesson 08's readings of FET diagram 9; I did not re-read the
  curve (the reviewer did, by eye: 2.11 at 175 °C matches 5.7 / 2.7 mΩ). Latest trip = highest trip voltage /
  2.4 mΩ, the typical figure at 25 °C. The datasheet gives no minimum on-resistance, so a better-than-typical
  part, or one colder than 25 °C, trips later still.
- **The board's own trip** is 79.7 A, or 82 A with 1 % parts, and the current rises about 3.4 A more before
  the gates act. That makes 85.4 A (lesson 08 DUAL). **0.5 V can fire first** at 79 A on a hot MOSFET. 0.6 V
  clears 85.4 A by 11 % at 175 °C. 0.7 V clears it by 30 %, but lets a short reach 321 A before acting. All
  three are under the 664 A pulse rating (FET p3).
- **What 0.6 V does not do.**
  - It does not catch lesson 21's blind-amplifier case (145 A) on a cold board: 145 A × 2.7 mΩ = 0.39 V,
    under the 0.54 V minimum. Lesson 21's README says the VDS trip "would act sooner". That holds only when
    the MOSFET is hot: 145 A needs 3.7 mΩ to reach 0.54 V and 4.6 mΩ to reach 0.66 V. On the "max" curve of
    FET p8 diagram 9, read by eye, that is about 85 °C before a worst-case part may trip and about 130 °C
    before it surely does (reviewer's reading).
  - The copper between the sense pins and the MOSFETs adds to what the driver sees. `circuit.py` ties VDRAIN
    to the bus net. That offset has not been worked out (pinlog DRV8353RS.md row "VDS trip at 0.6 V").
  - Whether a MOSFET survives a shoot-through for the 4 µs deglitch (OCP_DEG = 10b, same word) is not in its
    datasheet. OCP_DEG is not part of this decision.
- **Cost:** none. It is four bits of word W5, already 1001b in `drv8353_cfg.v`. The reset contradiction
  (1 V or 0.6 V) stops mattering once the word is written and read back.
- **Unblocks:** a short-circuit trip with a known level. `features.md` line 80: "its level is not chosen yet".

## Part 3: CBC = 0 against lesson 08's CBC = 1

- **The datasheet can be read two ways.** Table 16 (DRV p61) says CBC acts only in retry mode (OCP_MODE =
  01b). This board uses latched mode (00b), so on that reading the bit does nothing. Section 8.3.6.3 (DRV p51)
  says the trip "operates in cycle-by-cycle (CBC) mode by default", and that a new rising PWM edge clears the
  fault, with no mention of the mode. On that reading, lesson 08's CBC = 1 would let a latched shoot-through
  trip clear itself at the next PWM edge, up to every 50 µs. That is the automatic retry the latched mode is
  chosen to prevent.
- **CBC = 0 gives the same result under both readings:** no restart on a PWM edge. It costs nothing (one bit
  of word W4; it changes 0x6xx to 0x2xx). No reference says it is needed, so it is logged as a **design
  decision** (DRV8353.md section 3).
- **It only works if the FPGA also latches.** Audit finding 8: today the FPGA restarts by itself once nFAULT
  goes high. When the FPGA drops ENABLE, the driver resets and releases nFAULT, and the host's run bit is
  still set. So "the driver stays off" needs the FPGA-side fault latch from audit 8, fix (a), as well.

## Recommendation

1. **Wire in `drv8353_cfg.v` now with IDRIVE 300 / 300 mA (W3 = 0x343, W4 = 0x243), i.e. the module as it
   is.** Lower register 32's power-up value from 70 A to 60 A or less at the same time; the wire's 54 A
   suggests 54 A.
   - Of the options that meet TI's slew limit (DRV p11), this is the only one that keeps the MOSFET inside its
     100 V rating (FET p4) at the inductance this project has assumed (at 60.3 V and 80 A; on BRINGUP 6.8's
     86 A and 63.1 V it sits at about 100 V, see Part 1). A spike over 100 V puts the MOSFET into
     avalanche at every edge, and the MOSFET is only rated for single pulses (FET p3).
   - Its cost is heat at currents the board should not hold anyway (54 A wire, 35 A capacitors), plus a
     dead-time stretch the driver's handshake covers.
   - Do not leave the reset values. They are outside TI's recommended operating conditions on both edges.
2. **Plan one step up, IDRIVEN 300 → 600 mA (W3 = 0x344, W4 = 0x244), only after the loop inductance is
   known.**
   - Do it only if the layout extraction and BRINGUP test 6.8 show that 600 mA keeps
     (overshoot per ampere × 86 A + 63.1 V) under 100 V. On that basis it needs roughly 5 nH or less (the "about 6 nH"
     above is for 80 A at 60.3 V; scaled to 86 A and 63.1 V it is about 5.2 nH, reviewer's arithmetic).
   - It cuts switching heat by about a quarter and nearly restores the FPGA's dead-time cover (209 ns
     against 208 ns at the most gate charge).
   - Leave IDRIVEP at 300 mA unless heat forces it. Its bump margin rests on assumed hot thresholds. TI itself
     says to set these "in system" (DRV p68).
3. **VDS_LVL = 0.6 V (1001b).** It is the lowest level that cannot fire before the board's own 80 A trip on a
   175 °C MOSFET, and it still acts far below the 664 A pulse rating. W5 = 0x329 with the driver's 400 ns dead
   time, or 0x129 with 100 ns (B5 decides that part).
4. **CBC = 0.** It is free, and under both readings of DRV p51 / p61 a short-circuit trip then stays latched.
   Pair it with the FPGA fault latch from audit 8.
5. **Record the choice** in `board/decisions.md` as a new entry. It replaces entry 36 d ("left at its reset
   settings") and the 0x328 of the line-793 entry.

## What would confirm it after the choice

- **Words.** `fpga/dual/tests/test_drv8353_cfg.py` builds each word from DRV's field tables and checks the
  module against them. Its `WANT` changes only if 300/600 or another option is chosen. Add it to `make check`
  (DRV8353.md section 6).
- **Lessons.**
  - Swap `ADVISED` and `RESET` in `sim/02_gate_drive/dual.py` and in lesson 08's `dual.py`, as both DUAL.md
    files ask. Both should then pass their bump and spike rules.
  - Add a 600 mA row to lesson 02's inductance sweep, to replace my "about 6 nH".
  - Re-run `sim/06_heat_path/dual.py` at the chosen current, and reconcile its heat sum with lesson 02's
    (owner-decision-8).
  - Not run here, because the machine is under a no-load rule today.
- **Layout.** Work out the commutation loop's inductance from `board/dual/kicad/dual.kicad_pcb`. That replaces
  the assumed 10 nH in lessons 02, 08 and 09.
- **Bench (BRINGUP).**
  - Stage 5: probe the off gate at the MOSFET's own leads during the other's edge. This measures the bump
    that neither model can bound.
  - Test 6.8: measure overshoot per ampere at 300 and at 600 mA turn-off. That gives the go or no-go for
    step 2.
  - Read back all five registers after each ENABLE. The module already does this; status bit 11 is
    proposed for it.
  - A planted VDS trip: VDS_LVL set to its lowest code (0.06 V) for one run at about 20 to 25 A, within stage
    8's 30 A. Confirm that the driver stays off across many PWM edges with CBC = 0. Optionally repeat with
    CBC = 1 to learn which reading of DRV p51 / p61 is true. The owner should approve this test; it is not
    yet in BRINGUP.md.
- **What none of these cover:** the driver's IDRIVE spread (typical only, DRV p13-14), the MOSFET's minimum
  Qgd and minimum on-resistance (not given), and the true hot threshold (FET gives only typical curves).

## Reviewed

Reviewed 2026-12-10 against DRV SLVSDY6A (p11, p12, p13-14, p16, p31, p36-37, p50-51, p53, p60-62, p68), FET
Rev 2.4 (p3, p4, p8 diagrams 9-11), lessons 02, 06 and 08 `DUAL.md`, the hand-calcs, lessons-dual and audit
reviews, `DRV8353.md`, `drv8353_cfg.v`, its test, `features.md`, `decisions.md`, `BRINGUP.md`, `HANDOVER.md`
and lesson 21's README on its branch. Every code value, word (0x343, 0x243, 0x344, 0x244, 0x384, 0x284,
0x388, 0x288, 0x3FF, 0x7FF, 0x328, 0x329, 0x129, 0x32A), slew, bump, gate-empty time, heat, temperature,
interpolation and trip current was recomputed and agrees. Corrected:

- The CBC sentence of 8.3.6.3 is on DRV **p51**, not p50 (section starts on p50). Fixed in the source list,
  the table, Part 3, recommendation 4 and the bench test.
- "Forgets after 1 ms of ENABLE low": the 1 ms is tSLEEP's maximum on DRV **p12**; p53 says only that the
  registers reset in sleep. Citation added.
- Rule 1: the 23.4 nC is for the 61.2 V swing (bus plus diode), not 60.3 V; the 1.35 factor is a slew ratio
  (17.5 ns against 23.5 ns), not an edge time; and the figures use typical IDRIVE and Qgd, so "no assumption"
  was too strong.
- That factor was not applied. On it, a 600 mA turn-off is about 2.1 V/ns, so "passes slew by a wide margin"
  for 300 / 600 (and the pass for 550 / 600) holds only on the average. Note added under the table and in
  both options.
- 300 / 300's "5 V to spare" is on lesson 02's 60.3 V, 80 A basis. On BRINGUP 6.8's 86 A, 63.1 V basis it is
  about 100.4 V (overshoot scaled with current). Added to the option and recommendation 1.
- Recommendation 2: on BRINGUP 6.8's basis the inductance needed is about 5 nH, not 6 nH; "restores" the
  dead-time cover became "nearly restores" (209 against 208 ns), matching Part 1.
- Lesson 21 case: "only when warm" made specific (about 85 °C may trip, about 130 °C surely, worst-case part,
  diagram 9 read by eye).
- Latest VDS trip uses 2.4 mΩ typical at 25 °C; colder parts trip later. Stated.
- `features.md` quote is line 80, not 79.

Not changed, but noted: the 550 / 600 and 300 / 600 gate-empty figure (209 ns) is 0.5 ns over half of
417 ns; the study calls it "the boundary" rather than bolding it. The hot thresholds (1.06, 1.10, 1.55 V) and
the 10 nH remain assumptions, as the study says. No simulation, lesson script or build was run for this review.
