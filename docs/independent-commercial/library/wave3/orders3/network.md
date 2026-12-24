# Who may move the robot, over a network or bus

> **Corrected after the citation audit, 2026-12-23.** Where this page differs from [REPORT](REPORT.md) or [SECOND](SECOND.md), those count.

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Not a safety assessment. Code paths start at `independent/commercial/`.*

## The answer

**On a CAN bus and in ROS, whoever can reach the wire can move the robot. The cheapest cure is one sender, not encryption.** ROS (Robot Operating System) is the most common open robot software.

1. **The drives we would buy have no idea who is talking.** moteus, VESC and the open ODrive firmware obey any well-formed order. For moteus the sender's number is only a return address (F1, F2).
2. **Our planned protections do not close this.** The permission patch proves that *somebody* sends. It does not prove that the order came from the same program (F3).
3. **On a joint without our stop board, a stop order from a second program is not a stop.** The main program's next order starts the motor again about 13 to 16 ms later at our 20 kHz setting. That stop can also clear a fault that was holding the drive off. With the board and our health wire, the brake closes and stays closed (F4).
4. **Small industrial arms use one idea: a single place that may start motion.** Taking that place over needs a switch or button at the robot (F6 to F8).
5. **Robots really have been moved by the wrong sender.** The published cases are household robots driven by strangers, and a forgotten program on the builder's own computer (F9 to F12). We found no published injury caused by a network command.

**For one owner, the forgotten program is the likelier fault. The open network is the worse one.** This ranking is our judgement; nobody has published rates.

**Words**
- **Bus:** the two-wire CAN FD cable that all drives of a limb share.
- **Sender:** any program or device that puts orders on it.
- **DDS:** the message system under ROS 2. Programs on one network find each other by themselves.
- **Domain number:** a ROS 2 setting. Only programs with the same number hear each other.
- **Latched:** stays stopped until somebody deliberately ends it.

## The smallest rule set

Each rule names the fault it is for. Rules 1 to 5 are for the first joint. Rules 6 to 8 matter once the robot has a network.

| # | Rule | Stops | Cost |
|---:|---|---|---|
| 1 | **One program owns the bus.** It takes a lock at start and refuses to run if the lock is taken. Everything else asks it | Forgotten program, second terminal | A few lines (estimate) |
| 2 | **The adapter belongs to a separate user account** on the robot computer. The maker's tools then need a deliberate step | The maker's tool started by habit while the robot runs | One system rule |
| 3 | **Before the start, listen to the bus for 1 s.** Any order on it means: do not start | A sender on another computer or a second adapter | 1 s per start |
| 4 | **A stop goes to the stop board, not only to the drive.** Anybody may stop. Only the button at the robot allows a start | F4 | Already in the board program |
| 5 | **Drive and board take orders with the next number only.** An order *without* a number is dropped as well | Two senders in turn, stock tools | Small addition to a planned change |
| 6 | **The robot computer accepts no motion orders from outside.** Motion software listens on the computer itself only (`localhost`). Remote work goes through an encrypted login (SSH) | House guests, infected devices, other robots | Settings |
| 7 | **No open port to the internet, no maker's cloud, no radio left in set-up mode** | F9, F11 | Settings |
| 8 | **Simulator and robot never share a default.** Different domain number, and the simulator stays on `localhost` | A test program that finds the real robot | One setting |

**What we would not build now**
- **Signed orders on the CAN bus.** The bus is inside the robot. Whoever clips onto it can also cut the wires. Today's order uses 52 of 64 bytes, and the planned additions already need more than the 12 left ([REPORT](../../orders/REPORT.md), finding 5). This changes if the bus ever leaves the robot or gets a radio bridge.
- **ROS 2's security layer (SROS2) as the only wall.** It has had published holes (F13), and it does not stop a forgotten program of ours that holds valid keys.

**What these rules cannot do.** They do not catch a wrong plan from the right program. They do not help if the robot computer itself is taken over: then the intruder *is* the one sender. Only the wired stop button, the board's own limits and distance are left.

## What it would change in our design

1. **Extend the planned number rule in the drive.** [SECOND](../../orders/SECOND.md), change 1, drops an order with an *old* number. It does not say what happens to an order with *no* number. Such an order must be dropped too while the drive runs. Affects `topics/PATCHREVIEW.md`.
2. **Do not let any sender restart the count unseen.** The same change says that a stop order clears the stored number and the next order sets it. So after any stop, the first sender to speak owns the drive. Propose: only a stop *with* a valid number clears it, or the board must have gone through its start procedure. Affects `topics/PATCHREVIEW.md`, `topics/BOARDFIRMWARE.md`.
3. **Write "stop goes to the board" into the instructions.** The board's stop is latched and needs a person. The drive's own is not. On the bench, before the board exists, the only real stop is the supply switch. Affects `topics/BOARDFIRMWARE.md`, `topics/BENCHDAY.md`.
4. **Lock the adapter in our own path to the hardware.** `openstack/path/live.py` checks that the stage is allowed, but not that it is alone.
5. **Give our program a sender number other than 0.** The maker's library also uses 0. Two senders with the same number cannot be told apart in a recording, and their frames can collide (F5). The board must first learn to accept answers sent to that number ([protocols](../../orders/protocols.md), "If the drive must stay stock").

## Findings

**F1. moteus obeys any sender on its bus.**
- Value: the receive filter compares the drive number and the bus prefix with mask `0x1fff00ff`. The 8 sender bits are left out. The sender field is used only to address the reply. The maker's text calls it an arbitrary number.
- Source: `vendor/moteus/fw/moteus.cc:318-348`; `vendor/mjlib/mjlib/multiplex/micro_server.cc:229-247`; `vendor/moteus/docs/protocol/can.md`, "CAN ID".
- Type: code reading. Confidence: high; the filter is explicit. Not run.
- Affects: `RECOMMENDATION.md`, `topics/PATCHREVIEW.md`.
- Also: the prefix keeps two robots on one cable apart by mistake-proofing. It is not a secret.

**F2. VESC and the open ODrive firmware do the same.**
- Value: both look only at the target number and the kind of command. ODrive (open 0.5.x source) also takes a new operating state and a new drive number this way. VESC accepts commands for number 255 as "everybody".
- Source: `vendor/ODrive/Firmware/communication/can/can_simple.cpp:44-110, 226`; `vendor/bldc/comm/comm_can.c:1610-1650`.
- Type: code reading. Confidence: high for these copies. ODrive's newer closed firmware: unverified.
- Affects: `CONTROLLERS.md`. **So a change of drive does not solve this.**

**F3. A second sender can ride on the first one's permission.**
- Value: in our patch the permission (register `0x180`) and the target angle are separate fields. `Arm()` sets only the time. An order with an angle and no permission therefore still changes the target, as long as the main program keeps renewing.
- Source: `studies/image/patches/0003-reflex.patch`, `case 0x180`; `studies/patchreview/patches/0102-permission-latch.patch`, `Arm`; `vendor/moteus/fw/moteus_controller.cc:617-650, 702-705`.
- Type: code reading. Confidence: high for the logic; not run.
- Size: two targets less than about 0.10 rad apart are not noticed, up to 0.20 rad or more depending on timing ([SECOND](SECOND.md)). 0.10 rad × 0.4 m = **40 mm** at the hand. [ours.md](../../orders/ours.md), row 5, gets the same.
- Affects: `topics/PATCHREVIEW.md`, `topics/WATCHMORE.md`.
- With the *proposed* number rule (newer by 1 to 10), an unrelated counter fits by chance in 10 of 65,536 cases, 0.015%. Two programs that both start counting at 0 fit far more often. So start from a random number.

**F4. On a drive alone, a stop order from a second program does not last, and can undo a latch.**
- Value: from "stopped", the next position order starts the drive again. From "fault" or "timed out", position orders are ignored, but a stop order leads back to "stopped". So a second program's stop removes the latch, and the main program's next order runs the motor.
- By hand: a current check of 256 control steps, 12.8 ms at our 20,000 steps a second, plus up to 2 ms until the next order and 1 ms for the poll: 13 to 16 ms. A loaded arm at rest falls ½ × (17.3 N·m ÷ 0.308 kg·m²) × (0.0158 s)² = 7.0 mrad, **2.8 mm** at the hand, friction left out. If the gate driver was already off: up to about 21 ms and 5 mm. Then it goes on.
- **With our stop board it is different.** The health wire is silent in "stopped" and during the check. The board closes the brake after 0.23 ms of silence and keeps it closed. So there a foreign stop does stop the joint. The other side of it: one frame from anybody brakes one joint, which a stepping robot may not survive ([ROBOTSTOP](../../../topics/ROBOTSTOP.md)).
- Source: `vendor/moteus/fw/bldc_servo_control.h:1667-1755`; `bldc_servo.cc:57, 340-365, 1086-1097`; `drv8323.cc:117-165`; `joint/outside/data.py:34`; `studies/faultwire/patches/0002-health-wire.patch`, `kHealthy`; `stopboard.c:17`, `lapse_us`; inertia from [REPORT](../../orders/REPORT.md), finding 6.
- Type: code reading, hand sum. Confidence: high for the state changes, medium for the times. Not run.
- The supply comes back only after a person has held the start button (`studies/boardfirmware/fw/decide.h`, `sb_branch`).
- Affects: `topics/BOARDFIRMWARE.md`, `topics/BENCHDAY.md`.

**F5. Neither Linux nor the maker's library keeps a second program out.**
- Value: Linux's CAN sockets are made for several programs at once, and nothing in the documentation tells a receiver which program sent. For the USB adapter, the library passes `exclusive=None`, so it does not ask for sole use. Its default sender number is 0.
- Source: [Linux kernel, SocketCAN](https://docs.kernel.org/networking/can.html); `vendor/moteus/lib/python/moteus/posix_aioserial.py:29-44`, `fdcanusb_device.py:188`, `moteus.py:283`; [pySerial API, `exclusive`](https://pyserial.readthedocs.io/en/latest/pyserial_api.html).
- Type: documentation, code reading. Confidence: high.
- pySerial's lock works only between programs that both ask for it. With `None` the code skips the lock ([source, `_reconfigure_port`](https://raw.githubusercontent.com/pyserial/pyserial/master/serial/serialposix.py)). So our lock alone does not keep the maker's tool out. That is why rule 2 exists.
- Two devices that send the same CAN number with different contents at the same moment cause a bus error; too many errors take a device off the bus ([ROAD dataset paper, section on CAN](https://ar5iv.labs.arxiv.org/html/2012.14600), a paper on car networks). Confidence for our bus: medium.
- Affects: `openstack/path/live.py`, `topics/FIRSTJOINT.md`.

**F6. The industrial word is "single point of control".**
- Value: motion can be started from one source only, and no other source can override it.
- Source: [ISO/DIS 10218-1:2020, public preview, definition 3.28 and contents 5.1.11, 5.2.2, 5.2.5](https://cdn.standards.iteh.ai/samples/73933/51ea7a500a384be4bab63272fba6e8be/ISO-DIS-10218-1.pdf), which takes it from ISO 8373.
- Type: draft standard. Confidence: high for the definition; the clause text and the final 2025 wording were not readable, so unverified.
- Affects: `RECOMMENDATION.md`.

**F7. Universal Robots switches between local and remote at the robot.**
- Value: in local mode the arm refuses program text on ports 30001 to 30003. Starting, power on, brake release and unlocking are marked "only remote control". In remote mode the hand panel cannot start motion. PolyScope X ships with network services off.
- Source: [ports article](https://www.universal-robots.com/articles/ur/interface-communication/remote-control-via-tcpip/); [Dashboard commands, 5.25](https://www.universal-robots.com/manuals/EN/HTML/SW5_25/Content/prod-dashboard/Dashboard_table.htm); [maker's ROS 2 driver, operation modes](https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_ROS2_Driver/main/ur_robot_driver/doc/operation_modes.rst); [security page, 10.15](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-usr-man/complianceG5/H_g5_sections/security_en.htm).
- Type: maker's specification. Confidence: high.
- **Evidence against copying it blindly:** the network "stop" is on the same "only remote control" list. In local mode it is refused. In our robot a stop must always be accepted.
- Affects: `topics/BOARDFIRMWARE.md`.

**F8. Franka lets one user hold control, and a forced takeover needs a hand on the robot.**
- Value: the user in control holds a token. Someone without it can take over by force only by pressing a button on the arm within a time limit. While the research interface is active, the normal operating page cannot be used.
- Source: [panda-py documentation, `Desk`](http://www.hyperturing.de/panda-py/panda_py.html), an outside library; [Franka overview](https://frankarobotics.github.io/docs/overview.html) for the second part.
- Type: documentation of an outside library; maker's documentation. Confidence: medium for the button: the maker's own manual was too large to open here.
- Unitree's open library has a similar "lease": a program applies with computer, name and process number, and renews at 30% of the term ([source](https://raw.githubusercontent.com/unitreerobotics/unitree_sdk2_python/master/unitree_sdk2py/rpc/lease_client.py)). Which services enforce it was not found.
- Affects: rules 1 and 4 here.

**F9. Strangers have moved robots in people's homes.**
- Value: at least three Ecovacs vacuums in Minnesota, California and Texas were taken over by unknown hackers, reported in 2024. One chased a dog. The PIN was checked in the phone app, not in the robot. Researchers reached such robots by Bluetooth from up to 50 m.
- Source: [Kaspersky, January 2025](https://www.kaspersky.com/blog/ecovacs-robot-vacuums-hacked-in-real-life/52837/), reporting owners' accounts and the researchers' talk.
- Type: news report of user accounts. Confidence: medium; the original broadcast report was not opened.
- Lesson: **check at the robot, never in the remote control's program.**
- Affects: rule 6.

**F10. A forgotten program moved a builder's own arm.**
- Value: an old window was still running and sent all-zero targets 10 times a second. The arm went to its goal, back to zero, and out again. The cure was to kill old programs before each start.
- Source: [student project, appendix, defect 2, cause A](https://cheer-up-dimbo.github.io/IS431/pages/appendix-system-troubleshooting.html). Already in [protocols](../../orders/protocols.md), F12; reopened here.
- Type: user report, one case. Confidence: medium.
- Affects: rules 1, 3 and 5.

**F11. Robots sold to builders have shipped with open doors.**

| Robot or software | What was open | Source | Type, confidence |
|---|---|---|---|
| Unitree Go2, B2, G1, H1 | Bluetooth set-up with one key for all robots gave full control of the robot's computer; an infected robot could infect others in range. Published 20 September 2025 | [IEEE Spectrum](https://spectrum.ieee.org/unitree-robot-exploit) | news report with the finders, high |
| Unitree Go1 | An undocumented remote-access tunnel started at power-up. CVE-2025-2894 | [CVE author's page](https://takeonme.org/cves/cve-2025-2894) | finder's report, high |
| Universal Robots CB2, CB3, e-Series | Port 29999 took start, stop and safety-reset commands with no login. CVE-2020-10265, 9.4 of 10 | [CVE record](https://cveawg.mitre.org/api/cve/CVE-2020-10265) | public record, high. Later versions add local mode, F7 |
| Universal Robots CB3.1, 3.4.5 | Ports 30001 to 30003 ran any program text. CVE-2018-10635, 9.8 of 10 | [CISA advisory](https://www.cisa.gov/ics/advisories/ICSA-18-191-01) | public record, high |
| LeRobot up to 0.6.1 | The link between model computer and arm computer ran code from anyone who could reach it. CVE-2026-25874, 9.3 of 10 | [CVE record](https://cveawg.mitre.org/api/cve/CVE-2026-25874), [issue 3047](https://github.com/huggingface/lerobot/issues/3047) | public record, high |

- The LeRobot row matters most to us, because small open arms use it. The maintainers closed the issue on 2026-10-07 because that part is being removed. The version that contains the change: unverified. Its examples use the computer's own address, `127.0.0.1`, which is the safe setting ([guide](https://huggingface.co/docs/lerobot/main/en/async)).
- Affects: `topics/ROBOTS.md`; rules 6 and 7.

**F12. Robots are found on the open internet by accident.**
- Value: three scans in December 2017 and January 2018 each found 102 to 144 ROS systems, 12 to 19 of them likely real robots. In late 2023 it was about 194 per scan.
- Source: [DeMarinis et al. 2018, table II and section VI](https://arxiv.org/pdf/1808.03322); [Chen et al. 2024](https://par.nsf.gov//servlets/purl/10519158).
- Type: measured, by classifying names; the 2018 authors call their classes approximate. Confidence: high for the counts, medium for "real robot".
- **The authors found their own robot.** A forwarded port was forgotten after a project and stayed open for months. From outside they could set joint angles and change control gains.
- **Evidence against alarm:** 38 bait systems saw no malicious scan aimed at ROS (2024 paper).
- Affects: rule 7.

**F13. ROS 2 is open to the whole local network by default.**
- Value: the discovery range is `SUBNET` and the domain number is 0 unless changed. `LOCALHOST` limits it to one computer. The TurtleBot 4 manual warns that two robots as delivered will mix their messages.
- Source: [ROS 2 discovery](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Advanced/Improved-Dynamic-Discovery.rst), [domain numbers](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Concepts/Intermediate/About-Domain-ID.rst), [TurtleBot 4](https://turtlebot.github.io/turtlebot4-user-manual/tutorials/multiple_robots.html).
- Type: maker's documentation. Confidence: high. The discovery setting has no effect with the Zenoh message system.
- A domain number is a label, not a lock.
- SROS2, the security layer, had four published weaknesses, including a way round its access control ([Deng et al. 2022, introduction](https://tianweiz07.github.io/Papers/22-ccs-2.pdf)). Whether all are repaired today: unverified.
- Affects: `openstack/`, if it is ever joined to ROS.

**F14. Open software already has the two patterns we need.**
- **One owner per joint:** `ros2_control` refuses a second controller for a joint command that is already claimed ([source, `claim_command_interface`](https://raw.githubusercontent.com/ros-controls/ros2_control/master/hardware_interface/src/resource_manager.cpp)). This works inside one program only. It does not see another sender on the CAN bus.
- **Ranked sources with time limits:** `twist_mux` passes on one source. Its example gives the joystick rank 100, navigation 10, each with 0.5 s ([example settings](https://raw.githubusercontent.com/ros-teleop/twist_mux/rolling/config/twist_mux_topics.yaml)).
- **Switch the built-in controller off first:** Unitree's low-level example repeats "release mode" until no built-in motion program is left ([source](https://raw.githubusercontent.com/unitreerobotics/unitree_sdk2_python/master/example/g1/low_level/g1_low_level_example.py)).
- **Separate the simulator:** Unitree's simulator uses domain 1 on `lo`, the real robot domain 0 on the cable ([readme](https://raw.githubusercontent.com/unitreerobotics/unitree_mujoco/main/readme.md)).
- Type: code reading and documentation. Confidence: high. Affects: rules 1 and 8.

**F15. Our board's own commands do not check the sender either.**
- Value: "start", "open brake" and "stop" are accepted from any sender number, if the word and its inverse agree.
- What limits it: the supply comes on only after a person has used the start button. A foreign "open brake" works only while a drive is awake with its brake closed, at most 10 s.
- Source: `studies/boardfirmware/fw/stopboard.c:69-77`; `decide.h`, `S_READY` and `sb_branch`.
- Type: code reading. Confidence: high. **The button is the right design. Keep it.**
- Affects: `topics/BOARDFIRMWARE.md`.

## Contradictions with our pages

| File, line | Says | Source says |
|---|---|---|
| `library/orders/SECOND.md`, change 1 | "A stop order clears the stored number; the next order sets it" | True for a restart, but it also gives the drive to whoever speaks first (F3, F4) |
| `library/orders/protocols.md:127` | A shared running number finds two programs | Only if orders without a number are refused too, and the counters do not both start at 0 (F3). [ours.md](../../orders/ours.md), row 12, already warns of orders without a number |
| `topics/BOARDFIRMWARE.md:57` | A start needs the button **and** the robot computer | The second half is "any sender on the bus" (F15). The button carries the protection |

We found no contradiction in `topics/ROBOTSTOP.md`. Its rule "the other joints keep balancing" does need one trusted sender after a fault, so a second program matters most just then.

## What remains unknown

- **How often a wrong sender moves a robot.** We searched for lab reports of shared ROS networks, second publishers, simulators that moved a real arm, and injuries from remote starts. We found warnings and one student report, but no counts and no injury report. Our searches were short.
- Whether Franka's own manual describes the button as the outside library does.
- What ISO 10218-1:2025 requires in its clauses on single point of control and cybersecurity.
- Whether a user account can also be kept away from a Linux CAN socket (rule 2 is written for the USB serial adapter).
- What a phone or gamepad link should look like. That belongs to the operator page.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Second sender on the virtual joint | 2. Does the lock hold? | 3. Listen before start |
|---|---|---|---|
| **Question** | Does the arm follow a stock order without a number while the main program renews? | Can the maker's tool open the adapter while our program holds it? | Does 1 s of listening find a second sender? |
| **Why** | F3 and F4 are read, not run | Rule 1 may be worth nothing without rule 2 | Rule 3 is the only one that sees another computer |
| **Method** | In the whole-joint emulator, with and without the board, add a sender with a target 0.05 and 0.2 rad away, then one that sends only "stop". Repeat with the extended number rule | Use a pretend serial port. Open it with sole use asked for, then open it the maker's way. Repeat under a second user account | Replay a bus with a sender at 10, 50 and 500 orders a second |
| **By hand** | 0.05 rad: unnoticed, up to 20 mm. 0.2 rad: board stops. "Stop" on a joint without the board: about 2 to 3 mm of sag, then on. With the board: brake closed. With the new number rule: foreign targets have no effect | Second open succeeds with the lock alone, fails with the account | Even 10 a second gives about 10 frames in 1 s: always found |
| **Would change our minds** | Drive ignores the foreign order today, or a foreign stop holds on a drive alone | The lock alone keeps the tool out: drop rule 2 | A healthy bus is not silent before a start |
| **Load** | heavy | light | light |
| **Priority** | 1 | 1 | 2 |

## Sources opened

Web pages were read through a converter that answers questions about the text, so wording may be lost. PDFs marked * were read as text directly.

| Source | What was read |
|---|---|
| Our files: `moteus.cc`, `micro_server.cc`, `bldc_servo_control.h`, `moteus_controller.cc`, `posix_aioserial.py`, `can_simple.cpp`, `comm_can.c`, `stopboard.c`, `decide.h`, patches 0003 and 0102, `path/live.py` | The functions named above |
| Our pages: ROBOTSTOP, BOARDFIRMWARE (start section), `library/orders/` SECOND, REPORT, protocols, ours; `library/upkeep/SECOND.md` | For overlap and contradictions |
| [DeMarinis 2018](https://arxiv.org/pdf/1808.03322)* | Sections II to VIII |
| [Chen 2024](https://par.nsf.gov//servlets/purl/10519158)* | Extracts: counts, bait systems |
| [ISO/DIS 10218-1 preview](https://cdn.standards.iteh.ai/samples/73933/51ea7a500a384be4bab63272fba6e8be/ISO-DIS-10218-1.pdf)* | Contents, definitions 3.27 to 3.30 |
| [Deng 2022](https://tianweiz07.github.io/Papers/22-ccs-2.pdf)* | Extracts of the first three pages |
| [ROAD dataset paper](https://ar5iv.labs.arxiv.org/html/2012.14600) | Parts on CAN errors and injected frames |
| Universal Robots: ports article, [secure set-up](https://www.universal-robots.com/articles/ur/cybersecurity/secure-setup-of-ur-cobots/), [Dashboard article](https://www.universal-robots.com/articles/ur/dashboard-server-e-series-port-29999/), command table, security page, ROS 2 driver pages | Modes, ports, services |
| CVE records 2020-10265 and 2026-25874; CISA ICSA-18-191-01; CVE-2025-2894 page | Description, versions, scores |
| LeRobot issue 3047, [pull request 3048](https://api.github.com/repos/huggingface/lerobot/pulls/3048) (closed, not merged), async guide | State, examples |
| ROS 2 documentation source (two pages), TurtleBot 4 manual, `twist_mux` settings, `ros2_control` source | Defaults and claiming |
| Unitree: lease client, G1 example, simulator readme; IEEE Spectrum; Kaspersky; panda-py; Franka overview; student appendix; kernel CAN page; pySerial page and source | As cited |

**Could not be opened**
- Franka's operating and product manuals: file too large or not found.
- The Universal Robots software handbook: too large.
- The ROS question archive: refuses automated readers. A search result there describes a leftover joystick program that disturbed a mobile robot. Not used as evidence.
- The final text of ISO 10218-1:2025: sold only.

**Opened, not used as a case:** a [report of February 2026](https://www.malwarebytes.com/blog/news/2026/02/hobby-coder-accidentally-creates-vacuum-robot-army). One owner's access key opened data of about 7,000 DJI vacuums. The report does not say whether he could have moved them.
