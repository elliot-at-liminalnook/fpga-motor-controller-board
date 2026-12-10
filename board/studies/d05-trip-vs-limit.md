# Study d05: the hardware trip against the FPGA's current limit

Written 2026-12-10. Read-only: no simulation, lesson script or build was run. The only thing run was a small
arithmetic script, `/tmp/claude-1000/s/375823816851/scratchpad/d05/sums.py`. It copies lesson 22's own
formulas (`trip_current`, `i_fpga`, `corner`, on branch `worktree-agent-aaabf56e3ba05300d`,
`sim/22_tolerances/run.py` lines 174 to 245 and 472 to 497) and works the same corners for the other resistor
values. For the divider as drawn it matches lesson 22 exactly: 77.57 A against "77.6 A". For the two changes
lesson 22 only estimated by scaling, it lands near but not on lesson 22's figures: 81.39 A against "81.3 A"
(20.5 kΩ) and 78.71 A against "about 78.9 A" (0.1 % parts).

## The question in one sentence

On a board whose parts sit at the wrong end of their tolerances, the hardware over-current trip can act at a
current the FPGA is allowed to ask for (70 A, register 32). Should the owner fix this by raising the trip, by
using tighter resistors in the trip, or by lowering the FPGA's limit?

## Words used

- **Hardware trip**: six comparators on each motor's three current readings (`board/dual/circuit.py`, the
  "hardware trip" block, about lines 314 to 360). If any phase current goes past a fixed level, a latch turns
  all six switches off. It needs no FPGA. It stays off until the FPGA resets it, so a trip is a **stop**.
- **Trip divider**: three resistors from 3.3 V to ground: 10 kΩ, 18.7 kΩ, 10 kΩ. The voltages between them set
  the trip's high and low levels. Lesson 22 names them R42 to R44 and R91 to R93.
- **Register 32 (`i_max`)**: the most current the FPGA lets flow in a winding, counting torque current and
  field-weakening current together. After reset it is 70 A (`fpga/dual/rtl/can_regs2.v` line 88, value 13902).
  The host refuses more than 70 A unless told to insist (`host/motorctl/registers.py` line 27,
  `controller.py` lines 316 to 322).
- **Field weakening**: extra current that the FPGA pushes against the magnets so the motor can turn faster than
  the battery voltage alone allows.
- **Ripple**: the current is not flat. It rises while a switch is on and falls while it is off, 20,000 times a
  second. The FPGA holds the **average** at its limit, and the peak sits above it by half the ripple: bus
  voltage / (24 × winding inductance × 20 kHz) (lesson 01, `sim/01_half_bridge/DUAL.md`).
- **Tolerance**: how far a part may be from its printed value. **Corner**: a board with every part at the limit
  that hurts most.
- **"In the FPGA's own amperes"**: the current as the FPGA's converter reads it. The trip and the FPGA read the
  same amplifier output, so some errors move both of them together and do not matter here (below).

## Why it matters

If the trip can act below what the FPGA asks for, a healthy board can stop for no reason under hard
acceleration or hard braking. It latches off and the motor coasts. Nothing is damaged: the trip is the safe
thing to happen (`sim/05_motor_plant/DUAL.md`: "A trip here is safe... It is a board that stops when it should
not"). But it may happen on one board in a batch and not on another, which is hard to diagnose. On a vehicle, a
sudden loss of drive under load is a real nuisance and can be a hazard.

## The numbers as drawn today

### Where the trip acts

| Figure | Value | Source |
|---|---|---|
| Nominal trip, both directions | 79.73 A: (3.3 V × 28.7 / 38.7 − 1.65 V) / (20 × 0.5 mΩ) | `circuit.py` lines 324 to 326; lesson 22 check 4 |
| Lowest trip **in the FPGA's own amperes**, every part at its worst | **77.6 A** (77.57 A by my copy) | lesson 22, check 4 and "What fails" 1 |
| Lowest trip in true amperes | 74.4 A | lesson 22's hand corner, 74.57 A, less 0.18 A for the amplifier's common-mode error and noise (`run.py` lines 754 to 755) |
| Highest trip in true amperes | 86.2 A | lesson 22's hand corner, 86.06 A, plus the same 0.18 A; lesson 22 check 4 gives "86.2 A at most" |

**Why the brief says 77.5 A and this study uses 77.6 A.** The hand-calculation review
(`board/reviews/hand-calcs-2026-12-10.md`, "01_half_bridge") reached 77.50 A. It added up three errors:

- the divider at 1 %, which moves the trip by 1.59 %;
- the shunt at 1 %;
- the amplifier's gain at 0.2 %.

The shunt and the gain move the FPGA's reading and the trip together, because both look at the same amplifier
output. A shunt 1 % high makes the FPGA hold 1 % less true current, and makes the trip act 1 % lower as well
(`sim/05_motor_plant/DUAL.md`, "What cancels"; lesson 22 README, "Between the trip and the FPGA's own limit the
rail, the shunt and the amplifier's gain cancel"). So 77.50 A mixes a true-ampere trip with a limit that is in
the FPGA's amperes.

Lesson 22 does the sum the right way round. It leaves those three errors out and puts in the ones that do not
cancel:

| Error that does not cancel | Size | Source |
|---|---|---|
| The divider, 1 % parts | 1.27 A | Vishay CRCW0603 e3, `docs/datasheets/vishay_dcrcwe3.pdf` p1: ±1 % or ±5 % only. `board/dual/BOM.md` line 140: every resistor without a maker's number is 1 % thick film |
| The comparator's offset | 3 mV at most over −40 to 125 °C, which is 0.30 A | LM339LV, SNOSDA4D p12, table 5.11 (checked here) |
| The amplifier's mid-point, which the FPGA zeroes out and the trip does not | reference divider 0.1 %, 0.17 A; offset 25 µV plus supply and drift terms, 0.11 A | INA240, SBOS662C p5 (checked here) |
| The converter's gain and non-linearity | about 0.1 A | ADS7038, SBAS979C p5, as cited by lesson 22 (not re-read here) |
| The amplifier's common-mode error and noise | 0.18 A | lesson 22 |

The two sums land 0.1 A apart, so the answer barely moves. The 77.6 A figure is the one to use, and the reason
for it is the one above. Lesson 05 gives 78.16 A (`sim/05_motor_plant/DUAL.md` line 99). That sum leaves out the
amplifier's zero and the common-mode error, so it is the least complete of the three.

### What the FPGA can actually reach at 70 A

| Case | Peak in a winding | Source |
|---|---|---|
| 16 µH motor at 50.4 V (full battery), ripple only | 76.6 A | 70 + 50.4 / (24 × 16 µH × 20 kHz) |
| The same at 60.3 V (the over-voltage trip's nominal level at a rail of exactly 3.3 V; 60.6 V with the rail's real 3.318 V, `circuit.py` lines 337 to 339, which gives 77.9 A; hard braking) | 77.85 A | lesson 01 DUAL.md; the hand-calculation review agrees |
| The same at 63.1 V (the over-voltage trip's highest level with its 0.1 % divider, `circuit.py` lines 336 to 341) | 78.2 A | the same sum |
| Lesson 15 run 5, turning fast, field weakening | 76 A at worst | `sim/15_limits/README.md` lines 126 to 134 |
| Lesson 22, 70 A asked with 60 A of field weakening up to top speed, perfect parts | **78.5 A** | lesson 22 check 4 |
| Lesson 22, the same run on the board whose trip is lowest | **tripped at 89.2 ms** | lesson 22 check 4: FAIL |

On top of the ripple-only hand figures (the first three rows), the loop hunts by about one switching step,
0.88 A (lesson 01 DUAL.md finding 5, cited in the hand-calculation review; measured there in a clamped motor).
The simulated rows (lesson 15, lesson 22) already contain the loop's own hunting, so the 0.88 A is not added to
them. Working the other way, in the board's favour and not counted here, the trip's 1 kΩ / 1 nF filter hides
about 0.6 A of a short peak (`board/reviews/lessons-dual-2026-12-10.md`, owner-decision-2).

**Room today:** 77.6 − 78.5 = **−0.9 A** (lesson 22's case) and 77.6 − 78.2 = **−0.6 A** (braking at the highest
over-voltage level). Either way there is no room, and lesson 22 has already shown one actual trip in a
simulation.

### A second limit that no fixed number solves

The ripple grows as the inductance falls. 70 A needs at least 12.9 µH in a winding at 60.3 V (owner-decision-1
in `board/reviews/lessons-dual-2026-12-10.md`). That figure is against the nominal 79.7 A trip. Against the
lowest trip, 77.6 A, it is 60.3 / (24 × 20 kHz × 7.6 A) = 16.5 µH, which the lessons' own 16 µH motor is
already under. A 5 µH motor at 70 A reaches the trip on any board. Whatever is
chosen below, register 32 should also be capped from the inductance the FPGA measures, or the rule should at
least be written beside register 32. That is a separate decision. It is mentioned because it changes how much
any option below is worth.

## The options

All of them cost no board area, need no new footprint, and put no parts on the second side.

### A. Make the three trip resistors 0.1 % parts (six on the board)

- **Numbers:** the lowest trip in the FPGA's amperes rises from 77.6 to **78.7 A**. My copy gives 78.71 A;
  lesson 22 says "about 78.9 A". Nominal stays 79.73 A, and the highest true trip falls to 85.1 A.
- **Room:** +0.2 A over lesson 22's 78.5 A, and +0.5 A over 78.2 A while braking. In the braking hand sum the
  loop's 0.88 A of hunting uses all of that, and 0.2 A over a simulated peak is no margin. **Not enough on its own**, and lesson 22 says the same ("Resistors of 0.1 % in that
  divider are not enough alone"). What is left is the comparator's 3 mV and the amplifier's zero, which no
  resistor can remove.
- **Cost:** six resistors of a dearer kind. No 0.1 % series has been picked yet. Vishay CRCW e3, the board's
  resistor, comes only in 1 % and 5 % (vishay_dcrcwe3 p1). The over-voltage divider, made 0.1 % by
  decisions.md 41, needs a 0.1 % series too, so A would share that new BOM line. Its price is not known here.
- **Blocks / unblocks:** it unblocks nothing alone. Combined with B or C it adds about 1.1 A of room.

### B. Change the middle trip resistor from 18.7 kΩ to 20.5 kΩ (two parts, one for each motor)

20.5 kΩ is in the E96 range of the same Vishay series (vishay_dcrcwe3 p2), so there is no new kind of part.

- **Numbers:**
  - Nominal trip 3.3 × (30.5 / 40.5 − 0.5) / 0.01 = **83.5 A**.
  - Lowest in the FPGA's amperes **81.4 A** (lesson 22: 81.3 A).
  - True amperes 78.1 to 90.2 A.
  - Both levels stay symmetric about 1.65 V: 2.485 V and 0.815 V.
- **Room:** 81.4 − 78.5 = **+2.9 A** (lesson 22's case) and 81.4 − 78.2 = **+3.2 A** while braking. That is
  enough to cover the loop's 0.88 A. With 0.1 % parts as well (A + B): 82.5 A at the least, 89.0 A at the most.
- **Still within the parts' limits:**
  - **Shunt.** The highest trip, 90.2 A, is under the shunt's 109.5 A held. That figure comes from 6 W with its
    terminals at 70 °C (Bourns CSS2H-2512 REV. 01/26 p1, footnote 1: "Terminal temperature"; now in
    `docs/datasheets`, read here; lesson 22 says it was not read then). Holding the terminals at 70 °C is up to
    the copper around it. The shunt also passes a "short time overload" test of 5 × rated power for 5 s with at
    most 0.5 % change, which is 245 A (the same page).
  - **MOSFET.** 90.2 A is under the MOSFET's 127 A continuous at a 100 °C case (IPB027N10N5 Rev. 2.4 p3, read
    here).
  - **Converter.** The converter reads up to 165 A, so the trip stays readable.
  - **The gate driver's own trip.** `fpga/dual/DRV8353.md` section 3 ("A short circuit latches off") chose
    VDS_LVL = 0.6 V so that the driver's own trip stays clear of the board's 80 A: its earliest is 95 A with the
    MOSFETs at 175 °C, 107 A at 150 °C (DRV8353 p16 and lesson 08's reading of the MOSFET's on-resistance curve,
    as cited there; not re-read here). That was "clear by 18 %". Against B's highest trip, 90.2 A, it is clear by
    only about 5 % at 175 °C. The board's trip still acts first, but the gap between the two is much smaller.
- **Costs:**
  - **A larger current at the moment of a trip.** The energy left in the windings grows with the square of
    the current: +9.7 % at nominal. The largest motor whose energy fits under 80 V after a trip, by lesson 22's
    formula (`run.py` line 830) at today's highest over-voltage level, 63.1 V, falls from about 269 µH (at
    86.2 A) to about 246 µH (at 90.2 A). That is only my arithmetic; nothing was simulated. (Lesson 22 itself
    printed this with 1 % parts, at 64.5 V: about 249 µH at 86.2 A.)
  - **A larger turn-off spike at a trip.** The voltage spike when a switch turns off grows roughly with the
    current it turns off. Lesson 02 simulated 95 V at 80 A, a 60.3 V bus and the proposed 300 mA gate drive,
    on an **assumed** 10 nH (`lessons-dual` review, fpga-7). Scaled in proportion, that spike is about 1.6 V
    higher at 83.5 A. At the worst corner (90.2 A on a 63.1 V bus) it is near 102 V on a 100 V part, against
    about 100.5 V with today's 86.2 A. This is a rough scaling of a figure that rests on an inductance nobody
    has measured. Until the layout's loop inductance and the gate drive are settled, it is a real cost and not
    a known one.
  - **Every lesson that uses the trip level has to be re-run.** Lessons 01, 03, 05, 08, 10 and 11 (their
    `dual.py`), and lesson 14's simulator (so lessons 15, 16 and 22 too), read the resistors from `circuit.py`.
    Four lessons have 80 A written into their own code and would need editing: 02 (`sim/02_gate_drive/dual.py`
    line 155, used for the turn-off spike), 09 (`sim/09_bus_capacitors/dual.py` line 70), 13
    (`sim/13_overvoltage_ladder/dual.py` line 195) and 15 (`sim/15_limits/run.py` line 47, `I_TRIP = 80.0`).
    STATUS.md (line 227, "+-80 A") and features.md (line 182, "trip at 80 A") say 80 A once each.
  - The board stops later in a real fault. In a hard short the current runs past 80 A and 90 A alike within
    the trip's own 2 µs, so the higher level changes little there; it matters most for a slow overload. (The
    gate driver's own trip is not faster: it waits 4 µs, OCP_DEG in `fpga/dual/DRV8353.md`, and acts at 95 A or
    more, so the board's trip stays the first to act in either case.)
- **Blocks / unblocks:** keeps 70 A, and keeps lesson 15's "70 A, not 76" and the host's 70 A as they are. Needs
  a schematic change, so it touches the layout's parity check, though not its geometry.

### C. Lower register 32's reset value from 70 A to 66 A (lesson 22's proposal)

- **Numbers:** the peak falls by about the same 4 A, because the ripple does not depend on the current asked
  for. Lesson 22's case becomes about 74.5 A, and braking at 63.1 V becomes 74.2 A.
  - Room against 77.6 A: **+3.1 A** and **+3.4 A**. Lesson 22's simulated peak already has the loop's hunting
    in it, so its 3.1 A stands; the braking hand sum, less the loop's 0.88 A, leaves about 2.5 A.
  - The most that keeps 2 A of room in lesson 22's case is 67.1 A. The most that keeps 1 A in the braking case,
    after the hunting, is 67.5 A. So 66 A has about 1 A in hand, and **67 A** is the most a number can be with
    2 A kept.
- **Cost:**
  - About 5.7 % less peak torque current, 66 A against 70 A. This changes little in use. The board's held
    limits are already much lower: 54 A for the motor wire, and about 35 A in both motors for the bus
    capacitors (`board/features.md` line 182, "Largest phase current held"). 70 A was only ever a short peak.
  - No parts, no area, no change to the board.
- **What changes:**
  - `can_regs2.v` line 88: 13902 becomes 13107, which is 66 A in the same units (round(66 / 165 × 32768) =
    round(13107.2), the host's own rule, `registers.py` lines 88 to 90; scaling 13902 by 66 / 70 gives 13108,
    which the host's tests would not accept). Its comment at lines 12 to 13, and `channel_core.v` line 222's
    comment, say "70 A after reset".
  - `host/motorctl/registers.py` line 26 (`I_MAX_RESET_RAW`), line 27 (`I_MAX_ADVISED_A` becomes 66.0) and
    line 75 (the register's description). The host's check at `controller.py` line 457 follows the constant,
    but its message says "no more than 70 A" in so many words.
  - The 70 A refusal in `controller.py` lines 315 to 322 follows `I_MAX_ADVISED_A`; only its docstring says
    70 A. (`identify.v` has no 70 A cap: it does not touch register 32. The lessons-dual review's
    owner-decision-1 says it does; that is wrong.)
  - The tests that hold 13902 or 70 A: `fpga/dual/tests/test_can_regs2.py` lines 72 and 716,
    `host/tests/test_registers.py` (lines 11 to 12, 63, 113, 136, 224, 238), `host/tests/test_verilog.py`
    line 123. `host/tests/test_controller.py` line 183 (76 A refused) still holds. Also `host/README.md` line
    128 and `fpga/dual/DRV8353.md` line 204.
  - features.md line 182 ("the figure to rely on is 70 A").
  - Lesson 15 run 5, and lessons 05 and 22's "70 A" rows, need re-running.
- **What it does not fix:**
  - A user can still set more than 66 A with `above_advised=True`.
  - A low-inductance motor is still a problem: at 66 A and 63.1 V, a winding under about 11.3 µH reaches the
    trip, or under 12.3 µH once the loop's 0.88 A of hunting is counted. That is
    63.1 / (24 × 20 kHz × (77.6 − 66)), and the same with 0.88 A less room. The L-based cap in the section above is still needed.
- **Blocks / unblocks:** reversible at any time from the FPGA, with no new board. It keeps every hardware figure
  that has been worked or simulated at the 80 A level (lessons 01 to 03, 05, 08 to 11, 13, 15 and 22) as it is.

### Not recommended: changing the divider in other ways

The trip is set by the ratio of the three resistors, so only the middle one needs to change. I also worked two
smaller steps (1 % parts):

| Middle resistor | Lowest trip, FPGA's amperes |
|---|---|
| 19.6 kΩ | 79.5 A |
| 20.0 kΩ | 80.4 A |

Neither gives 2 A of room over 78.5 A, so 20.5 kΩ is the smallest E96 step that does.

## Recommendation

**Take C now: register 32's reset value becomes 66 A (or 67 A at most). Also write the inductance rule beside
register 32. Leave the trip divider as drawn until the turn-off spike is known. Then reconsider B if the
70 A peak is wanted back.**

Why:

1. **C closes the gap with the same room B gives (about 3 A) and changes no hardware.** Every trip figure that
   lessons 01, 03, 05, 08, 10, 11 and 22 have worked from the drawn divider stays valid. B would invalidate them,
   and lessons 02, 09, 13 and 15 have 80 A written into their code.
2. **B makes the trip act at a higher current.** That gives a larger switch-off spike at a moment when, by the
   only figure we have (95 V on an assumed 10 nH, gate drive not yet joined up), the margin on 100 V MOSFETs is
   already about nothing. Making the board's last line of defence act later, while that margin is unmeasured,
   is the wrong way round for a design that has to be checkable.
3. **The 4 A given up costs almost nothing in use.** The board holds 54 A for the wire and about 35 A for the
   bus capacitors. 70 A was a short peak.
4. **A on its own does not work** (+0.2 A). It would only be worth adding if B is chosen later, and decisions.md
   41's over-voltage divider already needs a 0.1 % series to be picked.
5. **C is reversible.** After bring-up has measured the real switching spike, the owner can move to B (or
   A + B) and set 70 A back, without throwing away a board.

If the owner prefers to keep 70 A from the start, B with 20.5 kΩ is the only one-part change that gives enough
room. It should be taken together with joining the gate-driver configuration (300 mA, `fpga/dual/DRV8353.md`
section 6) and a spike check on the real layout.

## What would confirm the choice

For **C**:

1. Lesson 22 re-run on the corner board (`run.py`, the `("limit", "corner")` scenario) with 66 A asked and the
   same 60 A of field weakening. Pass: **no trip**, and the peak in that board's own amperes at least 2 A under
   its lowest trip, 77.6 A.
2. A test in the FPGA's own test bench that register 32 reads 13107 after reset.
3. The host's check at `controller.py` line 457 passing with 66 A.
4. Lesson 15 run 5 at 66 A: no trip, peak under 77.6 − 2 A.
5. A one-line hand check in a lesson script, which fails if this is broken:
   `i_max + bus_ov_max / (24 × L_min × 20 kHz) + 0.88 A + 2 A ≤ lowest trip in the FPGA's amperes`, where
   `L_min` is the smallest inductance the FPGA allows without lowering register 32 further.

For **B** (if chosen instead):

1. `board/dual/check.py` ERC and round trip, and `kicad-cli pcb drc --schematic-parity` after the value change.
2. Lesson 22 re-run. Pass: the lowest trip in the FPGA's amperes is near 81.4 A (this study's hand
   sum; lesson 22's scaled estimate is 81.3 A) and within 0.7 A of the
   simulation; the highest is still under 109.5 A (shunt, 6 W) and 127 A (MOSFET at a 100 °C case); the corner
   board at 70 A does not trip.
3. Lessons 01, 03, 05, 08, 10 and 11 re-run, and lessons 02, 09, 13 and 15 re-run with their `I_TRIP`
   changed to 83.5 A (90.2 A where the case is the highest corner).
4. Lesson 02 / 08's turn-off spike re-done at 90 A with the layout's own loop inductance, which is the open
   question behind recommendation point 2.

## What this study does not cover

- No simulation was run. The B and A + B figures are hand sums that copy lesson 22's formulas; lesson 22 itself
  ran only the drawn divider.
- The converter's figures (ADS7038 p5) and the TLV62569 rail figures were taken from lesson 22's citations and
  not re-read. The LM339LV, INA240, CSS2H-2512, IPB027N10N5 and CRCW e3 figures above were read here.
- The temperature drift of the shunt (100 ppm/K, CSS2H p1) and of the resistors while running. Lesson 22 fixes
  them for a run.
- The turn-off spike scaling in option B assumes the spike grows in proportion to the current. The 10 nH behind
  the 95 V is assumed, not measured.
- Production spread: the corners are a worst case, not a likelihood.
- The gate driver's own over-current trip (DRV8353). `fpga/dual/DRV8353.md` proposes VDS_LVL = 0.6 V and a
  4 µs wait, but that module is not yet joined to the design (its section 6), and features.md lines 73 to 80
  still say its level is not chosen.

## Reviewed

Reviewed 2026-12-10 against lesson 22's `run.py` and README (branch `worktree-agent-aaabf56e3ba05300d`), the
other lessons, the reviews, the host and FPGA code and the datasheets in `docs/datasheets`. The arithmetic in
`d05/sums.py` was re-run and reproduces every figure the study quotes from it. Corrected:

1. Register 32 at 66 A is **13107**, not 13108: the host's own rule is round(66 / 165 × 32768) = round(13107.2).
2. `identify.v` has no 70 A cap (it does not touch register 32); the study had copied that from the lessons-dual
   review. The list of what changes for option C now names the comments, host constants and tests that hold
   13902 or "70 A".
3. The lessons that use the trip level: 03 and 10 also read the divider from `circuit.py`, and 02, 09 and 13, not
   only 15, have 80 A written in. "±80 A in several places" in STATUS.md and features.md is once in each.
4. The lowest true trip, 74.4 A, is lesson 22's 74.57 A **less** 0.18 A, not plus.
5. The loop's 0.88 A of hunting was subtracted from lesson 22's simulated peak, which already contains it;
   now it is applied only to the ripple-only hand sums (option C's room is 3.1 A and 2.5 A, not 2.2 to 2.5 A).
   The trip filter's 0.6 A is now said to work in the board's favour.
6. The shunt's 6 W is with its terminals at 70 °C (Bourns p1 footnote 1), and the 5 × for 5 s figure is an
   overload test, not a rating.
7. Option B gains a cost the study had missed: the gate driver's own trip (95 A at the earliest, hot, per
   `DRV8353.md`) would be clear of the board's highest trip by about 5 % instead of 18 %. The claim that a
   short is caught first by the driver's trip was wrong (it waits 4 µs and acts at 95 A or more) and is replaced.
8. The energy figure (269 µH falling to 246 µH) is now stated as this study's arithmetic at 63.1 V, not as a
   figure of lesson 22's, which printed about 249 µH at 64.5 V with 1 % parts.
9. Smaller: the claim that every figure matches lesson 22's (78.71 A against lesson 22's "about 78.9 A" does
   not); the 12.9 µH minimum is against the nominal trip (16.5 µH against the lowest); the 60.3 V level is at a rail of exactly 3.3 V (60.6 V with the real rail); lesson 22 line ranges.

Checked and found right: 79.73 A, 77.57 A, 1.27 A, 1.59 %, 77.50 A, 78.16 A (lesson 05 line 99), 76.6 / 77.85 /
78.2 A peaks, 12.9 µH, 0.88 A, 0.6 A, the B and A + B corners, 2.485 / 0.815 V, 67.1 and 67.5 A, 11.3 and
12.3 µH, the turn-off spike scaling, LM339LV p12 table 5.11 (3 mV, −40 to 125 °C), INA240 SBOS662C p5 (25 µV,
0.1 % reference divider), IPB027N10N5 Rev. 2.4 p3 (127 A at a 100 °C case), Vishay CRCW e3 p1 (±1 % or ±5 %)
and p2 (E96), BOM.md line 140, can_regs2.v line 88, registers.py line 27, controller.py lines 315 to 322 and
457, features.md lines 73 to 80 and 182, lesson 15 `run.py` line 47 and README lines 126 to 134. The ADS7038
and TLV62569 figures were still not re-read. The recommendation (C now, B later if wanted) is unchanged.
