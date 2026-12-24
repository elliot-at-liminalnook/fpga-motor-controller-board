# Wires, connectors and noise: report, corrected

2026-12-23. Reading and hand sums only; nothing was measured. Votes: [SECOND](SECOND.md). Details: [noise](noise.md), [wear](wear.md), [grounds](grounds.md), [review](REVIEW.md), [sources](SOURCES.md).

## Answer

**Fix the ground problem before the noise problem.** Current in a power minus wire moves the drive's ground against the stop board's. This is *ground shift*. It could stop a healthy joint.

**Two limits in our own rules fail first, not the health wire.** When a joint pulls hard, the reset-lead limit trips at 0.09 to 0.23 V of shift and the 3.3 V limit at 0.30 V. Health needs about 0.52 V, and only while braking.

**A broken minus wire is the worst wiring fault here.** Our model wrongly calls that drive unpowered.

**Plain CAN is good enough inside the robot.** Its chips work to ±12 V; we estimate at most 1 V.

**We found no published voltage picked up by a logic wire beside a 24 to 48 V joint's motor leads,** in about 20 searches.

## What it changes in our design

**Stands** (numbered as in SECOND):

1. Measure each drive's ground shift, in both directions. With a CAN ground wire, a fixed 1 V limit acts only from about 8 A.
2. Correct "open minus wire means no power".
3. Plan health receiver levels of 1.6 V rising and 1.0 V falling. Simulate first.
4. Keep the CAN ground wire until the open-minus test. It does not protect the pins.
5. Clamp cables beside each plug, signal plugs too.
6. Store each reset lead's voltage. Warn on drift, never stop.
7. Halve the finger drive's (c1) health pulse rate, once the emulator confirms the longest gap.
8. Measure cable coupling before settling the health wire.

**Fell:** the differential health pair, alloy wire at the plugs, and "health fails first". Strong cable coupling could revive the pair.

**Undecided:** how to fix the two limits, and which wire to read the shift from.

## Findings

**1. Ground shift leaves the health wire some room.**
- *Value:* two heavy joints braking return 34 A at 37.8 V, or 52 A at 24.8 V. An x1 pulse then keeps **0.26 or 0.16 V** of its 0.46 V.
- *Conditions:* 1 m of cable at 80 °C, two contacts, drive pin at 3.0 V, slowest receiver. Overspeed could still use it up.
- *Fallen:* "0.02 V left". It used the 77 A driving peak for braking.
- *Source:* `studies/stopspec/circuits.json`; `studies/package/supply.json` (647 W per joint); [TI SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), Table 5-1, interpolated.
- *Type:* estimate on our simulation. *Confidence:* medium, cable length is a guess. *Affects:* STOPBOARD.md.

**2. An open minus wire is noticed only sometimes.**
- *No CAN ground:* 10 Ω in the lead ground carries the current. At 12 W the shift is 3.2 V, pulses vanish and the brake closes. At 5 W it depends on the chip.
- *CAN ground fitted (0.124 Ω, estimate):* hidden at rest. Pulses should end at **8 to 11 A, about 300 to 420 W**.
- *Source:* [part 10](../failures/part-10.md), test 6; grounds.md, sums D and E. *Type:* estimate. *Confidence:* medium. *Affects:* STOPBOARD.md, `walk.py`.

**3. The CAN ground wire has no clear winner.**
- *Without it:* an open minus can push 37.1 V ÷ 100 Ω = 0.37 A out of a processor pin rated for 5 mA.
- *With it:* that fault still gives 41 mA. A healthy heavy peak sends up to 3.5 A through a plug rated 2 A, if the wire runs back to the star point (where all minus wires meet).
- *ODrive* advises two wires for a Pro whose isolation was removed. For the S1 and Micro it wants the bus ground joined to battery minus at the star point.
- *TI* is on both sides: two wires work while the shift stays in range, a third is best practice in noisy systems. It was asked about isolated nodes.
- *Sevcon* (vehicle controllers) wants a common ground.
- *Source:* [ODrive CAN guide](https://docs.odriverobotics.com/v/latest/guides/can-guide.html); [Sevcon Gen4 p. 31](https://www.manualslib.com/manual/1546040/Sevcon-Gen4.html?page=31); [TI SLLA486C](https://www.ti.com/lit/pdf/slla486), section 7; ST DS12288 p. 83; JST PH p. 1. *Type:* maker's guidance, estimate. *Confidence:* high that they conflict. *Affects:* STOPBOARD.md, PACKAGE.md.

**4. The old r4.11 does not tolerate a lost ground.** A fact to record; we do not plan to use it.
- *Value:* its CAN chip (TCAN337G or TCAN334G, same sheet and limits) survives only ±14 V. The x1 and n1 chip survives ±58 V. Both work to ±12 V.
- *Source:* TI SLLSEQ7F and SLLSFM8C, p. 5 and 8. *Type:* maker's specification. *Confidence:* high. *Affects:* PACKAGE.md.

**5. Motor noise can make a broken health wire look alive.**
- *Value:* our limit is 183 pF per metre at 37.8 V, by hand 151 at 45.8 V, for 2 m of cable with all three motor leads switching together. TI gives 33 to 164 for most standard ribbon cables and wires.
- *Warning case:* on 2.5 feet of unshielded hall wire beside motor leads, a user saw every pulse. Capacitors did little; a 1 kHz filter helped, but not enough. No volts given.
- *Source:* [TI article](https://e2e.ti.com/blogs_/archives/b/precisionhub/posts/how-to-minimize-crosstalk-in-cable-designs); [thread 10495](https://discourse.odriverobotics.com/t/sensor-noise-issue-with-cots-hoverboard-motor/10495). *Type:* vendor claim, user report, our simulation. *Confidence:* medium. *Affects:* STOPBOARD.md, FAULTWIRE.md.

**6. Sharp bends at a plug break soft copper fast.**
- *Value:* 28 AWG, ±60° round a 0.8 mm **radius** with a 0.4 kg pull: 20 to 21 **cycles** for soft copper, 74 to 99 for alloy 135, 400 to 413 for CS95 and HS95.
- *Effect:* clamp there. That prevents this bend, so the alloy rule fell.
- *Source:* [US 7,700,872](https://patents.google.com/patent/US7700872B2/en), Table 1 (results) and Table 1.0 (settings). *Type:* measured by the patent's owner. *Confidence:* medium, far harsher than a good loop. *Affects:* PACKAGE.md.

**7. A worn reset lead can pass the check made while running.**
- *Value:* 10.7 to 42.6 kΩ of contact looks healthy at the lowest pull-up, 25 kΩ; 17.1 to 27.6 kΩ at the typical 40 kΩ. Reset is then not guaranteed.
- *Effect:* a weaker stop; the supply is cut 4 to 9 ms later. The reset test at every start should still find it.
- *Source:* `limits.py`, `walk.py`; DS12288 Table 58. *Type:* code reading, estimate. *Confidence:* high for the sum, low for how often. *Affects:* STOPBOARD.md, RESETSTOP.md.

**8. A very short contact gap drops the load.**
- *Value:* an x1 can let go after about 0.067 ms. Our firmware runs gave 0.14 ms at most; by hand it can reach about 0.17 ms on a busy bus. The brake needs 24 to 32 ms.
- *Compare:* on another maker's high-speed board connector, set 1 mm out and shaken 1 mm at 20 Hz, 3 of 8 gaps (over 7 Ω) lasted 0.6 to 1.3 ms. The test length is not given.
- *Source:* `0003-stop-input.patch` (two readings); `topics/FAULTWIRE.md:70`; `nuisance.json` (0.103 ms step); [Inventions 11(3) 64](https://www.mdpi.com/2411-5134/11/3/64). *Type:* code reading, executed firmware, estimate, measured by others. *Confidence:* low for our plugs. *Affects:* FAULTWIRE.md, FALSESTOP.md.

**9. Halving the c1's pulse rate costs little.**
- *Value:* longest gap in normal running 0.0587 + 0.0333 = 0.092 ms; the timer acts from 0.17 ms. Room rises from 0.10 to 0.46 V.
- *Condition:* changing the switching rate or port settings while holding faults the drive and stops the pulses for about 0.1 s, at any rate.
- *Source:* `faultwire/results/nuisance.json`; `topics/STOPBOARD.md:280`. *Type:* executed firmware for 0.0587 ms, estimate for half rate. *Confidence:* medium. *Affects:* FAULTWIRE.md.

## Contradictions with our pages

| File in topics/ | Problem |
|---|---|
| STOPBOARD.md:98, `walk.py:165` | Open minus treated as "no power" |
| `walk.py:103–104` | Fixed limits that normal ground shift can trip |
| STOPBOARD.md:204 | Sees a broken reset lead, not a worn one |
| STOPBOARD.md:205 | Ground limit for reset only. Health needs its own |
| STOPBOARD.md:220 | 1.92 V is for a 3.0 V supply. At 3.3 V it is 2.08 V |
| GUARDPACK.md:289 | Waits 3 ms; STOPBOARD acts after 0.23 ms |
| FAULTWIRE.md:152 | Leans on a rate check; the two rates differ only about twofold |

## Still unknown

- Real ground shift, cable length, coupling and moteus edge times.
- How often small plugs flicker in a joint.
- **How to join the frame to battery minus.** Vertiq removed the noise in its [bench test](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html) by joining each motor body directly to power ground. It advises a fuse there, but shows no test with one. Student-robot rules keep the frame apart.

## Experiment cards

*Proposals only. Hardware steps are not approved; each needs the owner's written yes first.*

| Question, and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| Which limit fails first? False stops | Sweep −1 to +1.5 V of shift; check all three limits | Reset +0.09 V, 3.3 V +0.30 V, health −0.52 V | Health fails first | Light, **first** |
| Is an open minus found? Worst fault | Walk with the drive still powered, with and without CAN ground | Only above 8 to 11 A with it | Found at rest | Light, high |
| How strongly do wires couple? | LCR meter, unpowered cable | 33 to 164 pF/m per lead | Over 100: reconsider the pair | Hardware, high |
| What is the real shift? | Planned cable, dummy load, 10 to 40 A | 5.7 mV per amp | Over 12 | Hardware, high |

## Corrected after the citation audit

All corrections in the [audit](../audit/wiring.md) were checked again and applied; none was rejected.

- **Patent (6):** results are in Table 1; 0.8 mm is a radius; cycles, not bends.
- **Stop wire (8):** 0.14 ms comes from our runs, not the patch, and is not a firm limit. The 0.17 ms leaves out up to 15 µs to act (FAULTWIRE).
- **Shaken plug (8):** "half-pulled" removed; the paper says 1 mm.
- **Vertiq:** the fuse is advice, not tested.
- **Conditions added:** findings 1, 3, 4, 5, 7 and 9, and STOPBOARD:205.
- **After the second reviews:** three changes marked as fallen; 0.02 V became 0.16 to 0.26 V.
- **Confidential sources:** we found no such mark in this folder's sources, so nothing was deleted. Most were checked by text search only, and the Sevcon manual's cover was not seen.
