# Second review 1 of 3: do the sources say it?

*2026-12-23. Reading and hand sums only: nothing was built, run or measured. Project numbers are simulation or estimates. Not a safety assessment. Code paths start at `independent/commercial/`. I did not read the other second reviews.*

## Verdict

**All six design changes rest on sources that say what is claimed. Two need a correction before anybody builds from them (points 1 and 3). Two supporting numbers are also off (points 2 and 4).**

1. **"Refuse everything but reading on the text channel" would also refuse the text stop.** That contradicts the report's own rule "always obey a stop".
2. **The restart time in finding 4 uses the wrong switching rate.** The drive we would buy does not run at 30 kHz. The time is about 13 to 21 ms, not 10 to 15.
3. **The start-up checks have a hole.** A lock on the adapter does not stop two of our own programs that both feed the one program holding it.
4. **0.20 rad is not a ceiling** for the unnoticed gap between two senders.

Finding 9 describes two of its sources wrongly. That changes no design.

## The changes

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1, 2, 3 | While running, the drive refuses orders without a valid number, and everything but reading as text | **Uphold with correction** | Filter, text path and missing time limit are in the code. Exempt `d stop` (`board_debug.cc:441`) |
| 4 | Always obey a stop. Only a valid number or the board's start procedure restarts the count | **Uphold** | `bldc_servo_control.h:1676-1678`: a stop is taken from any state, also from a fault. `library/orders/SECOND.md`, change 1, does let the next order set the number |
| 4 | Until the board exists, the supply switch is the real stop | **Uphold with correction** | Logic right, times wrong. See A |
| 5 | If key and held button are built: losing HANG while hanging must lock | **Uphold**, conditional | `stop-button.md:100`: key "Read only in OFF". The bridge exists only in the proposal in `modes.md` |
| 6 | Split the speed limit from the bad-reading filter. Measure slow speed over a longer time | **Uphold** | Both limits use `c->over` in `stopboard.c`, `watch`. MA600 Rev 1.0 confirms 12 bits. See B |
| 7 | `servo.max_velocity` = 1.5 does not hold 0.25 m/s | **Uphold with correction** | True for a runaway, and for our library's orders. The drive has a second setting the report leaves out. See C |
| 8 | Tie the computer's start request to this press | **Uphold** | `decide.h`, `sb_branch`: any request counts from 20 ms to 10 s after release. `SB_START` is one fixed word without a number |
| 11 | Sole use of the adapter, listen 1 s, no motion orders from the network | **Uphold with correction** | `live.py:24-28` has no such check. The case cited does not show that a lock would have helped. See D |
| 3 | Gaps of 0.10 to 0.20 rad may be missed (experiment A) | **Uphold with correction** | See E |
| 9 | No held button for stepping yet | **Uphold the caution, correct the evidence** | See F |
| 10 | The machine must refuse, not only remind | **Uphold as judgement** | Numbers right. Neither trial tested refusal by a machine |

## Details

### A. Restart after a foreign stop (finding 4)

- The restart waits for a current check of 256 control steps (`bldc_servo.cc:57, 1087-1097`).
- `network.md` divides by "the default 30,000 steps a second". In the code that default does not hold for every board: hardware family 3 gets 15,000 (`bldc_servo_structs.h:505-511`). `topics/PACKAGE.md:80` and `:134` say the x1 is delivered at 15 kHz and that we chose 20 kHz. `joint/outside/data.py:34` also uses 20,000.
- At 20 kHz: 256 / 20,000 = **12.8 ms**. At 15 kHz: 256 / 15,000 = **17.1 ms**.
- Add up to 2 ms for the next order and up to 1 ms for the once-a-millisecond poll. That gives about 13 to 16 ms at 20 kHz.
- If the gate driver was already off, for example after a held fault, add about 3 to 5 ms (`drv8323.cc:117-165`). That gives up to about 21 ms.
- Sag, with the report's own 17.3 N·m and 0.308 kg·m², friction left out: ½ × 56.2 rad/s² × 0.4 m = 11.2 m/s². Times (0.0128 s)² is 1.8 mm. Times (0.021 s)² is 5.0 mm.
- **So write "13 to 21 ms, 2 to 5 mm" at our setting.** The conclusion stands.
- *Type:* code reading, hand sum. *Confidence:* high for the rate, medium for the added polls.

### B. Slow limit (finding 6)

- MA600 Rev 1.0, page 7: PWM resolution 12 bits, 0.975 to 1.025 kHz. Table 25: 4,095 data counts in a frame of 4,119. The board program uses the same frame.
- 6.283 / 4,096 = 1.53 mrad. Over 5 ms: 0.307 rad/s a step. Over 20 ms: 0.077. Three steps over 5 ms: 0.92 rad/s. All as reported.
- One addition: at the *allowed* 0.625 rad/s the joint moves 3.1 mrad in 5 ms, which is 2.04 steps. So a healthy move already reads two or three steps, and three is over 0.9.
- The rule needs two such readings in a row (`past(&w->n_over, …, 2)`). So steps alone may rarely trip it. Added noise may do it more often. Card B is the right test.
- Extra travel: the average lags 10 ms instead of 2.5 ms. 7.5 ms × 0.9 rad/s × 0.4 m = 2.7 mm. The report's 3 mm is fair.

### C. The drive's speed settings (finding 7)

- Fading ends at 1.5 + 2.0 = 3.5 turns/s. The limit only acts on current that speeds the motor up (`bldc_servo_control.h:984-1000`). Upheld.
- 3.5 / 15 × 6.283 × 0.4 m = 0.59 m/s. **This assumes speeds in motor turns.** If somebody enters 1/15 as `motor_position.rotor_to_output_ratio`, the same 1.5 means output turns, and the fade ends at 3.5 × 6.283 × 0.4 = 8.8 m/s. The settings page must state the unit. Our board program assumes motor turns (`stopboard.c`: it divides the reported position by the ratio).
- The report leaves out `servo.default_velocity_limit` and the per-order `velocity_limit`. These cap the path the drive itself plans, and never above `servo.max_velocity` (`bldc_servo_control.h:310-323`; `docs/reference/configuration.md:64-98`).
- Our library switches that cap off by sending −1 (`openstack/interface/drive.py`, `_encode`; `bldc_servo_control.h:283-287`).
- **So a cheap extra layer exists for slow tests: send a real `velocity_limit`.** It limits a wrong order. It does not stop a drive that runs away, so the board's check is still needed.

### D. Start-up checks (finding 11)

- The student page says a stale *window program* sent all-zero targets 10 times a second. It does not say whether that program opened the motor bus itself or went through a shared driver program.
- If it went through a shared program, an adapter lock and a 1 s listen on the bus would both have found nothing wrong.
- **Correction:** the program that holds the adapter must also accept orders from one source only, and refuse a second one.
- Kaspersky lists three cases: Minnesota, California, Texas. No injury is mentioned. It supports "no motion orders from the network". It says nothing about adapters.
- `TIOCEXCL`: the Linux page says later opens fail with `EBUSY`, except with `CAP_SYS_ADMIN`. It does not mention programs that already have the port open. The report says the same.

### E. Two senders (finding 3)

- `Arm()` handles only number and time, and the target is taken separately (`moteus_controller.cc:617-650`). So a second sender can move the target while the first renews. Upheld.
- The upper figure assumes that both send equally often and that the joint settles exactly midway. Then each target is half the gap away, and 0.20 rad gives the 0.10 rad limit twice in a row.
- If the joint sits nearer to one target, the distances alternate between small and large. The counter returns to 0 at each small one (`past`, `n_track`). A gap over 0.20 rad could then pass this rule.
- **So call 0.20 rad an estimate, not a limit.** Add an uneven case to experiment A: a loaded joint, and gaps up to 0.5 rad. My hand reasoning, not run.
- Chance sum: 65,536 / 10 = 6,554 orders. At 10 a second that is 655 s, or 10.9 minutes. Upheld.

### F. Walking robots (finding 9)

- **MIT's program does not use a start press.** The mode follows the position of radio switches, which stay where they are put. No button is held, so the wider point survives. Only Unitree's guide describes a press.
- **The 15 pushes were on a robot standing still**, not stepping (arXiv 2611.15928v1, section IV, part B, and section VI; the report cites section III). The numbers are right: 15 of 15 with one program, recovery in 14 of 15 with the other. They say nothing about letting go in mid step.
- The same robot has a physical stop button, and losing contact with its small reader board also counts as a stop. The report does not mention this.
- The humanoid-control page says the server stops when the browser link drops during motion. The page also says its runner never steps. So it is **not** an example of a walking robot.

### Smaller points

- **Finding 1:** the maker describes a 7-bit sender number plus one bit that asks for a reply (`docs/protocol/can.md`, "CAN ID"). "8 sender bits" should read "the sender byte". The maker's current page describes no check of the sender either.
- **Finding 2:** upheld. `d pos` starts with no time limit (`board_debug.cc:712`), though an option can set one. `library/patches/whole.md` confirms that the first patch set has no permission in it.
- **Finding 8:** both sources say what is claimed. The contest paper takes its statement from the teams' own reports. The FAA report blames a skipped checklist as well as a display that did not show the waiting order.
- **Finding 10:** according to PubMed, [Haugen 2015](https://doi.org/10.1097/SLA.0000000000000716) gives 19.9 to 11.5% complications in 2 hospitals, and [Urbach 2014](https://doi.org/10.1056/NEJMsa1308261) gives 0.71 to 0.65% deaths, P = 0.13. Complications in the second barely changed: 3.86 to 3.82%.

## Contradiction table

I opened five of the six lines or changes named: `STOPBOARD.md:244`, `BOARDFIRMWARE.md:57`, `safety-B.md:76` and `:84`, `joint-mechanics.md` row 35, and `library/orders/SECOND.md` change 1. Each says what the report claims.

`protocols.md:127` is only an addition: it says a shared number finds a second program, and does not discuss orders without a number.

## Not checked

- The 0.65 m/s foot peak in our stepping simulation: I did not redo it.
- ODrive's newer closed firmware: unverified, as the report's detail page says.
- Pages read through a page reader, not word by word: Unitree, MIT, humanoid-control, Kaspersky, the student project, the Linux page, the maker's current bus page.
