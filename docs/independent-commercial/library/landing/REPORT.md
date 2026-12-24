# Landing legs: what the evidence supports

**Keep the 46 mm rubber block as the catch, and "brake at once" everywhere.** The brake holds; it does not catch. We found no published landing of a leg like ours after its drive died, so our design has no outside proof.

Project numbers are **our simulation** or hand sums. Nothing was built or measured. Details: [published landings](published.md), [absorbers](absorbers.md), [shorted windings](shorting.md), [first review](REVIEW.md), [sources](SOURCES.md). [SECOND.md](SECOND.md) holds the votes of three second reviews and wins where a page differs.

**Words.** *Tied windings*: the motor's three wires joined, so the turning motor brakes itself. *Tie circuit*: switches that would do this; none is designed. *Energy in*: work done on the block in one squeeze, which its maker rates.

## Changes to our design

|Finding|Change|Status|
|---|---|---|
|1|Correct the block's energy sentence|Stands|
|2|Delay the brake until the leg is at rest|**Fallen**; only a later test|
|4|Remove the listed normally-on transistor|Stands|
|5|Tie circuit: own stored charge, and close only after the drive is off|Stands, corrected|
|6|Test the block at room temperature, then at the lowest the robot must meet|Stands, corrected|
|7|One tie resistor per joint|**Fallen.** Keep 50 mΩ|
|7|Test the magnets up to 168 A|Stands|
|8|Simulate the hydraulic absorber|**Fallen**|
|9|Give a damper model a 24 ms delay|Simulation only|
|10|Stiffer knee spring with a clutch|**Fallen**|

None changes what to buy.

## Findings

Every finding affects topics/LANDCATCH.md; others are named.

**1. With a sprung foot, the block stays inside its 34.5 J rating at 3.0 m/s if torque is lost, torque sticks or the gear breaks. It is not shown if the motor pulls the wrong way, or with a stiff foot on a hard floor.**
- Value, energy in per hit, full set, 200 machines, sprung foot:
  - Gear broken: at most 10.5 J at 1.8 m/s and 26 J at 3.0 m/s.
  - Torque lost or stuck at 3.0 m/s: at most about 16 J.
  - Wrong-way motor: at most 7.4 J at 1.8 m/s and 36 J at 3.0 m/s.
- Gear broken at 3.0 m/s, stiff foot, floor four times harder, 100 machines: at most 36 J. The maker allows 43 J in an emergency.
- Not shown even at 1.8 m/s: a fault noticed after 60 ms, or a 140 A wrong pull.
- Hand sum, torque lost: 20.5 mm of squeeze gives 12.7 J, times 1.25 for the stiffest block = 15.9 J. Others: [SECOND-1.md](SECOND-1.md).
- Source: `studies/landcatch/sim.c` line 97, `results/built.json`, `results/rough.json`; [ACE sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), p. 101.
- Type: estimate from stored simulation. Confidence: medium, because the block's curve is scaled from a larger size.

**2. A brake closed around touchdown adds a hop and some force. That does not justify a delay.**
- Value: torque lost in flight, 1.8 m/s, 100 machines. With tied windings and block, 100 passed our stillness score. With the brake added, 0 passed, and the middle peak ground force rose from 444 to 606 N.
- The score fails a leg for one hop above 10 mm (`model.py` line 112). So "0 ended still" is not shown.
- At 0.05 to 0.6 m/s with torque gone, the prompt brake held 96 of 96 legs at each speed. With tied windings alone, 96 of 96 sank to the stop (`results/gait.json`).
- A 300 ms delay passed on 48 of 48 other machines with torque lost, but on only 28 of 48 with a wrong-way motor (`results/bounce.json`). Neither was repeated. Arms and standing legs must never wait.
- Source: `results/rough.json`, "fault in the last 160 ms of flight".
- Type: our simulation. Confidence: medium. One leg, vertical.
- Affects also: topics/ROBOTSTOP.md.

**3. Published pieces fit our plan, but nobody shows the whole.**
- Value: in simulation, a 0.6 kg leg dropped from 42.5 cm settled on its knee spring alone. It landed at about 1.4 m/s (hand). The authors also dropped a real leg with the knee spring carrying all the load, but its hip motor stayed under control. The text does not state that drop's result separately.
- Exception: a 220 g robot dropped with motor torque off survived 75 cm in five positions. At 100 cm gearboxes failed in two. No forces are given.
- Source: [parallel compliance paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8302765/), sections 2.3, 3.2 and 3.4, figure 9; [arXiv 2508.01149](https://arxiv.org/pdf/2508.01149), table III. The gap: about 31 searches, no log kept.
- Type: authors' simulation, with hardware tests. Confidence: medium for that leg, low for ours, medium for the gap.

**4. The transistor proposed for tying does not fit when hot.**
- Value: with 0 V on the gate at 175 °C, its curve ends near 150 A at about 90 mΩ. Our simulation reaches 168 A at 1.8 m/s with a wrong-way motor, and 69 A with torque lost.
- Source: [onsemi UJ3N065025K3S/D rev. 4](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf), p. 4, figure 3, and p. 5, figure 8, read by eye. The table on p. 3 gives 43 mΩ at 20 A and 175 °C.
- Type: maker's typical curves. Confidence: high when hot, medium when cold.

**5. Shorting through the drive is not a power-loss brake.**
- Value: moteus brakes with its lower transistors on. A driver fault, too high a bus or a bus under 4 V moves it to its fault state, which turns them off. So does our stop board's reset.
- A separate tie circuit that needs voltage to turn on must store its own charge. If it closes while the drive still switches, it shorts the supply: 37.8 V / 0.1 Ω = about 380 A.
- Source: `fw/bldc_servo.cc` line 1320 (brake); `fw/bldc_servo_control.h` lines 1781 to 1800 (enter the fault state), 1830 to 1833 and 1565 to 1580 (stop the output); `fw/bldc_servo.cc` lines 1307 to 1314 and 1327 to 1332 (gate driver off). Vendor copy dfd74db. topics/FAULTWIRE.md line 123.
- Type: code reading, then estimate. Confidence: high for the code.
- Affects also: topics/ROBOTSTOP.md.

**6. Cold may make the catch harder.**
- Value: foam bumper blocks struck at 1.79 m/s gave 1.5 to 1.9 times the force at -29 °C as at 24 °C. Our model allows only 1.25 times the stiffness.
- Source: [US 3,939,106](https://patents.google.com/patent/US3939106), table 6.
- Type: measured, by the inventors. Confidence: medium for foam, low for our block (another plastic).
- Affects also: `studies/landcatch/fail.py`.

**7. Tied windings pass the hand check, and 50 mΩ stays for both joints.**
- Value: an arm holding 17.3 N·m sinks at 1.29 rad/s with 50 mΩ added, and at 0.45 rad/s with a bare short.
- A bare short's 130 N·m at 4.2 rad/s acts on the rotor. By hand the gear feels about 91 to 107 N·m.
- **Magnet survival above the maker's 80 A for 3 s is unknown.** Test up to 168 A; a pass at 71 A proves little.
- Source: [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html); [SECOND-2.md](SECOND-2.md), section 7.
- Type: estimate. Confidence: medium: no friction or magnetic saturation.

**8. A bought hydraulic absorber is not shown to fit.**
- Value: ACE MC600EUM takes 136 J in 25.4 mm and returns with 5 to 10 N. It is made for an effective weight (the mass it feels) of 9 to 136 kg. By hand our leg feels like 4.2 to 8.9 kg, so our 510 to 625 N (block: 890 N) is outside what the maker covers. It works only from 0 to 66 °C.
- Source: [ACE sheet](https://clcautomation.github.io/documents/pdf/ace/ft_mc150-mc600.pdf), pp. 20-21.
- Type: maker's specification, then estimate. Confidence: high for the table, low for the force.

**9. A real oil damper needs time to build force.**
- Value: about 24 ms for one small damper tested alone. Ours acts at once.
- Source: [Mo and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805837/), section 4.1.
- Type: measured. Confidence: high for that damper only.

**10. A stiffer knee spring is only an idea.**
- Value: about 620 N at 1.8 m/s, but folding the leg in the air needs 65 N·m and our 42 A limit gives 42 N·m.
- Source: hand. Type: estimate. Confidence: low.

## Contradictions with our pages

- topics/LANDCATCH.md:86: 14.2 J at 3.0 m/s is energy kept, not energy in (finding 1).
- topics/LANDCATCH.md:255 and 273: 25 mΩ and 250 A pulsed hold at 25 °C only (finding 4).

## What remains unknown

The cards below, and whether foot, knee and frame survive 930 N.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

|Question|Why|Method|Expected by hand|Would change our minds|Load, priority|
|---|---|---|---|---|---|
|Do magnets survive tying?|Finding 7|Guarded bare motor, warm rotor: short at rising speed to 168 A, compare voltage before and after|No lasting change|Loss above 1 %|Hardware, high|
|Block's real curve?|All leg forces rest on it|ACE's curve, then a guarded 8 kg drop, 165 mm, 20 °C first|22 mm, 1,300 N at 23 °C|Outside 0.5 to 1.25 times our curve|Hardware, high|
|Does a braked leg come to rest?|Finding 2|Record time to rest, hop and final fold, 0.05 to 1.8 m/s|One hop of up to 3 cm|Repeated hops, or sinking|Heavy, high|
|Is 50 mΩ right for the arm?|Finding 7|Other values, plus a dead brake|91 to 107 N·m bare|Clearly less at another value|Heavy, medium|

## Corrected after the citation audit

On 2026-12-23 each of the audit's seven corrections was checked at its source: code, stored results, datasheet or paper. All seven were accepted, one with a narrower wording.

- Finding 1 now also covers torque lost and stuck. **Narrowed:** the audit wrote "if the foot is stiff". The upper bound passes 34.5 J only with a stiff foot on a floor four times harder. On the normal floor a broken gear gives at most about 30 J (hand: 1,755 N × 48.2 J / 2,805 N).
- Finding 2 gives both halves of the 300 ms result and says what the score means.
- Finding 3: the 0.6 kg and 42.5 cm belong to the authors' simulation. The hip motor was powered in the hardware drops.
- Finding 4: figures 3 and 8 are on pages 4 and 5.
- Finding 5: the code lines that really switch the output off were added.
- Finding 8: the maker's weight range was added.
- SOURCES.md: the heise article is about a gentler stop, not the false alarm.

**Fallen in the second reviews:** the brake delay, one tie resistor per joint, the absorber simulation, and the stiffer spring with a clutch.

**Withdrawn after the first review:** a locked leg's first hit of 870 N, a flange that breaks at 75 N·m, one damper setting giving both 6.3 body weights and no rebound, and "up to 50 J" at 3.0 m/s.

**Confidential sources:** none found in this folder. A word search of the local copies of the cited ACE, onsemi, TI, BASF, Hytrel and Arnitel sheets and of the G1 manual found no such mark. The ACE DVC-32 and MA30 to MA900 pages have no link and no local copy, so their figures are now marked unverified.
