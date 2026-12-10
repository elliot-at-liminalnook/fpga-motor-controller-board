# Owner decision study d07: the encoder's 5 V, and the encoder pull-ups

Read-only study, 2026-12-10. Nothing was run but small arithmetic. Sources: `sim/19_encoder_ports/README.md` and
`run.py`, `board/decisions.md` (40 e, 42 q, 42 s), `board/dual/circuit.py` (block 8, the supplies, `OPEN`),
`board/dual/check.py` ([42 s]), `sim/17_supplies/run.py`. Datasheets were read again from `docs/datasheets`:
TPS62933 (BK5), TPS2553 (LIM), Bourns CRL (CRL), AM26LV32E (RX), TLV62569 (BK3), JST GH (GH).

## The question

What should the board do so that a plugged-in encoder always gets enough voltage? Today's figure is 4.748 V at the
switch's current limit against the 4.75 V asked. And should the six encoder + wire pull-ups stay at 2.2 kΩ? They
were 4.7 kΩ, and the change is already applied (decision 42 q).

## Why it matters

The encoder is the sensor that tells the FPGA where the rotor is. If its supply falls below what the encoder
needs, its signals can go wrong with no warning, and the motor is then controlled from a wrong angle.

- **Current limit.** Each port's 5 V passes through a TPS2553 supply switch. The switch stops a shorted cable
  taking down the board's 5 V. Its **current limit** is the most current it lets through. It is set by a
  resistor on its ILIM pin, now 47.5 kΩ: 499 / 551 / 610 mA (least / typical / most; LIM p16 to 17, equations 1
  to 3).
- **Series resistor.** 0.27 Ω sits after the switch (decision 40 e). It keeps the board's 5 V above the module's
  3.6 V during the 2 µs the switch takes to answer a dead short. It also costs voltage at the encoder.
- **Feedback divider.** Two resistors, 53.6 kΩ over 10.2 kΩ, set the 5 V regulator's output. The output is
  the chip's 0.8 V reference times (1 + 53.6/10.2), which gives 5.004 V. The reference itself can be anywhere
  from 784 to 816 mV over −40 to 150 °C (BK5 p6). That figure is the **tolerance**.

**The 4.748 V hides a larger gap.** Lesson 19 and `check.py` both start from an exact 5 V. With the regulator
at its lowest, the figure is much lower:

| Rail at its lowest | How | Encoder at 610 mA, hot |
|---|---|---|
| exact 5.000 V | the lesson's assumption | 4.748 V |
| 4.822 V | reference 784 mV, both 1 % resistors the wrong way, divider worked exactly | **4.570 V** |
| 4.806 V | lesson 17's figure (it multiplies by 0.98 to cover the resistors; more pessimistic) | 4.554 V |

The drop in the "hot" column is 0.610 A × (0.278 Ω + 0.135 Ω) = 252 mV. 0.278 Ω is the 0.27 Ω with its 1 % and
200 ppm/°C over 100 °C (CRL p1). 0.135 Ω is the switch's most from −40 to 125 °C (LIM p6, DBV). **Even with no
series resistor at all, the encoder would get 4.740 V at 610 mA from a 4.822 V rail.** Lesson 19 says the same
thing: no choice of resistor alone closes the gap.

**Three things the sum leaves out, all of which make it worse:**
- The GH connector's contacts, 30 mΩ at most each when new (GH p1). The 5 V contact and the ground contact
  together cost 18 mV at 300 mA and 37 mV at 610 mA.
- The board's copper.
- The cable. Lesson 19 allows 0.2 Ω for 2 m of cable, but that figure is a guess.

**The 4.75 V itself is an allowance.** No encoder is chosen. 4.75 V is the bottom of a ±5 % 5 V part. No
encoder datasheet is in `docs/datasheets`, so whether real candidates need 4.75 V or 4.5 V is **unverified**.

**Asking for 4.75 V at the current limit is a strict reading.** At the limit the switch is starting to hold the
current back, so an encoder that draws that much is already in fault. What matters is the encoder's working
current, plus room for its start-up. TI says to set the least limit above the full load, including start-up into
capacitance (LIM p16).

## The options for the 5 V

Each option is a value change only: no new parts and no board area. Volts are at the encoder pin, hot, with
the regulator at its lowest worked exactly (4.822 V with 1 % feedback resistors, 4.896 V with 0.1 %). Connector
and cable are not included.

### A. Change nothing; restate the requirement at a working current

- Numbers: 4.75 V is met up to about 175 mA with the regulator at its lowest, worked exactly:
  (4.822 − 4.75) / 0.413 Ω. With lesson 17's more pessimistic 4.806 V it is met up to 135 mA. The lesson's guess
  for an encoder is 50 mA (`circuit.py`, supplies comment), which leaves 4.801 V.
- Cost: none.
- Blocks: any encoder that needs 4.75 V and draws more than about 135 mA. The OPEN line stays.

### B. 0.22 Ω in place of 0.27 Ω (lesson 19's proposal)

- Numbers: 4.779 V at 610 mA from an exact 5 V; 4.602 V from 4.822 V. A dead short at the connector dips the
  board's 5 V by 0.38 V, to 4.62 V (0.33 V now), per the lesson's scratch run. The short's first 2 µs put
  16 A through the resistor, up from 14 A, and the resistor has no pulse rating (CRL p1 gives only a 5 s
  overload).
- Cost: value only. Same CRL1206 series; 0.22 Ω is inside its 0.10 to 0.91 Ω range (CRL p1).
- Blocks: nothing new, but it does not close the gap once the regulator's tolerance is counted. Lesson 19,
  lesson 17's encoder-short step and `check.py` part 13 must be rerun.

### C. Raise the 5 V set point (10.2 kΩ → 9.76 kΩ, 1 %)

- Numbers: nominal 5.193 V, range 5.004 to 5.388 V. At 610 mA, hot: 4.752 V, which is 2 mV of room before the
  connector.
- Cost: value only.
- Blocks: the top of the range moves up to 5.388 V. That leaves 112 mV under the 5.5 V the 3.3 V regulator
  accepts (BK3 p4) and the module's 5.5 V (Sipeed spec 1.4, as lesson 17 cites it), before ripple and the
  load-step overshoot. A ±5 % encoder (5.25 V at most) would see up to 5.39 V at light load, over its top. This
  option trades the bottom for the top. Lessons 17 and 20 must be rerun.

### D. Lower the encoder current limit (ILIM 47.5 kΩ → 100 kΩ, 1 %)

- Numbers: limit 234 / 266 / 303 mA (LIM p16 to 17, equations 1 to 3). TI's equations leave out the ILIM
  resistor's own tolerance (LIM p16); with a 1 % part it is 232 to 306 mA. At 303 mA the drop is 125 mV: 4.875 V from
  an exact 5 V, 4.697 V from 4.822 V. 124 kΩ would give 188 / 216 / 247 mA and 4.720 V.
- Cost: two resistor values.
- **Unblocks:**
  - The board's worst 5 V load, both cables shorted, falls by 2 × (610 − 303) = 614 mA: about 1.56 A → 0.95 A.
  - The 12 V rail's worst falls by about 0.30 A: 614 mA × 5 V / 85 % / 12 V. That takes it from 0.765 A to about
    0.46 A of its 1 A, more room for the module's unknown current.
  - The 0.27 Ω takes 25 mW in a long short, not 100 mW.
  - The dead-short dip is unchanged in the lesson's model, which depends on the resistor and the 2 µs, not
    the limit.
- Blocks: any encoder drawing over 234 mA, including its start-up surge.
- Reruns: lesson 19, lesson 17 (its load step was 1.12 A for both cables at 610 mA), and `check.py` part 5. The
  `LOADS` and `BY_HAND` rows in `circuit.py` change. `check.py` also types the limit by hand
  (`LIMIT_MOST = 0.610`, line 483, used by [42 s] and the resistor's watts), so that must be changed too; lesson 17
  and lesson 19 read the limit from `circuit.py` themselves.

### E. 0.1 % feedback resistors (53.6 kΩ and 10.2 kΩ, same values)

- Numbers: rail 4.896 to 5.113 V, against 4.822 to 5.191 V with 1 % parts. At 610 mA: 4.644 V, still short. At
  200 mA: 4.813 V.
- Cost: two resistors of a better grade; no area. The board already uses 0.1 % parts for the over-voltage
  divider. **No 0.1 % resistor datasheet is in `docs/datasheets`.** The Vishay D/CRCW e3 family on file is ±1 %
  and ±5 % only. So whether 53.6 kΩ and 10.2 kΩ come at 0.1 % is unverified.

### F. D and E together, 0.27 Ω kept (recommended)

- Numbers: at the most the limit lets through (303 mA), hot, with the regulator at its lowest: 4.896 − 0.125 =
  **4.771 V**, 21 mV above 4.75 V. The connector's 18 mV at 303 mA takes almost all of that, which leaves
  4.753 V. At 150 mA, connector included: 4.825 V. At light load the top is 5.113 V, inside a ±5 % encoder's
  5.25 V.
- How thin that is: with the ILIM resistor's own 1 % the most is 306 mA, which leaves 4.751 V with the connector,
  1 mV of room before the board's copper and the cable. And the 21 mV is smaller than what the feedback
  resistors' temperature drift could take: if each drifted only 25 ppm/°C the wrong way over 100 °C (an example
  figure, not from any datasheet read; no 0.1 % part's datasheet is on file), the rail's bottom would fall from
  4.896 V to about 4.875 V, and F would miss 4.75 V too.
- Cost: four resistor values (two ILIM, two feedback) and the 0.1 % grade. No area, no new part, short
  protection unchanged.
- Blocks: encoders over 234 mA. Unblocks: everything listed under D. It is the only option here that meets
  4.75 V at every current the limit allows with the regulator's tolerance AND the connector's contacts counted,
  without raising the top of the rail. (C also meets it before the connector, by 2 mV, but misses by 35 mV once
  the connector's 37 mV at 610 mA is counted.)

## Recommendation

**Choose F: limit 100 kΩ, 0.1 % feedback resistors, keep 0.27 Ω.** Change the 4.75 V check so it starts from
the regulator's lowest output, not an exact 5 V. That makes the check stricter, not weaker.

Why:
- Every other option either fails once the regulator's tolerance is counted (A, B, D and E alone) or pushes the
  top of the rail toward 5.5 V (C).
- F costs no board area and keeps the dead-short protection as simulated.
- Its least limit, 234 mA (232 mA with the ILIM resistor's 1 %), is still more than four times the 50 mA
  guessed for an encoder in `circuit.py` and lesson 17. (The 303 mA is the most the switch may let through, not
  what an encoder can count on.)
- F also gives back about 0.3 A of 12 V headroom, which helps the module's unknown current.

**Revisit it when an encoder is chosen.** Its datasheet sets the real minimum voltage and current, and may make
the 4.75 V moot. If the owner prefers to wait, choose A and write the encoder's current ceiling (about 135 mA)
into `features.md` as a condition on the encoder choice.

## The pull-ups, 4.7 kΩ → 2.2 kΩ (applied, decision 42 q)

**Pull-up:** a resistor that pulls a wire up to 3.3 V when nothing drives it.

**Fail-safe:** a defined reading with no encoder plugged in. The receiver needs the two wires of a pair 0.2 V
apart to read high or low (RX p5).

Each input of the receiver loads its wire with 4 kΩ at least and 17 kΩ typical. No maximum is given, and
nothing says the two inputs match (RX p5, measured with the other input at 0 V). The worst case is + at 4 kΩ
and − open. The − wire is held at 1.65 V by 4.7 kΩ up and 4.7 kΩ down.

| + pull-up | worst idle (4 k, open) | (4 k, 17 k) | sink per wire held low | 5 V output back into 3.3 V | all six held low | open-collector limit (2 m) |
|---|---|---|---|---|---|---|
| 4.7 kΩ (old) | **−133 mV, undefined** | +68 mV, undefined | 0.70 mA | 0.36 mA | 4.2 mA | 314 kHz (lesson 19) |
| 3.3 kΩ | +158 mV, undefined | +359 mV | 1.00 mA | 0.52 mA | 6.0 mA | about 440 kHz (hand, not simulated) |
| 2.7 kΩ | +320 mV | +521 mV | 1.22 mA | 0.63 mA | 7.3 mA | about 530 kHz (hand, not simulated) |
| **2.2 kΩ (now)** | **+479 mV** | +679 mV | 1.50 mA | 0.77 mA | 9.0 mA | 648 kHz (lesson 19) |
| 1.5 kΩ | +750 mV | +950 mV | 2.20 mA | 1.13 mA | 13.2 mA | about 920 kHz (hand, not simulated) |

These are by hand, the same sum as lesson 19's [30]; the 4.7 kΩ and 2.2 kΩ rows match its figures. The speeds
for 3.3, 2.7 and 1.5 kΩ use lesson 19's own hand formula (`run.py` lines 277 to 281: the pull-up's rising edge
against 200 pF, plus one 36 MHz clock), which gives its 314 and 648 kHz back exactly. None of the
values changes board area. The single-ended ground-shift margin (0.44 V) depends only on the − wire, so it is
the same for every row.

**Recommendation: keep 2.2 kΩ.** Of the values in the table it is the largest (so the least current) with more
than twice the 200 mV needed in the worst idle case; 1.5 kΩ also clears it, at half as much current again. Its costs are small: 9 mA from a 3.3 V rail that carries 180 mA of its 2 A, and 1.5 mA for an
encoder to sink. It also doubles the open-collector speed limit. 2.7 kΩ is a fair middle if the owner wants less
current, at +320 mV.

The other way out is to keep 4.7 kΩ and write down that matched inputs are assumed. That rests on something
the datasheet does not promise, so it is not recommended.

## What would confirm the choice

1. `circuit.py`: change the values. Remove the 4.75 V entry from `OPEN` only if the new sum passes. Update the
   `LOADS` and `BY_HAND` rows for the new limit.
2. `sim/19_encoder_ports/run.py`: in the 4.75 V line, take the rail from the regulator's lowest (BK5 p6 with the
   resistors' stated tolerance) and add the GH contacts (GH p1). It must PASS, not print OPEN. The dead-short
   line and its planted old-port line must still pass, and the six [30] idle cases must still pass with 2.2 kΩ.
3. `board/dual/check.py` [42 s] with the same sum, plus part 5 (loads) and part 13 (the dip with half the
   capacitance).
4. `sim/17_supplies/run.py`: the 5 V by-hand line, the tolerance range (it must stay inside 4.5 to 5.5 V), and
   the encoder-short load step with the new limit.
5. Then `make check`, and ERC on the schematic. Values only, so no layout change, but parity must still pass.

**Not covered by any of these:**
- The encoder's own datasheet (none is chosen).
- The cable's real resistance.
- The 0.27 Ω's 2 µs pulse rating.
- Whether the 0.1 % values exist (no datasheet read).
- The feedback resistors' temperature drift (±100 or ±200 ppm/K for thick film, D/CRCW e3 p1), which the "1 %
  each the wrong way" sum does not cover.

## Reviewed (2026-12-10)

Every number was rechecked by hand against its source: TPS2553 p6 (135 mΩ) and p16 to 17 (equations 1 to 3),
TPS62933 p6 (784 to 816 mV), Bourns CRL p1, JST GH p1 (30 mΩ), AM26LV32E p5 (4 kΩ / 17 kΩ, 0.2 V), TLV62569 p4
(5.5 V), Vishay D/CRCW e3 p1, lesson 19's README and `run.py`, lesson 17's `run.py` (the 0.98 factor, the 1.12 A
step), `circuit.py` (values, loads, 50 mA guess) and `check.py` [42 s]. Most were right. Corrected:

1. Option A: 174 mA → about 175 mA ((4.8223 − 4.75) / 0.413).
2. Option F claimed to be the only option meeting 4.75 V at every current with the tolerance counted. C does too
   before the connector (4.752 V); reworded to "with the connector counted, without raising the top".
3. Option F: added how thin its margin is (306 mA with the ILIM resistor's 1 %, leaving 1 mV; feedback-resistor
   drift could take more than the 21 mV). The drift figure is marked as an example, not a datasheet value.
4. Option D: added the ILIM resistor's 1 % (232 to 306 mA, LIM p16 says to count it) and that `check.py` types
   `LIMIT_MOST = 0.610` by hand (line 483), so it must change with the resistor.
5. Recommendation: "300 mA limit is six times the 50 mA guess" used the most, not the least; now 234 mA, more
   than four times.
6. Pull-ups: 2.7 kΩ open-collector speed was "about 550 kHz (scaled)"; lesson 19's own hand formula gives about
   530 kHz. Filled in 3.3 kΩ (about 440 kHz) and 1.5 kΩ (about 920 kHz) by the same formula.
7. Pull-ups: "the only common value with more than twice the 200 mV" was wrong (1.5 kΩ gives 750 mV); now "the
   largest such value in the table".

Not rechecked: whether `circuit.py`'s "pull resistors and dividers" row (8.9 mA a channel, taken as given by
`check.py`) already counts the 2.2 kΩ pull-ups; it does not change any conclusion here.
