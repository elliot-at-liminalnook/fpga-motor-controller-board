# Testing and commissioning: collector B

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

*2026-12-23. Desk study: nothing here was built, run or measured by us. Collector B looked in open projects' test rigs, bring-up pages and failure reports.*

**Conclusion.** The strongest lesson is not about more tests. It is about tests that could not have failed: a soft bench supply hid a fault, a tester was blamed, a filter was checked against its own formula. So test with the real power switch, compare with something independent, and plant a fault to prove the test can say no.

**How sources were read.** "Read in full text" means I searched and read the document's own words. "Read as a summary" means a web tool summarised the opened page, so check the wording before quoting. Code was read in the local vendor copy, not run.

**Strength.** Strong: measured, or agreed by independent sources. Medium: one good case. Folklore: repeated without data. A single accident proves that something can happen, not how often.

## The ten rules

### 1. Test switch-on with the real switch and the real source, cold, as well as with a bench supply

- **Number:** in the WIRE spacecraft, the bench supply rose in 150-200 ms. The harmful pulse lasted about 2 ms. The supply was 75 to 100 times too slow to show it (150/2 = 75, 200/2 = 100).
- **Why it works:** a relay or electronic switch applies power fast. Logic chips can put out wrong signals until their clock and internal supply have started. A slowly rising supply may let the logic settle before the output stage has enough voltage to act.
- **What failed:** the box fired its explosive release at first power-on in orbit and the science mission was lost. The board said a relay in front of the same bench supply would have found it. The effect also depended on how long the chip had been unpowered.
- **When it fails:** a few clean starts do not cover every temperature, off-time or supply. A fast edge can also cause an over-voltage spike, so begin with a dummy load.
- **Strength:** strong for the mechanism (reproduced on an engineering unit). Medium as a rule for robots.
- **Source:** [NASA WIRE Mishap Board Report, vol. 1](https://llis.nasa.gov/llis_lib/pdf/1009462main1_0637-mr.pdf), pp. 17-22, read in full text. Robot-drive relative: older moteus firmware could stop with an internal error if commanded within a few ms of power-on ([release notes post, 2023-07-14](https://blog.mjbots.com/2023/07/14/moteus-firmware-releases/), read as a summary).
- **Check in under an hour:** use the stop board alone, with resistors in place of the brake coil and the drive's reset input. Record supply, logic supply and each output on a scope. Do 10 starts through the real switch, some after a long time off, then 10 switch-offs. Pass: no output leaves its safe state at any time.
- **Affects:** topics/STOPBOARD.md ("Power-up and restart"), topics/ROBOTSTOP.md.

### 2. Do not blame the test equipment until you have reproduced the odd result and explained it

- **Number:** one unexplained event is enough to hold the test. If about 2% of boards fail the same check, suspect the design as well as the parts.
- **Why it works:** a rare fault usually shows itself first as a "glitch".
- **What failed:**
  - WIRE's tester tripped at power-on during integration. The team put it down to an over-sensitive tester. The board says it was possibly the real fault.
  - About 2% of moteus boards failed the factory check for current-sensor noise, and swapping parts rarely helped. The cause was a chip fault that the maker had added to its errata (its list of known chip faults) in March 2023. Running the converters in step removed most of the extra noise; one channel stayed noisier.
  - On the space station's Robonaut, two suspect cards were sent to Earth and passed. The project manager later named a missing ground path. The ground robots were a different version, which made it hard to find.
- **When it fails:** testers do go wrong. Prove it by swapping the tester or feeding it a known signal.
- **Strength:** strong: three independent cases, though Robonaut's repair was not confirmed.
- **Source:** WIRE report p. 20 (full text). [moteus converter noise, part 2](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/) and [IEEE Spectrum on Robonaut](https://spectrum.ieee.org/robonaut-has-been-broken-for-years-and-now-nasa-is-bringing-it-home) (summaries).
- **Check in under an hour:** list every odd event so far with three columns: reproduced, cause shown, fix proven. Search the current errata sheet of each chip involved.
- **Affects:** topics/BENCHDAY.md, topics/FIRSTJOINT.md.

### 3. Check each result against an independent answer, never against the formula that produced it

- **Number:** moteus's encoder filter, set to 100 Hz, really cut off at about 248 Hz, 2.48 times too high. The derivation dates from 2021 and was corrected in July 2025.
- **Why it works:** code and test share the same mistake if both come from the same derivation. Here the author had confused two definitions of filter frequency. The motors still ran, so nothing looked broken.
- **What fixed it:** a tool that feeds in sine waves and compares the output size with the textbook response. The current test fails if the gain is more than 5% off for ordinary encoders, or 12-13% for Hall sensors.
- **When it fails:** the "independent" answer may copy the same source or model. A match in simulation says nothing about parts the model leaves out.
- **Strength:** strong: a known error, with a repeatable test.
- **Source:** [Correcting the encoder filter frequency](https://blog.mjbots.com/2025/07/24/correcting-the-encoder-filter-frequency/) (summary); test code `fw/test/encoder_bw_regression_test.py` (read).
- **Check in under an hour:** for one setting, write down its exact definition, a hand value and a tolerance before looking at the output. For a filter, compare one point at the cut-off: the gain should be 0.707.
- **Affects:** independent/commercial/joint/outside/data.py; every simulation page that quotes a bandwidth.

### 4. Prove each protection by causing its fault at low energy, including a wrong setting

- **Number:** two bad cases per protection: the part missing, and the part present but set wrongly.
- **Why it works:** a normal run never uses the protection. Only a planted fault shows that it detects, acts and reports.
- **Example:** ODrive's test brakes a motor from 15 turns/s three ways: brake resistor working, resistor disabled, and resistance falsely set to 100 ohm. The last two must end in the named over-regeneration error. (Regeneration is a braking motor pushing energy back into the supply.)
- **When it fails:** the planted fault may differ from the real one. A test at low energy does not prove that the part survives full energy. Never plant a fault on a loaded joint or near a person.
- **Strength:** medium: sound practice in released test code, supported by WIRE's advice to test for abnormal behaviour (p. 22). I found no published count of faults caught this way.
- **Source:** ODrive `tools/odrive/tests/closed_loop_test.py`, class `TestRegenProtection`, lines 120-193 (read).
- **Check in under an hour:** on the stop board with dummy loads, remove one input at a time: watch signal, sensor, logic supply. Record what trips, how long it takes and what it reports.
- **Affects:** topics/STOPBOARD.md, topics/REGEN.md, topics/WATCHDOG.md.

### 5. Turn every failure into a saved recording that is replayed on every firmware change, with limits on both sides

- **Number:** set the limit about 20% above today's result, and also fail if the result falls below half the limit.
- **Why it works:** the bug cannot quietly return. The lower limit catches a broken test, for example one that reads zeros and "passes" perfectly.
- **Example:** moteus replays 10 saved Hall-sensor data sets, including real-motor recordings. One came from hardware running at a steady 1 Hz, the condition that exposed about 2% speed ripple.
- **Three layers:** replay and simulation on a PC for every change; a motor-against-motor bench for every release; a short check of every board built. moteus uses all three.
- **When it fails:** a recording is open loop: the motor cannot react to the new code. moteus's simulated motor leaves out cogging (magnetic notchiness), iron loss and encoder noise.
- **Strength:** strong as established practice; the 20% figure is one project's choice.
- **Source:** `fw/test/hall_regression_test.py` and `utils/firmware_validate.py` (read); [Host side simulation for regression tests](https://blog.mjbots.com/2026/06/18/host-side-spmsm-simulation-for-regression-tests/) (summary). Board check: converter-noise post in rule 2.
- **Check in under an hour:** pick the last bug fixed. Is there a saved input that fails on the old code and passes on the new?
- **Affects:** topics/BOARDFIRMWARE.md, topics/FORK.md.

### 6. After any firmware update, re-measure what the software tests cannot see: zero-current offset, switching edges and heat

- **Number:** compare at least three readings before and after: each phase current at zero, one switching edge, and temperature at one fixed load.
- **Why it works:** an update can change the power stage while every motion test still passes.
- **What failed:**
  - A moteus update chose the wrong gate-drive table for the n1, so its transistors switched harder than designed. Damage was mainly seen at 36 V or more with poor phase soldering. The author doubts that any reasonable set of regular tests would have caught it. An outside user and a line-by-line audit both found it.
  - The current changelog reports another case: repeating the current-sensor self-calibration at each enable left an offset step on some units. It was most visible on the n1 since firmware 1.1.0. The affected list includes the x1. The fix is under "Unreleased" in our copy.
- **When it fails:** readings from one unit miss faults that affect only some units.
- **Strength:** strong that it happens; medium for this exact list of three.
- **Source:** [moteus-n1 gate drive strength fix](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) (summary); vendor `moteus/CHANGELOG.md`, firmware "Unreleased" (read).
- **Check in under an hour:** with no motor motion, enable and disable 20 times and record the three phase currents each time. Look for steps between enables, not only the average.
- **Affects:** topics/LATEST.md, topics/CURRENTCHECK.md, topics/QUIETFW.md. The virtual joint uses an x1.

### 7. If a motor grows weak and hot, test for a moved encoder magnet before changing gains

- **Number:** in one build, 2 of 12 motors faded this way. Glueing the magnets cured them; the builder confirmed it six days later.
- **Why it works:** the drive uses the magnet's angle to aim its current. If the magnet slips, the same current makes less torque and more heat. With 20 pole pairs, as planned here, 90 electrical degrees is only 90/20 = 4.5° of shaft. At that slip useful torque is zero.
- **When it fails:** encoder noise, magnet heating and current limits look similar. Another user in the same thread had firm magnets and no answer. Restarting can hide the fault if the drive finds its angle again at start.
- **Strength:** medium: a user report with a confirmed cure, plus simple geometry.
- **Source:** [ODrive forum, motor becomes weak over time](https://discourse.odriverobotics.com/t/bldc-motor-becomes-weak-over-time/7643) (summary). Pole-pair count: library/procedures/start-angle.md.
- **Check in under an hour:** paint a line across magnet and shaft. Save the calibration offset, run a bare, guarded motor, calibrate again with the motor free, and compare. Allow 1° of shaft at most: 20 electrical degrees, a torque loss of 1 - cos 20° = 6%. The 1° limit is our estimate.
- **Affects:** topics/FIRSTJOINT.md, library/procedures/start-angle.md.

### 8. Choose a torque sensor to fit the load, and check it with a known weight on the day

- **Number:** moteus's first motor bench had a much oversized sensor, with an error worse than 0.2 N.m. Its own pass limit for torque is 0.15 N.m, on tests that make only 0.1-0.2 N.m.
- **Why it works:** sensor makers usually state error as a share of full range (general reasoning, check your sheet), not of the load you apply. An error as large as the signal can hide a real fault.
- **When it fails:** a sensor sized tightly breaks under a jerk or a stop against the brake. Our joint needs both: 17.3 N.m of load, and small friction torques. That may take two sensors.
- **Strength:** strong: measured by the rig's owner, and it follows from how sensors are specified.
- **Source:** [Improved dynamometer](https://blog.mjbots.com/2025/06/03/improved-dynamometer/) (summary); `utils/dynamometer_drive.cc`, `ValidateCurrentMode` (read). The [MIT motor-testing guide](https://evt.mit.edu/textbooks/Dynos_for_Dummies.pdf) §3.2.4 also says to check every sensor, torque with a torque wrench (full text).
- **Check in under an hour:** unpowered, hang a known mass on a measured arm. 1.00 kg at 0.400 m gives 1.00 × 9.81 × 0.400 = 3.92 N.m. Load up, unload, repeat on the other side. Note zero before and after.
- **Affects:** topics/TORQUECELL.md, topics/FORCESENSOR.md.

### 9. Run a life test for longer than 10 hours on a realistic load, stopping to measure play and efficiency

- **Number:** in a 57-hour test of two printed 7.5:1 actuators, efficiency fell for 8-10 hours, levelled off 3.5% lower, then recovered. Play grew steadily, about 0.25 mrad per hour per actuator.
- **Why it works:** wear shows as a trend. A one-hour burn-in would have seen neither the recovery nor the play growth clearly.
- **What it means at a hand:** 13 mrad of added play per actuator, 0.4 m out, is 0.013 × 0.4 = 5.2 mm. That is an illustration from plastic gears, not a forecast for our metal gear.
- **When it fails:** smooth cycling misses impacts. A small robot passed 5,000 jumps in 5 hours, yet its gearboxes broke in drops from 0.75 m with the motors on.
- **Strength:** strong for "wear is not a straight line" (measured); medium for 10 hours, which comes from plastic gears.
- **Source:** [Open-source printed actuators](https://arxiv.org/pdf/2202.12395) §3.5 and §4.5; [Q8bot](https://arxiv.org/pdf/2508.01149) §III-B and Table III (both full text). [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249) §IV-C ran 60 hours, stopping hourly for the first 12 (summary).
- **Check in under an hour:** not possible. In an hour you can only record the starting play and no-load current that the test will need.
- **Affects:** topics/GEARING.md, library/upkeep/.

### 10. Bring up in stages, one new thing at a time, and give braking energy somewhere to go before the first fast stop

- **Number:** a TI motor-board guide uses at least 6 V with the motor disconnected, checks the 3.3 V logic supply, then connects the motor at 8 V from a current-limited supply. These voltages suit that board only.
- **Order:** logic alone; dummy load; bare motor, guarded; motor with gear; joint without a load; loaded joint with a mechanical support under it. Test modules apart before joining them.
- **Why it works:** when something fails, only one thing is new. Low voltage and limited current also reduce the damage.
- **The trap:** a current limit restricts what the supply gives. It does not absorb what a braking motor sends back. The MIT guide warns that this can damage many lab supplies.
- **When it fails:** a tight current limit can sag the supply and create false faults. A pass at low voltage says little about switching spikes at 37.8 V.
- **Strength:** strong: a chip maker, a university lab and an open robot leg project agree on the parts of it. The full six-step order is our synthesis.
- **Source:** [TI TIDUCL0](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86) §8.1.3 (summary); MIT guide §3.1.3-3.1.4 (full text); [open robot leg tests](https://opensim2real.github.io/os2r-superbuild/docs/open_sim2real/physical_monopod/hardware_documentation/physical/basic_tests_leg.html) (summary).
- **Check in under an hour:** on paper. For each stage write what is new, the pass number, and where braking energy goes. A blank box means the stage is not ready.
- **Affects:** topics/FIRSTJOINT.md, topics/BENCHDAY.md, topics/REGEN.md.

## Rules rejected, and why

| Candidate | Why not |
|---|---|
| "Burn in every board for 24 or 48 hours" | I found no open robot project with data for a duration. A short check of each board plus rule 9 is better supported. |
| "A current-limited supply makes first tests safe" | Half true and misleading: see the trap in rule 10. |
| "If the full test suite passes, ship it" | Contradicted by the gate-drive case in rule 6. |
| "Fault 33 means a dead moteus drive" | Too strong. The maker's page says the under-voltage kind is recoverable, and most other kinds mean damage (`docs/troubleshooting/gate-driver-faults.md`). Read the detailed flags first. |
| "Loose connectors cause most robot failures" | Plausible, and the moteus manual warns of it. I found single stories but no counts. |
| "Always practise in the final set-up, on battery" | Good advice, weak proof. One DARPA Robotics Challenge team had to change well-tested settings on the day, and only guessed that first use of a battery was why ([Atkeson et al.](http://chenggang-liu.com/publications/jfr-what.pdf) §2.2, full text). Rule 1 has the stronger case. |
| "Log everything at 3 kHz" | The MIT guide suggests 3 kHz for finding controller faults, 500 Hz for torque-speed curves and about 100 Hz as a minimum (§3.2.4). It gives these as opinion. A 2 ms pulse needs a scope: 3 kHz gives only 6 samples. |
| "Plot the commanded path before tuning gains" | A good rule from a real case: a walking robot's legs scooted because the [commanded speed jumped](https://blog.mjbots.com/2020/06/05/improved-swing-trajectory/). It belongs in the control chapter. |
| "Expect the torque constant to be below the data sheet" | [One paper](https://arxiv.org/html/2404.05039) §II-D reports this for three actuators, with values only in a figure. Units also differ between makers. Measure it; do not assume a direction. |

## Gaps

- I found no published failure rate per test stage for open robot drives. I ran fewer than 20 general web searches, in English only.
- I found no published power-on test of a robot brake or stop board. This was not a dedicated search.
- No source gives acceptance limits for a complete geared joint that we could simply adopt.

## Experiment card

- **Question:** does any stop-board output leave its safe state while power rises or falls?
- **Why it matters:** a pulse there could release the brake or enable the drive.
- **Method:** rule 1's check, comparing a slow bench supply with the real switch. Dummy loads only.
- **Expected by hand:** no pulse. If one exists and lasts 2 ms like WIRE's, it is 2/24 = 1/12 of the brake's fastest listed time of 24 ms. The brake may not move, but its release time is unverified here, and the drive's reset input could still react.
- **Would change our minds:** any pulse on the brake or reset output, however short.
- **Load:** hardware. **Priority:** high, once a board exists.
