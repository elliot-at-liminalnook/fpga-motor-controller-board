# Who may move the robot

*2026-12-23, corrected after review and audit. Reading and hand sums only: nothing was built, run or measured. Project numbers are simulation or estimates. Not a safety assessment. Code paths start at `independent/commercial/`.*

## The answer

**One program sends motion orders. A person at the robot starts it with a wired button. Every stop goes to the stop board. Nobody is in reach.** The drives obey any sender, so we must add these rules ourselves.

While the robot hangs, a person may also hold a wired button; letting go locks the joints. For stepping robots nobody has shown that to be harmless.

Details: [network](network.md), [modes](modes.md), [operator](operator.md), [review](REVIEW.md), [sources](SOURCES.md). This page and [SECOND](SECOND.md) override them.

## What it changes in our design

*Two of three votes keep a change ([count](SECOND.md)). F = finding.*

1. **Drive, orders:** while running, refuse every register write without a valid number. The text channel may only read and stop. *F1 to F3; 3 votes.*
2. **Drive, stop:** always obey it. Only a valid number or the board may restart the count. The drive forgets its number when its stop wire closes again; otherwise a restarted program stays locked out. *F4; 3 votes.*
3. **Stop board:** measure slow speed over more than 5 ms. Choose limit, time and bad-reading filter together. *F6; 3 votes.*
4. **Key and held button, if built:** losing the HANG contact while hanging must lock. *F5; 2 votes.*
5. **Robot computer:** one program owns the bus adapter. It looks for programs already on the port, then listens 1 s before a start. *F11; 3 votes.*
6. **Start:** tie the computer's start *and* open-brake requests to this press of the button. *F8; 2 votes.*

**Fallen, 1 vote:** "no motion orders from the network". A search of `openstack/` found no network input to close.

## Findings

**1. The drives have no idea who is talking.**
- *Value:* moteus' receive filter leaves out the 8 sender bits (mask `0x1fff00ff`). VESC and open ODrive look only at the target.
- *Source:* `vendor/moteus/fw/moteus.cc:318-341`; `vendor/ODrive/Firmware/communication/can/can_simple.cpp:44-110`; `vendor/bldc/comm/comm_can.c:1610-1650`.
- *Type:* code reading. *Confidence:* high, explicit code. *Affects:* `RECOMMENDATION.md`.

**2. Numbered orders do not close the text channel.**
- *Value:* `d pos` and `conf set` travel as text in the same bus frames and never touch the numbered register. `d pos` has no time limit by default.
- *Limit:* our permission ends such motion once nobody renews it. But `conf set` can switch that off, and our first patch set lacks it.
- *Source:* `vendor/moteus/fw/moteus.cc:248-264`, `board_debug.cc:441, 695-731`; [patch review](../../patches/whole.md), table and finding 8.
- *Type:* code reading. *Confidence:* high for the path, medium for the effect. *Affects:* `topics/PATCHREVIEW.md`.

**3. A second program can move the target while ours renews the permission.**
- *Value:* the board may miss targets about 0.10 to 0.20 rad apart (40 to 80 mm at the hand). With uneven senders the gap can be larger.
- *With the proposed number rule* (newer by 1 to 10), a stray numbered order fits by chance in 10 of 65,536 cases. At 10 a second that is one about every 11 minutes. Today's patch 0102 has no such window: any number renews the permission.
- *Source:* `studies/patchreview/patches/0102-permission-latch.patch`, `Arm`; `studies/boardfirmware/fw/stopboard.c`, `watch`; [orders count](../../orders/SECOND.md), change 1.
- *Type:* code reading, estimate. *Confidence:* medium, friction left out. *Affects:* `topics/WATCHMORE.md`.

**4. Without our board, a second program's stop does not last.**
- *Value:* the next order restarts the motor after about 13 to 16 ms at our 20 kHz setting. A loaded arm sags about 2 to 3 mm. If the gate driver was already off: up to about 21 ms and 5 mm. The stop also clears a held fault. With the board, the brake stays closed.
- *By hand:* 256 ÷ 20,000 = 12.8 ms, plus up to 3 ms of waiting. ½ × 56.2 rad/s² × 0.4 m × (0.0158 s)² = 2.8 mm.
- *Source:* `vendor/moteus/fw/bldc_servo_control.h:1667-1757`, `bldc_servo.cc:57, 340-365, 1086-1097`, `drv8323.cc:117-165`; `joint/outside/data.py:34`; `studies/faultwire/patches/0002-health-wire.patch`.
- *Type:* code reading, estimate. *Confidence:* high for the logic, medium for times. *Affects:* `topics/BENCHDAY.md`: until the board exists, the supply switch is the real stop.

**5. As proposed, the key can disable the held button in mid-run.**
- *Value:* the key's mode is read only when off, but its contact bridges the button at once. Turned from HANG to LINE, the board still believes HANG, and letting go does nothing.
- *Cheaper rival:* a button in the stand's plug needs no bridge.
- *Source:* [modes](modes.md), design table; [stop button](../../followup/stop-button.md), line 100.
- *Type:* paper check. *Confidence:* high. *Affects:* `library/followup/stop-button.md`.

**6. The board cannot yet watch a slow limit.**
- *Value:* 0.25 m/s at the hand is 0.625 rad/s. A 0.9 rad/s limit would shrink the bad-reading filter to 2.7 and 1.35 mrad.
- *Steps:* the angle comes in steps of 1.53 mrad (4,096 a turn). Over 5 ms one step is 0.31 rad/s, more than the 0.275 of room.
- *Cost:* over 20 ms, about 3 mm more travel at a steady 0.9 rad/s, but about 26 mm in a full-torque runaway (10 mm over 10 ms).
- *Fit:* the board stores 16 readings, 1 ms apart: 10 ms fits today, 20 ms does not.
- *Source:* `stopboard.c:109-126`, `stopboard.h`, `SB_RING`; MA600 Rev 1.0, page 7, "PWM resolution".
- *Type:* code reading, maker's specification, estimate. *Confidence:* high for the steps, medium for false stops. *Affects:* `topics/BOARDFIRMWARE.md`.

**7. The drive's speed setting does not hold 0.25 m/s.**
- *Value:* `servo.max_velocity` = 1.5 fades the push out only at 3.5 motor turns/s. That is 0.59 m/s (15:1 gear, hand at 0.4 m). This limit never brakes.
- *Source:* `bldc_servo_control.h:984-1000`; `bldc_servo_structs.h:691-692`.
- *Type:* code reading. *Confidence:* high. *Affects:* `library/guide/safety-B.md`.

**8. Old orders and wrong choices are real operator failures.**
- *Value:* the top six teams of the 2015 DARPA contest all had a major operator error. A waiting engine-kill order crashed a second drone. Our board would obey a repeated old start request about 20 ms after the button is let go.
- *Source:* [contest paper](http://chenggang-liu.com/publications/jfr-what.pdf), 2.1; [FAA AM-04/24](https://rosap.ntl.bts.gov/view/dot/5920/dot_5920_DS1.pdf), Shadow; `studies/boardfirmware/fw/decide.h`, `sb_branch`.
- *Type:* user reports, accident record, code reading. *Confidence:* high for the cases; we found no rate for humanoids. *Affects:* `topics/BOARDFIRMWARE.md`.

**9. Evidence for a held button on walking robots is thin.**
- *Value:* one published walking program uses a start press, another a switch that stays where it is put. Neither needs a held button.
- *Measured:* on a standing 70 kg humanoid, the operator cut all torque in 15 of 15 pushes with one balance program; another recovered in 14 of 15. Stepping was not tried.
- *Partial counter-example:* one humanoid project stops, in software, when its browser link drops. It is not shown walking.
- *Source:* [Unitree](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md); [MIT](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/rt/rt_rc_interface.cpp); [arXiv 2611.15928](https://arxiv.org/pdf/2611.15928v1), IV (results), VI (limits); [humanoid-control](https://raw.githubusercontent.com/topolski852/humanoid-control/main/README.md).
- *Type:* instructions, code reading, measured. *Confidence:* medium, few examples. *Affects:* `library/followup/stop-button.md`.

**10. Checklists help sometimes, so the machine must also refuse.**
- *Value:* according to PubMed, complications fell from 19.9 to 11.5% in a randomised trial ([Haugen 2015](https://doi.org/10.1097/SLA.0000000000000716)). In 101 Ontario hospitals, adjusted deaths in hospital or within 30 days after surgery went from 0.71 to 0.65%, perhaps chance (P = 0.13, [Urbach 2014](https://doi.org/10.1056/NEJMsa1308261)).
- *Type:* measured. *Confidence:* high for the numbers, low for robots. *Affects:* `topics/STOPBOARD.md`, start test.

**11. Wrong senders have moved robots.**
- *Value:* unknown hackers took over at least three household vacuums, reported in 2024. A forgotten program moved a builder's own arm. Short searches found no injury.
- *Source:* [Kaspersky](https://www.kaspersky.com/blog/ecovacs-robot-vacuums-hacked-in-real-life/52837/); [student project, defect 2](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html).
- *Type:* user reports. *Confidence:* medium. *Affects:* `openstack/path/live.py`, which does not check that it is alone.

## Contradictions with our pages

| File, line | Problem |
|---|---|
| `topics/STOPBOARD.md:244` | Releasing the stop button suffices; `topics/BOARDFIRMWARE.md:57` requires a start button |
| `library/guide/safety-B.md:76` | New code at 250 mm/s: our simulated foot peaks near 0.65 m/s. Keep it for hanging |
| `library/orders/SECOND.md`, change 1 | After any stop, the first sender to speak sets the count |
| `library/orders/protocols.md:127` | A running number works only if unnumbered orders are refused |
| `library/specs/joint-mechanics.md:87` | **Fallen:** the smaller filter at 2.3 rad/s matters little |

## What remains unknown

- What letting go does to a healthy stepping robot (card A of the [stop button page](../../followup/stop-button.md)).
- Real angle noise on our joint, and whether 10 ms is enough.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | A. Second sender | B. Slow limit | C. Adapter lock |
|---|---|---|---|
| **Question** | Do stray orders move the joint? | False stops at 0.9 rad/s? | Can the maker's tool still open the port? |
| **Why** | Findings 2 to 4 are only read | Decides the hanging mode | Cheapest wall |
| **Method** | Joint emulator: unnumbered, `d pos`, `conf set`, stop; gaps 0.05, 0.15, 0.3 rad | Replay slow moves in 12-bit steps, over 5, 10 and 20 ms, with noise and a fast chip clock | Pretend port, Linux `TIOCEXCL` lock, second open |
| **By hand** | 0.05 unnoticed, 0.15 unclear, 0.3 stops | 5 ms: false stops; 10 and 20 ms: none | Refused, except for administrators |
| **Changes our minds** | No effect | None at 5 ms, or any at 10 ms | It opens: use a second account |
| **Load, priority** | heavy, 1 | light, 1 | light, 2 |

## Corrected after the citation audit

[Audit](../../audit/wave3/orders3.md): five wrong, all checked again at the source.

- **W1, applied:** restart 13 to 16 ms, not 10 to 15; sag 2 to 3 mm.
- **W2, applied with a change:** the window of 10 is a proposal. The audit says patch 0102 accepts any *changed* number. The code renews the permission with *any* number; a changed one is needed only to end a trip.
- **W3, applied:** the MIT program follows switch positions; it has no start press.
- **W4, applied:** the push results are in sections IV and VI; the robot stood.
- **W5, applied in SOURCES:** the readme describes a gamepad link, not a held button.
- **N1 to N7, applied:** conditions and units added. N4 (engine kill) and N7 (check-off marks) rest on the audit's reading; I did not reopen those two papers.
- **EU 2023/1230, Annex III, 1.2.5:** the audit could not open it. Now read through the page reader: one position, one mode.
- **Detailed pages:** the same corrections were made in network, modes, operator and review.
- **Agreement with the vote:** one design change and one contradiction marked as fallen; the other changes use the corrected wording.
- **Confidential sources:** none found in this folder. MA600 Rev 1.0 is the released sheet.
- **Withdrawn in review:** the number rule stops the maker's tools; a stuck bridge is the key's only new hidden fault; the drone study shows mistakes at the edges of a run; "one start in 48 misses an item".
- **Rejected in part:** "any key difference is a stop" (only while hanging); "add a session number" (52 of 64 bytes are used); "`TIOCEXCL` makes the second account a spare" (not before card C).
