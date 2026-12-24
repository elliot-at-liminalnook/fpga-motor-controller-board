# Review of network.md, modes.md and operator.md

> **Corrected after the citation audit, 2026-12-23.** Where this page differs from [REPORT](REPORT.md) or [SECOND](SECOND.md), those count.

*2026-12-23. An attacker's reading: sources reopened, sums redone by hand. Nothing was built, run or measured. Not a safety assessment. Code paths start at `independent/commercial/`.*

## Verdict

**The main advice survives: one sender, a start button at the robot, a stop that goes to the stop board, and nobody in reach. Five details would mislead a builder and need a correction first.**

1. **The number rule does not cover the maker's text channel** (network, rule 5). The drive also takes `d pos` and `conf set` as text on the same bus. That path never touches the register that carries the number.
2. **"Fits by chance in 0.015% of cases" is the chance per order, not per session** (network, F3). A stray program that sends 10 orders a second would get one accepted about every 11 minutes.
3. **The key bridge can switch the held button off while the robot runs** (modes, held button). The key's *mode* is read only in OFF, but its bridge contact acts at once. Nothing in the proposal notices.
4. **The drone study is mostly about badly named files** (operator, finding 2). At least 37 of its 51 errors are data files in the wrong format or missing. It cannot carry "most mistakes sit at the edges of a run".
5. **The sum for a seven-item list uses the figure for lists of more than ten items** (operator, sum 1). The 2.1% has no source.

We found no invented source and no false quotation in what we reopened. Most numbers are on the page that is cited.

## Claims checked

"Upheld" means we opened the source and it says this. It does not mean the claim was tested.

### network.md

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| F1 | moteus obeys any sender | **Upheld** | `vendor/moteus/fw/moteus.cc:318-341`: mask `0x1fff00ff` leaves out the sender bits. `micro_server.cc:229-247`: the sender is used only for the reply |
| F2 | VESC and open ODrive do the same | **Upheld** | `can_simple.cpp:44-110, 226`; `comm_can.c`, target 255 accepted |
| F3 | An order without permission still moves the target while another program renews | **Upheld** | `0003-reflex.patch` and `0102-permission-latch.patch`: `Arm()` sets only the time and the number. `moteus_controller.cc:617-650`: mode and position are taken on their own |
| F3 | Two targets less than 0.10 rad *apart* go unnoticed, 40 mm. "ours.md gets the same" | **Corrected** | See A below. ours.md, row 5, says 40 mm *from each*, so up to 0.20 rad or 80 mm apart |
| F3 | A foreign counter fits in 0.015% of cases | **Corrected** | See B below |
| Rule 5 | Dropping orders without a number stops "stock tools" | **Refuted as worded** | See C below |
| F4 | A foreign stop does not last on a drive alone, and can undo a latch | **Upheld** | `bldc_servo_control.h:1667-1757`: fault and time-out ignore position orders. "Stopped" is always accepted and the next position order starts the drive |
| F4 | About 10.5 ms, 1.2 mm | **Upheld for one case** | Add 0 to 1 ms, because the start is noticed once a millisecond (`bldc_servo.cc:340-365`). It holds only while the 256-step cool-down still runs. After about 8.5 ms in "stopped" or "fault" the gate driver is off. Restarting it takes over 1 ms plus three more polls (`drv8323.cc:117-165`). Then it is nearer 15 ms: ½ × 56.2 × 0.015² × 0.4 m = 2.5 mm |
| F4 | With the board, the brake closes and stays closed | **Upheld** | `0002-health-wire.patch`, `kHealthy` leaves out stopped and starting. `stopboard.c:17`, 230 µs. Code reading only |
| F5, rule 2 | Our lock alone does not keep the maker's tool out, so use a second account | **Upheld, but a simpler cure was missed** | pySerial skips its lock when `exclusive` is `None`. Linux has a stronger one, see D |
| Change 5 | "The board must first learn to accept answers sent to that number" | **Corrected** | `stopboard.c`, `hear`: answers from the board's *own* drives are taken whatever number they are sent to. Only the power report of a *neighbour* must go to 0. **New trap:** a sender number equal to a drive number makes the board read answers as orders |
| F6 | "Single point of control" | **Upheld** | ISO/DIS 10218-1 preview: definition, and contents lines 5.1.11, 5.2.2, 5.2.5. Draft only |
| F7 | Universal Robots' network stop is refused in local mode | **Upheld** | Dashboard table 5.25: play, stop, pause, power and brake release are all "Only Remote Control". It is a program stop, not the emergency stop |
| F8 | Forced takeover needs a button on the arm | **Upheld** | panda-py, `take_control`. No time is given there |
| F9 | Three vacuums taken over | **Upheld, one detail** | Kaspersky names the X2 for Minnesota and California only. The Texas model is not named |
| F10 | A forgotten program moved a builder's arm | **Upheld** | Project appendix: all-zero targets at 10 a second, real hardware |
| F11 | Unitree, LeRobot and Universal Robots rows | **Upheld** | IEEE Spectrum; CVE-2026-25874 (up to 0.6.1, 9.3); CVE-2020-10265 (9.4); issue 3047 closed 2026-10-07. Spectrum also reports that the maker said most fixes were done. The page should add that |
| F12 | 102 to 144 systems, 12 to 19 likely robots; about 194 later; 38 bait systems | **Upheld** | DeMarinis table II and section VI; Chen, table of scans. In the later paper about 31 of the 194 look like simulations |
| F15 | The board's own commands do not check the sender | **Upheld** | `stopboard.c`, `hear`. `decide.h`: "open brake" counts only in READY, at most 10 s |

### modes.md

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| Sum 1 | 0.25 m/s is 1.5 motor turns/s; 0.16 J against 3.1 J | **Upheld** | Redone |
| Sum 2, F9 | `servo.max_velocity` = 1.5 lets push go on to 3.5 turns/s, 0.59 m/s, and never brakes | **Upheld** | `bldc_servo_control.h:984-1000`; default fade 2.0 in `bldc_servo_structs.h:692`. Our library does send `velocity_limit=-1.0` (`openstack/interface/drive.py:71`) |
| Sum 3 | Lowering `over` also shrinks the bad-reading filter, to 2.7 and 1.35 mrad | **Upheld. The most useful finding of the three files** | `stopboard.c`, `watch`: 3 × and 1.5 × `over` × 1 ms. So row 35 of `library/specs/joint-mechanics.md` (2.3 rad/s) really has this side effect |
| Sum 4 | Our simulated foot peaks at 0.65 m/s | **Upheld** | `studies/stepping/__init__.py`: the path uses 0.6 of 0.959 s, and its curve peaks at 1.875 times the average |
| Key and button | Held button in S1 and S2, bridged by the key in LINE and FREE. The only new hidden fault is a stuck bridge | **Corrected** | See E below |
| F2 | OSHA: at most 250 mm/s, three-position button | **Upheld** | OSHA manual, chapter 4. The wording is about teaching and set-up |
| F5 | IDEC button: 1 A and 0.7 A, 100,000 operations, IP65 | **Upheld** | IDEC HE5B sheet. IP65 needs the rubber cover |
| F6 | Two published walking programs use a start press | **Upheld** | Unitree README and `deploy_real.py`; MIT `rt_rc_interface.cpp`. Two old examples, not a survey. *Later corrected: only Unitree's uses a press; MIT's follows switch positions* |
| F7 | On a 70 kg humanoid the stop was pressed in 15 of 15 trials, 4.68 ± 2.86 s | **Upheld, with a limit** | arXiv 2611.15928, section IV, robot standing. That is one of two balance programs. The other recovered in 14 of 15 without a stop. The 4.68 s includes waiting to see whether the robot recovers, so it is not a reaction time |
| F8 | About a third of protective devices bypassed | **Upheld** | IFA sheet 0395, first page |
| F10 | A held gamepad button can fail towards "go" | **Upheld, two details** | `teleop_twist_joy.cpp` has no timer. A normal release does send one zero order. "Turbo" ignores the held button but is off by default (−1) |
| F13 | Three keys enable; stop needs a restart; practice mode re-enables | **Upheld** | WPILib 2025. The self-restart is described after an "A-Stop", not after the emergency stop |

### operator.md

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| F1 | All six top teams had a major operator error | **Upheld** | Atkeson and others, section 2.1 |
| F1 | MIT skipped a listed step; TRACLabs, KAIST and NimbRo chose wrongly | **Upheld** | Event page. The TRACLabs menu errors cost time. Its two *falls* have other stated causes: a toe drag put down to the operator, and the walking program |
| F1 | About 20 falls, 5 with operator error named | **Corrected, roughly** | We count 6: KAIST, two of IHMC, Tartan, MIT, TRACLabs. Read through a page reader |
| F2 | 31 of 34 missions with errors, 48 of 51 outside the flight | **Numbers upheld, use refuted** | See F below |
| F3 | Hunter 15 of 32, Shadow 5 of 24, Pioneer 68 of 239, Predator 67%; the waiting "engine off" order | **Upheld** | Williams, tables and the Shadow section. The report also blames an unfinished hand-over checklist, so it supports rule 4 as well as rule 5 |
| F4 | 41 deaths, 32 under own power, 24 with maintenance | **Upheld** | Layne 2023, results. The "12" is out of 17 cases where the task was described, not out of 24 |
| F6 | 0.53 s average, 1.42 s at two standard deviations; pauses judged safe | **Upheld** | Helander and Karwan 1987. The robot moved at 14 cm/s |
| F7, sum 1 | 1 in 100 without marks, 3 in 1,000 with | **Upheld as quoted, misapplied** | See G below |
| F7 | Checklists: a large gain in one study, none in a larger one | **Corrected: a trial is missing** | See "Contrary evidence" |
| F11 | Valkyrie: 33 runs, 19 good, 10 falls, 4 stuck | **Upheld** | Table II. The paper also puts 6 of the 14 failures down to wrong force sensor readings. The page leaves that out |
| Card B | A repeated start request starts the robot about 20 ms after the button is let go | **Upheld by reading** | `decide.h`, `sb_branch`: `T_LOOSE` is 40 steps of 0.5 ms. The 100 ms hold comes first |
| Contradictions | `STOPBOARD.md:244` still says releasing the stop button is enough | **Real** | `BOARDFIRMWARE.md:57` has the newer rule |

## The corrections, with reasons

**A. How far apart may two targets be?**
- The board looks once a millisecond and wants two bad looks in a row (`stopboard.c`, `past(&w->n_track, …, 2)`).
- Two equal senders, 1 ms apart, pull the joint to the middle. Each target is then half the gap away.
- So the gap can reach 2 × 0.10 = **0.20 rad, 80 mm at the hand**, before both looks are bad.
- With a slower second sender the limit lies nearer 0.10 rad and depends on timing.
- **Card 1 of network.md expects "0.2 rad: board stops". That is exactly the edge.** Use 0.15 and 0.3 rad as well.
- Hand reasoning from code; friction and gravity left out. Confidence: medium.

**B. The chance of a fitting number.**
- The window is 10 of 65,536 numbers, so each foreign order has a chance of 0.015%, if its counter runs at another rate than ours.
- At 10 orders a second: 65,536 ÷ (10 × 10) = 655 s, about **11 minutes** on average. At 50 a second: 131 s.
- One hit also moves the stored number ahead by up to 10. Our own next orders then look old for up to about 18 ms, close to the 20 ms permission.
- If both send at exactly the same rate, the offset stays fixed and the page's figure holds.
- **Cure to consider:** a session number that must match exactly, beside the counter. It costs bytes in a frame that is nearly full.

**C. The text channel.**
- The drive opens a text channel inside the same bus frames (`moteus.cc:248-264`, `MakeTunnel(1)`). It carries `d pos`, `d stop`, `conf set` and the update command (`board_debug.cc:142, 441, 695, 983`).
- `d pos` hands its order straight to the motor control and **has no time limit by default** (`board_debug.cc:716-731`).
- A number rule placed at register `0x180` never sees it. We searched our patches in `studies/image/patches` and `studies/patchreview/patches` by name and found none that closes it.
- What still helps: with `require_lease` on, no current flows without a renewed permission. But the main program renews it, as in F3. `conf set` could change that setting.
- The board counts such a frame as unreadable and does not stop for it.
- **Proposal:** while the drive runs, refuse everything on the text channel except reading. Add `d pos` and `conf set` to card 1.
- Code reading. Confidence: high for the path, medium for the effect.

**D. A lock that the maker's tool cannot ignore.**
- Linux's `TIOCEXCL` marks a serial port as taken. Later opens fail, except for a process with administrator rights ([man page](https://man7.org/linux/man-pages/man2/TIOCEXCL.2const.html)).
- It needs one call and no second account. It does not remove a program that already had the port open. Rule 3 is for that one.
- Add it to card 2. If it works, rule 2 becomes a spare. It does nothing for Linux CAN sockets.

**E. The key and the held button.**
- [stop-button.md](../../followup/stop-button.md) stores the key's choice in OFF and never changes it while running.
- The proposed bridge is a plain contact across the held button. Turning the key from HANG to LINE closes it at once.
- **The board then still believes HANG, but letting go no longer stops anything.**
- Item 9 of the page's own list demands that turning the key must stop the robot. No part of the proposal does that.
- **Proposal:** the board compares the key with the stored choice all the time, and a difference is a stop. Or the bridge is driven by the stored choice, not by the key. Card D should start with this case.

**F. The drone study.**
- The paper lists 27 missions whose data came in the wrong format and 10 without a requested file. At one error each that is 37 of 51, or 73%.
- "Before or after the flight" therefore mostly means office work after landing.
- The page mentions wrongly filed data, but not that it is most of the count.
- Its fourth bullet, "edges of a run", then rests on factory deaths during maintenance and single accident stories. That is still fair support for rule 10, and weak support for rule 3.

**G. The list sum.**
- The figure of 0.01 belongs to long lists, **more than 10 items**, without tick marks. A thesis that prints the table entry shows this condition ([table 4, entry 7-4](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1415989024&disposition=inline)). NASA CR-177549 leaves it out.
- So 11% for our 12 items without marks is a fair use. The 6.8% and 2.1% for 7 items are not.
- The entries for short lists: **unverified**. The original handbook could not be opened.
- The advice does not change: the machine must refuse, not only remind. Drop "1 start in 48" and the "2 and 0 in 20" of card C.

## Do the three files agree?

| Point | Files | What to settle |
|---|---|---|
| "One red button, one meaning" | operator rule 1; modes table | In HANG the same button locks at once, in LINE it means "foot down first". That is two meanings. Say so on the screen and in the list |
| "Count about four seconds" | operator, "What to do at a stop"; modes | True for LINE and FREE only. In HANG, motion after 0.1 s is a fault |
| Restart after a held-button release | modes; operator rule 5 | Both want the start button again. The modes page's fallback, "return to READY", breaks the three-act start. Do not adopt it without a new decision |
| Stop always accepted | network rule 4 and change 2 | They fit together: a stop without a number must stop, but must not clear the number. Without a board, a crashed program that restarts with a new random number is then locked out until the drive is reset. [SECOND](../../orders/SECOND.md) already warned of this |

## Contrary evidence the pages missed

- **A randomised trial favours checklists.** According to PubMed, complications fell from 19.9 to 11.5% in two Norwegian hospitals. Deaths did not fall clearly overall ([Haugen 2015](https://doi.org/10.1097/SLA.0000000000000716)). The Ontario result ([Urbach 2014](https://doi.org/10.1056/NEJMsa1308261)) and the first study ([Haynes 2009](https://doi.org/10.1056/NEJMsa0810119)) are quoted correctly. The fair reading is "it depends on how the list is used", not "weak".
- **Some legged robots do stop when a sign of life ends.** An open program for a small Berkeley humanoid triggers its emergency stop if the browser closes or the radio link drops. A stop on lost gamepad signal is prepared there but off by default ([readme](https://github.com/topolski852/humanoid-control), page reader). It is software, not a wire, so the modes claim stands. It is not evidence for a held button.
- **How a random stop ends on a humanoid has been studied.** The library already has two such papers (`library/fall/falling.md`, arXiv 2609.02358 and 2603.22703). The modes page should cite them beside "nobody has shown that to be harmless".

We searched for a published reason for 250 mm/s and for a table of short-list errors. We found neither.

## What to change first

1. Close or restrict the text channel while the drive runs, and test it (C).
2. Make a key that differs from the stored choice a stop (E).
3. Reword the 0.015% and the 0.10 rad (A, B).
4. Try `TIOCEXCL` before setting up a second account (D).
5. Correct operator.md: finding 2, sum 1, and the missing trial (F, G).

## What we did not check

- **Not reopened:** EU regulation and directive, ABB and Universal Robots mode pages, SPARC and FIRST manuals, Spot guide, LeRobot calibration page, integrator pages for Go2 and H1, G1 manual, NVIDIA and PX4 guides, Collins, Guinter, Guo, Sanderson, Etherton 1989, the CISA and CVE-2025-2894 pages, Deng, ROS 2, `twist_mux`, `ros2_control` and Unitree library sources, TurtleBot 4.
- **Read only through a page reader:** DARPA event page, Kaspersky, IEEE Spectrum, CVE records, LeRobot issue, Universal Robots pages, MIT and Unitree programs, ROS joystick node, OSHA, the Korean study (369 cases, 46% and 43%, agree).
- **Not run:** anything. Every statement about our drive, patch and board is code reading.
- **Not judged:** whether the rules are enough for a person near the robot. They are not meant to be.
