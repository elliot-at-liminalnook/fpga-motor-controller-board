# d03-precharge: pre-charge and the battery entry

Study for an owner decision. Written 2026-12-10, read-only: nothing in the project was changed. No simulation was run.
The new numbers here are hand arithmetic. Every simulated figure is quoted from a file and the file is named.

## The question, in one sentence

How should the board's 1.24 mF of bus capacitors be filled from a 50.4 V battery? The choices are a resistor and
switch on the lead, an anti-spark plug, or an active circuit on the board. Each closing contact must stay inside the
gate driver's 2 V/µs, the capacitors' 100 A, and a spark-free plug.

## Terms used once

- **Bus**: the battery's two rails on the board, VBUS and GND. Both bridges and all the supplies hang on it.
- **Bus capacitors**: 12 × 100 µF Panasonic hybrid cans (EEHZS1K101UP, 80 V) plus the small ceramics. Lesson 21
  lumps the ceramics as 18 × 2.2 µF, which gives 1.24 mF, as `sim/21_faults/run.py` gives it (branch worktree-agent-a5f06cdf5fdd45424, line 49:
  `C_BUS = 12 * 100e-6 + 18 * 2.2e-6`). Counting every printed value on VBUS in `board/dual/circuit.py` (lines 166,
  168, 184, 185, 197, 791: 12 × 100 µF, 16 × 2.2 µF, 2 × 10 µF, 2 × 100 nF) gives 1.26 mF. `dual/check.py` uses the
  cans alone, 1.2 mF (`circuit.py` line 1204, `bus_F`). The difference does not change anything below.
- **Inrush**: the current that flows the instant an empty capacitor is joined to a battery. Only the wire's
  resistance and inductance hold it back.
- **Pre-charge**: filling the capacitors slowly through a resistor first. The main contact then closes onto a bus
  that is already nearly at the battery's voltage, so almost no current jumps.
- **Dwell**: how long the pre-charge path is in place before the main contact closes. Five time constants (5 RC)
  fill the bus to within 1 %.
- **Slew rate**: how fast a voltage rises, in volts per microsecond (V/µs).
- **Anti-spark plug**: a battery plug with an extra contact that touches first, through a built-in resistor.
- **UVLO divider** (under-voltage lock-out): two resistors on a regulator's enable pin. The regulator stays off until
  its input passes a set voltage.

## Why it matters

Joining a full battery straight to empty capacitors is close to a short for a moment. Four things go wrong, and each
has a source:

1. **The gate drivers' VDRAIN pin.** DRV8353 SLVSDY6A p10, Absolute Maximum Ratings: "MOSFET drain sense pin voltage
   slew rate (VDRAIN) 0 ... 2 V/µs". VDRAIN sits straight on VBUS (`circuit.py` line 175, the `drv` map; the audit's "line 170" is from an older copy). `dual/check.py`
   part 13 [15] steps a battery onto the bus with no pre-charge:
   - The project's own case (50.4 V, 0.05 Ω, 0.37 µH lead) gives 0.67 V/µs. That is inside the limit.
   - The sweep at 60.3 V gives up to 3.56 V/µs on a 5 mΩ, 0.1 µH source, and up to 103 V peak on a 1 µH lead.
     The peak is over the 80 V parts. `features.md` allows any battery under 0.05 Ω.
   - Correction recorded in `decisions.md` 41, "Corrections, row e": the fastest rise and the highest peak are
     different cases. Each one alone fails.
2. **The bulk capacitors' own rule.** Panasonic ZSU sheet p6 (`panasonic_zsu.pdf`; the 2026.5 catalogue p6 says the
   same), precautions (2): "Ensure that a rush current does not exceed 100 A." FMEA H38
   (`board/reviews/fmea-2026-12-10.md` line 1850) gives the plug-in figures, from a scratch ngspice run (rush.py,
   0.37 µH lead unless said), not part of `make check`. The voltages are read from rush.py's case list:
   - 65 A per can at 50.4 V and 78 A at 60.3 V, both at 0.05 Ω;
   - 138 A at 0.02 Ω, 60.3 V;
   - 182 A at 0.01 Ω, 60.3 V;
   - 335 A at 5 mΩ with 0.1 µH, 60.3 V.
   Panasonic lists rapid degradation, short circuit and, in the worst case, explosion or ignition.
3. **The spark at the plug.** The current at first touch is set by the source alone:
   - 50.4 V / 0.05 Ω = 1008 A as an upper bound with no inductance;
   - about 800 A with the 0.37 µH lead (check.py's rule: peak current = C × peak slew = 1.2 mF × 0.67 V/µs);
   - about 4.3 kA for the 5 mΩ, 0.1 µH battery at 60.3 V (1.2 mF × 3.56 V/µs).
   Amass says its XT90 may not be plugged or unplugged live (`datasheet-log.md` line 1409). Each such touch pits the
   contacts (`decisions.md` 39 c: the spark "wears any plug"). The fuse is not at risk: 1/2 C V² / R = 30 A²s against
   its 5000 A²s typical pre-arcing I²t (`circuit.py` lines 1150 and 1166; Bel 0ACH p2, a typical figure measured at
   10 × its rating).
4. **Every closing contact counts, not just the first plug-in.** FMEA H38 (iii, iv):
   - The bus drains in 0.14 to 0.5 s once the battery path opens (1.5 J at 10.8 to 3.1 W).
   - So the isolator switch on the lead gives a full un-precharged closure every time it is used. So does a
     bouncing plug.

How the energy works out: filling 1.24 mF to 50.4 V stores 1/2 C V² = **1.57 J** (2.25 J at 60.3 V). Charging
from a fixed voltage through any resistance also burns the same 1.57 J in that resistance. A pre-charge does not
avoid the energy. It moves it from a plug contact and the cans into a resistor made to take it.

Today's state:
- `REQUIRED_OFF_BOARD["pre-charge"]` (`circuit.py` ~line 1285) says only "1 ohm or more ... before the main contact
  closes".
- The OPEN list says pre-charge is "REQUIRED, off the board, and not chosen".
- check.py simulates the pre-charge only at 1 Ω, with no load on the bus (FMEA H38).

## The limits any pre-charge must meet (hand figures)

**Lower limit on the resistor: none that matters.** Even 1 Ω gives:
- a peak of 50.4 A, 4.2 A per can;
- a rise of 0.04 V/µs (V / RC);
- 5 RC = 6.2 ms.

The check's "1 Ω or more" is a fair floor.

| R | Peak current (all / per can) | Peak power in R | τ = RC | 5τ (dwell) |
|---|---|---|---|---|
| 1 Ω | 50 A / 4.2 A | 2.5 kW | 1.2 ms | 6.2 ms |
| 4.7 Ω | 10.7 A / 0.9 A | 540 W | 5.8 ms | 29 ms |
| 10 Ω | 5.0 A / 0.42 A | 254 W | 12.4 ms | 62 ms |
| 15 Ω | 3.4 A / 0.28 A | 169 W | 18.6 ms | 93 ms |

Each row: 1.57 J into the resistor per charge at 50.4 V. The peak power lasts about one τ.

**Upper limit on the resistor: the board's own load.** The 12 V regulator (LM5164) has EN/UVLO tied to VIN. LM5164
SNVSAU4D p14: "If EN/UVLO is directly connected to VIN, the regulator begins switching as soon as the internal bias
rails are active". Its least recommended VIN is 6 V (p4). From about 6 V up, the board is taken to draw its logic load
as constant power. Both the 6 V start and the constant power are **assumptions** (FMEA H38: no efficiency curve at low
input was read). That load is up to 10.8 W (`circuit.py` line 721: 0.765 A × 12 V / 85 %, with both encoder cables
shorted). The 3.1 W "typical" figure is FMEA H38's own and, by its correction (d), has no source in `circuit.py`.

The bus passes 6 V only if R < 6 V × (V_batt − 6 V) / P:
- **16.7 Ω** at 36 V and 10.8 W;
- 24.7 Ω at 50.4 V;
- 58 Ω at 36 V and 3.1 W.

Above that the bus stalls near 6 V, and the main contact closes onto a 30 to 44 V step. That is no pre-charge at
all, and nothing shows it. `questions.md` row 25's 100 Ω is in that range. So is a common 1 kΩ (FMEA H38). FMEA
H38's correction (a): just above the limit, whether it stalls depends on how fast the load comes on (a slow ramp can
carry the bus past the stall); the limit is the safe side. 36 V as "empty" is an assumption
(`sim/17_supplies/README.md` line 143).

**What is left at closure** (hand: V = V_b/2 + √(V_b²/4 − P R), with the load on):

| R | 50.4 V, 10.8 W | 36 V, 10.8 W | 36 V, 3.1 W |
|---|---|---|---|
| 4.7 Ω | 1.0 V step | 1.5 V | 0.4 V |
| 10 Ω | 2.2 V | 3.3 V | 0.9 V |
| 15 Ω | 3.5 V | 5.3 V | 1.3 V |
| 22 Ω | 5.3 V | **stalls near 6 V** (30 V step) if the load comes on at once; a slow load ramp can carry it past the unstable point at 8.7 V, then it settles with an 8.7 V step | 2.0 V |

The closing edge is a linear circuit, so the sweep's worst figures scale with the step. Worst case: 5.3 V on the 5 mΩ,
0.1 µH battery gives 3.56 × 5.3 / 60.3 = 0.31 V/µs and 335 × 5.3 / 60.3 = 29 A per can. Both are well inside 2 V/µs
and 100 A. So **1 to 15 Ω with a dwell of 5 RC or more passes all three limits**, with margin. This agrees with FMEA
H38's corrected fix.

## The options

### Option 1: a resistor and a switch on the lead, off the board

A pulse-rated resistor of about 4.7 to 10 Ω in a second path around the main isolator switch, through a push button
or a "pre-charge" position. The procedure: press for about 1 s (about 80 τ at 10 Ω), then close the isolator, then
release. The keyed plug is mated only while the isolator is open, so it never makes or breaks current.

- **Numbers:** 10 Ω gives 5 A peak, 254 W peak for about 12 ms and 1.57 J a charge. It leaves 2.2 to 3.3 V at
  closure: 0.2 V/µs and under 20 A per can at worst. 4.7 Ω halves the step and doubles the pulse.
- **Resistor rating: not chosen and unverified.** It must take 1.6 J (2.3 J at 60.3 V) in about 10 ms, repeatedly,
  by its maker's pulse curve. Held on a shorted bus it would see 254 W steady at 10 Ω and burn. A part is needed whose
  maker gives a pulse rating, read from its datasheet.
- **Cost:** no board area, no parts on the board. Off the board: one resistor, one button or a switch with a
  pre-charge position, wire. Price not looked up.
- **What it does not cover:** it relies on the user pressing first, every time. A closure without the button is a
  full inrush. The plug still has to carry 95 A (A4, separate).
- **Unblocks:** REQUIRED_OFF_BOARD can name a range, a dwell and "every closing contact". BRINGUP.md stage 8 (lines
  116, 448) gets a real part list. OPEN's pre-charge line can close to "chosen, off the board".

### Option 2: an anti-spark plug on the lead

A plug whose first contact runs through a built-in resistor.

- **Numbers: none verified.**
  - No maker's datasheet for an anti-spark plug is in `docs/datasheets`. Amass's site did not serve one at the URLs
    tried (XT90-S, AS150; 404). Retailer listings for the XT90-S say 40 A rated, and one gives 40 A and 90 A at once.
    A shop listing is not a datasheet, so these are **unverified**.
  - The built-in resistor's value is not published in anything read. Whether it falls inside 1 to 15 Ω, or above
    the 16.7 Ω stall limit, is **unknown**.
- **Current:** the maker's figure for the plain XT90 (XT90PW-M) is 45 A (`datasheet-log.md` line 1409). That is under
  the 95 A two channels draw at their corner, which is why there is no connector on the board (`decisions.md` 39 c).
  An XT90-size anti-spark plug is very likely the same contact system, but that is unverified. A larger anti-spark
  plug's ratings were not read.
- **Dwell:** set by how slowly the hand pushes, between the first and second contact. Not controlled and not known.
  15 Ω needs 93 ms.
- **What it does not cover:** the isolator switch. FMEA H38 (iii): every isolator closure after the bus has drained
  is a full inrush, unless the plug is the *only* way the circuit is ever made. Then the isolator is redundant, and
  `decisions.md` 39 b makes it the only off switch.
- **Cost:** none on the board; one plug pair on the lead. Price not looked up.
- **Unblocks:** answers A3 and the keyed plug of A4 together (HANDOVER A4), *if* a plug rated for 95 A with a known
  resistor exists. That is not shown.

### Option 3: active pre-charge on the board (bring back a battery switch)

The channel board had one. TI TPS48111 drives an Infineon IPB020N10N5LF "linear" MOSFET with a gate RC "gentle
start", with a second MOSFET in the negative wire against a reversed battery (`board/channel/circuit.py` lines 744
to 876).

- **Numbers, from the channel board's record:**
  - Gentle start: I = 0.63 × 12 V × C_bus / (100 kΩ × 47 nF) (TPS4811 p20 figure 8-6, eq. 3, as quoted in
    `channel/circuit.py` line 798, which gives 1.01 A for its 630 µF). With 1.24 mF that is about **2.0 A**, the bus rising at 0.0016 V/µs, **31 ms** to 50.4 V.
  - The MOSFET's safe area at 50 V is "about 5.1 A held, 13 A for 10 ms" (IFXLF p6 diagram 3, read off the page,
    `channel/circuit.py`). 2 A for 31 ms is inside it.
- **Unverified today:** the TPS4811 datasheet (`datasheet-log.md` line 380) and the IPB020N10N5LF datasheet are **not
  in `docs/datasheets` now**. These figures are the channel board's reading of 2026-11-30 to 12-06 and were not
  re-read.
- **The catch at 95 A:** one 2.0 mΩ MOSFET (at most, 10 V gate, IFXLF p4 as recorded) loses 95² × 0.002 = **18 W**
  (7.2 W at 60 A), more when hot. The channel board carried one channel. Two channels need parallel MOSFETs or a
  different part. Not sized.
- **Cost:**
  - It **reverses the owner's cut 4** (`features.md` line 64), which removed "the electronic power switch, its two
    MOSFETs, the power button (most of `entry`, 38 parts)".
  - Board area: not measured for this board. Next to the fuse's 33 mm of 6 oz copper it is a real layout change.
  - Parts on both MOSFET sides of a 95 A path.
- **What it adds:** every closure is soft, automatically, whatever the user does. It is the only option that
  answers FMEA H38 (iii) and (iv) by design. It brings back a board that can switch itself off (MkVI 5), a 75/120 A
  electronic trip, and the reverse-battery FET (A4). The plug and isolator then never make current.
- **Blocks:** layout (the battery entry's copper), BOM, `sim/14_closed_loop` (`circuit.py`'s group note: a new
  group stops its netlist).

### Option 2b (small, on the board, goes with Option 1 or 2): a UVLO divider on the 12 V regulator

Two resistors from VBUS to the LM5164's EN/UVLO pin, in place of the present tie to VIN. LM5164 p14, eqs. 13 and 14:
V_on = 1.5 V × (1 + R_UV1 / R_UV2) and V_off = 1.4 V × (1 + R_UV1 / R_UV2). TI suggests R_UV1 about 1 MΩ.

- Example, ratio 19 (e.g. 1 MΩ over 52.3 kΩ; not checked against a value series): on at 30 V, off at 28 V.
- The logic now stays off until the bus reaches 30 V, so it fills with no load up to there; the load starts at 30 V,
  not 6 V. Up to R = V_off (V_batt − V_off) / P = **20.7 Ω** at 36 V and 10.8 W (72 Ω at 3.1 W) the bus then settles
  with the logic on, at the upper root of the table's sum. Above that the logic cycles on and off between 28 and 30 V.
  (At 36 V the bus keeps rising past 30 V only below 16.7 Ω, the same figure as without the divider; between 16.7 and
  20.7 Ω it falls back and settles between 28 and 30 V.)
- If too large a resistor is used anyway, the step at closure is bounded by V_batt − V_off: 8 V at 36 V, 22 V at
  50.4 V and 32 V at 60.3 V. Worst source at 32 V: 1.9 V/µs (just under 2) but 179 A per can (over 100). A press that
  is too short is **not** bounded: the bus is wherever it had reached. **So it is a safety net, not a replacement.**
- A ratio for 40 V (1 MΩ / 39 kΩ: 40.0 V on, 37.3 V off) would refuse to start from a 36 V battery.
- **Cost:** two resistors on the board (0603 is enough by area; voltage rating to be checked as `questions.md` row
  19). About 50 µA from the battery all the time. A new point to check: the logic switches off at 28 V, so a heavy
  load on an empty battery (36 V − 95 A × 0.05 Ω = 31 V) has 3 V of margin. Not simulated.
- **Blocks:** `sim/17_supplies` would need a re-run, because its start-up order changes.

### Not an option here

- **A filter on VDRAIN:** VDRAIN is the charge pump's reference, and a filter changes the VDS trip level (audit 15,
  `decisions.md` 41 e).
- **An NTC inrush thermistor:** it would sit in the 95 A path. No datasheet read; not pursued.

## Recommendation

**Option 1, a 4.7 to 10 Ω pulse-rated resistor through a pre-charge button around the isolator, with the plug
mated only while the isolator is open, plus Option 2b, the UVLO divider, as a cheap safety net.**

The reasons:
- It meets all three limits with margin: about 0.2 V/µs against 2, and under 20 A per can against 100.
- It costs no board area and keeps the owner's cut 4.
- Unlike the anti-spark plug it has known numbers: the resistor is the builder's choice, so its value and pulse
  rating can be read from a datasheet. It also covers the isolator, which H38 says the anti-spark plug does not.
- The divider makes one likely mistake (too big a resistor) bounded rather than invisible, for two resistors. It
  does not help a press that is too short.

The requirement text should be FMEA H38's corrected wording: 1 to 15 Ω, at least 5 RC (say "hold 1 s"), at every
contact that can close the battery path.

**If the owner wants the board to look after itself** (no procedure to forget, plus soft off and reverse-battery
protection), Option 3 is the better engineering. But it means reopening cut 4 and sizing a 95 A switch (18 W in one
MOSFET is too much), so it is a bigger decision than pre-charge alone.

**Not recommended:** the anti-spark plug as the only answer. Its resistor value and current rating are unverified,
and an XT90-size plug is likely under the 95 A.

## What would confirm it, after the choice

1. **Text:** rewrite `REQUIRED_OFF_BOARD["pre-charge"]` (`circuit.py`), `features.md` line 185 and `BRINGUP.md`
   lines 116 and 448 with the range, the dwell and "every closing contact".
2. **`dual/check.py` part 13 [15]:** add a pre-charge run with a constant-power load (on at 6 V, or at the UVLO
   level, ramped over a few ms) at R_max and 36 V. Require the step left at closure to be under a stated figure.
   Then plant R = 100 Ω and confirm the check fails (CLAUDE.md: a planted violation for each new rule).
3. **The closing edge:** add the per-can rush model (FMEA's rush.py, with its hand bound V / (R + ESR/12) / 12) as a
   lesson case with a hand figure and tolerance. Check under 100 A per can and under 2 V/µs at the leftover step,
   swept over 5 to 50 mΩ and 0.1 to 1 µH.
4. **If Option 2b:** log LM5164 p14 eqs. 13 and 14 for the two resistors in `datasheet-log.md`. Re-run
   `sim/17_supplies` across 36 to 63.9 V with the new start threshold. Add a check that the 28 V off level stays
   below the battery's sag at 95 A.
5. **The chosen resistor (and plug or switch):** download the maker's datasheet into `docs/datasheets`, log it, and
   check the pulse rating against 1.6 J (2.3 J at 60.3 V) in about τ, repeated.
6. **Bench, bring-up stage 8:** scope VBUS and a current probe on the lead at the main closure after pre-charge.
   Expect a step of a few volts and well under 100 A. Measure the battery's real resistance and lead inductance.
   Nothing above has been measured.

## What this study does not cover

- No simulation was run.
- The anti-spark plug's ratings and resistor value: not verified.
- The TPS4811 and IPB020N10N5LF figures were not re-read; their PDFs are not in `docs/datasheets`.
- The choice of plug for 95 A (HANDOVER A4).
- Reverse battery.
- A bus discharge path.
- Inrush into the 12 V regulator's own input capacitors beyond the lumped bus.
- What the DRV8353 does below its own VM threshold during a slow pre-charge: not read. A slow rise is the normal
  case for a bench supply, so it is not expected to matter.

## Reviewed

Reviewed 2026-12-10 against the sources (datasheets in `docs/datasheets`, `dual/circuit.py`, `dual/check.py`,
`channel/circuit.py`, FMEA H38 and its scratch rush.py, the audit, decisions 39 and 41, HANDOVER A3 and A4, lesson 21's
run.py). Hand figures were recomputed. Nothing was simulated. Corrected:

- **22 Ω at 36 V, 10.8 W.** The table said "stalls at about 9 V". The lower root, 8.7 V, is an unstable point: below it
  the bus falls. So with the load coming on at once it stalls near 6 V (a 30 V step). Only if a slow ramp carries it
  past 8.7 V does it settle, leaving an 8.7 V step.
- **Option 2b.** "The bus reaches the battery's voltage with no load" was wrong: the logic starts at 30 V. Explained
  what 20.7 Ω means: above it the logic cycles between 28 and 30 V. The claim that a too-short dwell is also bounded
  by V_batt − V_off was wrong, and was taken out here and in the recommendation. Added the 8 V bound at 36 V.
- **Assumptions and sources made visible.** The 6 V start and the constant-power load are assumptions (FMEA H38).
  The 3.1 W "typical" figure has no source (FMEA H38 correction (d)). Added H38 correction (a): near the limit, the
  stall depends on how fast the load ramps up.
- **Citations.** The VDRAIN tie is at `circuit.py` line 175, not 170. The channel board's entry block runs to line
  876, not 866. ZSU p6 is the ZSU sheet, and the catalogue's p6 says the same. Panasonic's worst case is "explosion
  or ignition". The fuse's 5000 A²s is a typical figure (Bel p2). Added `circuit.py` line numbers for the fuse sum
  and the 1.01 A gentle start.
- **Context added.** The voltage of each rush figure (from rush.py's case list). The 4.3 kA spark is at 60.3 V. The
  board's real VBUS capacitor list is given. `check.py` uses 1.2 mF.
- **Wording.** "More than 15 τ" for a 1 s press is now "about 80 τ".

Checked and found right: every row of both resistor tables (except the 22 Ω cell above), 1.57 J and 2.25 J, the
stall limits 16.7 / 24.7 / 58 Ω, the scaled 0.31 V/µs and 29 A, the 2.0 A, 0.0016 V/µs and 31 ms gentle start, 18 W
and 7.2 W, the UVLO thresholds (LM5164 p5 and p14), DRV8353 p10's 2 V/µs, check.py's 60.3 V sweep (3.56 V/µs; 103 V
on 1 µH), XT90PW-M's 45 A and its "no live plugging" (the XT90 datasheet and `datasheet-log.md` line 1409), and the
absence of the TPS4811 and IPB020N10N5LF PDFs from `docs/datasheets`. Not checked: the author's report that Amass's
anti-spark pages returned 404, and the retailer listings.
