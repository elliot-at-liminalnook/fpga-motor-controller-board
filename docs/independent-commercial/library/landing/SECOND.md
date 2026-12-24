# Landing: what survived three second reviews

**The brake delay as first proposed fell. Keep "brake at once" everywhere.** Six changes stand, all corrections, conditions or tests. None changes what to buy now.

Project numbers are **our simulation** or hand sums. Nothing was built or measured. A change stands with two upholds out of three, corrected votes included. Reviews: [1, sources](SECOND-1.md), [2, physics](SECOND-2.md), [3, use](SECOND-3.md).

**Words.** *Tied windings*: the motor's three wires joined, so the turning motor brakes itself. *Tie circuit*: switches that would do this. None is designed.

## Changes that stand

|Finding|Final wording|Votes|Evidence|File affected|
|---|---|---|---|---|
|1|"14.2 J is energy the block kept, not energy put in. With the sprung foot and a broken gear, one hit puts in at most 10.5 J at 1.8 m/s and 26 J at 3.0 m/s. At 3.0 m/s, a wrong-way motor or a stiff foot on a hard floor may reach 36 J, above the 34.5 J rating."|3 of 3|`sim.c` line 97; ACE sheet p. 101|topics/LANDCATCH.md:86|
|2, narrowed|Keep the immediate brake order on every joint. A delay is only a later test, for a landing leg whose tie circuit is seen to conduct. Never for an arm or a standing leg.|2 of 3; the third also keeps it only as a test|`results/rough.json`, `gait.json`, `bounce.json`|topics/LANDCATCH.md, topics/ROBOTSTOP.md|
|4|Remove the UJ3N065025K3S. Hot, with 0 V on its gate, its curve ends near 150 A; our worst case at 1.8 m/s is 168 A.|3 of 3|onsemi sheet, figures 3 and 8, **pages 4 and 5**, not 3|topics/LANDCATCH.md:255, 273|
|5|A tie circuit that needs voltage to turn on must store its own charge. It may close only after the drive is off, or it shorts the supply (about 380 A by hand).|Charge 3 of 3; order 2 of 3|moteus `bldc_servo_control.h` lines 1781 to 1800, 1830 to 1833 and 1565 to 1580; `bldc_servo.cc` lines 1307 to 1314|topics/LANDCATCH.md, topics/ROBOTSTOP.md|
|6|Test the block at room temperature, then at the lowest temperature the robot must meet. Write that temperature down.|3 of 3|US 3,939,106, table 6: another plastic, so only a warning|topics/LANDCATCH.md, `fail.py`|
|7, magnets|Test magnet survival up to 168 A. A pass at 71 A proves little: the maker already allows 80 A for 3 s.|2 of 3; reviewer 1 did not judge it|topics/LANDCATCH.md, current table|[shorting.md](shorting.md), card A|

**Simulation only (9, 2 of 3):** if a damper is ever chosen, run it with a 24 ms delay as a hard case. The figure comes from one small damper.

## Changes that fell

- **Delay the brake until the leg is still (2, first wording).** I opened the code and stored results to settle this.
  - The score "held" fails a leg for one hop above 10 mm (`model.py`, `verdict()`). So "0 ended still" is not shown.
  - With torque gone at 0.05 to 0.6 m/s, the prompt brake held 96 of 96 legs at each speed. With tied windings alone, 96 of 96 sank to the stop.
- **One tie resistor per joint (7), 1 of 3.** The 130 N·m acts on the rotor. By reviewer 2's hand sum the gear feels about 91 to 107 N·m. Keep 50 mΩ, the only value simulated on the arm.
- **Simulate the hydraulic absorber (8), 1 of 3.** All three put our leg below its 9 kg minimum: 4.2 to 8.9 kg, depending on the energy assumed.
- **Stiffer knee spring with a clutch (10), 0 of 3.** It rests on a hand sum.

**No design change:** finding 3. Its "nobody published" claim needs an exception: a 220 g robot dropped with motor torque off ([arXiv 2508.01149](https://arxiv.org/pdf/2508.01149), table III; reviewer 1 only).

## Undecided, and what would settle it

*A hardware entry here is a proposal, not an approved step; it needs the owner's decision first.*

|Question|What settles it|Load|
|---|---|---|
|Does a braked leg come to rest after its hop?|New run recording time to rest, hop height and final fold, 0.05 to 1.8 m/s|Heavy|
|Is 50 mΩ right for the arm?|Joint simulation with other values, plus a dead brake|Heavy|
|How hard is the block, warm and cold?|ACE's force curve, then a guarded drop test|Hardware|
|Should RECOMMENDATION.md:114 link the block study? One vote.|A second reviewer. No main or topic page names LANDCATCH.md today|Light|
