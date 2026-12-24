# Vote 2 of 3 on permission-time.md

Written 2026-12-23. Reading and hand sums only; nothing was run, built or measured. I did not open the earlier review of this page. Joint numbers are our simulation or estimates.

**Result: keep 20 ms, and do not split the time yet. Both are upheld.** One correction matters: the Raspberry Pi figures come from a specially prepared computer. They do not show what an ordinary set-up does, and "it is only a setting" is too simple.

"Permission" is the time limit in each order. "Mode 11" is the drive's own state after its maker's time limit ends.

## Votes on what would change the build

| Finding | Change | Verdict | My own evidence |
|---|---|---|---|
| Answer; sums 1 to 3 | Keep 20 ms, not 50 ms | **Uphold** | Room for one late order: 20 − 2 = 18 ms. Extra travel: 4.69 rad/s × 0.030 s × 0.4 m = 56 mm; at 6.25 rad/s, 75 mm. The base figures 115 / 131 / 148 and 82 / 99 mm are in VIRTUALJOINT.md:276 and :83. This supports 20 ms over 50 ms. It does not prove 20 ms quiet. |
| 1, 2 | Set real-time priority first, then the real-time kernel | **Uphold with correction** | Table 4 of [arXiv 2604.19275](https://arxiv.org/html/2604.19275) does give 8.6 / 9.4 ms without priority and 0.70 / 1.85 ms with it. But sections 4.2 and 5 say that the timed task was pinned to an isolated core in **all** tests. The clock speed was locked and the kernel's limit on real-time programs was off. See correction 1. |
| 2 | "Worst was 13.4 ms", inside 20 ms | **Uphold with correction** | I read the text of [arXiv 2307.04148](https://arxiv.org/pdf/2307.04148): 13.4 ms without and 0.159 ms with the real-time kernel; priority 80, 0.2 ms interval, 5 minutes, kernel 4.19. 13.4 + 2 = 15.4 ms, so 4.6 ms is left. That test has no CAN path in it. See correction 2. |
| 4 (hand sum), decision table | Record gaps at the drive for 100 h; repair above 10 ms | **Uphold with correction** | The place and the method are right. Zero events in 100 h still allows 3 / 100 × 500 = 15 stops in 500 h. The page's own target is 0.1. So passing means "no reason to change", not "target met". The 10 ms mark is a judgement, as the page says. |
| The split; 9 | Do not set 60 / 20 ms with today's board | **Uphold** | Full chain read; see below. |
| "Under 2 mm" gain | Withdraw 100 and 46 mm | **Uphold** | Redone below: about 1.7 mm. |
| Repair 1 | Board waits for the brake if the orders stopped first | **Uphold with correction**, as something to test only | `poll_age` exists and counts in 1 ms steps (`stopboard.c:107`). It helps only when the board also stops hearing orders. If only the drive's own bus lead breaks, the board still hears them, so it resets as today. Card 2 should include that case. |
| Repair 2 | Try `servo.inertia_feedforward` | **Uphold**, as something to test only | The code adds 2π × acceleration × setting to the torque (`bldc_servo_control.h:1348-1350`). Value: 0.308 / 225 = 0.00137 kg.m². It replaces the slowing torque only, not the 17.28 N.m of weight. |
| Repair 3 | Keep the last extra torque after a time-out | **Uphold**, as something to test only | The maker's code passes 0.0 there (`:1600-1602`). RECOVER.md:241 already proposes the line. |
| 60 ms as last resort | Only if the split is ever used | **Uphold** | 20 + 0.23 + 31.9 = 52.1 ms, plus up to 0.5 ms for the board's step. 50 ms is too short. |
| 10 | Never save settings while loaded; 500 Hz sender for walking programs | **Uphold** for saving; **could not check** the sender | PATCHREVIEW.md:42 gives 98 to 128 ms, from our emulator. That is longer than 20 or 50 ms. I did not open the walking source. |
| 12 | Correct STOPBOARD, step 1, or let the board ask | **Uphold** | The only transmit code in `board_g474.c:117-118` sends one frame, to the robot computer. The step says that the board asks the drive. Correct the sentence first; a second sender on the bus needs its own study. |
| Card order | Card 1 (real gaps) and card 2 (the split) first | **Uphold with correction** | Card 1 decides the number. Card 2 can wait: the split is not in the build, and 20 ms stays whatever it shows. Its light first step is worth doing early. |

## The reset chain, read again

1. At 20 ms the drive goes from mode 10 to mode 11 (`bldc_servo_control.h`, the check on `timeout_s`).
2. The health wire patch leaves mode 11 out of `kHealthy` on purpose. The pulses stop.
3. The board calls them missing after 230 µs (`stopboard.c:17`) and closes the brake.
4. `decide.h` resets when the count is above `T_ASK` = 6 steps of 0.5 ms, unless the drive says "running". That is the 7th step, 3.0 to 3.5 ms after the limit.
5. Only an answer newer than the pulse loss counts, and only mode 10 without a fault means "running". Silence and mode 11 both lead to reset.

Total: 20 + 0.23 + 3.0 to 3.5 = **23.2 to 23.7 ms**. This agrees with the page. Type: code reading. Confidence: high for each rule, medium for the chain, because nobody has run it.

## The gain with today's board, redone

- Inertia: 0.18 + 0.000569 × 225 = 0.308 kg.m². Damping: 1.4 × √(400 × 0.308) = 15.5 N.m.s/rad.
- Torque missing against the plan: 17.28 + 0.308 × 100 = 48 N.m, or 156 rad/s².
- After 3.7 ms: 156 × 0.0037 = 0.58 rad/s, less about 9 % for damping = 0.53 rad/s.
- Mean torque about 0.27 × 15.5 = 4.2 N.m. Speed saved: 4.2 × 0.0037 / 0.308 = 0.05 rad/s.
- Before the brake grips: 0.05 × 0.028 × 0.4 = 0.6 mm. While braking from 8 rad/s at 139 rad/s²: 8 × 0.05 / 139 × 0.4 = 1.2 mm.
- **Sum: about 1.7 mm.**

**For a board that waits 32 ms,** I solved the spring and damper equation again. Natural speed 36 rad/s, damping ratio 0.70, final error 48 / 400 = 0.12 rad. At 32 ms, 38 % of it is reached: 0.045 rad, or 18 mm. This agrees with the page.

## Corrections to make

1. **The Raspberry Pi test was not an ordinary computer.**
   - Say "on an isolated core, with fixed clock speed" beside 9.4, 0.70 and 1.85 ms.
   - Remove "even on a badly set up computer" from the answer. An ordinary set-up without isolation may be later than 9.4 ms. We have no published figure for it here.
   - Replace "it is only a setting" with a short list: priority, an isolated core for the sender, fixed clock speed, and a decision on the real-time limit. The paper does not say which of these did the work.
   - In card 1, "up to about 11 ms" for the ordinary set-up becomes "unknown".
2. **Say how thin the margin is for the worst case.** The computer test and the CAN test come from different machines, so their sum is not a forecast. But 13.4 + 3 + 2 = 18.4 ms shows that the two together could use nearly all of 20 ms. This is a reason to use the real-time kernel from the start, not a reason for 50 ms.
3. **A clean 100 h run is not proof of the false-stop target.** Put that sentence beside the decision table.

## Sources behind the common-practice argument

These support 20 ms as usual practice. They do not set our number.

| Finding | Verdict | What I saw |
|---|---|---|
| 3, CAN path about 3 ms | **Could not check** | The paper's server did not answer on two tries. The mailing list did not open either; a search extract mentions some runs near 10 ms under load. |
| 5, Universal Robots | **Uphold** | [Header file](https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_Client_Library/master/include/ur_client_library/ur/robot_receive_timeout.h): default 20 ms, most 200 ms. The robot script stops the joints and ends at the first time-out. Read through a page converter. |
| 6, Franka | **Uphold with correction** | The page gave error 404. Search extracts of two versions differ: "after 20" and "more than 20" packets. Say 20 to 21. |
| 7, Stäubli driver | **Uphold** | [Driver page](https://icube-robotics.github.io/staubli_driver_ros2/demo_applications/troubleshooting.html): 5 or more missed cycles, about 20 ms at 250 Hz. |
| 8, planted pause | **Uphold** | CAPSTONE.md:103 says that the 20 ms time-out was our own setting. It shows a rule working, not how often pauses occur. |

Not checked, because they change nothing in the build: findings 4 and 11, and the OSADL pages.
