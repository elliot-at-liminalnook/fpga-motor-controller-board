# Guess register: brake, stop boards, wires, sensors and timing

Written 2026-12-23, by reading only. No code was run and nothing was measured. "Model" means our simulated joint in `independent/commercial/joint/`. Its results are simulation, not hardware.

## The answer

**The guesses that can change our advice are the watching limits and the brake's real behaviour. The brake coil's inductance, which looked like a large guess, hardly matters.**

1. **The watching limits are too tight for a person who pushes.** The "off its path" limit is reached at about 100 N at the hand. In one published test, men pushed 113 to 136 N on average with one hand (S1).
2. **The angle chip needs programming.** The MA600's factory pulse rate is 1 kHz, but as delivered no pin carries the pulse signal. The simulated board would call that sensor dead (S3).
3. **The brake maker promises less than our model assumes.** 4 N·m is "very likely", not guaranteed. The ±20 % on time is "typical". Our model never draws a brake below those lines (S4, S5).
4. **Our brake test is too weak on paper.** Our page asks for 1.0 times the load. The German accident insurers ask for 1.3 times, repeated at least every 8 hours or shift (S6).
5. **Two milliseconds separate the slowest modelled brake from the earliest timer reset** (S7).
6. **An ordinary Linux program can be about 9 ms late.** That is still inside the 20 ms permission, so the permission length survives this check (S10).

## Terms

- **Stop board:** our paper design that watches a joint, closes its brake and resets the drive.
- **Health wire:** a line the drive toggles while its control loop runs. Silence closes the brake.
- **Permission:** a time limit sent with each order. The drive lets go when it runs out.
- **Clamp:** here, a part that lets the brake coil's voltage rise so that its current dies quickly.
- **Play:** the free movement in the gears.
- **PWM:** pulses whose width carries a value.

## The register

"Spread" is what the model draws for its random machines. "Effect" is our judgement from hand sums, not a simulated ranking.

| # | Value in the model | Spread | Origin | What a source says | Effect if wrong |
|---|---|---|---|---|---|
| G1 | Off-path limit 0.10 rad | fixed | tuned on 40 simulated machines, nobody pushing | about 100 N at the hand; people push harder (S1) | **high** |
| G2 | Motor and joint angle apart, 0.065 rad | fixed | tuned the same way | a soft gear uses it up under a push (S2) | **high** |
| G3 | Joint may move 0.05 rad after a stop | fixed | our choice | a push on a braked arm can pass it (S2) | **high**: leads to a reset, then possibly a supply cut |
| G4 | Faster than ordered, 1.5 rad/s | fixed | tuned the same way | no source found; equals 0.6 m/s at the hand | high |
| G5 | Brake torque 4 N·m | ×1.0 to ×1.75, ×0.9 when hot | maker | lower end not guaranteed; to -30 % when hot (S4) | **high** below about 1.2 N·m, else moderate |
| G6 | Brake grips in 24.3 to 31.9 ms | uniform | our sum from the maker's times | mean values, "typical" ±20 % (S5) | **high**: 0.9 to 4.3 mm at the hand per ms |
| G7 | Coil inductance and release current | 0.3 to 0.7 of holding current | estimate | not published; the maker's two times pin the result (S8) | low |
| G8 | Angle pulse every 1 ms, 1 ms late | fixed | MA600 sheet | the rate is right, but no pin sends it as delivered (S3) | **high** if the chip is not programmed |
| G9 | Angle noise 0.015°, 12 bit | fixed | sheet | confirmed; the step size is the larger error (S9) | low |
| G10 | Cable coupling 50 pF/m | 20 to 150 | estimate | up to 150 pF/m stated for one motor cable; our filter fails at 183 (S11) | moderate |
| G11 | Health timer 0.23 ms | 0.17 to 0.29 | curve read by eye | removable by choosing a listed capacitor (S12) | moderate |
| G12 | Board alive timer 3 ms | 2.25 to 3.75 | our choice | consistent with the chip's sheet (S12) | low |
| G13 | Brake to reset 45 ms | 33.9 to 56 | our circuit sum | 2 ms from the slowest modelled brake (S7) | moderate: stop button and frozen board processor |
| G14 | Orders every 2 ms, exactly on time | none | our choice | real programs jitter (S10) | moderate: false stops |
| G15 | Bus delay 0.3 ms | none | our emulator | 12 drives took about 0.74 ms per full cycle (S10) | low |
| G16 | Permission 20 ms | fixed | our choice | above published worst lateness (S10) | low as a false stop |
| G17 | Robot computer quiet, 100 ms | fixed | our choice | cannot act before the 20 ms permission (S13) | none today: a dead rule |
| G18 | Neighbour's current known exactly, at once | none | a gift to the board | nobody can know it that well | moderate; a reviewer saw false stops without it |
| G19 | Force sensor 1 ms late, 0.2 N·m zero error | drawn | estimate | flange maker states no delay | low today, it only advises |

## What it would change in our design

1. **Do not freeze the four motion limits.** Tune them with a person pushing up to about 180 N at the hand. "Off its path" already closes the brake and leaves the drive holding, which is right. The other limits (S2) should not answer a push with a reset or a supply cut.
2. **Name the exact angle chip in the parts list.** Program its pin setting and pulse rate, read both back at every start, and measure the pulse period.
3. **Test the brake at 1.3 times the load:** 22.5 N·m at the joint, or 1.5 N·m at the motor, at every start and at least once a shift.
4. **Move the shortest automatic reset later,** or measure each brake and store its time. Any delay costs time when a dead board hides a pushing drive, so this is a trade, not a free gain.
5. **Use 22 kΩ and 10 nF for the health timer,** close to a value the chip's maker lists.
6. **Run the robot program with real-time priority.** Permission can stay at 20 ms.

## Findings

### S1. A normal push passes the "off its path" limit

- **Claim:** the 0.10 rad limit is reached by a one-handed push at the hand.
- **Value:** stiffness 400 N·m/rad × 0.10 rad = 40 N·m. At 0.4 m that is **100 N**, held still. Published one-handed push, standing: men 113 N (aluminium handle) and 136 N (rubber) on average with their preferred grip, women 62 and 65 N. Highest single values: 179 N (man), 152 N (woman). 12 healthy adults aged 21 to 35.
- **The drive does not run out first.** Pushing down at 100 N asks for 40 + 17.3 = 57.3 N·m. The 60 A limit allows 60 × 0.083 × 15 = 74.7 N·m before losses.
- **Source:** Seo and others, *Human Factors* 2008, [PMC6774193](https://pmc.ncbi.nlm.nih.gov/articles/PMC6774193), results on push method, sex and handle. Stiffness and limit: `outside/data.py` (`KP`), `outside/boards.py` (`LIMITS`).
- **Type:** measured (people), code reading and hand sum (joint). **Confidence:** high for the sum; medium for the match, because the test used a fixed handle and not a yielding arm. The values were read through a page summary, not checked against the paper's tables by eye.
- **Affects:** `topics/VIRTUALJOINT.md` line 171, `topics/STOPBOARD.md`, `outside/PARTS.md` limits table.

### S2. The same push can use up the other two angle limits

- **Claim:** with a soft gear, a push can trip "motor and joint angle disagree". On a braked arm it can trip "joint still moves after the stop".
- **Value, drive holding:** the model's gear stiffness is 807 to 2,421 N·m/rad and play 2 to 30 mrad. A 113 N push down gives 45.2 + 17.3 = 62.5 N·m. On the softest gear that is 62.5 ÷ 807 = **77 mrad** of twist, above the limit of 65. On the nominal gear it is 39 mrad.
- **Value, brake closed:** the extra twist from the push alone is 45.2 ÷ 807 = **56 mrad**, above the limit of 50. On the nominal gear it is 28 mrad. An upward push also crosses the play.
- **Why it matters:** the first limit resets the drive at once. The second resets it too, and if the joint still moves the branch is cut. That takes the branch's healthy joints down.
- **Source:** `studies/watcher/watcher.c` (`WT_CROSS` leads to `WT_NOW`); `outside/boards.py` lines 127 onward; `outside/data.py`.
- **Type:** code reading and hand sum. **Confidence:** medium. Stiffness and play are themselves guesses, the twist is static, and no run was made.
- **Affects:** `outside/PARTS.md` limits table, `topics/ROBOTSTOP.md` (which shows that a cut leg makes a robot fall far more often).

### S3. The angle chip sends no pulse until it is programmed

- **Claim:** the MA600 has a factory pulse rate, but as delivered no pin carries the pulse signal.
- **Value:** bit PWMF chooses 250 Hz (0) or 1 kHz (1). Factory byte 0x08 is 192, so the rate is 1 kHz. Register 0x0E is 0 as delivered, and with that value the six pins carry U, V, W, A, B and Z.
- **Effect:** the simulated board calls the sensor dead when the last sample is over 3.5 ms old. A chip set to 250 Hz sends one angle every 4 ms, so a wrong rate setting would also look dead. The board firmware page accepts only a pulse from the last 2 ms.
- **Sources:** MPS MA600 Rev. 1.0, specification table p. 7, Tables 10, 24 and 29.
- **Type:** maker's specification. **Confidence:** high for what the sheet says. The factory settings of the successor, the MA600A, are unverified: no public sheet was found.
- **Affects:** `outside/sensors.py` line 3, `topics/STOPBOARD.md` lines 71 and 328, `topics/BOARDFIRMWARE.md` line 45.

### S4. Brake torque: the lower end is not a promise

- **Claim:** our model's lowest brake is stronger than the maker's lowest stated brake.
- **Value:** nominal 4 N·m, tolerance "+75 %". The maker calls the nominal value a lower limit that is very likely reached but **cannot be guaranteed**. Hot: -10 % over 60 °C, -20 % over 80, -30 % over 100. Grease, oil or water: torque is lost. After long storage or standstill the brake may need running in.
- **Need, by hand:** 17.28 N·m ÷ 15 = 1.15 N·m at the motor, without help from friction. The nominal brake has 3.5 times that. At -30 % it has 2.8 N·m, or 2.4 times.
- **So a dry, warm brake is not the problem.** An oily, frozen or unused one is, and no spread covers it.
- **Supporting evidence:** a second brake maker says a pure holding brake must have its lining reactivated regularly. A third, for permanent-magnet brakes (another type), says torque may drop after storage or when the brake only ever holds.
- **Sources:** mayr B.8981.EN (23/11/2023) p. 13, p. 15 notes 1 to 3, p. 25 section 10.2. Kendrion INTORQ [BFK458, BA 14.0168](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), p. 19 section 3.5. Kendrion BA 86 611..H00, p. 10 and 11.
- **Type:** maker's specification. **Confidence:** high.
- **Affects:** `outside/data.py` (`brake_nm` and the ×0.9 in `heavy()`), `topics/VIRTUALJOINT.md`.

### S5. Brake time: mean values with a "typical" spread

- **Claim:** 31.9 ms is not a worst case.
- **Value:** 20 ms to grip and 15 ms before torque starts, at nominal air gap, with the coil allowed to rise to just under 1,200 V. The maker calls these mean values with a **typical** tolerance of ±20 %. Temperature, air gap and the voltage-limiting part all change them. The page contradicts itself: the text says warm brake, the table says cold brake.
- **Cross-check:** another maker's 4 N·m brake (BFK458 size 06) is given as 15 ms delay plus 13 ms rise, 28 ms in all, with fast switching. So 20 ms is on the quick side for this torque.
- **What a millisecond costs, by hand:** turning mass 0.18 + 5.69e-4 × 15² = 0.308 kg·m². Free fall: 17.28 ÷ 0.308 = 56 rad/s². With the 4 N·m brake: (60 - 17.28) ÷ 0.308 = 139 rad/s² of slowing. From rest and a 30 ms gap, the hand moves at 56 × 0.03 × 0.4 = 0.67 m/s, so each extra ms costs 0.67 × (1 + 56/139) = **0.9 mm**. Already falling at 6 rad/s it costs (6 + 1.7) × 0.4 × 1.40 = **4.3 mm**. Friction is left out, so real values are a little smaller.
- **Sources:** mayr B.8981.EN p. 18; BFK458 p. 29 Tab. 10.
- **Type:** maker's specification, hand sum. **Confidence:** high for the sheet, medium for the sum.
- **Affects:** `topics/STOPBOARD.md` brake drive table, the locked prediction ("brake grips after 25 / 28 / 32 ms").

### S6. The brake test should be stronger and repeated

- **Claim:** our start test asks for too little.
- **Value:** the German accident insurers' sheet on vertical axes asks for a test moment of **1.3 times the load torque**, at the latest after 8 hours or one shift, held for a sufficient time. mayr adds that the lowest brake torque should be 1.25 times the test torque, suggests holding 1 to 5 s, and allows about 5° of rotor turn for friction to build up.
- **By hand:** 1.3 × 17.28 = 22.5 N·m at the joint, 1.50 N·m at the motor. Times 1.25 = 1.87 N·m needed from the brake. Even at -30 % it has 2.8, so **size 80 passes this rule**. The 5° at the rotor is 0.33° (6 mrad) at the joint, so the test must not count that as slipping.
- **Sources:** DGUV FBHM-005 "Gravity-loaded axes", p. 9 of 13, points 2.1 to 2.4. mayr "Remarks and recommendations for the static brake test", 04/26/2022, p. 1 and 2.
- **Type:** published guidance and maker's recommendation. **Confidence:** high for the text. Low that the rule applies to us legally: it is written for machine axes, not for walking robots.
- **Affects:** `topics/STOPBOARD.md` line 255, `topics/HOLDARM.md`.

### S7. The automatic reset may come before a slow brake grips

- **Claim:** the timer chain leaves 2 ms.
- **Value:** earliest reset 33.88 ms, slowest modelled brake 31.85 ms: **2.0 ms**. The model's mean slow brake is 31.85 ÷ 1.2 = 26.5 ms, so a brake 28 % slower than the mean meets the reset. The maker's "typical" 20 % does not exclude that.
- **When it matters:** when the timer chips do the stop: a frozen board processor, or the stop button. In other stops the processor times the reset. If it happens, the load falls until the brake grips, at the cost per ms in S5.
- **Source:** `studies/stopspec/limits.json` (`brake_to_reset_ms`, `brake_grip_ms`), mayr p. 18.
- **Type:** our simulation and hand sum. **Confidence:** medium.
- **Affects:** `topics/STOPBOARD.md` line 297.

### S8. The coil inductance guess hardly matters

- **Claim:** a wide guess gives nearly the same brake time, because the maker's two switching times fix the rest.
- **Value:** the maker gives 15 ms delay with fast switching and 60 ms through a rectifier, 45 ms apart. If the brake lets go at 30, 50 or 70 % of holding current, the coil's time constant is 44, 74 or 141 ms and its inductance 0.42, 0.71 or 1.35 H. With our 68 V clamp the added delay is then 3.4, 4.0 or 4.5 ms.
- **Worked line (50 %):** τ = 45 ÷ ln((8 + 0.8) ÷ (4 + 0.8)) = 74 ms. Added delay = 74 × ln((8 + 68) ÷ (4 + 68)) = 4.0 ms.
- **Sources:** mayr B.8981.EN p. 15 and 18; method in `studies/stopspec/circuits.py`.
- **Type:** hand sum on maker's data. **Confidence:** medium: it assumes a simple coil without eddy currents (currents in the iron that slow the decay). No published inductance or release current for this brake was found, in two web searches and in the maker's sheet.
- **Affects:** `outside/data.py`; it lowers the priority of measuring the coil itself.

### S9. Angle noise is confirmed and small

- **Claim:** the 12-bit pulse is coarser than the chip's own noise.
- **Value:** noise 0.002 to 0.015° RMS. One 12-bit step is 360 ÷ 4096 = 0.088°, or 0.025° RMS. Speed taken over 5 ms then steps by 1.53 mrad ÷ 5 ms = 0.31 rad/s, a fifth of the 1.5 rad/s limit.
- **Source:** MA600 Rev. 1.0 p. 7. **Type:** maker's specification, hand sum. **Confidence:** high for the chip on its bench magnet, low for a real mounting.
- **Affects:** `outside/sensors.py`. The magnet's mounting error is a question for the angle pages of this library.

### S10. Computer lateness: published numbers support 20 ms, not a perfect 2 ms beat

- **Claim:** a Linux program with ordinary priority can be several orders late, but not 20 ms late in the tests found.

| Setup | Worst lateness | Load and length |
|---|---:|---|
| Raspberry Pi 5, ordinary kernel, ordinary priority | 8.6 to **9.4 ms**, 99 % under 0.6 to 3.1 ms | heavy synthetic load, 10,000 cycles at 250 Hz |
| Same, real-time kernel and real-time priority | 0.16 to **0.23 ms** | same |
| Raspberry Pi 4 with pi3hat and moteus, isolated cores, ordinary kernel | under 0.004 ms start jitter, under 0.1 ms hand-over | 300,000 cycles at 1 kHz |

- **By hand:** 9.4 ms late plus the 2 ms period is 11.4 ms, inside the 18.5 ms after which our simulated drive lets go. 10,000 cycles at 250 Hz are only 40 s, so rarer delays are unknown.
- **Bus:** mjbots measured about 0.74 ms for command and full answer of 12 drives plus a motion sensor, on several buses and a Raspberry Pi 3B+. No worst case is given. Our model uses 0.3 ms for each order and no jitter.
- **Sources:** [arXiv 2604.19275](https://arxiv.org/html/2604.19275) Table 4; [arXiv 2603.07442](https://arxiv.org/html/2603.07442v1) sections III and IV; [mjbots blog, 2020-06-26](https://blog.mjbots.com/2020/06/26/measuring-the-pi3hat-r4-2-performance/). All three were read through page summaries.
- **Type:** measured, by others. **Confidence:** medium.
- **Affects:** `joint/host.py` (`EVERY`, `BUS_S`), `topics/WATCHMORE.md` (its order rules live on this beat).

### S11. Cable coupling: our range reaches the published maximum, with little room

- **Claim:** 20 to 150 pF per metre is reasonable, and the failure point is only 22 % above its top.
- **Value:** a drive maker lists at most 150 pF/m for the power cores of its motor cables, and 100 and 120 pF/m for the signal pairs, at 20 °C. Our filter fails at 183 pF/m with three leads (our simulation).
- **Limits:** these are values inside one cable. A separate health wire beside a motor cable should couple less. The page does not say which column is core to core.
- **Source:** [Beckhoff AX5000 manual, motor cables](https://infosys.beckhoff.com/content/1033/ax5000_usermanual/13129602571.html). **Type:** maker's specification. **Confidence:** medium.
- **Affects:** `outside/data.py` ("cable coupling"), `topics/STOPBOARD.md` line 218.

### S12. The health timer's guess can be designed away

- **Claim:** the timer chip's sheet gives limits only at some capacitor sizes, and we chose one in between.
- **Value:** at 3.3 V: 10 kΩ with 10 nF gives 100 to 110 µs, and 10 kΩ with 100 nF gives 1.0 to 1.1 ms. Our 200 kΩ with 1 nF is not listed, so its factor of 1.15 was read off a curve.
- **Proposal:** 22 kΩ (1 %) with 10 nF (5 %) should give 0.99 × 0.95 × 220 = 207 µs to 1.01 × 1.05 × 242 = 257 µs. The longest healthy gap is 103 µs (vendor code executed). This assumes that the factor at 22 kΩ equals the one at 10 kΩ.
- **Source:** TI SN74LVC1G123, switching characteristics tables 5.8 and 5.9. **Type:** maker's specification, hand sum. **Confidence:** medium.
- **Affects:** `studies/stopspec/limits.json` (`health_lapse_ms`).

### S13. The 100 ms "robot computer quiet" rule never acts first

- **Claim:** the drive's permission runs out long before the board's rule.
- **Value:** permission 20 ms (18.5 ms in the locked prediction) against 100 ms. The board's gentle answer, brake first while the drive holds, therefore never happens on silence. The arm drops instead: 131 mm of hand movement in the prediction, against 65 mm for a planned stop.
- **Source:** `image/settings.py` line 4, `studies/watcher/watcher.c` (`host_s`), `topics/VIRTUALJOINT.md` lines 275 and 276. **Type:** code reading, our simulation. **Confidence:** high.
- **Affects:** `topics/STOPBOARD.md` line 285. A board rule at about 12 ms would come before the permission, but only just after the 11.4 ms in S10, and the brake still needs about 28 ms. Lengthening the permission to about 60 ms would be the other half of a cure. Not simulated.

### S14. The false-stop evidence is far too short

- **Claim:** nothing we have can support the limits as "safe from false stops".
- **Value:** 200 s of real work, 0.056 h, with one false stop. The exact 95 % upper limit for one event is 4.74 events, so up to 85 stops an hour are not excluded. To show under one stop in 100 joint-hours takes about 300 joint-hours without any (3 ÷ 0.01).
- **Source:** healthy-work table in `topics/VIRTUALJOINT.md`. **Type:** our simulation, hand sum. **Confidence:** high. The sum treats runs as independent; they are not, so the truth is less certain still.

## Contradictions with our pages

| File, line | It says | The source or sum says |
|---|---|---|
| `topics/STOPBOARD.md` 255 | test the brake with "at least the largest load", 17.3 N·m | 1.3 times, 22.5 N·m, at least every 8 hours or shift (S6) |
| `topics/STOPBOARD.md` 71, 328; `outside/sensors.py` 3 | MA600, 1 kHz pulses | only after the pin setting is programmed (S3) |
| `topics/STOPBOARD.md` 285 | no word from the robot computer for 100 ms: pause | the drive has already let go after 20 ms (S13) |
| `outside/data.py`, `brake_nm` | "-10 % over 60 C" | the same page of the maker goes on to -20 % and -30 %. `PARTS.md` already admits this |
| `outside/PARTS.md`, "What to buy" | brake times 15 and 20 ms, no condition | only with fast switching and up to 1,200 V on the coil. `STOPBOARD.md` says so |

## What remains unknown

- **The real spread of brake torque and time between units.** No measurements of this brake were found.
- **Lateness of a robot computer over hours,** with cameras and networks running. The published tests last 40 s to 5 min.
- **What the MA600A does as delivered.** No public sheet was found, so this is unverified.
- **Coupling in a real robot cable bundle.** Only values inside single cables were found.
- **How people push on a yielding, moving arm.** The published test used a fixed handle.
- **How well the board can know the neighbour's current** (G18). No source was sought beyond our own pages.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**C1. Push the healthy arm.**
Question: do the four limits survive a person? Why: they decide false stops and supply cuts. Method: play pushes of 60, 100, 140 and 180 N at the hand, up and down, holding and moving, also on a braked arm, on fresh machines with the softest and stiffest gears. By hand: "off its path" trips near 100 N; "angles disagree" trips near 62 N·m only on soft gears. Would change our minds: no trip at 180 N. Load: heavy. Priority: **1**.

**C2. Gentle answer to a silent computer.**
Question: does a longer permission with an earlier board rule shorten the drop? Why: silence now costs 131 mm. Method: permission 60 ms, board rule 12 ms, compare hand movement; repeat with orders up to 9.4 ms late. By hand: somewhere between a planned stop, 65 mm, and today's 131 mm, because no computer is left to order the slowing down. Would change our minds: more false stops than today, or a frozen drive that pushes longer. Load: heavy. Priority: **1**.

**C3. Measure ten brake closings, cold and warm.**
Question: where does our brake lie in 24 to 32 ms? Why: up to 4.3 mm per ms. Method: brake on a bench, no load on any arm, coil current and slip torque recorded with the planned clamp. By hand: 26.5 ms mean. Would change our minds: any closing over 33.9 ms, the earliest timer reset. Load: hardware. Priority: **1**, once parts exist.

**C4. Read one angle chip as delivered.**
Question: does any pin send pulses before setting up, and at what rate after? Method: scope on the pins before any setting is written, and again after programming. By hand: no pulse on an MA600 as delivered, then a 1.0 ms period. Load: hardware, minutes. Priority: **2**.

**C5. Late and uneven orders.**
Question: does jitter cause false stops? Method: draw order delays from the published 99 % and worst values instead of a fixed 0.3 ms. By hand: none from the permission, because 11.4 is under 18.5 ms. Would change our minds: any stop below 10 ms of lateness. Load: light for one machine, heavy for a set. Priority: **2**.

**C6. Coil and clamp.**
Question: does the simple coil sum hold? Method: record the coil current at switch-off with a diode and with the clamp. By hand: 45 ms between the two delays, and 3.4 to 4.5 ms added by the clamp. Would change our minds: over 6 ms added. Load: hardware. Priority: **3**; can be part of C3.

## Sources opened

| Source | What was read |
|---|---|
| mayr B.8981.EN, 23/11/2023 | p. 13 to 19, 25, 26: conditions, torque, friction work, times, run-in, brake test |
| mayr static brake test note, 04/26/2022 | both pages |
| Kendrion INTORQ BFK458, BA 14.0168, 06/2021 | planning notes p. 19, times p. 29, switch-off p. 58 |
| Kendrion BA 86 611..H00, 2021 | p. 10 and 11, torque loss and break-in |
| DGUV FBHM-005, English edition | p. 9 of 13 |
| MPS MA600 Rev. 1.0 | p. 7, factory defaults, PWM and pin tables |
| TI SN74LVC1G123 | pulse duration tables |
| Seo and others 2008 | page summary of the push forces |
| arXiv 2604.19275 and 2603.07442 | page summaries of the timing tables |
| mjbots blog, 2020-06-26 | page summary |
| Beckhoff AX5000 manual, cable page | page summary of the capacitance table |
| Our own files | `outside/data.py`, `boards.py`, `brake.py`, `sensors.py`, `host.py`, `watcher.c`, `circuits.py`, `limits.json`, and the pages named above |

**Could not be opened:** two Czech Technical University and RTLWS papers on Linux CAN delays (no connection), a study by Das and Wang on arm strength (no connection), and a Nexans cable page (moved). The Lapp cable page opened but gives no capacitance.

**Searched without a result:** measured torque or time spread of this kind of brake, measured release currents, and measured brake delay of a collaborative robot joint. One to two general web searches each, so this is weak evidence that none exist.
