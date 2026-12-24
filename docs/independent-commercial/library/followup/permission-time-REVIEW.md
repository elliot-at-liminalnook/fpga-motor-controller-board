# Review: 20 ms stands, but the split does not work with today's stop board

Attack on [permission-time.md](permission-time.md). Written 2026-12-23. Reading and hand sums only. Joint numbers are our simulation or estimates; nothing was built or measured.

## Verdict

- **Keep 20 ms: upheld as the better choice, not as proven quiet.** The page says this itself.
- **The split (20 ms gentle stop, 60 ms permission): refuted as written.** Our own stop board resets the drive about 3 ms after the health wire goes quiet. The gentle stop is cut off almost before it starts.
- **The promised 100 mm and 46 mm must not be used.** With today's board rules, expect close to today's 131 mm and 82 mm.
- **The gentle stop is also weaker than a planned stop.** It drops the extra torque that carries the arm.
- **"Real-time priority without the real-time kernel is not enough" is too strong.** The page's own first source shows 1.85 ms at worst for that set-up. The page left this out.

## The main fault: the board resets the drive

**What happens in the split, step by step**

| Time after the last order | Event | Source |
|---|---|---|
| 20 ms | The drive enters mode 11, "position timeout", and slows down | moteus `fw/bldc_servo_structs.h:124` |
| 20.2 ms | The health wire counts as quiet. The brake is ordered closed | health wire patch, `kHealthy`; board limit 0.23 ms |
| about 23.2 ms | **The board resets the drive. All torque goes** | `studies/boardfirmware/fw/decide.h`, `T_ASK` 3 ms |
| about 52 ms | The slowest brake grips | 31.9 ms, joint model |

- The board spares the drive only if it answers "running". Only mode 10 counts as running (`stopboard.c:203`). Mode 11 counts as "stopped", and that leads to reset while the brake is still closing.
- The simulated board has the same rule: `studies/stopspec/walk.py`, `rules()`, and `joint/outside/boards.py:132`.
- The [written design](../../topics/STOPBOARD.md) says it too, line 174: no healthy answer within 3 ms means reset.
- With the robot computer silent there may be no answer at all. The board firmware never asks the drive: its only message goes to the robot computer (`board_g474.c:117`). STOPBOARD line 174 says that the board does ask. **These two disagree.**
- Type: code reading. Confidence: high for each rule, medium for the whole chain, which nobody has run.

**What is left of the gain, by hand**

- Self-slowing lasts about 0.23 + 3 = 3.2 ms, not 32 ms.
- Speed shed at best: 100 rad/s² × 0.0032 s = 0.32 rad/s.
- Distance saved at best: 0.32 × 0.0287 s × 0.4 m = 3.7 mm. The 0.0287 s is the rest of the brake's 31.9 ms.
- The page's own test says that under 10 mm speaks against the split.

**What would repair it.** The board must tell "silent computer" from "dead drive".

- It hears the orders on the bus. If orders stopped first and the pulses ended about 20 ms later, it could wait for the brake before the reset.
- The price: a drive that truly freezes in that same moment pushes for longer. That is two faults at once.
- This is a proposal, not a tested design. It belongs in card 2 below.

## The second fault: the gentle stop is not a planned stop

- In mode 10 after a time-out, moteus passes zero extra torque (`bldc_servo_control.h:1600-1602`). [RECOVER](../../topics/RECOVER.md) already warns about this. The page does not mention it.
- In a planned stop the robot computer still sends that torque. So the 65 mm of a planned stop is not a fair stand-in.

**Holding still.** Stiffness is 400 N.m/rad and the load 17.28 N.m (`joint/outside/data.py:21`). There is no integral term. Sag = 17.28 / 400 = 0.043 rad = **17 mm at the hand**, if the brake did not catch it first.

**Slowing while moving down.** This is a rigid model without gear play or friction.

- Inertia at the joint: 0.18 + 0.000569 × 15² = 0.308 kg.m².
- Missing torque: 17.28 for the load + 0.308 × 100 = 30.8 for slowing = 48 N.m.
- That is an error of 48 / 0.308 = 156 rad/s² at the first instant.
- With the model's damping of 0.7 and 36 rad/s natural frequency, after 32 ms the arm is about 2.0 rad/s faster and 0.045 rad further than the drive's plan.
- 0.045 × 0.4 = **18 mm further when the brake grips.** The extra 2.0 rad/s then costs more brake travel.
- The plan sheds 100 × 0.032 = 3.2 rad/s. The arm really sheds about 1.2 rad/s.

So even with a repaired board, 46 mm is too good for a downward move. A fix is to keep the last extra torque after a time-out, as RECOVER proposes. Type: estimate. Confidence: medium.

## Verdict per finding

| # | Claim | Verdict | Reason |
|---|---|---|---|
| 1 | An ordinary program was at most 9.4 ms late | **Upheld** | Table 4 read again: 8.626, 9.424, 9.015 and 4.351 ms under load, 10,000 cycles at 250 Hz |
| 2 | Priority without the real-time kernel is not enough | **Number upheld, title too strong** | See below |
| 3 | CAN path late by 10 ms on a real-time kernel | **Upheld, still a user report** | See below |
| 4 | ROS 2 and USB add milliseconds | **Partly** | The 6.1 ms had a known cause, see below |
| 5 | Universal Robots uses 20 ms | **Upheld** | Default 20 ms, real-time maximum 200 ms. One time-out ends the script with a stop at 4.0 rad/s² |
| 6 | Franka stops after 20 lost packets | **Upheld from a search extract** | The maker's page did not open for us either. The extract adds that the arm reuses the last torques until then |
| 7 | Stäubli driver, 5 missed cycles | **Upheld, wrong label** | 5 cycles at 250 Hz = 20 ms. The driver comes from a research group, so "three robot makers" should be two makers and one driver |
| 8 | Our 50 ms came from a planted pause | **Upheld** | [CAPSTONE](../../topics/CAPSTONE.md) line 103 says so. Three arms only |
| 9 | The gentle stop exists but comes too late | **Half right** | Mode 10, 50 ms and 100 rad/s² are correct. The board's reset after 3 ms is missing |
| 10 | Some pauses beat either number | **Upheld** | [PATCHREVIEW](../../topics/PATCHREVIEW.md) line 42: 98 to 128 ms while saving |
| 11 | A longer permission hides more delay | **Upheld** | 6.25 × 0.048 × 0.4 = 0.120 m |

### Finding 2: priority alone did well in the other test

- Same paper as finding 1, ordinary kernel, heavy load, real-time priority: worst 0.700 ms at priority 50 and 1.848 ms at priority 99. Source: [arXiv 2604.19275](https://arxiv.org/html/2604.19275), table 4, read through a page converter.
- The 13.4 ms is real: we read it in the PDF text of [arXiv 2307.04148](https://arxiv.org/pdf/2307.04148). It comes from kernel 4.19 on slower cores, with an SD card scan as load.
- By hand, both pass 20 ms: 1.8 + 2 = 3.8 ms, and 13.4 + 2 = 15.4 ms.
- **Better wording:** set real-time priority first. It costs nothing. Add the real-time kernel because one old system still reached 13.4 ms.

### Finding 3: the same thread points at the CAN path

- A search extract of a [later message](https://spinics.net/lists/linux-rt-users/msg28239.html) repeats 10 ms under load. It also says that the plain latency test on that board stayed near 0.25 ms or less.
- So a good kernel test does not prove a good bus. A reply suggested moving the CAN interrupt or raising its priority. We found no confirmed cure.
- Confidence: low to medium. The hardware is a research CAN core, not a USB adapter.

### Finding 4: do not add the 6.1 ms

- The reporter traced it to a slow packaged version of one controller. A build from newer source reduced it. Source: [ros2_control issue 808](https://github.com/ros-controls/ros2_control/issues/808).
- The Jetson spikes of 4 ms came mainly on the first transfers, and had no confirmed cause.
- The page's sum of 29.5 ms adds four unrelated worst cases. The page admits this. We would delete the sum.

## Sums checked

| Sum | Result |
|---|---|
| Travel for each ms, and 20 → 50 ms: 30, 56, 75 mm | Correct |
| 171 / 187 / 204 mm and 157 / 174 mm at 50 ms | Correct additions, not simulated |
| 20 + 0.3 + 31.9 = 52.2 ms | Correct, but the reset at about 23 ms comes first |
| 35 + 65 = 100 mm, and 46 mm | Arithmetic correct, **assumption wrong** |
| 3 / T table: 135,000 / 18,000 / 188 / 15 / 1 | Correct |
| Nine lost messages: about 10⁻⁹ | Correct for independent losses only. Real losses come in bursts |
| False stops of about 40 and 1,000 in 500 h | Correct arithmetic, **no meaning** |

**Why 40 and 1,000 mean nothing.** The same method on the paper's two other rows without real-time priority gives very different answers:

- Real-time kernel, normal priority: (9.015 − 2.420) / 2 = 3.30 ms a step. (18 − 9.015) / 3.30 = 2.72 steps. 90,000 × 10^−2.72 = about 170.
- Real-time kernel, raised normal priority: (4.351 − 0.669) / 2 = 1.84 ms. (18 − 4.351) / 1.84 = 7.4 steps. 90,000 × 10^−7.4 = about 0.004.

Four similar set-ups give 0.004 to 1,000. The line rests on one largest value each. Use the table only to say "unknown without real-time priority".

## What we looked for and did not find

- A count of late orders over hundreds of hours. Our searches found none either.
- A worst case for a USB CAN FD adapter. One search gave only plots without numbers.
- One vendor describes a kernel test of 100 million cycles at 1 ms, about 28 h by hand, with a target under 0.1 ms: [Qualcomm validation page](https://dragonwingdocs.qualcomm.com/System/Kernel/rt-validation-and-known-limitations). That is a target for tuned systems, not a robot's record. It names heat as a cause of spikes, so card 1 should run warm.

## Changes we ask for

1. Mark the split "does not work with the present board". Remove 100 mm and 46 mm.
2. Say that the gentle stop loses the extra torque.
3. Put real-time priority before the real-time kernel.
4. Delete the 29.5 ms sum and the 40 / 1,000 column.
5. Correct "three robot makers".
6. In STOPBOARD line 174, settle whether the board asks the drive or only listens.

## Experiment card: card 2, corrected

- **Question:** does the split stop the arm sooner, and what must the board do for that?
- **Why:** as written, card 2 would test the split with a board that defeats it.
- **Method:** silent computer, 16 machines, random moments and top speed downwards. Four set-ups: 20 / 50 today; 60 / 20 with today's board; 60 / 20 with a board that waits when orders stopped first; the same plus the last extra torque kept. Then freeze the drive during its own slowing.
- **Expected by hand:** the second gains under 4 mm. The third lands between today's 82 mm and the page's 46 mm. The fourth comes nearest to 46 mm.
- **Changes our mind:** the second gains 10 mm or more, so we misread the reset rule. Or the frozen drive in the third moves the hand further than today.
- **Load:** heavy. **Priority:** 1. First check the reset time on one machine, which is light.

## How this was checked

- **Read directly:** the page under review; moteus source; the health wire and permission patches; `decide.h`, `stopboard.c`, `board_g474.c`; `walk.py`; `boards.py`; `data.py`; the project pages named above; the PDF text of arXiv 2307.04148.
- **Through a page converter:** arXiv 2604.19275; both Universal Robots files; the Stäubli page; issue 808; the Jetson thread; the Qualcomm page.
- **Search extract only:** Franka; the CAN thread.
- **Not opened:** the Czech Technical University CAN paper, no connection.
- **Not checked:** the 18.5 ms, 65 mm, 82 mm and 131 mm. We confirmed that [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) says them, not that they are right.
