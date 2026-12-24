# Wires, connectors and noise: report after review

2026-12-23. Reading and hand sums only; we built and measured nothing. Details: [noise](noise.md), [wear](wear.md), [grounds](grounds.md), [review](REVIEW.md), [sources](SOURCES.md).

## Answer

**Fix the ground problem before the noise problem.** Current in a power minus wire moves the drive's ground against the stop board's. This is *ground shift*. By hand it uses up nearly all the room of the single health wire, so a hard-braking healthy joint could be stopped.

**Plain CAN is good enough inside the robot.** Its chips accept ±12 V of shift. We estimate at most 1 V.

**A broken minus wire is the worst wiring fault here.** Our board should measure it directly.

**We found no published voltage picked up by a logic wire beside a 24 to 48 V joint's motor leads,** in about 20 searches.

## What it changes in our design

1. **Measure each drive's ground** across the 10 Ω already in the lead ground (finding 2). The input must survive 37.8 V.
2. **Move the health receiver's trip levels,** or use a differential pair (finding 1).
3. **Do not remove the CAN ground wire yet** (finding 3).
4. **Clamp cables beside each plug, and use high-strength alloy wire there** (finding 6).
5. **Store each reset lead's voltage at start and warn when it drifts** (finding 7).

## Findings

**1. Ground shift reaches the health wire first.**
- *Value:* a heavy branch shifts 0.50 V at 77 A (assumed: 1 m of cable at 80 °C, two contacts). The receiver sees 1000 ÷ 1125 of it, 0.44 V. An x1 pulse has 2.54 − 2.08 = 0.46 V of room, so **about 0.02 V is left.** A c1 at full rate has 0.10 V and loses 0.26 V on an arm branch.
- *Conditions:* drive pin at only 3.0 V, slowest receiver at 3.3 V, braking current as large as driving current. With 3.3 V from the drive, the x1 keeps 0.27 V.
- *Effect:* a false stop, which is the safe side.
- *Possible cure, not simulated:* a comparator that rises at 1.6 V and falls at 1.0 V. Shifted signals span 0.57 to 2.10 V (x1) and 0.74 to 1.92 V (c1, arm). Simulated noise on a broken wire is 0.44 V.
- *Source:* `studies/stopspec/circuits.json`; [TI SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), Table 5-1, interpolated; grounds.md, sum A.
- *Type:* estimate on our simulation. *Confidence:* medium, cable length is a guess. *Affects:* STOPBOARD.md.

**2. An open minus wire is noticed more often than our pages say.**
- *No CAN ground:* the 10 Ω carries the current. At 12 W the shift is 3.2 V, pulses vanish and the brake closes. At 5 W it depends on the chip.
- *CAN ground fitted (0.124 Ω, estimate):* hidden at rest. The low level of the pulse has 0.89 to 1.23 V of room, so pulses should end at 1.0 to 1.4 V of shift. That is **8 to 11 A, about 300 to 420 W**. This sum is new.
- *A differential health pair would remove this accidental alarm.* Fit it only with the ground measurement. Start with a limit near 1 V; healthy peaks reach 0.5 V.
- *Source:* [part 10](../failures/part-10.md), test 6; grounds.md, sums D and E. *Type:* estimate. *Confidence:* medium. *Affects:* STOPBOARD.md, `walk.py`.

**3. The CAN ground wire has no clear winner.**
- *Without it:* an open minus can pull the drive's ground toward 37.8 V. Then 37.1 V ÷ 100 Ω = 0.37 A leaves a processor pin rated for 5 mA.
- *With it:* a healthy heavy peak sends about 3.5 A through a plug rated 2 A, and a broken minus hides at low power.
- *Advice conflicts:* ODrive recommends only the two signal wires when CAN ground is joined to drive ground, as on a moteus. TI and a battery-vehicle controller manual (Sevcon Gen4) want a common ground.
- *Source:* [ODrive CAN guide](https://docs.odriverobotics.com/v/latest/guides/can-guide.html); [Sevcon p. 31](https://www.manualslib.com/manual/1546040/Sevcon-Gen4.html?page=31); [TI SLLA486C](https://www.ti.com/lit/pdf/slla486), section 7; ST DS12288 p. 83; JST PH p. 1. *Type:* maker's guidance, estimate. *Confidence:* high that they conflict. *Affects:* STOPBOARD.md, PACKAGE.md.

**4. The old r4.11 does not tolerate a lost ground.**
- *Value:* its CAN chip survives only ±14 V. The x1 and n1 chip survives ±58 V. Both work to ±12 V.
- *Source:* TI SLLSEQ7F and SLLSFM8C, p. 5 and 8. *Type:* maker's specification. *Confidence:* high. *Affects:* PACKAGE.md.

**5. Motor noise can make a broken health wire look alive.**
- *Value:* our limit is 183 pF per metre at 37.8 V, by hand 151 at 45.8 V. TI's range for neighbouring wires is 33 to 164.
- *Warning case:* on 2.5 feet of unshielded hall wire beside motor leads, a user saw every switching pulse. Capacitors did little.
- *Practice:* Sevcon asks for 300 mm between power and signal cables. A joint cannot give that.
- *Source:* [TI article](https://e2e.ti.com/blogs_/archives/b/precisionhub/posts/how-to-minimize-crosstalk-in-cable-designs); [thread 10495](https://discourse.odriverobotics.com/t/sensor-noise-issue-with-cots-hoverboard-motor/10495); Sevcon p. 30. *Type:* vendor claim, user report, our simulation. *Confidence:* medium. *Affects:* STOPBOARD.md, FAULTWIRE.md.

**6. Sharp bends at a plug break soft copper fast.**
- *Value:* 28 AWG, ±60° round about 0.8 mm: 20 to 21 bends for soft copper, 74 to 99 for alloy 135, 400 to 413 for CS95 and HS95.
- *Source:* [US 7,700,872](https://patents.google.com/patent/US7700872B2/en), Table 1.0. *Type:* measured by the patent's owner. *Confidence:* medium, far harsher than a good loop. *Affects:* PACKAGE.md.

**7. A worn reset lead can pass today's check.**
- *Value:* with a 25 kΩ pull-up, 10.7 to 42.6 kΩ of contact looks healthy, but reset is no longer guaranteed.
- *Effect:* a weaker stop, not a lost one. The supply is cut 4 to 9 ms later.
- *Source:* `limits.py`, `walk.py`; DS12288 Table 58. *Type:* code reading, estimate. *Confidence:* high for the sum, low for how often. *Affects:* STOPBOARD.md, RESETSTOP.md.

**8. A very short contact gap drops the load.**
- *Value:* an x1 can let go after about 0.067 ms, at latest 0.14 ms. The brake needs 24 to 32 ms. On another, half-pulled plug, 3 of 8 gaps lasted 0.6 to 1.3 ms.
- *Source:* `0003-stop-input.patch`; [Inventions 11(3) 64](https://www.mdpi.com/2411-5134/11/3/64). *Type:* code reading, measured by others. *Confidence:* low for our plugs. *Affects:* FAULTWIRE.md, FALSESTOP.md.

**9. Halving the c1's pulse rate costs little.**
- *Value:* longest gap 0.0587 + 0.0333 = 0.092 ms; the timer acts from 0.17 ms. Room rises from 0.10 to 0.46 V.
- *Source:* `faultwire/results/nuisance.json`. *Type:* executed firmware, estimate. *Confidence:* medium. *Affects:* FAULTWIRE.md.

## Contradictions (pages checked again today)

| File in topics/ | Problem |
|---|---|
| STOPBOARD.md:98, `walk.py:165` | Open minus treated as "no power". The drive can run on |
| STOPBOARD.md:204 | Sees a broken reset lead, but not a worn one |
| STOPBOARD.md:205 | Ground limit for reset only. Health fails first |
| STOPBOARD.md:220 | 1.92 V is for a 3.0 V supply. At 3.3 V it is 2.08 V |
| GUARDPACK.md:289 | Waits 3 ms; STOPBOARD acts after 0.23 ms. Its false-stop count does not carry over |
| FAULTWIRE.md:152 | Leans on a rate check, but motor and health rates differ by only about two |

FALSESTOP.md does not count contact gaps. We found no conflict in WATCHER.md.

## Still unknown

- Real ground shift, cable coupling and moteus edge times.
- How often small plugs flicker in a moving joint.
- **How to join the frame to battery minus.** Vertiq cured noise by bonding each motor body directly, through a fuse. Student-robot rules keep the frame apart. We found no source for a resistor with a capacitor here.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question, and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| Does health survive shift? Picks the receiver | `healthy_pulse`, −1 to +1.5 V between grounds, both trip choices | x1 fails near −0.52 V, c1 −0.11 V | Pulses count at −0.8 V | Light, **first** |
| Is an open minus found? Worst fault | Walk and circuit, with and without CAN ground | Above 8 to 11 A with it | Pulses go on at 15 A | Light, high |
| How strongly do wires couple? Single or pair | LCR meter, unpowered cable | 33 to 164 pF/m per lead | Under 50: single. Over 100: pair | Hardware, high |
| What is the real shift? Scales every sum | Planned cable, dummy load, 10 to 40 A | 5.7 mV per amp | Over 12 | Hardware, high |

## What changed after review

**Withdrawn (7):** only a clamp helps against breakage; half rate stretches the c1's gap to 0.136 ms; no rule reports an open minus; leaving CAN ground out, as advice on its own; normal shift puts 5 mA into the stop pin; the reset lead is the last stop without the drive's program; an ODrive developer endorsed open CAN grounds.

**Fixed:** shift is 0.50 V, not 0.25. About 54 Ω of contact stops a c1's health pulse, not 150. The Figure report never says cables failed. A cut differential pair is quiet only below 140 mV of noise, so the filter stays.

**Review points rejected:**
- *"Missed" with CAN ground fitted:* only below about 8 to 11 A.
- *Two slow steps could share one gap:* a clock starts each step, so lateness should not add up. The emulator can check.
- *TI's ground advice says little about our drives:* its two-wire rule covers any network, and Sevcon agrees for a battery drive.
