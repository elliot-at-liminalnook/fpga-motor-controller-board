# Keep the 20 ms permission. A gentler stop needs a changed board first

Written 2026-12-23, corrected the same day after [a review](permission-time-REVIEW.md). Reading and hand sums only. Joint numbers are our simulation or estimates; nothing was built or measured.

## The answer

- **Use 20 ms.** No published lateness we found would end it by itself, even on a badly set up computer. The worst was 13.4 ms.
- **50 ms buys little and costs much.** It adds 30 ms of blind motion: 56 mm at the hand at 4.69 rad/s, 75 mm at 6.25 rad/s.
- **Repair the computer, not the number.** Set real-time priority first: it is only a setting. Then add a real-time kernel.
- **Nobody has shown that 20 ms is quiet for 500 hours.** The published tests we could read last seconds to minutes for each run. This is the main doubt.
- **Two robot makers and one research driver use about 20 ms** (findings 5 to 7). At least one of them then slows the robot down. Our drive lets go instead.

**When to change the number.** Record the gaps between orders *as the drive receives them*, during 100 hours of real work.

| Longest gap | Do |
|---|---|
| Up to 10 ms | Keep 20 ms. The factor of 2 is our judgement |
| Over 10 ms | Repair the computer or the bus adapter first |
| Still over 10 ms after repair | Consider twice the longest gap, but only once a controlled stop has passed card 2. Never simply 50 ms |

**Do not split the time into 20 ms and 60 ms yet.** An earlier version of this page advised that. It does not work with our present stop board, which resets the drive about 3 ms after the gentle stop begins. See "The split" below.

## Words

- **Permission:** the time limit in each order. When it runs out, the drive lets go and needs a deliberate restart.
- **Maker's time limit:** a separate limit in the bought drive. When it ends, the drive does what `servo.timeout_mode` says.
- **Health wire:** a wire on which the healthy drive sends pulses. When they stop, the board closes the brake.
- **Extra torque:** the torque the robot computer sends with each order to carry the arm's weight ("feedforward").
- **Gap:** the time between two orders arriving at the drive. Orders are due every 2 ms.
- **Real-time priority:** the setting that marks a program as urgent.
- **Real-time kernel (PREEMPT_RT):** a Linux version that lets urgent programs interrupt almost everything.

## Hand sums

### 1. How late may one order be?

20 ms − 2 ms period = **18 ms**. With 50 ms: 48 ms.

### 2. Extra travel for each extra millisecond

While it waits, the drive goes on at the last ordered speed. Travel = speed × time × 0.4 m.

| Moment | Each ms | 20 → 50 ms |
|---|---:|---:|
| Holding still | 0 mm | 0 mm |
| 2.5 rad/s, average of 1 rad in 0.4 s | 1.0 mm | 30 mm |
| 4.69 rad/s, top speed of that move | 1.9 mm | 56 mm |
| 6.25 rad/s, fastest case used in our order study | 2.5 mm | 75 mm |

### 3. Whole distance when the computer goes silent

| Case | 20 ms, our simulation | 50 ms, simulation plus the sum above |
|---|---:|---:|
| 4.69 rad/s, hand moves (low / middle / high) | 115 / 131 / 148 mm | 171 / 187 / 204 mm |
| About 6 rad/s, beyond a healthy stop (middle / worst) | 82 / 99 mm | 157 / 174 mm |

### 4. False stops in 500 hours

- 500 h = 1,800,000 s. At 500 orders a second that is **900 million orders**.
- One late computer stops all 24 joints together. So count it once for each robot, not for each joint.
- Our suggested target is 1 false stop for each robot in 500 h, all causes. Give lateness a tenth: 0.1 in 500 h, or one in 9 billion orders.

**What a clean test proves.** Zero events in a time T still allows about 3 / T.

| Clean test | Still possible in 500 h |
|---|---:|
| 40 s, the length of one published run | 135,000 |
| 5 minutes | 18,000 |
| 8 h | 188 |
| 100 h | 15 |
| 1,500 h | 1 |

**We give no estimate of the real rate.** Without real-time priority it is unknown. Extending the published tests by a straight line gave anything from 0.004 to 1,000 stops for four similar set-ups, so that method says nothing.

**Single lost messages do not matter.** Nine lost in a row make a 20 ms gap. At 1 % random loss: 0.01⁹ × 900 million = about 10⁻⁹ in 500 h. This holds only if losses are independent. Real losses can come in bursts, and card 1 must look for them.

## The split: why it fails today

**The idea.** At 20 ms the maker's time limit ends and the drive slows down by itself. At 60 ms our permission ends as the last resort. Today the order is reversed: permission 20 ms, maker's limit 50 ms. So the arm is dropped before the gentle stop can start.

**What our board would do**

| After the last order | Event | Source |
|---|---|---|
| 20 ms | The drive enters mode 11, "position timeout", and starts to slow down | moteus `fw/bldc_servo_structs.h:124` |
| about 20.2 ms | The health wire counts as quiet. The board orders the brake closed | health wire patch, `kHealthy`; limit 0.23 ms, STOPBOARD |
| **about 23.2 to 23.7 ms** | **The board resets the drive. All torque goes** | `studies/boardfirmware/fw/decide.h`, `T_ASK`: more than 6 steps of 0.5 ms |
| about 52 ms | The slowest brake grips | 31.9 ms, joint model |

- **Only the answer "mode 10, no fault" stops that reset.** Mode 11 counts as "stopped" (`stopboard.c:203`). No answer at all has the same result.
- With a silent robot computer there is normally no answer, because nobody asks the drive.
- The simulated board has the same rule: `studies/stopspec/walk.py:96-98` and `joint/outside/boards.py`, `bus`.
- Type: code reading. Confidence: high for each rule, medium for the whole chain, which nobody has run.

**What is left of the gain: under 2 mm, by hand**

- The drive also drops the extra torque at 20 ms (next section). So its torque starts near zero and the arm at first falls as if let go.
- Damping then builds torque. Damping is 1.4 × √(400 × 0.308) = 15.5 N.m.s/rad.
- After 3.7 ms the arm is about 0.53 rad/s off the drive's plan, 0.27 on average. Torque: 0.27 × 15.5 = 4.2 N.m.
- Speed saved: 4.2 / 0.308 × 0.0037 s = 0.05 rad/s.
- Distance saved before the brake grips: 0.05 × 0.028 s × 0.4 m = 0.6 mm.
- Braking travel saved: about 1 mm, from 8 rad/s at 139 rad/s² of brake slowing. (4 N.m × 15 − 17.28) / 0.308 = 139.
- **So expect today's 131 and 82 mm.** The 100 and 46 mm in the earlier version are withdrawn.

### The gentle stop is weaker than a planned stop

- After the time-out, moteus passes **zero extra torque** (`fw/bldc_servo_control.h:1600-1602`). In a planned stop the robot computer still sends it.
- So the 65 mm of our simulated planned stop is not a fair stand-in.
- **Holding still:** 17.28 N.m / 400 N.m/rad = 0.043 rad = 17 mm of sag at the hand, unless the brake catches it first.
- **Slowing while moving down**, rigid model without friction or gear play, for a board that waits:
  - Inertia: 0.18 + 0.000569 × 15² = 0.308 kg.m².
  - Missing torque: 17.28 + 0.308 × 100 = 48 N.m, or 156 rad/s² at the first instant.
  - After 32 ms the arm is 0.045 rad further than the plan: **18 mm at the hand**, and 2.0 rad/s faster.
  - The plan sheds 3.2 rad/s in that time. The arm sheds about 1.2.
- Type: estimate. Confidence: medium.

### What would repair it

Three changes, none tested:

1. **The board tells a silent computer from a dead drive.** It already hears the orders and counts the time since the last one (`poll_age`, `stopboard.c`). If the orders stopped first and the pulses ended about 20 ms later, it could wait for the brake before the reset. The price: a drive that truly freezes in that moment pushes for longer. That takes two faults at once.
2. **The drive gives the slowing torque itself.** moteus has a setting for this, `servo.inertia_feedforward` (`docs/reference/configuration.md:100`; `bldc_servo_control.h:1348-1350`). Our model does not use it. By hand the value is 0.308 / 15² = 0.00137 kg.m² at the motor. The 18 mm would shrink to 18 × 17.28 / 48 = 6.5 mm. The setting also acts in ordinary orders that use an acceleration limit, so it needs its own test.
3. **The drive keeps the last extra torque after a time-out.** This is one firmware line, already proposed in [RECOVER](../../topics/RECOVER.md).

We give no distance for the repaired split. Card 2 has to find it.

If it is ever used, 60 ms is about right for the last resort: 20 + 0.3 + 31.9 = 52.2 ms until the slowest brake grips. 50 ms is just too short.

## Findings

**1. An ordinary Linux program was at most 9.4 ms late.**
- Value: 8.6 and 9.4 ms on the ordinary kernel, 9.0 and 4.4 ms on the real-time kernel, all *without* real-time priority. Raspberry Pi 5, heavy artificial load, 10,000 cycles at 250 Hz for each row.
- Source: [arXiv 2604.19275](https://arxiv.org/html/2604.19275), table 4.
- Type: measured by others. Confidence: medium; about 40 s for each row, read through a page converter.
- Affects: topics/VIRTUALJOINT.md:22.

**2. Real-time priority does most of the work. The real-time kernel makes it safer.**
- Value, priority alone: 0.70 ms worst at priority 50 and 1.85 ms at priority 99. Same test as finding 1.
- Value, both together: 0.224 ms or less in that test.
- **But one older system did badly with priority alone:** 13.4 ms worst, against 0.159 ms with the real-time kernel. Priority 80, one wake-up each 0.2 ms, five minutes, heavy load, ARM Cortex-A53, kernel 4.19.
- By hand: 1.85 + 2 = 3.9 ms and 13.4 + 2 = 15.4 ms. Both are inside 20 ms.
- Source: arXiv 2604.19275, table 4; [arXiv 2307.04148](https://arxiv.org/pdf/2307.04148), evaluation section, text read.
- Type: measured by others. Confidence: medium; two computers, short runs.
- Affects: library/guesses/REPORT.md, finding 8, which calls 9.4 ms the worst published value.

**3. The CAN path adds its own delay, usually about 3 ms at worst.**
- Value: a university has tested this daily since April 2023. A program with real-time priority 80 that passes CAN messages on was usually at most about 3 ms late on the ordinary kernel under load. Inside the kernel it was about 1 ms.
- The authors blame the kernel's network code, which mixes CAN with other traffic.
- Conditions: 32-bit Zynq board, typically 10,000 messages a test. "Usually" is their word. It is not a hard limit.
- Source: [Píša and others, embedded world 2024](https://canbus.pages.fel.cvut.cz/files/ewc24-can-latester.pdf), section VI, text read.
- **One worse report:** the same project's mailing list post tells of some runs with 10 ms under load, on a 6.13 real-time kernel. [First message](https://spinics.net/lists/linux-rt-users/msg28232.html), [later message](https://spinics.net/lists/linux-rt-users/msg28239.html). The pages did not open for us; earlier passes saw search extracts only. No confirmed cure found.
- By hand: 3 + 2 = 5 ms and 10 + 2 = 12 ms. Both are inside 20 ms, but the second is over our 10 ms mark.
- Type: measured by others; user report for the 10 ms. Confidence: medium for 3 ms, low for 10 ms. The hardware is a research CAN core, not a USB adapter.
- **So a good kernel test does not prove a good bus.** Measure at the drive.
- Affects: topics/WATCHMORE.md:217, the lateness of messages.

**4. Robot software and USB add milliseconds of their own.**
- Value: one ROS 2 loop with a 1 ms period printed a 6.1 ms period on a real-time kernel. The reporter traced it to a slow packaged version of one controller. A build from newer source ran much faster. The printing may have added to it.
- One USB 3 chip on a Jetson had spikes to 4 ms, mainly on the first transfers, with no confirmed cause. A Raspberry Pi 5 had none.
- Source: [ros2_control issue 808](https://github.com/ros-controls/ros2_control/issues/808); [Jetson forum](https://forums.developer.nvidia.com/t/usb-latency-with-ftdi-601/324499).
- Type: user reports. Confidence: low as limits. The USB chip is not a CAN adapter.
- Do not add these to findings 1 to 3: they come from different systems.
- Affects: `joint/host.py`, which has no such delays.

**5. Universal Robots' driver uses 20 ms by default.**
- Value: 20 ms, at most 200 ms in real-time modes. On the first time-out the robot program stops the joints at a set deceleration and ends. Until then it continues at the last speed.
- Source: [`robot_receive_timeout.h`](https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_Client_Library/master/include/ur_client_library/ur/robot_receive_timeout.h); [`external_control.urscript`](https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_Client_Library/master/resources/external_control.urscript).
- Type: code reading through a page converter. Confidence: high for 20 ms, medium for the reaction.
- Affects: topics/PACKAGE.md:140.

**6. Franka's arm stops after about 20 lost packets in a row, which is about 20 ms.**
- Value: "more than 20" packets at 1,000 a second. Until then the arm carries the last motion on, or reuses the last torques.
- Source: [Franka requirements page](https://support.franka.de/docs/requirements.html). It did not open. Search extract only.
- Type: maker's specification. Confidence: medium.
- Affects: the same.

**7. A research group's driver for Stäubli robots stops after 5 missed cycles, about 20 ms.**
- Value: 5 cycles at 250 Hz. The page names an overloaded computer as one cause.
- Source: [driver troubleshooting page](https://icube-robotics.github.io/staubli_driver_ros2/demo_applications/troubleshooting.html), ICUBE laboratory, University of Strasbourg. Not the robot maker.
- Type: driver authors' documentation. Confidence: medium.
- Affects: the same. Findings 5 to 7 show common practice, not a safe value for our arm.

**8. Our reason for 50 ms was a planted pause, not an observed one.**
- Value: a planted 20 ms pause met a 20 ms *maker's time limit* and stopped 3 of 3 arms. A 10 ms pause did nothing. With a 25 ms limit the arms carried on.
- By hand: 20 ms pause + up to 2 ms = 22 ms, so 20 ms had to end.
- Source: topics/CAPSTONE.md:103.
- Type: our simulation. Confidence: high for the reading. Three arms only. It says nothing about how often such a pause occurs.
- Affects: topics/PACKAGE.md:140, PROTECTION.md:150, FLEET.md:105.

**9. The drive has a gentle stop, but our settings and our board both defeat it.**
- Value: mode 10 slows to zero and holds. Our settings give 50 ms and 100 rad/s² at the joint. The permission ends first, at 20 ms.
- Moving the permission later is not enough. The board's reset then comes about 3 ms into the gentle stop.
- Permission also covers this mode, so it must outlast the brake.
- Source: moteus `docs/reference/configuration.md:361-375`; `fw/bldc_servo_control.h:522-524` and `:1582-1604`; `studies/faultwire/patches/0002-health-wire.patch`, `kHealthy`; `studies/patchreview/patches/0102-permission-latch.patch`; `joint/outside/data.py`; the board files named above.
- Type: code reading. Confidence: high for each part, medium for the whole chain, which was not run.
- Affects: RECOMMENDATION.md, topics/STOPBOARD.md.

**10. Some pauses are too long for either number.**
- Value: saving settings stops the drive's main loop for 98 to 128 ms. A walking program that sends every 20 ms *plus* its calculation time misses 20 ms at every step.
- Source: topics/PATCHREVIEW.md:42; library/orders/REPORT.md, finding 10.
- Type: our emulator work, code reading. Confidence: medium.
- Cure: never save while loaded, and put a 500 Hz sender between a walking program and the drives. That sender must stop when the walking program hangs.
- Affects: topics/PATCHREVIEW.md:42 and every walking plan.

**11. A longer permission also hides more delay.**
- Value: a sudden steady delay just under 18 ms passes today, 45 mm at 6.25 rad/s. At 50 ms it is 48 ms and 120 mm.
- Source: library/orders/REPORT.md, finding 7; hand sum 6.25 × 0.048 × 0.4 = 0.120 m.
- Type: estimate. Confidence: high.
- Affects: topics/WATCHMORE.md.

**12. The board only listens to the drive. Its design page says that it asks.**
- Value: the firmware sends one kind of message, to the robot computer. It never sends to a drive. It uses answers that the robot computer asked for.
- So when the health wire breaks and the computer is silent too, the board cannot learn that the drive is well, and it resets.
- Source: `studies/boardfirmware/fw/board_g474.c:117`; `stopboard.c:201-203`; against topics/STOPBOARD.md:174, step 1.
- Type: code reading. Confidence: high.
- Affects: topics/STOPBOARD.md:174. Either change the sentence or let the board ask. Asking adds a second sender to the bus, which was not studied here.

## Our pages disagree

| File, line | Says | Suggested |
|---|---|---|
| topics/PACKAGE.md:140, FLEET.md:105 | Maker's limit 50 ms, because 20 ms stopped healthy arms | Say "a planted 20 ms pause". Keep 50 ms until card 2 is decided |
| PROTECTION.md:150 and :156 | Text 50 ms, table 20 ms | The table is for other joints. Say so beside it |
| topics/STOPBOARD.md:174 | The board asks the drive for 3 ms | The firmware only listens (finding 12) |
| topics/STOPBOARD.md, "How a stop runs" | Reset after 3 ms; PROTECTION would wait for the brake | The page says that this is open. The split depends on it |
| topics/RECOVER.md:240 | 30 ms | A third value. Not studied here |
| topics/STOPBOARD.md:285 | Board pauses after 100 ms of silence | It never acts first, with 20, 50 or 60 ms |

## What would change our mind

- **Towards longer:** a gap over 10 ms in 100 h that no repair removes.
- **Towards shorter:** a person or a hard object within about 50 mm of a fast path. Each millisecond saved is worth up to 2.5 mm.
- **Towards the split:** a repaired board gains 10 mm or more in card 2, and a frozen drive does no more harm than today.
- **For legs:** everything here is for one arm joint. In a standing robot, 24 joints letting go together is a fall. The balance of harm may differ.

## Not found

- Any count of late orders over hundreds of robot hours. We searched for long latency tests, ROS 2 loop overruns and USB CAN round trips. The review searched again and found none.
- A published worst case for a USB CAN FD adapter in ordinary use.
- Numbers from the longest tests. OSADL runs 100 million cycles, 5.6 h each, but the results on its [system page](https://www.osadl.org/profile-of-system-in-rack-2-slot-5.qa-profile-r2s5.0.html?shadow=1) are pictures we could not read.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**1. How long are the real gaps?**
- Why: it decides the number.
- Method: robot computer, bus adapter and one bare drive, no motor. Count gaps at the drive over 4, 10 and 18 ms, and messages lost in a row. Run the real robot software, cameras and logging, with the computer warm. Start with 8 h, then 100 h. Compare three set-ups: ordinary, priority only, priority and real-time kernel.
- By hand: 2 to 5 ms with priority. Ordinary set-up under load up to about 11 ms.
- Changes our mind: one gap over 10 ms with priority and the real-time kernel.
- Load: hardware. Priority: 1.

**2. Does the split stop the arm sooner, and what must the board do for that?**
- Why: with today's board the test would only show the board's own reset.
- First, on one machine: does the reset come 3 to 4 ms after the pulses end? Load: light.
- Method: silent computer, 16 machines, random moments and top speed downwards. Permission / maker's limit:
  - A: 20 / 50 ms, as today.
  - B: 60 / 20 ms with today's board.
  - C: as B, with a board that waits for the brake when the orders stopped first.
  - D: as C, with `servo.inertia_feedforward` set.
  - E: as D, with the last extra torque kept.
  - Then freeze the drive during its own slowing in C to E.
- By hand: B within about 2 mm of A. C better than A. D and E better again, E the best. We give no distances for C to E.
- Changes our mind: B gains 10 mm or more, so we misread the reset rule. Or C to E gain less than 10 mm. Or the frozen drive moves the hand further than today.
- Load: heavy. Priority: 1.

**3. Which single pauses stop a healthy arm?**
- Why: the healthy list has no pause, so its false-stop count is blind to this.
- Method: one pause of 5, 10, 15, 17, 19, 25 and 45 ms in healthy work, with 20 / 50 ms.
- By hand: up to 17 ms passes, 19 ms and more can stop it.
- Changes our mind: a stop at 15 ms or less.
- Load: light at level 1. Priority: 2.

**4. Does a dead board spoil the split?**
- Why: the last resort then acts alone. Only worth running if card 2 favours C, D or E.
- Method: the best of card 2 with the board broken, brake still closed by the health wire, then not closed at all.
- By hand: with no brake, the plan slows for 40 ms and sheds 100 × 0.040 = 4 rad/s, then the arm drops. Without the extra torque the arm sheds less.
- Changes our mind: the split is worse than today with the brake lost.
- Load: heavy. Priority: 3.

## Sources opened

**Read directly:** the text of arXiv 2307.04148 and of the CAN latency paper; moteus code and manual; our patches; `decide.h`, `stopboard.c`, `board_g474.c`; `walk.py`; `boards.py`; `joint/outside/data.py`; `joint/image/settings.py`; `joint/host.py`; the project pages named above.

**Read through a page converter:** arXiv 2604.19275; the two Universal Robots files; ros2_control issue 808; the Jetson forum thread; the Stäubli driver page; two OSADL pages; [arXiv 2603.07442](https://arxiv.org/html/2603.07442v1), whose 5 minute test on isolated cores stayed under 0.1 ms for the hand-over.

**Search extract only:** the Franka requirements page; the linux-rt-users messages.

**Refused or unreachable:** the nightly results of the Czech Technical University; a 2023 paper on ROS 2 with PREEMPT_RT (Springer).

## Changed after review

**Accepted, checked in the code or source**

- The split is no longer advised. The board's reset after about 3 ms is confirmed in the firmware and in both simulated boards.
- 100 mm and 46 mm are withdrawn, and nothing replaces them yet.
- The loss of the extra torque is stated, with the 17 mm and 18 mm sums. We worked both out again and agree.
- Finding 2 has a new title. Table 4 does show 0.70 and 1.85 ms for priority alone, which this page had left out. Priority now comes before the kernel.
- The 29.5 ms sum and the "about 40" and "about 1,000" false stops are deleted.
- "Three robot makers" is now two makers and one research driver.
- The cause of the 6.1 ms is added.
- Card 2 is rebuilt around the board. Card 4 waits for it.

**Settled differently from the review**

- **Gain with today's board.** The review gave 3.7 mm "at best". That sum assumed that the arm follows the plan at once. It also left out both the fall in today's case and the braking travel. With the extra torque gone we get under 2 mm. The verdict is the same.
- **Reset time.** The rule is "more than 6 steps", so 3.0 to 3.5 ms after the pulses count as missing, not exactly 3.
- **PROTECTION.md lines 150 and 156.** The text there says that the table belongs to other joints. So this is an unclear page, not a contradiction.

**New since the review**

- The CAN latency paper opened this time. It gives finding 3 a measured value, about 3 ms.
- moteus can supply the slowing torque by a setting, `servo.inertia_feedforward`. Neither text had seen it.
- Finding 12 settles the review's open question: the board only listens.
