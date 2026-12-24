# Who may move the robot

*2026-12-23, after review. Reading and hand sums only: nothing was built, run or measured. Project numbers are simulation or estimates. Not a safety assessment. Code paths start at `independent/commercial/`.*

## The answer

**One program sends motion orders. A person at the robot starts it with a wired button. Every stop goes to the stop board. Nobody is in reach.** The drives obey any sender, so we must add these rules ourselves.

While the robot hangs, a person also holds a wired button; letting go locks the joints. Nobody has shown that this is harmless on a stepping robot.

Details: [network](network.md), [modes](modes.md), [operator](operator.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, this page counts.

## What it changes in our design

1. **Drive:** while running, refuse orders without a valid number, and everything but reading on the maker's text channel (findings 1 to 3).
2. **Stop order:** always obey it. Only a valid number or the board's start procedure may restart the count (4).
3. **Stop board:** separate the speed limit from the bad-reading filter, and measure slow speed over a longer time (6).
4. **Key and held button, if built:** losing the HANG contact while hanging must lock (5).
5. **Robot computer:** sole use of the bus adapter, listen 1 s before a start, no motion orders from the network (11).
6. **Start:** tie the computer's request to this press of the button (8).

## Findings

**1. The drives have no idea who is talking.**
- *Value:* moteus' receive filter leaves out the 8 sender bits (mask `0x1fff00ff`). VESC and open ODrive look only at the target.
- *Source:* `vendor/moteus/fw/moteus.cc:318-341`; `vendor/ODrive/Firmware/communication/can/can_simple.cpp:44-110`; `vendor/bldc/comm/comm_can.c:1610-1650`.
- *Type:* code reading. *Confidence:* high, explicit code. *Affects:* `RECOMMENDATION.md`.

**2. Numbered orders do not close the text channel.**
- *Value:* `d pos` and `conf set` travel as text in the same bus frames and never touch the numbered register. `d pos` has no time limit by default.
- *Limit:* our permission ends such motion once nobody renews it. But `conf set` can turn permission off, and our recommended first patch set has none.
- *Source:* `vendor/moteus/fw/moteus.cc:248-264`, `board_debug.cc:695-731`; [patch review](../../patches/whole.md), table and finding 8.
- *Type:* code reading. *Confidence:* high for the path, medium for the effect. *Affects:* `topics/PATCHREVIEW.md`.

**3. A second program can move the target while ours renews the permission.**
- *Value:* with two equally fast senders, the board may miss targets up to 0.10 to 0.20 rad apart (40 to 80 mm at the hand).
- *With the number rule:* a stray order fits by chance in 10 of 65,536 cases. At 10 a second that is one about every 11 minutes.
- *Source:* `studies/patchreview/patches/0102-permission-latch.patch`; `studies/boardfirmware/fw/stopboard.c`, `watch`.
- *Type:* code reading, estimate. *Confidence:* medium, friction left out. *Affects:* `topics/WATCHMORE.md`.

**4. Without our board, a second program's stop does not last.**
- *Value:* the next order restarts the motor after about 10 to 15 ms. A loaded arm sags 1 to 2.5 mm. The stop also clears a held fault. With the board, the brake stays closed.
- *Source:* `vendor/moteus/fw/bldc_servo_control.h:1667-1757`, `drv8323.cc:117-165`; `studies/faultwire/patches/0002-health-wire.patch`.
- *Type:* code reading, estimate. *Confidence:* high for the logic, medium for times. *Affects:* `topics/BENCHDAY.md`: until the board exists, the supply switch is the real stop.

**5. As proposed, the key can disable the held button in mid-run.**
- *Value:* the key's mode is read only when off, but its contact bridges the button at once. Turned from HANG to LINE, the board still believes HANG, and letting go does nothing.
- *Source:* [modes](modes.md), design table; [stop button](../../followup/stop-button.md), line 100.
- *Type:* paper check. *Confidence:* high. *Affects:* `library/followup/stop-button.md`.

**6. The board cannot yet watch a slow limit.**
- *Value:* 0.25 m/s at the hand is 0.625 rad/s. A 0.9 rad/s limit would shrink the bad-reading filter to 2.7 and 1.35 mrad.
- *New here:* the angle comes in steps of 1.53 mrad (4,096 a turn). Over the board's 5 ms, one step is 0.31 rad/s, so three steps read 0.92: over the limit. Over 20 ms one step is 0.08 rad/s, for about 3 mm more travel.
- *Source:* `stopboard.c`, `watch`, `sb_step`; MA600 Rev 1.0, "PWM resolution".
- *Type:* code reading, maker's specification, estimate. *Confidence:* high for the steps, medium for false stops. *Affects:* `topics/BOARDFIRMWARE.md`.

**7. The drive's speed setting does not hold 0.25 m/s.**
- *Value:* `servo.max_velocity` = 1.5 fades the push out only at 3.5 turns/s, 0.59 m/s. It never brakes.
- *Source:* `bldc_servo_control.h:984-1000`; `bldc_servo_structs.h:691-692`.
- *Type:* code reading. *Confidence:* high. *Affects:* `library/guide/safety-B.md`.

**8. Old orders and wrong choices are real operator failures.**
- *Value:* the top six teams of the 2015 DARPA contest all had a major operator error. A waiting "engine off" order crashed a second drone. Our board would obey a repeated old start request about 20 ms after the button is let go.
- *Source:* [contest paper](http://chenggang-liu.com/publications/jfr-what.pdf), 2.1; [FAA AM-04/24](https://rosap.ntl.bts.gov/view/dot/5920/dot_5920_DS1.pdf), Shadow; `studies/boardfirmware/fw/decide.h`, `sb_branch`.
- *Type:* user reports, accident record, code reading. *Confidence:* high for the cases; we found no rate for humanoids. *Affects:* `topics/BOARDFIRMWARE.md`.

**9. Evidence for a held button on walking robots is thin.**
- *Value:* two published walking programs use a start press. On a 70 kg humanoid the operator cut all torque in 15 of 15 pushes with one balance program; another recovered in 14 of 15.
- *Counter-example:* one open humanoid stops, in software, when its browser link drops.
- *Source:* [Unitree](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md); [MIT](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/rt/rt_rc_interface.cpp); [arXiv 2611.15928](https://arxiv.org/pdf/2611.15928v1), III; [humanoid-control](https://raw.githubusercontent.com/topolski852/humanoid-control/main/README.md).
- *Type:* instructions, code reading, measured. *Confidence:* medium, few examples. *Affects:* `library/followup/stop-button.md`.

**10. Checklists help sometimes, so the machine must also refuse.**
- *Value:* according to PubMed, complications fell from 19.9 to 11.5% in a randomised trial ([Haugen 2015](https://doi.org/10.1097/SLA.0000000000000716)). In 101 Ontario hospitals deaths went from 0.71 to 0.65%, perhaps chance ([Urbach 2014](https://doi.org/10.1056/NEJMsa1308261)).
- *Type:* measured. *Confidence:* high for the numbers, low for robots. *Affects:* `topics/STOPBOARD.md`, start test.

**11. Wrong senders have moved robots.**
- *Value:* strangers took over at least three household vacuums in 2024. A forgotten program moved a builder's own arm. Short searches found no injury.
- *Source:* [Kaspersky](https://www.kaspersky.com/blog/ecovacs-robot-vacuums-hacked-in-real-life/52837/); [student project, defect 2](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html).
- *Type:* user reports. *Confidence:* medium. *Affects:* `openstack/path/live.py`, which does not check that it is alone.

## Contradictions with our pages (rechecked today)

| File, line | Problem |
|---|---|
| `topics/STOPBOARD.md:244` | Releasing the stop button suffices; `topics/BOARDFIRMWARE.md:57` requires a start button |
| `library/guide/safety-B.md:84` | 1.5 turns/s in the settings does not give 0.25 m/s (finding 7) |
| `library/guide/safety-B.md:76` | New code at 250 mm/s: our simulated foot peaks near 0.65. Keep it for hanging |
| `library/specs/joint-mechanics.md:87` | 2.3 rad/s also shrinks the filter, to 6.9 and 3.45 mrad |
| `library/orders/SECOND.md`, change 1 | After any stop, the first sender to speak sets the count |
| `library/orders/protocols.md:127` | A running number works only if unnumbered orders are refused |

None in `topics/ROBOTSTOP.md` or `library/upkeep/SECOND.md`.

## What remains unknown

- What letting go does to a healthy stepping robot (card A of the [stop button page](../../followup/stop-button.md)).
- Real angle noise on our joint.
- Whether a second person helps: advice found, no trial.
- Whether to have a mode key: one vote yes, one no, one open.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | A. Second sender | B. Slow limit | C. Adapter lock |
|---|---|---|---|
| **Question** | Do stray orders move the joint? | False stops at 0.9 rad/s? | Can the maker's tool still open the port? |
| **Why** | Findings 2 to 4 are only read | Decides the hanging mode | Cheapest wall |
| **Method** | Joint emulator: unnumbered, `d pos`, `conf set`, stop; gaps 0.05, 0.15, 0.3 rad | Replay slow moves in 12-bit steps, over 5 and 20 ms | Pretend port, Linux `TIOCEXCL` lock, second open |
| **By hand** | 0.05 unnoticed, 0.15 unclear, 0.3 stops | 5 ms: at the edge; 20 ms: none | Refused, except for administrators |
| **Changes our minds** | No effect | None at 5 ms | It opens: use a second account |
| **Load, priority** | heavy, 1 | light, 1 | light, 2 |

## What changed after review

**Fixed:** 0.015% is per order. Unnoticed gaps reach 0.20 rad. The restart may take 15 ms. The board already accepts its own drives' answers to any sender number. "A list is weak" became "it depends". Two "contradictions" were additions.

**Withdrawn**
1. The number rule stops the maker's tools.
2. A stuck bridge is the key's only new hidden fault.
3. The drone study shows mistakes at the edges of a run: 37 of its 51 errors are misnamed or missing data files.
4. "One start in 48 misses an item": the rate belongs to lists of over ten items.

**Rejected in part**
- *"Any key difference is a stop."* Only while hanging: a stepping robot must not lock at once. Turning to HANG then asks for the two-step stop.
- *"Add a session number."* Not yet: 52 of 64 bytes are used.
- *"`TIOCEXCL` makes the second account a spare."* Not before card C.
