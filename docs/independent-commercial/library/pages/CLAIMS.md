# Corrections: CLAIMS, PROJECT-EVIDENCE, CONTROLLERS, CALIBRATION, FLEET, VETO, USEIT, CAPSTONE

*2026-12-23. Reading, stored rows and hand sums only. Nothing was run, built or measured. The eight pages were not edited.*

**The main message of all eight pages stands: buy the open drive, add separate stop parts, and do not build a controller for accuracy alone.** Only one sentence is plainly wrong now, and it is small: the source of a noise figure (N1). The most urgent row is V1 in VETO: older moteus programs did not switch off n1, c1 and x1 boards after a crash.

**Three groups of numbers need a new run before anyone quotes them:** the stopping distances in USEIT, the heat limits at 8:1 and 8.5:1 in CLAIMS and PROJECT-EVIDENCE, and the x1's accuracy at 12 A in CONTROLLERS (N7). The x1 was simulated with an encoder it does not carry.

*Second reading done on 2026-12-23. The last section lists what it changed.*

**Classes.** WRONG NOW: a source contradicts the sentence. NEEDS RERUN: a known fault moves the number, and only a run can give the new one. WEAKER / STRONGER: the evidence supports less or more than the sentence says. STALE LINK: the link leads to the wrong place.

**Check every link when you paste a replacement sentence.** Some are written for the target page, others were changed to open from here.

**Evidence.** Library paths are relative to `library/`. Code paths are relative to `independent/commercial/`. "Checked" is what a reader of this page opened. "Library only" means that I did not reopen the source behind it. Project numbers are simulation or estimates.

**Words.** *Slow noise*: a current reading that wanders. *Code*: the smallest step of a reading. *Permission*: our own time limit in each order; when it ends, the drive lets go. *Yardstick*: the healthy planned stop that a fault is compared with.

## Order of work

1. Fix V1 first, because it concerns safety. Then N1. Neither needs a run.
2. Mark the USEIT distances as waiting for a rerun (U1 to U3).
3. Say which current limit the 8:1 and 8.5:1 results assume (C2, P2).
4. Say that the x1 carries another encoder (N2, N3, N7, N8).
5. The rest are added conditions.

## CLAIMS.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| C1 | 7 | "the two tied, unless the bought drive has more than about 6 to 8 mA of slow current noise per phase" | The limit was found with slow noise alone. A real drive also has fast noise. We now have an estimate to set beside the limit | `pages/SHOWDOWN.md`; `blind/c1-noise-COMPARE.md`. Checked: both, and `studies/showdown/extra.py`, where slow noise is set by itself | "With better settings the two tied, unless the bought drive has more than about 6 to 8 mA of slow current noise per phase. Fast and slow noise were never tested together, so the real limit is probably lower. Below 300 Hz the limit is about 5 to 7 mA, and our estimate for a moteus c1 is about 3 to 10 mA. So it could go either way." Keep the two sentences that follow | WEAKER |
| C2 | 74 | "In the expected case an x1 at 8:1 passes this burst. 8.5:1 clears the drive's heat only." | Both need the delivered 120 A limit. Our settings list says 60 A, and the drive then starts to cut earlier | `pages/THERMAL.md` T3, T4; `code-studies/thermal-REVIEW.md`. Checked: `vendor/moteus/fw/bldc_servo_control.h:1021-1029`: the cut starts from `max_current_A`. The expected case at 60 A is also cut: `thermal-REVIEW.md` 5, 60 − 80 × 0.032 = 57.4 A | "In the expected case an x1 at 8:1 passes this burst at the delivered 120 A limit. There 8.5:1 clears the drive's heat only. With our own 60 A limit, by hand, 8:1 is cut to about 57 A even in the expected case, and the pessimistic case needs about 8.7:1. So use 9:1 or more for the drive." Keep the rest | NEEDS RERUN |
| C3 | 81 | "x1 at 62 A continuous with cooling … I did not recheck those ratings … nobody has measured which is right for this load" | The x1 rating is now traced. It is for 24 V, and it needs more cooling than a 12 V fan. The maker's own code comment gives far less for a stalled motor | `heat/drive.md` 1 and 3. Checked: [maker's post](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/), through a page summary; `vendor/moteus/fw/moteus_hw.cc`, x1 block: "from 36 A to 32 A" | "The maker rates the x1 at 62 A with its best cooling, at 24 V. The post does not say whether the motor turns. A comment in the maker's code gives 36 A for a locked motor with a fan, or 32 A with a more cautious setting. So do not use 62 A for a stalled joint. I did not recheck the S1 and Pro ratings." Keep the product-table sentence, and drop "harsher than the x1 rating" | STRONGER |
| C4 | 40 | "The newest stopped 8 of 704 healthy runs, all at start-up" | True for that set. At the reading noise the maker's code gives for an x1, the same kind of monitor stopped every healthy run | `evlogic/SECOND.md` 4. Checked: `studies/reveinjoint/results/x1-confirmation.json` holds 98 stops with this reason, `RETURN`, the rule that the three phase currents must add up to nearly zero. `code-studies/reveinjoint-REVIEW.md:152` confirms 98 of 98 | "The newest stopped 8 of 704 healthy runs, all at start-up †. In our later joint simulation, with 0.36 A of noise per reading, the project's monitor stopped 98 of 98 healthy runs. Its limit on the sum of the three currents must fit the real noise, which nobody has measured." | WEAKER |
| C5 | 151 | "VESC and S1 support for two simultaneous encoders is unknown here" | ODrive's manual describes two encoders at once: one on the load for position and speed, one on the motor for commutation. The data sheet itself says nothing about it | Checked, through page summaries: [ODrive manual, Dual-Encoder](https://docs.odriverobotics.com/v/latest/manual/hardware-config.html#dual-encoder). The section names no product. [S1 data sheet](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html): its RS485 and SPI inputs cannot be used together | "ODrive's manual describes a set-up with one encoder on the load and one on the motor. It does not name the S1 there, and we did not check whether it catches a one-turn error at startup. VESC support for two simultaneous encoders is **unknown** here." | STRONGER |
| C6 | 169 | "The ones we chose need 24 to 32 ms to grip." | That is an expected range from the maker's mean values. It is not a limit | `blind/brake-time-COMPARE.md`; `brakes/SECOND.md` 3. Checked: both pages | "We expect the ones we chose to grip in 24 to 32 ms. That is not a guaranteed limit. Measure it, and also test the design at 45 ms." | WEAKER |
| C7 | 171 | "Open the supply branch at least 3 ms after the reset" | Right for the drive. For a standing robot an early cut also takes the healthy joints on that branch | `switch/SECOND.md` 2 (3 of 3); `pages/ROBOTSTOP.md`. Checked: both | "**Open the supply branch at least 3 ms after the reset,** never before it or together with it. That could damage a drive ([reset stop](../../topics/RESETSTOP.md)). On a standing robot, wait longer: let the healthy joints steady it first, then cut. How long to wait is not settled." | WEAKER |
| C8 | 170 | "Reset every drive in that limb together." | On a stepping robot, losing a whole leg did far more harm than losing one joint: 22 of 76 fell against 2 of 76. Those runs cut the supply. A reset also takes the drive's torque away, so we expect the same direction | Checked: `topics/ROBOTSTOP.md:3-5`; `switch/SECOND.md` change 1 | Add: "On a robot that stands or steps, brake and reset only the bad drive first. In our simulation 22 of 76 robots fell when a whole leg lost its supply, and 2 of 76 when one joint did." | WEAKER |

## PROJECT-EVIDENCE.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| P1 | 11 | "tied in a later one, if its slow current noise is low" | As C1 | As C1 | "…tied in a later one, if its slow current noise is low. Fast and slow noise were never tested together, and nobody has measured a real drive." | WEAKER |
| P2 | 42 | "Our later model passes the burst at 8:1 in the expected case" | As C2 | As C2 | "Our [later model](../../topics/THERMAL.md) passes the burst at 8:1 in the expected case, at the delivered 120 A limit. With our own 60 A limit it is cut to about 57 A, by hand" | NEEDS RERUN |

## CONTROLLERS.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| N1 | 161 | "Its forum figure for x1 is 0.36 A, or 4.5 codes." | It is not from a forum. It is in the maker's test code, worked out from the sum of three phases: 0.62 ÷ √3 = 0.36 A | Checked: `vendor/moteus/fw/test/simulation_fixture.h:195-201`; `simulation_test.cc:1312`, which names an x1 rig at 18 V; `EVIDENCE-DRIVES.md:33, 200` | "The maker's test code gives 0.36 A per phase for an x1, or 4.5 codes. It is worked out from the sum of the three phases, and no raw data are published." | WRONG NOW |
| N2 | 207 | "Its usual encoder, the AS5047P, answers each request with the angle from the previous request" | True for the n1 and c1 drawings, and the matched run used an n1. The x1 drawing carries an MA600. On paper that chip answers with a fresh angle, but the firmware still turns it one update ahead. So "our mistake" may be what a real x1 does | `followup/x1-encoder-age.md` 1, 2, 4, 6 (its review is not finished). Checked: `vendor/moteus/hw/x1/r1/aux1.kicad_sch:4551`; `hw/c1/r1.2/aux1.kicad_sch:213`; `fw/moteus_controller.cc:512-517`; `studies/faceoff/setups.py:121`; MA600 Rev. 1.0 data sheet: refresh 800 kHz, added latency ±0.5 µs at filter settings 5 to 12. The n1 drawings and the read order are library only | "The encoder on the n1 and c1 drawings, the AS5047P, answers each request with the angle from the *previous* request (datasheet, figure 15)." Keep the rest, then add: "The x1 drawing has another chip, the MA600, whose answer should be fresh. A real x1 may therefore behave more like the row 'angle not late'. Nobody has measured it." | WEAKER |
| N3 | 323 | "The moteus boards may carry another encoder. The maker also fits an MA600." | We now know which board, and on paper how old the angle is | As N2 | "**The x1 carries another encoder.** Its drawing shows an MA600, and on paper its angle is fresh. All x1 rows here used the older angle of an AS5047P, so they may be too kind at 12 A." | STRONGER |
| N7 | 9 | "At 12 A, moteus n1 and x1 stayed under 30 mA even at twice the speed." | The x1 was simulated with an AS5047P's late angle. With a fresh angle the firmware is one update ahead. By hand at 30 kHz: 96 rad/s × 20 ÷ 30,000 = 0.064 rad, and 12 A × 0.064² ÷ 2 = 25 mA. At twice the speed it is four times that, 98 mA | Checked: `studies/faceoff/setups.py:104-107` gives c1, n1 and x1 the same late angle; `results/picks.json`: x1 on M83 at 30 kHz; `bench/motors.json`: 20 pole pairs. The same sum fits the page's own run at 20 kHz: 55 mA by hand, 53 simulated | "At 12 A, moteus n1 stayed under 30 mA even at twice the speed. The x1 did too, but with an encoder it does not carry. With its own chip we expect about 25 mA more at 96 rad/s and about 100 mA more at twice that, by hand. It needs a new run." | NEEDS RERUN |
| N8 | 295 | "The moteus gap was our encoder timing, not its algorithm" | Right for the n1, which was simulated. For an x1 the gap may be real, as in N2 | As N2 | "The moteus gap was our encoder timing, not its algorithm. That holds for n1 and c1. The x1 has another encoder and may really show the gap." | WEAKER |
| N4 | 232 | "For c1, VESC and G431 there is no usable figure." | We now have a paper estimate for the c1. At gain 40 one reading has 14 to 48 mA. The table above sets the c1's limit on motor P at 13 mA as shipped and 47 mA averaged | `blind/c1-noise-COMPARE.md`. Checked: that page and the page's own table, line 219 | "For VESC and G431 there is no usable figure. For the c1 we have only our own estimate, 14 to 48 mA per reading at gain 40. On motor P that means a miss as shipped, and probably a pass with averaging." | STRONGER |
| N5 | 317 | "Vendor code is real." | Our simulated boards leave out a fault that the maker describes. On some r4.8 and later, n1, x1 and r5 boards, one phase reading had a step at zero current. The fix is in our source copy, but in no numbered release | `field/REPORT.md` 1; `open/drives.md` 1. Checked: `vendor/moteus/CHANGELOG.md`, "Unreleased"; the maker's [release list](https://github.com/mjbots/moteus/releases), through a page summary: 1.2.1 is the newest and does not mention the fix | Add: "The maker reports a step near zero current on some n1, x1, r5 and later r4 boards. Our source copy has the fix, but no release had it on 23 December 2026. A bought board may therefore do worse at 50 mA than these tables." | WEAKER |
| N6 | 281 | "ODrive 0.5.6 … MIT" | ODrive's own files are MIT. Nine files of ST's USB library carry ST's own licence, which is not open source | `open/licences.md` 3; `open/SECOND.md` 6. Checked: the files under `vendor/ODrive/Firmware/ThirdParty/STM32_USB_Device_Library/` name SLA0044. Its terms are library only | "MIT for ODrive's own files. Its firmware also contains ST's USB library, under a licence that is not open source. The maker no longer develops the board." | WEAKER |

## CALIBRATION.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| K1 | 157 | "Gear wear, play: Not tested. No suitable open data found" | Still true for data sets. But growth of play has been published: one robot's roll joint reached about 50 arcmin after long use, and its gearbox type averages about 5 | `gears/play.md` 6, 7, 11. Checked: [arXiv 2604.21541](https://arxiv.org/html/2604.21541), section 5.4.2, through a page summary. Hours, load and method are not given, and the joint also has a locking mechanism that takes knocks | "**Not tested.** We found no open recordings. Play can grow: one published robot joint reached about 50 arcmin after long use, against about 5 on average for its gearbox type. Its hours and load are not given, so do not apply the factor to our gear. Repeat the play and friction measurements together" | WEAKER |
| K2 | 155 | "Load on a still joint: Unobservable from motor signals" | A published test with hanging weights points the same way. Motor current missed by 0.164 N·m RMSE and a joint sensor by 0.032, with loads up to about 2 N·m. It supports "poor", not "unobservable" | `reality/actuators.md` F4. Checked: [arXiv 2510.10843](https://arxiv.org/html/2510.10843), through a page summary. The test does not name its actuator. The paper's robot uses mjbots 6:1 units elsewhere. It does not say whether friction was corrected | Add to the evidence cell: "A published test with known weights on a low-ratio actuator points the same way: 0.164 N·m error from current, 0.032 from a joint sensor" | STRONGER |

*K3 was withdrawn by the second reader. See "Checked claims that still stand".*

## FLEET.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| F1 | 76 | "It takes 179 to 432 µs (fastest to 99th percentile) to act on a frame." | That is the c1 at 30 kHz, and the sentence does not say so. The page names the c1 elsewhere (62, 126). The heavy joints use the x1 | `blind/can-latency-COMPARE.md`. Checked: the table in `emulator/README.md`, all three boards | "In our emulator a c1 takes 179 to 432 µs (fastest to 99th percentile) to act on a frame, an n1 130 to 325 µs and an x1 119 to 367 µs, each at its default switching rate." | WEAKER |
| F2 | 105 | "At 20 ms, healthy arms stopped when the computer paused." | We planted that pause, and it was 20 ms long, as long as the time-out. It does not show how often a computer pauses. Our own drive program also has a 20 ms permission, so with it the drive lets go before the 50 ms hold can begin | `followup/permission-time.md` 8, 9, and its review. Checked: `topics/CAPSTONE.md:103`; `joint/image/settings.py:9` | "In our test a planted 20 ms pause stopped healthy arms whose time-out was also 20 ms. We have not measured how often a real computer pauses that long. With our own 20 ms permission in the drive, the drive lets go first and this hold never starts." | WEAKER |
| F3 | 105 | "Set `servo.timeout_mode` to 10 (slow down, then hold)" | For a standing leg the hold is not a stop by itself. In our runs 3 of 24 robots with a carrying hip roll stood, 16 of 24 with a hip pitch and 24 of 24 with a knee | `fall/SECOND.md` 5 (3 of 3). Checked: that page. The stored runs are library only | Add: "On a leg, do not count this hold as a stop. When the carrying joint went silent, 3 of 24 simulated robots stayed up with a hip roll, 16 of 24 with a hip pitch and 24 of 24 with a knee." | WEAKER |
| F4 | 124 | "It then came within 8% for the eight sizes between, up to 7% too fast." | True, but the fitted ten-drive point is itself 7.9% too fast, the worst of all ten | `blind/can-latency-COMPARE.md`. Checked: `studies/fleet/results/arch.json`: 442 Hz against 410 measured | "It then came within 8% for the eight sizes between, up to 7% too fast. The fit is worst at ten drives, 7.9% too fast. No published test covers orders sent without replies." | WEAKER |
| F5 | 125 | "Computer delays beyond a few tens of µs … are not modelled." | Published tests show much larger delays: up to 9.4 ms on an ordinary Linux computer under load, and 13.4 ms on an older one | `followup/permission-time.md`, findings 1 and 2, upheld in its review. The 13.4 ms system already had real-time priority, but no real-time kernel. Library only | "Computer delays beyond a few tens of µs are not modelled. Published tests on heavily loaded Linux computers reached 9.4 ms without real-time priority, and 13.4 ms on an older one with priority but without a real-time kernel. Set the priority first, then add the kernel. Several USB adapters sharing one hub are not modelled either." | WEAKER |

## VETO.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| V1 | 60 | "moteus does switch off when it detects a crash" | True for current firmware. Before release 0.1-20260505 the crash code pulled only the r4's pins, so on n1, c1 and x1 the transistors could stay on. A board bought earlier may still have such a program | `field/REPORT.md` 2. Checked: [release note](https://github.com/mjbots/moteus/releases/tag/0.1-20260505); today's code in `vendor/moteus/fw/moteus_hw.cc`, `MoteusEnsureOff`. The old code is library only | "moteus does switch off when it detects a crash, but on boards other than the r4 only from release 0.1-20260505. Load nothing older than 1.2.1, except our own pinned version, which has the fix. A silent freeze is not a crash." | WEAKER, urgent |
| V2 | 28 | "9 to 65 ms if a watcher must find it alone" | That range is for a slipped angle sensor. For a weak wrong voltage the same kind of board took up to 86 ms | Checked: `topics/USEIT.md:184`. I did not trace the stored runs | "about 1 to 3 ms if the drive reports it. A watcher alone took 9 to 65 ms for a slipped angle sensor, and up to 86 ms for a weak wrong voltage" | WEAKER |
| V3 | 56 | "None possible. The pins … share only general-purpose timers." | True for boards on sale. The firmware can now also run the motor from timer 1, which has such an input. On its own that input would short the windings and not free the motor | `open/drives.md` 5; `open/REVIEW.md` 1; `open/SECOND.md` 1. Library only | "None possible on boards sold today." Keep the explanation, then add: "A changed board could use timer 1, but its stop input alone brakes the motor instead of freeing it, and a braked motor does not hold a load" | WEAKER |
| V4 | 77 | "pinout drawings label it ground on those two boards, but the schematic and board files connect it to reset" | A third source agrees with the files: the maker's older written pin list says reset. The files for r4.9 and r4.10 are not published separately | `field/revisions.md` 1, 2. Library only for the list | Add: "The maker's written pin list from 2024 also says reset. So the drawing is probably wrong, but nobody has published a meter reading." | STRONGER |
| V5 | 82 | "Otherwise a stuck drive's motor energy can push the supply over 200 V." | The rule stands. The figure comes from a model without the surge diodes that sit on n1, c1 and x1 | `field/revisions.md`, contradictions table. Checked: `SMBJ51D` in `vendor/moteus/hw/x1/power_input.kicad_sch` and `hw/n1/moteus_n1.sch`, `SMBJ48D` in `hw/c1/power_input.kicad_sch`; no diode found by search in `studies/resetstop/*.py`; `topics/REGEN.md:35` | "Otherwise a stuck drive's motor energy can push the supply past the drive's limit. Our model gave over 200 V, but it left out the surge diodes on n1, c1 and x1. They lower the peak only while they survive. Another study of ours, with the diodes and a braking drive, still reached 66 to 69 V, above the x1's 54 V ([regen](../../topics/REGEN.md))." | NEEDS RERUN |
| V6 | 82, 98 | "Cut the supply 3 ms after the reset"; "Brake, then reset, then the shared supply cut 3 ms after the reset for failed parts." | As C7. Line 82 reads as exactly 3 ms | As C7 | Line 82: "**Cut the supply at least 3 ms after the reset, never before or together.**" Line 98: "Brake, then reset, then the shared supply cut for failed parts, at least 3 ms after the reset. On a standing robot, cut only after the healthy joints have steadied it. How long to wait is not settled." | WEAKER |

## topics/USEIT.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| U1 | 3, 63, 77, 82–91 | "The hand got 102 mm further after the freeze"; the range 82 to 112 mm | The numbers match the stored run. But the arm has the weight of a 17.28 N·m load and the inertia of one held 0.10 m out, while the hand is 0.4 m out. With the weight at the hand, a frozen stop at top speed gets longer, and stops from rest get shorter | `followup/true-arm.md` and its review; `guesses/SECOND.md` 1 (3 of 3). Checked: `joint/outside/data.py` (`J_LINK = .18`, `G = 17.28`); `studies/fresh2/results/watch.json`. By hand: 17.28 ÷ 9.81 ÷ 0.10 = 17.6 kg, × 0.10² = 0.18 kg·m² | Add under the first table: "These distances are for an arm whose weight sits close to the joint. With the weight at the hand, and the weak brake used here, hand sums give about 138 mm for the frozen case and 74 to 85 mm for the planned stop. A freeze at rest gets shorter, about 8 to 9 mm instead of 13. All need a new run." The 74 to 85 mm still contains the fault of U2 | NEEDS RERUN |
| U2 | 3, 64, 82–91 | "In a planned stop from the same moment it gets 63 mm further" | The simulated computer orders the arm to slow down, but sends no torque for the slowing. A repaired stop is shorter, by hand 8 to 23 mm for today's arm | `code-joint/FIXLIST.md` F3. Checked: `joint/host.py`, `orders()`: after a stop the acceleration sent is always 0 | Add: "The planned stop is probably too long: our computer model leaves out the torque needed to slow the arm. By hand the repair shortens it by 8 to 23 mm, most likely 8 to 15." | NEEDS RERUN |
| U3 | 107, 113 | "The list has 57 faults"; "NOBODY NOTICED: 17" | One entry, "output stage ignores off", plants nothing. The list gives it the value 0, and the code reads 0 as "healthy". It is one of the 17 | `stopboards/SECOND.md` 1; `code-joint/FIXLIST.md` F6. Checked: `joint/cases/faults.py:46, 92`; `joint/cases/more.cpp`, case 8; `studies/fresh2/results/every.json:365`, "finished" | "The list has 57 faults. One of them, 'output stage ignores off', is not really planted yet, so ignore its result." The count of 17 may stay the same after the repair, because nobody orders "off" in that run | NEEDS RERUN |
| U4 | 14 | "It takes time to **grip**, 28 ms here." | Our expected range is 24 to 32 ms, and that is not a limit | As C6 | "It takes time to **grip**, 28 ms here. We expect 24 to 32 ms from the real one, and nobody has measured it." | WEAKER |

## topics/CAPSTONE.md

| # | Line | Sentence now (short) | What is wrong or unsupported | Evidence | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| S1 | 7 | "Our later stop board expects 24 to 32 ms, so expect more travel." | As C6 | As C6 | "Our later [stop board](STOPBOARD.md) expects 24 to 32 ms, and that is not a guaranteed limit, so expect more travel." | WEAKER |
| S2 | 33, 102 | Pressing from motor current, "2.3 N" against "2.9 N"; "No false stops in 144 healthy runs" | Every drive had 0.6 code of reading noise. That is our guess and the kind case. The maker's figures for sister boards are about 2 to 4.7 codes | Our own CONTROLLERS lines 111 and 161. Checked: `bench/bm.py:83` (`noise_codes: .6`) and `studies/capstone/sim.py`, `unit()`, which uses it | Add to "What this does not show": "**Current noise was our kind guess, 0.6 code on every drive.** The maker's figures for n1 and x1 are three to eight times larger. Pressing from motor current and the false-stop count should be run again with them." | NEEDS RERUN |

*S3 was withdrawn by the second reader. CAPSTONE 103 and 114 already say that the equal 20 ms was our own setting. The fault is in the pages that quote it: FLEET 105 (F2) and PROTECTION 150.*

## Checked claims that still stand

- **CLAIMS 3, 5; PROJECT-EVIDENCE 3:** no project note shows an open bought drive losing a task to a custom one. Nothing in the library contradicts it.
- **CLAIMS 15, 157, 159; VETO 3, 21; PROJECT-EVIDENCE 7:** no moteus connector reaches the gate controls, and pin 2 is reset. A separate estimate gave 15.5 µs against our 14.9, so "about 15 µs" stands. The 61 µs stays our worst case, not a guaranteed maximum (`blind/stm32-reset-COMPARE.md`).
- **CLAIMS 78:** the maker's advice of at most eight cells for sharp braking. Checked in `electrical-setup.md`: 8S, 33.6 V peak.
- **CLAIMS 79:** landing forces of 466, 549, 627 and 698 N. They match `topics/REVENEW.md:32-35`.
- **CLAIMS 164:** the moteus time-out acts in position mode and in "stay within bounds" mode only. Checked in `bldc_servo_control.h`, near line 1805.
- **CLAIMS 173:** after a reset only the brake holds the load. `brakes/SECOND.md` and `gears/SECOND.md` agree.
- **PROJECT-EVIDENCE 131:** first a bare board, then an unloaded motor, never a raised load. `bench/SECOND.md` agrees.
- **CONTROLLERS 7, 11:** n1 and x1 can miss the wander limit at the maker's noise. The source of the x1 figure changes (N1), not its size.
- **CONTROLLERS 279:** current mode has no command time-out. `patches/SECOND.md` 6 agrees, and adds four more modes to avoid.
- **CALIBRATION 3, 91:** a steady zero matters more than fine steps. No library source contradicts it, and none tested finer steps.
- **CALIBRATION 37:** physics first, plus a learned correction, is the safe choice. A learned model alone beat the physics model alone by 10 to 22% on one harmonic arm. That is no exception. On joint 2, the only joint where all three were compared, physics plus a network did best: 2.33 and 2.42 N·m, against 2.40 and 2.51 for the network and 2.68 and 2.89 for physics ([arXiv 2310.16688](https://arxiv.org/html/2310.16688), through a page summary).
- **CALIBRATION 122:** about one minute of new data repairs an old fit. Another arm needed 43 s (`reality/actuators.md` F7).
- **FLEET 3, 15–45:** ordinary CAN FD is enough when each drive holds its own stiffness. The force and tilt tables already contain the queue and the drive's delay (`blind/can-latency-COMPARE.md`).
- **VETO 57:** VESC's watchdog times match `topics/WATCHDOG.md:166`.
- **VETO 75, 79, 81, 83:** filter, hold until restart, test at each start, and position loss after a reset. The library adds a lock after every start (`patches/SECOND.md` 1).
- **USEIT 63, 64, 69:** 102, 63 and 109 mm match the stored run. The wait is for the model, not for the copying.
- **USEIT 71:** the brake decides most of the distance. All later work agrees.
- **CAPSTONE 5:** the travel distances of its three-joint arm do not have the inertia fault of U1. That arm has real link masses (`followup/true-arm.md`; its review did not check this row).
- **CAPSTONE 11:** 24 and 4.5 false drops per 500 hours match `topics/WATCHER.md:44-45`.
- **Links:** every link from these eight pages to a file in the repository leads to an existing file. I did not test section anchors or every web link.

## What this page does not cover

- The 21 recomputed sums in CLAIMS and the tables in CONTROLLERS were not worked out again. The library has no code review of the comparison in CONTROLLERS, of the arm study in CAPSTONE, or of the fleet and calibration programs. A row missing here is therefore not proof that those are right.
- Prices were not refreshed.
- Several outside pages were read through a tool that summarises, so their wording may differ.
- The second reader did not reopen every STRONGER row, nor the list of claims that still stand.
- The encoder rows (N2, N3, N7, N8) rest on drawings, data sheets, code and hand sums. No x1 was looked at or measured.

## Changed by the second reader

*2026-12-23. Reading and hand sums. Nothing was run.*

**Withdrawn**
- **K3.** The paper it cites supports the sentence in CALIBRATION instead of weakening it.
- **S3.** The page already says it.

**Class lowered from WRONG NOW to WEAKER**
- **V1.** The sentence is true for the firmware we advise and false only for older programs. It stays first in the order of work.
- **F1.** The numbers are right. Only the board's name is missing on that line.

**Replacements corrected**
- **N2, N3.** They said that the age of the x1's angle is unknown. A newer library page and the MA600 data sheet say it is fresh.
- **C2, P2.** With our 60 A limit, 8:1 is cut even in the expected case. The first version named only the pessimistic one.
- **C1, P1.** Fast noise was tested, but never together with slow noise. C1 now compares limit and estimate in the same band.
- **C5.** The dual-encoder text is in ODrive's manual, not in the S1 data sheet, and it names no product.
- **C3.** The first version treated 62 A as a rating for a turning motor. The maker does not say.
- **C4.** The run has been reviewed since, and the rule that stopped it is now named.
- **F5.** The 13.4 ms system already had real-time priority, so priority alone is not the cure.
- **K1, K2.** Limits of the two papers added. K2's paper does not name the tested actuator.
- **V5, V6, C7, F3, U1.** Missing figures or conditions added.

**Rows the first reader missed**
- **N7 and N8,** the x1's accuracy at 12 A.
- **C8,** resetting a whole limb on a robot that stands or steps.
- **VETO 82,** now part of V6.

**Opened again and kept:** C6, F2, F4, N1, N4, N5, N6, S1, S2, U2, U3, U4 and V2. V3 was compared with its library pages only.
