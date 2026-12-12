# Lesson 09 again: the bus capacitors of the two-channel board

## Rev A update · December 12

Run `python3 sim/09_bus_capacitors/dual.py` and
`python3 fpga/dual/tests/test_interleave.py` from the repository root.
The 14 TDK bulk capacitors include two at the drivers. Assume only six
per bridge share ripple. The provisional budget is 2.56 A RMS per can,
80% of the 3.2 A rating at 100 kHz. The factor is an engineering
allowance. Verify the actual spectrum, temperature and unequal sharing.

Both 20 kHz carriers start 450 of 1800 clocks apart. For each ceramic
bias case the model samples 41,790 combinations of depth, current lag,
angle and electrical frequency at up to 30 A per motor. Include dead
time, compare correction, asymmetric driver delay and 16 µH winding
ripple. Assume no help from the lead. An independent three-node solve
checks the worst sampled point from the frequency-domain search.

| Effective µF per 1210 | Worst sampled stagger, A | Sustained alignment, A |
|---:|---:|---:|
| 0.65 | 2.516 | 2.608 |
| 0.50 | 2.520 | 2.615 |
| 0.30 | 2.515 | 2.622 |

**Sustained alignment fails.** It had been a required continuous case.
The updated design latches both channels off and stops the watchdog
on a wrong carrier peak. Only reset releases the latch. Alignment
is now a fault exposure. The same 2.56 A budget still applies to
continuous operation. The actual RTL test injected aligned, missing,
early, late and extra peak signals. A common clock failure or a
distorted pulse that leaves the peak signal correct needs separate
protection. The 1.6% margin on the worst stagger result is too small
to assume production sharing. This remains an engineering hold.
The analytical plot uses ideal waveforms for comparison only.

## Historical single-setting analysis before the Rev A changes

**What to take away:** twelve capacitors for two bridges holds, but only
just, and for a reason worth knowing. The FPGA switches both bridges
from counters that run together, so the two bridges' ripple currents
**add in full**. Two bridges with twelve cans is then the same sum as
one bridge with six: 2.5 A in each can at 30 A, against a rating of
2.98 A. **As far as these capacitors go, both channels may hold about
35 A all day.** 60 A and 76 A put 4.9 A and 6.3 A through each can,
which is fine for seconds and not for long, and nothing read for this
lesson limits how long. Moving one bridge's counter by a **quarter** of
a period would cut the ripple by about four fifths. That is an FPGA
change with a cost of its own; it is proposed below, not made.

Run it with `python3 dual.py`. It takes about six seconds, prints 30
PASS lines, and exits 1 if any fails. Nothing but this file, `dual.py`
and `dual_bus_capacitors.png` was changed.

## What the first lesson claimed, and what is new

[Lesson 09](README.md) found that one bridge at 30 A all day (60 A for
2 seconds) needs six Panasonic 100 µF hybrid capacitors.
`board/dual/circuit.py` copied that as six for each channel, and says
so: "Not re-worked for two bridges on one bus". This is the re-working.

Words, once each. **Ripple current:** the pulsing part of the current
the bridges take from the battery supply (the **bus**); the capacitors
supply it, and it heats them. **RMS:** the steady current that would
heat as much. **Can:** one bulk capacitor. **Counter:** the FPGA makes
its pulses by counting up and down 20,000 times a second; a switch is
on while the count is below a set value.

`dual.py` reads from `circuit.py` when it runs: the capacitors across
the bus and their values, the battery's voltage and resistance, the
trip level. It reads the counter's length and the dead time from
`fpga/dual/rtl/dual_top.v`. New against the first lesson:

- two bridges on one bus, with their counters together (`dual_top.v`
  gives both channels the same clock, reset and length);
- the FPGA's centred pulses ("min-max injection", `foc_core2.v`);
- **dead time**, 417 ns in which both switches of a pair are off;
- up to 76 A (lesson 15), where the first lesson stopped at 60 A;
- the battery joined between the two bridges through a fuse.

## Results

Phase currents are peak values, as in lesson 15. "Worst speed" is the
speed at which the bridge uses 0.61 of its voltage, about half the
corner speed; the ripple is largest there.

| | Simulated | By hand | Limit |
|---|---|---|---|
| Ripple from one bridge, per amp of phase current | 0.459 A | 0.459 A | (same as lesson 09: centring changes nothing) |
| One bridge at 76 A, with dead time | 34.8 A | 34.8 A | |
| Two bridges, counters together, per amp: worst angle between the motors | 0.919 A | 0.919 A | twice one bridge |
| The same, averaged over every angle | 0.905 A | 0.905 A | |
| Counters half a period apart, worst | 0.914 A | 0.919 A | no help |
| Counters a quarter period apart, worst | 0.196 A | 0.197 A | 79 % less |
| **Each can, both at 30 A all day** | **2.47 A** | 2.30 A (one tone) | **2.98 A** |
| The same with dead time, the motor's own ripple, no help from the lead | 2.52 A | | 2.98 A |
| Each can, 30 A and 60 A (lesson 15's run) | 3.78 A | | over: seconds only |
| Each can, both at 60 A | 4.94 A | | over: seconds only |
| Each can, both at 76 A | 6.25 A, 0.59 W | | over: seconds only |
| Warming of a can in 2 s at 76 A | 0.5 K | | 5 K |
| One bridge alone at 30 A: each of its own cans | 1.32 A | | 2.98 A |
| Bus swing either side of its average, both at 76 A | 2.6 V | | |
| Braking bus (53.0 V by hand) plus that swing | 55.6 V | | 60.3 V trip |
| Trip level plus that swing | 62.9 V | | 80 V, the cans' rating |

## What it found

1. **The two ripples add in full, at any angle between the motors.**
   The first lesson guessed that channels on one battery "partly add".
   On this board they add completely (0.919 = 2 × 0.459), and the angle
   between the two motors hardly matters (0.905 on average). The reason:
   four fifths of the ripple is at 40 kHz, twice the counter's rate, and
   its timing comes from the counters, not from the motors. Two ripples
   with nothing in common would give 0.650.
2. **So the count is right, with no extra margin from sharing.** Twelve
   cans under two bridges in step carry what six carried under one:
   2.47 A each at 30 A, the first lesson's figure exactly. The margin
   to the rating is 18 %. A can that takes more than 1.18 times its
   even share is over; how the cans of one row share is not modelled.
3. **The cans allow about 35 A all day in both channels.** Above that
   the rating is passed: 1.7 times at 60 A, 2.1 times at 76 A. The heat
   is small (0.59 W a can at 76 A), and a 2 second burst warms a can by
   half a degree if a can holds 2 J per degree (assumed). Lesson 15
   shows the board *holding* 76 A; neither it nor `features.md` gives a
   time limit above 30 A that anything enforces. **That is the open
   point for the owner:** 60 A "for a few seconds" is a decision
   (features.md, row O) that no part of the design keeps.
4. **When one bridge runs alone, the other's cans do nearly half the
   work** (47 %), if the bus copper between the two rows of cans is as
   the layout plans it: a plane over a ground plane, 4.3 nH by formula.
   Five times worse and the running bridge's own cans carry 3.2 A each
   at 60 A, not 2.6 A.
5. **Half a period between the counters does nothing; a quarter does a
   lot.** Half a period is one whole turn of the 40 kHz part. A quarter
   is half a turn of it, so the two bridges' 40 kHz parts cancel: what
   one bridge takes, the other gives back, through the bus copper and
   not through the cans. Each can then carries 0.94 A at 30 A and 2.4 A
   at 76 A, inside the rating at every current the board can hold.
6. **A new resonance, mild.** One row of cans against the other, round
   the bus copper: 57 kHz, sharpness (Q) 1.4. It is only pushed when
   the bridges differ and sits where 1 % of the ripple is. No hand
   check of its size.
7. **The bus swing does not reach the trip.** 2.6 V on a braking bus of
   53.0 V leaves 4.7 V. Nearly all of the swing is the 620 kHz ringing
   of lesson 09, which rests on guessed copper: with other guesses it
   is 1.0 V to 3.4 V. The trip has room for 2.8 times the figure.
8. **Dead time and the centred pulses change the ripple by under 1 %.**

## The option: move one counter by a quarter period

Not needed for the 30 A all-day figure. It would make the capacitors
stop being the limit at 60 A and 76 A. In the FPGA's code:

- `fpga/trial/rtl/pwm3.v`, line 7: add `parameter START = 0` to the
  module's parameters; line 19: `cnt <= START;` in place of `cnt <= 0;`.
- `fpga/dual/rtl/channel_core.v`: add `parameter PWM_START = 0`, and
  pass `.START(PWM_START)` to `pwm3` (line 297).
- `fpga/dual/rtl/dual_top.v`, line 96: add `.PWM_START(n * HALF / 2)`.

**What it costs, and is not checked here:** each channel reads its
currents at the top of its own counter. A quarter period apart, that
moment in one channel is when the other channel's three switches change
over, if that channel is near half voltage (a slow or stopped motor).
Switching noise on a current reading is what lesson 14 would have to
show is harmless before this is taken. The motor identification
(`identify.v`) assumes nothing about it that was read here.

## Changes proposed (none made)

- `board/dual/circuit.py`, line 143, the comment on `BULK_CAPS`: it can
  now say "re-worked for two bridges in sim/09_bus_capacitors/dual.py:
  holds at 30 A all day in both; the cans allow about 35 A".
- `board/features.md`: a row or note: capacitor limit, both channels,
  about 35 A all day; above it, seconds.
- A time limit on current above about 35 A, or the quarter-period
  option. An owner's decision.
- The Panasonic catalogue kept in `docs/datasheets` and logged, once
  it can be fetched.

## What this does not cover

- **The capacitor's figures were not re-read.** Panasonic's catalogue
  (the address is in lesson 09) timed out three times on 2026-12-10 and
  no copy is in `docs/datasheets`. The rating (3.5 A × 0.85), the
  15 mΩ and the 80 V are the first lesson's citations, **unverified
  here**. `circuit.py` draws the EEHZS1K101UP; lesson 09 read the row
  for the …UV and says the …UP is the standard version of it.
- **Sharing between the cans of one row.** Each row is one lump.
- **Nothing is measured.** The lead (30 cm), the copper between cans
  and half-bridges (10 nH), the cans' own inductance and the bus
  copper are guesses or formulas. The layout is not finished.
- **Heat around the cans.** The rating is for 125 °C around the part.
  How hot they run beside the MOSFETs, and their life, is not worked
  out. The 2 J per degree is assumed, and the burst sums let no heat
  out.
- **How long 60 A or 76 A is really held.** A matter for whoever sets
  the limits; see finding 3.
- **A battery that refuses charge,** and where braking energy goes
  without a brake resistor: lessons 04 and 13.
- **The trip's own tolerance and filter.** 60.3 V is taken as drawn.
- **Battery voltages other than 50.4 V.** The ripple current depends
  on the motor current, not the voltage. The ceramics keep more of
  their capacitance at 36 V; they are too small to matter either way.
- **The sharp edges:** switching speed, the gate driver's settings,
  spikes. The edges here are perfectly sharp, which overstates the
  620 kHz ringing. The ceramics' current has no hand figure.
- **The other capacitors across the bus** (four more 2.2 µF, two
  10 µF, two 100 nF at the drivers and the regulator) are left out.
- **Both motors at the worst speed at once** is taken as the case to
  design for. At other speeds the ripple is less.
- **Part 2 is a consistency check, not evidence,** as in lesson 09:
  both sides use the same impedances, one at a single frequency.

![Ripple against the angle between the motors, and each can against its rating](dual_bus_capacitors.png)
