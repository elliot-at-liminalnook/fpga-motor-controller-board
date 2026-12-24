# Control software: seven rules, checked against our project

**We follow three rules and miss four. The misses are missing checks, not bad gains.** Most urgent: one old order, repeated for ever, keeps our drive running.

Written 2026-12-23 from [A](control-A.md), [B](control-B.md) and the [challenge](control-CHALLENGE.md). Nothing was run or measured; joint figures are estimates or simulation. † = read through a summarising page reader. ‡ = read by an earlier agent, not reopened. Code paths start at `independent/commercial/`, pages at `docs/independent-commercial/`. Fixes need no parts; efforts are guesses.

**Words.** *Kp*: stiffness. *Kd*: damping. *Crossover*: roughly the fastest change the loop corrects. *Play*: free movement before gear teeth touch.

## 1. Put a deadline in every drive, with an action that holds the load

- **Rule:** when orders stop, the drive acts within a time worked out from the allowed fall.
- **Why:** a timer in the computer cannot help once the link is dead.
- **Fails when:** the drive or supply is dead, or the mode ignores the deadline.
- **Strength:** strong, but no source gives a universal time.
- **Sources:** moteus waits 0.1 s, then damps with at most 5 N·m (`vendor/moteus/fw/bldc_servo_structs.h:644-654`), in two modes only (`fw/bldc_servo_control.h:1804-1809`). A robot [drove on after losing its link](https://discourse.odriverobotics.com/t/last-input-vel-command-issue/10145)‡.
- **Check:** simulate silence in each mode at full load.
- **OUR STATUS: followed on paper.** 50 ms, then slow down and hold (`topics/PACKAGE.md:140-141`). Review bans modes that ignore silence (`library/patches/SECOND.md`, change 6).

## 2. Only a new order may restart the deadline

- **Rule:** number each order where its angle is calculated. An old number renews nothing.
- **Why:** a timer notices silence, not a stuck sender.
- **Fails when:** the number counts on while the planner hangs, or a new order is wrong.
- **Strength:** strong.
- **Sources:** [OPC UA Safety, 7.2.2.5](https://reference.opcfoundation.org/specs/OPC-10000-15/7.2.2.5)†: an unchanged number is not accepted and the timer runs on.
- **Check:** replay one valid order for ever; the drive must time out.
- **OUR STATUS: missed.** Any number renews permission (`library/orders/REPORT.md`, finding 1).
- **Smallest fix:** drive and board accept only numbers 1 to 10 newer, modulo 65,536; a stop clears the stored number (`library/orders/SECOND.md`). Effort: 1 to 2 days with tests.

## 3. At every enable, aim at the measured angle first

- **Rule:** target = measured angle, speed = 0, old sums cleared, gravity torque on before the brake opens.
- **Why:** no error, no jump. At 400 N·m/rad, a target 20° away asks for 140 N·m, up to the torque limit.
- **Fails when:** the measured angle is wrong (rule 4).
- **Strength:** strong, though mostly from one project.
- **Sources:** [ODrive changelog](https://github.com/odriverobotics/ODrive/blob/master/CHANGELOG.md)†, fixes in 0.5.2, 0.5.3 and 0.5.5. moteus accepts "not a number" as "where you are now" (`vendor/moteus/docs/guides/control-modes.md:20`).
- **Check:** simulate enabling with an old target 20° away. The first torque should equal gravity torque.
- **OUR STATUS: missed at restart.** The bench kit continues from where the arm stands (`studies/benchday/kit.py:108-114`). The robot computer model sends the *planned* angle (`joint/host.py:41`), and the restart list names no first target (`topics/STOPBOARD.md:236-242`).
- **Smallest fix:** one line in each, plus the 20° test. Effort: about 2 hours.

## 4. Prove sign, zero and motor turn before enabling

- **Rule:** one wrong motor turn moves the zero by 360° / gear ratio. Compare with an output sensor **and** a saved angle or known pose.
- **Why:** a motor sensor reads the same every turn. A wrong sign makes stiffness push away.
- **Fails when:** sensor error plus play exceeds half a step, 12° at 15:1.
- **Strength:** strong; exact geometry.
- **Sources:** the 9:1 [Solo robot](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html)† lists a zero wrong by exactly 40°. moteus leaves signs and offsets to the user (`vendor/moteus/docs/guides/dual-encoders.md:13-15`).
- **Check:** simulate one turn off, then each sign flipped. Enabling must be refused.
- **OUR STATUS: missed for whole turns.** We round to the nearest turn (`joint/host.py:38`). A 24° slip, 168 mm at the hand, passed on 16 of 16 simulated machines (`library/angle/REPORT.md`, finding 1).
- **Smallest fix:** save the angle at each clean stop; stay braked if it differs by over 100 mrad, a first value. Effort: about a day.

## 5. Find the gear spring and play before choosing gains

- **Rule:** keep crossover below √(gear stiffness / arm inertia) / 2π.
- **Why:** above that, the arm stops following the motor. Inside the play, the motor loses the arm's damping.
- **Fails when:** a notch filter removes the resonance (one example: 33 to over 100 Hz).
- **Strength:** strong for direction; no opened source gives a safe fraction.
- **Sources:** [Beckhoff](https://infosys.beckhoff.com/content/1033/te5960_tc3_autotuning/16806690315.html)†. Play: [Dills and Zinn](https://par.nsf.gov/servlets/purl/10506237)‡, one device.
- **Check:** our crossover is 8.9 Hz; the spring gives √(1614 / 0.18) / 2π = 15 Hz. With the kit's aluminium shaft (640 N·m/rad, a low case) it is **9.5 Hz**, almost no gap.
- **OUR STATUS: missed.** The model has the spring, but we found no page comparing the two. `topics/TORQUECELL.md:105` assumes 175 Hz. Play is measured only on bench day (`topics/BENCHDAY.md:81`).
- **Smallest fix:** list both frequencies per joint in PACKAGE, then run the challenge's card 1 at 640 N·m/rad. Effort: half a day.

## 6. Calculate damping from total inertia, and run it in the drive

- **Rule:** Kd = 2ζ√(Kp·J), where J = arm + rotor × ratio² and ζ, the damping ratio, is 0.7 to 1. At 0.7, keep Kp/Kd below about 1 / (4 × delay).
- **Why:** late damping pushes instead of resisting.
- **Fails when:** pose or payload changes J, or sensor noise limits Kd.
- **Strength:** strong; medium for the delay limit, our derivation for a rigid joint.
- **Sources:** *Modern Robotics*, page 423 ([PDF](https://hades.mech.northwestern.edu/images/archive/7/7f/20170504034625!MR.pdf)). [Zhao and others](https://arxiv.org/abs/1501.02854)†, abstract: damping is far more sensitive to delay than stiffness.
- **Check:** 1.4 × √(400 × 0.308) = 15.5 N·m·s/rad. Kp/Kd = 26 per second allows about 10 ms of delay.
- **OUR STATUS: followed.** `joint/outside/data.py:31` does this; moteus runs both terms.
- **Caution:** the 0.18 kg·m² arm is doubtful (`library/guesses/SECOND.md`, change 1). At 0.70, today's Kd gives ζ = 0.43; 0.7 needs 25.5.

## 7. Send gravity torque first; add an integral last

- **Rule:** send the holding torque with every order. Start with Ki, the gain on summed error, at 0. Refit after changing the arm.
- **Why:** otherwise the joint sags 17.3 / 400 = 0.043 rad, 17 mm at the hand.
- **Fails when:** the payload is unknown. Slow, precise motion may need an integral; stop it at every limit.
- **Strength:** strong.
- **Sources:** *Modern Robotics*, pages 425 and 432. moteus advises an integral for slow or precise work (`control-modes.md:243-250`).
- **Check:** simulate a level hold with and without gravity torque.
- **OUR STATUS: followed.** `joint/host.py:41` sends it; Ki is 0 (`joint/outside/data.py:35`). Gear twist remains: 4 mm, or 11 mm with the soft shaft.

## Rejected or left out

- **Kp/Kd below 1 / (sample time + delay):** about twice too loose at ζ = 0.7.
- **Crossover below 0.08 / delay:** covered by rule 6.
- **Outer loops 4 to 10 times slower:** we have one outer loop.
- **Compensate half the friction:** "half" has no source.
- **Speed filter equal to torque bandwidth:** one maker's default.
- **Standard 100 ms timeout:** makers range from 0.1 to 1 s.
- **Raise gain until it shakes, then halve:** no proven margin; unsafe when loaded.
- **Send only possible moves; report limits:** weaker evidence.
