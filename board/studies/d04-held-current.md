# Owner decision d04: the held current and the bulk capacitors

Written 2026-12-10 for the owner, read-only: nothing was run except a few lines of arithmetic. Every figure
names where it came from. "Unverified" means nobody has read it in a maker's document.

## The question, in one sentence

The twelve bulk capacitors can carry the ripple of about 35 A in both motors for as long as you like, but the
FPGA lets each motor hold 70 A. Should the board (a) get more or bigger capacitors, (b) have the FPGA fold the
current back after a short time, or (c) just write the limit down?

## Why it matters

Some words first:
- **Bulk capacitors** ("cans") are the twelve tall 100 uF capacitors across the battery supply (the **bus**).
- **Ripple current** is the pulsing part of the current the bridges draw, 20,000 pulses a second. The cans
  supply it, and it heats them.
- **Held current** is a motor current kept up for longer than a few seconds.
- **Fold-back** means the FPGA lowers the current limit after a time, then raises it again once the parts have
  cooled.

Each can has a ripple **rating**: the most ripple it may carry for its rated life. Panasonic's sheet says not to go
over it (`docs/datasheets/panasonic_zsu.pdf` p6, caution (5)). If you do, the can runs hot and wears out early.
The sheet says the causes it lists, excessive ripple among them, can in the worst case lead to "an explosion or
ignition incident" (p6, the paragraph above cautions (1) to (5)); caution (5) adds that a can used past its life
may short-circuit "and ignites or explodes". The FMEA adds that a can failing into a *resistive* short (leaking or
worn out, a few to tens of ohms) is neither cleared nor seen by anything on this board
(`board/reviews/fmea-2026-12-10.md` lines 36 and 1959); only a hard short is cleared, by the fuse, and only below
1000 A (line 1958). So a limit that is only written down is a limit that someone will pass.

**What to take away:** you already decided the requirement on 2026-11-25. Row O of
`board/features.md` (line 418) says "30 A all day, 60 A peak for a few seconds". The
capacitors meet that. What is missing is the part of the design that makes "a few seconds" true. That part is an
FPGA job, not a capacitor job.

## The facts the options share

| Fact | Figure | Source |
|---|---|---|
| The part | Panasonic EEHZS1K101UP: 100 uF, 80 V, hybrid polymer, size G16 (10 x 16.5 mm) | `board/dual/circuit.py` line 168; `panasonic_zsu.pdf` p2 |
| Its ripple rating | 3500 mA at 100 kHz and 125 C (2400 mA at 135 C); x 0.85 for 20 to 50 kHz, **2.98 A** | `panasonic_zsu.pdf` p2, the table and the frequency factors (checked again in `board/reviews/hand-calcs-2026-12-10.md` line 502) |
| Its ESR (series resistance) | 15 mOhm at 100 kHz, 20 C | `panasonic_zsu.pdf` p2 |
| How the two bridges add | **in full**: the FPGA starts both PWM counters together, so twelve cans under two bridges carry what six carried under one | `sim/09_bus_capacitors/DUAL.md`, finding 1 |
| Each can, both motors at 30 A | 2.47 A; 2.52 A with dead time and the motor's own ripple | DUAL.md, results table |
| Each can, both at 60 A / 76 A | 4.94 A / 6.25 A (1.7 and 2.1 times the rating) | DUAL.md |
| Each can, both held still at 70 A | about 3.36 A (still over) | `board/reviews/hand-calcs-2026-12-10.md` line 1536 |
| One motor alone at 30 A | 1.32 A in each of its own cans; the other row takes 47 %, **if** the bus copper between the rows is the planned 4.3 nH (five times worse: 3.2 A per can at 60 A, not 2.6 A) | DUAL.md, finding 4 |
| What else limits held current | the motor wire, **54 A** (Staubli FLEXI-2V 6,0, catalogue p11; conditions not read); 70 A FPGA reset limit (`channel_core.v` line 222); lesson 22 (unmerged branch) offers 66 A as one of two fixes for a trip that can act below 70 A | `board/features.md` line 182; `sim/22_tolerances/README.md` line 123 on branch worktree-agent-aaabf56e3ba05300d; integration list line 12 |

Arithmetic from those (python, this study). Ripple per can scales with current, so:
- Both motors equal: 2.98 / (2.52 / 30) = **35.5 A** each. This is the "about 35 A".
- One motor alone: 2.98 / (1.32 / 30) = **67.7 A**, about 66 A if the same 2 % that dead time and the motor's
  ripple add in the equal case (2.52 / 2.47) is applied (an estimate: DUAL.md gives no harsh figure for one
  alone). One motor alone at the 70 A reset limit is just over. With the bus copper five times worse than planned
  (finding 4), one alone at 66 A would be about 3.5 A per can, over.
- One can lost (open joint), both at 35 A: 3.21 A in each of the other eleven, over the rating
  (`fmea-2026-12-10.md` line 1960 gives 3.14 A, because it scales the 2.47 A figure, not the 2.52 A one).
  **At 35 A there is no margin for a lost can.**
- Not covered by any of these figures: how evenly the cans in one row share (DUAL.md models each row as one
  lump), and how hot the air round the cans is. The rating is for 125 C, and Panasonic gives no factor that raises
  the ripple rating in cooler air in what was read. What the sheet does give is a life equation (zsu p6) and the rule
  that 10 C cooler doubles the life (p5): cooler cans last longer at the same ripple. It does not give the
  temperature rise the rated ripple causes, so "cooler cans may carry more" cannot be turned into a figure here.

## Option A: more capacitors, or bigger ones

**Bigger ones do not exist in this family at 80 V.** Panasonic's 2026 hybrid catalogue
(`docs/datasheets/panasonic_hybrid_catalog_2026.5.pdf`) has eight 80 V surface-mount hybrids in four series. The
largest of each (all ripple figures at 100 kHz):

| Part | uF | Ripple | Catalogue PDF page |
|---|---|---|---|
| EEHZA1K470P (also 22 and 33 uF) | 47 | 1.7 A at 105 C (ZA is a 105 C series; p22 footnote *1) | p22 |
| EEHZC1K470P (also 22 and 33 uF) | 47 | 1.36 A at 125 C | p25 |
| EEHZS1K820P | 82 | 3.5 A at 125 C | p42 |
| **EEHZS1K101UP (on the board)** | 100 | 3.5 A at 125 C | p44 |

The radial-lead (through-hole) versions at 80 V, ZA-A and ZC-A, go only to 47 uF and the same 1.7 A and 1.36 A
(PDF p54 and p56). The board already has the best of them. The 63 V parts carry more ripple: EEHZU1J181UP (ZUU series) is 5.5 A at 125 C (p48). But
63 V is under the bus's own ceiling. The over-voltage trip can sit as high as 63.1 V and the surge diode at
64.4 V (`board/decisions.md` 41 j), and the owner chose 80 V on 2026-11-28 (decisions.md 23). **Rejected.**
Other makers' hybrids, and film capacitors, were not studied. Their datasheets are not in `docs/datasheets`.

**More of the same part.** The number needed for a held current I in both motors is 12 x I / 35.5:

| Held in both | Cans in all | Added | Extra keep-out area (13.3 x 11 mm each, decisions.md 23, written for the single-channel board; this layout sets the cans 10.9 mm apart, `layout.py` line 130) |
|---|---|---|---|
| 35 A (today) | 12 | 0 | 0 |
| 54 A (the wire's limit) | 19, so 20 to keep the channels alike | +8 | 11.7 cm2 |
| 60 A (row O's peak, all day) | 21, so 22 | +10 | 14.6 cm2 |
| 70 A (FPGA reset limit) | 24 | +12 | 17.6 cm2 |

- **Cost:** about $3 each, but that is a placeholder price. `board/dual/bom.py` line 363 says "NO SELLER FOUND"
  for this part number after four searches. Adding more of a part nobody can be shown to sell makes the supply
  risk bigger. The review asks for a seller before layout is final (`lessons-dual-2026-12-10.md` line 194).
- **Board area:** the board is 191 x 121 mm, four layers (`board/dual/LAYOUT.md`). Eight more cans is 5 % of
  it, as keep-out alone. In practice that means a second row of cans in each motor's tile, which makes the board
  about 11 mm taller (the same estimate in decisions.md 23 for the single-channel board; not measured on this
  layout). The cans are the tallest parts on the board (16.8 mm, decisions.md 23; Panasonic gives 16.5 +/- 0.3 mm
for the standard G16, zsu p1).
- **Farther from the bridges:** a second row sits farther from the MOSFETs. Panasonic warns that cans in
  parallel do not share evenly, and that unequal paths make some cans carry more than their rating (zsu p7).
  The more rows there are, the less the 35.5 A arithmetic can be trusted.
- **Blocks:** the layout. It has been placed and partly routed, and the router has to be run again (hours, and
  heavy on this machine). `layout.py` loops over `circuit.BULK_CAPS` (lines 460 and 741), but the positions come
  from a fixed list of six in one row (`BULK_U`, `Y_BULK`, lines 129 to 130). More than six a channel stops
  `layout.py` with an error until a second row is written into it by hand. `sim/09_bus_capacitors/dual.py` counts
  the parts drawn (lines 45 to 49), so its check re-works itself.
- **Unblocks:** a held current up to the wire's 54 A with no FPGA rule. But the MOSFETs' heat, the shunts at
  76 A (decisions.md 42 n, OPEN) and the wire still limit held current. Capacitors alone do not get you to 60 A.

## Option B: fold-back in the FPGA

The FPGA already limits each winding to register 32 (`fpga/dual/rtl/channel_core.v` lines 222 to 233), and
limits battery current with a smooth "cut" (lines 192 to 210). A fold-back would add one more limit, shared by
both channels because the cans are shared:

- Measure the **sum** of the two winding currents. The ripples add in full, so the sum is what heats the cans.
- While the sum is over about **66 A** (33 A each, or 66 A in one motor alone), fill a "budget" counter. While it
  is under, empty it. When the budget is full, bring the limit back to 33 A each until the budget has emptied.
- Size the budget from row O: **60 A in both for 2 s**, the case lesson 09 already checked. At 76 A each can
  warms about 0.5 K in 2 s, if a can holds 2 J per degree (DUAL.md finding 3; the 2 J/K is assumed, not read).
  Heat goes as current squared. A small table of steps (1, 2, 4 counts a period for bands above 66 A) is enough,
  so no multiplier is needed. Multiplier blocks are not the constraint (5 of 28 used, `fpga/dual/README.md`
  line 129); logic cells are (below).

Numbers:
- **Board cost and area:** none.
- **FPGA cost:** about 100 to 150 LUT4 by estimate (two size estimates already exist in `channel_core.v`, plus
  an adder, a compare and a counter). The room left is "at most some 1,300 places" (`board/STATUS.md`, FPGA code
  row; `fpga/dual/README.md` line 14 says a trial with 1,300 more did not place). This estimate is unverified until `build.py` runs.
- **What 33 A (not 35) buys:** a margin of 7 %, so one lost can (3.21 A at 35 A, 3.02 A at 33 A) is only just
  over (1.5 %), not 8 % over. Your choice: 35 A has no margin, and anything under 33 A costs torque.
- **What it does not cover:** the rating is an rms figure. Panasonic does not say over what time a burst above
  it may be averaged, and caution (5) (zsu p6) simply says not to exceed it. **A burst above the rating is a design
  decision with no reference.** It is the same one row O already made. The can's thermal time constant (how fast
  it heats and cools) is not published in what was read and would have to be measured. The one-motor-alone case
  at a summed 66 A is inside the rating only if the bus copper between the rows is as planned (DUAL.md finding 4).
- **Blocks:** nothing on the board. It is already on the FPGA list (`integration_todo.md` line 5, "held-current
  fold-back").
- **Unblocks:** it closes OPEN `held_current_bulk_caps_A` in `circuit.py` FPGA_MUST (line 1291) and the row in
  `features.md` line 186. It makes row O true instead of only written down.

## Option C: accept it, written down only

- **Cost, area:** none.
- **What it leaves:** the board ships with a 70 A reset limit and nothing to stop someone holding 60 to 70 A in
  both motors for minutes. The cans run at 1.7 to 2 times their rating. The FMEA says a can that fails short is
  neither cleared nor seen if the short is resistive. This fails the project's own test of "a design worth using", and the OPEN line stays
  open. A user who sets register 32 to 35 A by hand gets a safe board, but nothing makes them do it.

## Also possible: move one channel's PWM by a quarter period

This is not one of the three options, but it changes the sums. Starting one counter a **quarter** period late
makes the two bridges' 40 kHz ripple cancel. Each can then carries 0.94 A at 30 A and 2.4 A at 76 A, inside the
rating at every current, with no new parts (DUAL.md finding 5, and "The option": a few lines in three files,
`pwm3.v`, `channel_core.v` and `dual_top.v`).

- **Cost:** each channel reads its currents just as the other channel's switches change over. Lesson 14 would
  have to show that the switching noise does no harm. It only works when both motors carry similar current: one
  motor alone still has the 66 A figure above. Unequal currents and speeds are not covered by DUAL.md.
- **A text fault to fix whatever you choose:** `circuit.py` line 1292 and decisions.md 41 k say "half a period".
  DUAL.md finding 5 shows that half a period does **nothing** ("0.914 A, no help"). It must say a quarter.

## Recommendation

**Option B, fold-back in the FPGA, at a summed 66 A (33 A each), with a budget that allows row O's 60 A in both
for 2 s.** Do not add capacitors now.

Why:
1. It enforces a requirement you have already set (30 A all day, 60 A for a few seconds) and changes no copper.
2. More cans cannot reach your 60 A peak as a held current anyway, because the wire stops at 54 A. They would
   cost about 12 to 15 cm2 and a full re-route. And they are a part with no seller found.
3. No bigger 80 V part exists in Panasonic's hybrid range. The 63 V ones are under the bus ceiling.
4. The quarter-period shift may later remove the limit for equal loads at no board cost. It needs its own
   lesson 14 check, so it is a follow-up, not a replacement. Fold-back is still needed for unequal loads.

If you later want more than about 33 A **all day** (a change to row O), go back to option A with 20 cans. Get a
confirmed seller first.

## The checks that would confirm it after the choice

For option B (the recommendation):
1. **A rerunnable sum in `sim/09_bus_capacitors/dual.py`:** at the fold-back level (a summed 66 A, equal and
   one-alone), each can is at or under 2.98 A. The hand figure is the scaling above. It fails beyond a stated
   tolerance. Also report the case with one can lost.
2. **A run in `sim/14_closed_loop`** (the FPGA's own code against the circuit): ask both motors for 60 A. The
   limit holds 60 A for the budget time (hand figure: budget / fill rate, about 2 s), then folds to 33 A, and it
   comes back after the budget has emptied. The script fails if the time or the level is off by more than a
   stated tolerance. A planted case with the fold-back disabled must make it fail.
3. **`board/dual/check.py` part 13:** replace the OPEN line `held_current_bulk_caps_A` with a PASS. It reads the
   FPGA parameter and compares it with dual.py's limit.
4. **`fpga/dual/build.py`:** it still places, routes and meets 36 MHz with the added logic.
5. **On the first board (not before):** a thermocouple on the hottest can through a 60 A run in both motors.
   This measures the can's real heating and time constant, and replaces the assumed 2 J/K.

For option A: set `BULK_CAPS`, add the second row's positions to `layout.py`, and run `dual.py` again (each can at or under 2.98 A at the new held current); run
`layout.py`, `layoutcheck.py` and DRC with `--schematic-parity`; then the sharing between rows, which DUAL.md
does not model, needs a model of its own.

For the quarter shift: `dual.py` already shows 0.196 A per amp. Lesson 14 would need to show the current
readings are not disturbed at every duty, and a new case with unequal currents is needed.

## Reviewed

Reviewed 2026-12-10 against the sources named (read-only; arithmetic redone in python). Corrected:
- Row O is `board/features.md` line 418, not `sim/baseline_vesc6/mkvi-features.md` (81 lines long).
- The "explodes" quote: caution (5) (zsu p6) says it of a can used past its life; the excessive-ripple warning
  is the p6 paragraph above (1) to (5) ("explosion or ignition incident"). Both now cited as such.
- The FMEA does not say *every* short goes unseen: a hard short is cleared by the fuse below 1000 A (line 1958);
  a resistive or leaking one is neither cleared nor seen (lines 36, 1959). Option C changed to match.
- The catalogue has eight 80 V surface-mount hybrids (ZA and ZC each at 22, 33 and 47 uF, ZS 82 uF, ZSU 100 uF),
  not four, plus radial ZA-A and ZC-A to 47 uF (PDF p54, p56). The ZA figure's condition was readable: 100 kHz,
  105 C (p22 footnote). Conclusion unchanged: nothing at 80 V beats 3.5 A.
- `layout.py` does not follow a larger `BULK_CAPS` by itself: the positions are a fixed list of six (lines
  129 to 130). Option A's checks now include writing the second row.
- Multiplier blocks: 5 of 28 are used (`fpga/dual/README.md` line 129), not "none to spare". The limit for the
  fold-back is logic cells.
- One lost can at 33 A: 3.02 A, not 3.03 A. The FMEA's 3.14 A differs from 3.21 A because it scales 2.47 A.
- "About 66 A" for one motor alone is now marked as an estimate (DUAL.md has no harsh one-alone figure) and as
  resting on the planned bus copper (finding 4: five times worse gives about 3.5 A a can at 66 A).
- Lesson 22's 66 A is one of two fixes it offers, on an unmerged branch; line cited. The fold-back is already on
  the integration list (line 5).
- The quarter-period change is a few lines in three files, not three lines. Can height: 16.5 +/- 0.3 mm standard
  (zsu p1); 16.8 mm is decisions.md 23's figure. The 13.3 x 11 mm keep-out is the single-channel board's.
- Added: the ZSU sheet's life equation (p6) and "10 C cooler doubles the life" (p5), which the earlier text
  passed over when it said Panasonic gives nothing for cooler air.

Checked and found right: 3500 mA x 0.85 = 2.98 A, 15 mOhm, G16, 80 V (zsu p2; 0.85 applies to both 20-30 kHz and
30-50 kHz); 2.47 / 2.52 / 4.94 / 6.25 / 1.32 A, 47 %, 0.94 and 2.4 A, 0.196, 0.5 K (DUAL.md); 35.5 A, 67.7 A,
3.21 A, the can counts 19/21/24 and areas 11.7/14.6/17.6 cm2, 5 % of 191 x 121 mm; hand-calcs lines 502 and 1536;
fmea line 1960; bom.py line 363; lessons-dual line 194; decisions.md 23, 41 j (58.2 to 63.1 V, 64.4 V), 41 k
("half a period"), 42 n; circuit.py lines 168, 1291, 1292; channel_core.v lines 192 to 210 and 222 to 233;
features.md lines 182 and 186; STATUS.md FPGA row; Staubli FLEXI-2V 6,0 at 54 A (p11); EEHZU1J181UP 5.5 A (p48).
