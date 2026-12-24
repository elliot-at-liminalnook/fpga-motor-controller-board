# Testing and commissioning rules: challenge to collectors A and B

**No rule is wrong at its core, but only 3 of the 20 survive as written. 16 need a condition and 1 leaves the top list. Four pairs say the same thing, so 20 rules become 16.**

The three corrections that matter most:

1. **Counting clean stops is the expensive way to prove a brake.** 300 clean stops support "fewer than 1 in 100 fail". About 20 *timed* stops can support a similar claim about lateness. The brake maker also limits the number of hard stops.
2. **A long run is not a life test.** Both collectors give hours (10, 100, 350). NASA Goddard's own rule is at least twice the expected life, in representative motion. Neither collector cites it, although it is in a document A used.
3. **Both missed the regular brake holding test.** The German insurers' sheet asks for 1.3 times the load, after 8 hours or a shift at the latest.

*2026-12-23. Desk study: nothing was run or measured by us. Joint numbers are simulation, makers' figures or hand sums.*

## How the sources were checked

- **Read in the document's own text:** the server-failure study (Yuan), the Goddard rules, the WIRE report, the Aerospace checklist, the MIT motor-bench guide, UKAS LAB 48, IEEE 112, the printed-actuator paper, Q8bot, Atkeson, the DGUV sheet, the mayr brake sheet, and the moteus and ODrive code. For long documents I read the cited parts, not every page.
- **Read as a tool's summary of the opened page:** NIST, Texas Instruments, mjbots posts, the ODrive forum and manual, ABB, IEEE Spectrum, Berkeley Humanoid Lite, OSHA, the NIST robot-stopping paper and the open robot leg page.
- **Could not be opened:** the Quality Digest page (A3). The formula does not depend on it.

## Verdicts on collector A

| # | Rule | Verdict | Strength after checking |
|---|---|---|---|
| A1 | Trigger every fault path | **Keep**, merge with B4 | Strong |
| A2 | One layer at a time, low voltage first | **Keep with condition**, merge with B10 | Strong for the order, medium for the voltages |
| A3 | 0 failures in n proves only 3/n | **Keep with condition** | Strong |
| A4 | Check the sign of every loop | **Keep with condition** | Strong |
| A5 | Test as you will use it | **Keep with condition**, B1 is its best example | Strong as practice |
| A6 | Tighten the limit by the error | **Keep** | Strong |
| A7 | Log command, measurement and supply | **Keep with condition** | Medium |
| A8 | Repeat a reference test | **Keep with condition** | Medium to strong, not "two bodies" |
| A9 | Motor against motor, fit the sensor | **Keep with condition**, merge with B8 | Medium |
| A10 | Failure-free hours at the end | **Keep with condition**, merge with B9 | Medium |

### A1. Trigger every fault path

- **Source says it:** yes. Yuan gives 92 % (Finding 10) and 58 % (introduction). Aerospace items 11.18 to 11.20 ask for the right end state, on the real flight hardware.
- **Independent:** yes, two fields and two methods.
- **Where it fails:** a planted fault must be able to fail the test. See the moteus torque check under B8, where a dead motor would pass some steps.
- **At our size:** holds. Start on dummy loads. A planted fault on the loaded joint drops 17.3 N·m.

### A2. One layer at a time, at low voltage

- **Source says it:** partly. TIDUF28 starts at 24 V on a 320 V design. TIDUCL0 uses at least 6 V, then 8 V with a current limit. SPRACO3 gives **no voltage**; it only says to raise the bus gradually.
- **Independent:** one maker, as A admits. The MIT guide and the open robot leg page support testing parts first, but neither gives a bring-up voltage.
- **Where it fails:** a low current limit can make the supply sag. moteus documents this as a recoverable under-voltage fault (fault 33 with `uvlo`), so the "fault" may be your supply.
- **At our size:** 12 V is above the listed 10 V minimum. Switching spikes, heat and braking energy still need a separate pass at 37.8 V.
- **Condition:** add "then repeat every power test at full voltage".

### A3. Zero failures in n tries

- **Source says it:** yes. NIST's zero-failure factors are 2.30 (90 %) and 3.00 (95 %). A's table and the 33 h and 800 h sums are correct.
- **The brake limits the count.** The size 80 brake allows at most 200 J per stop. At that energy and up to 2500 rpm the maker lists 1000 stops. It also calls the brake unsuitable for repeated stopping in normal cycles (mayr B.8981.EN, sections 5.2.3 and 6.1, pages 16 and 19; maker's specification).
- **So A's 3000-stop row could use up the brake.** Our load alone carries about 35 J at 10 rad/s: 17.3 / (9.81 × 0.4) = 4.4 kg, and ½ × 4.4 × (10 × 0.4)² = 35 J. The rotor's energy is extra and its inertia is unpublished. The maker gives no stop count for lighter stops.
- **The gear pays too.** Our simulation puts 84 N·m on the gear in a full-speed brake stop.
- **Condition:** use 3/n for yes-or-no events, such as "did the output switch?". For lateness, use missed rule M1.

### A4. Sign of every loop

- **Source says it:** yes, Goddard rule 1.07, including the independent observer. The TI step is weaker support: it is fault-finding for a motor that will not turn.
- **Where it fails:** A's one-hour check says to disconnect the motor supply and read the angle sensors. I found no separate logic supply in the moteus documents, so an unpowered x1 probably reads nothing. **Condition:** power the drive at low voltage with its output stopped, or read the sensor with another device.
- **At our size:** holds. A drive may find its own phase order, but that does not check the joint sensor's sign or the stop board's.

### A5. Test it as you will use it

- **Source says it:** yes. Goddard rule 1.09 also asks teams to list the differences and judge the risk.
- **Counter-example:** in the DARPA Robotics Challenge, several teams missed bugs despite careful copies of the course. Behaviours also failed on setups meant to be identical (Atkeson, section 2.2 and the software-bug discussion). A perfect copy is still one condition.
- **Condition:** also vary the setup a little. See M4.
- **At our size:** "a battery absorbs braking energy" is not always true. A full pack, or one whose protection has opened, may not. Test at full charge.

### A6. Tighten the limit by the error

- **Source says it:** yes. UKAS LAB 48, pages 7 and 8: 50 % at the limit, 2.5 % with a guard band equal to the 95 % error. A also states the two-sided limit on this correctly.
- **Independent:** one source, but it is accepted laboratory practice.
- **Where it fails:** it covers measurement error only. It does not cover the next brake being slower. The maker's ±20 % on switching time needs its own allowance.
- **At our size:** holds at any size.

### A7. Log command, measurement and supply together

- **Source says it:** partly. The MIT list asks for torque, speed, voltage and current. It calls the command only "sometimes useful". A should present the command as our addition.
- **Yuan's 84 % is about event messages** in server logs, not about sampled currents. It is weak support here.
- **Better support, missed:** Goddard rule 2.27 asks for basic health data to be recorded outside the spacecraft's own telemetry, fast enough to diagnose power events. It is in the document A already cites, but A did not use it.
- **At our size:** 3 kHz from 24 drives over the bus is unlikely to be practical (our judgement). **Condition:** keep the fast record inside each drive or stop board, and send it after the fault. A 2 ms pulse needs an oscilloscope.

### A8. Repeat a reference test

- **Source says it:** NIST does: 3 to 5 centre points, at the start, the end and evenly between, not randomized.
- **Independence is overstated.** IEEE 112 supports only the 1 °C in 30 minutes rule and the highest-load-first order. It does not ask for a repeated reference. So the headline rule has **one** source.
- **Where it fails:** highest-load-first is for efficiency tests of induction motors, where it keeps the winding temperature steady (our reading). For a first run of new hardware it conflicts with A2. **Condition:** go upwards on the first run, downwards only for later measuring runs.

### A9. Motor against motor

- **Source says it:** yes for the 2 s ramps, and the guide says the times are free to choose. IEEE 112 does say ±0.2 % of full scale.
- **At our size the example is out of date.** A uses a 50 N·m sensor. Our [parts page](../../../../independent/commercial/joint/outside/PARTS.md) rejects that size, because a brake stop puts 84 N·m on it (simulation) and it is destroyed at 75 N·m.
- **Corrected sum:** the chosen 100 N·m flange, at 0.3 %, gives 0.3 N·m. That is 1.7 % of 17.3 N·m: good for load, poor for friction.
- **Condition:** plan two sensors, a large one for stops and a small one for friction.

### A10. Failure-free hours

- **Source says it:** yes. Goddard 2.01 gives 1000 hours with the last 350 failure-free. Rule 3.11 gives 72, 48 and 36 hours by mission class. The August 2025 edition calls its rules guidelines, not requirements.
- **For scale, from real robots:** a study of rescue and military ground robots found a mean time between failures of only 6 to 20 hours ([Carlson's thesis, abstract](https://digitalcommons.usf.edu/etd/980)). It is old and covers tracked and wheeled machines. Still, 100 clean hours would be well above that record.
- **Condition:** separate the two aims. Software gets one long run without a restart. Wear gets a life test (M2).

## Verdicts on collector B

| # | Rule | Verdict | Strength after checking |
|---|---|---|---|
| B1 | Test switch-on with the real switch | **Keep** | Strong for the mechanism |
| B2 | Do not blame the tester | **Keep with condition** | Medium to strong |
| B3 | Check against an independent answer | **Keep with condition** | Medium to strong |
| B4 | Cause each fault, and a wrong setting | **Keep with condition**, merge with A1 | Strong once merged |
| B5 | Replay every failure, limits on both sides | **Keep with condition** | Medium to strong |
| B6 | Re-measure after a firmware update | **Keep with condition** | Medium |
| B7 | Weak and hot: suspect the magnet | **Reject from the top list**, move to fault-finding | Medium |
| B8 | Fit the torque sensor, check with a weight | **Keep with condition**, merge with A9 | Medium, not strong |
| B9 | Life test over 10 hours | **Keep with condition**, merge with A10 | Strong that wear is not a straight line; weak for 10 h |
| B10 | Stages, and a path for braking energy | **Keep with condition**, merge with A2 | Strong |

### B1. Real switch, cold

- **Source says it:** yes, on every point: 150 to 200 ms against 2 ms, the relay remark, and the effect of time spent unpowered (pages 19 to 21).
- **Add:** the board also says switch-**off** may matter, and advises two separate actions before anything irreversible.
- **At our size:** this is the best-supported rule for the stop board. A hard start into the drive's capacitors also causes a current rush, so test the stop board alone first, as B says.

### B2. Do not blame the tester

- **Source says it:** yes, with two softenings. WIRE's board says the tester event "possibly" showed the real fault. Robonaut's repair was never confirmed, so it shows a hard search, not a proven cause.
- **Independent:** yes, three unrelated teams. Only the moteus case has a shown cause, and one noisy channel stayed unexplained there.
- **Condition:** set a time limit. If the event cannot be reproduced, log it as open and name what it could break.

### B3. Independent answer

- **Source says it:** yes. A 100 Hz setting gave about 248 Hz.
- **Strength:** B says strong. It is one good case, though the logic is sound.
- **Condition:** for our simulations, a hand sum with the same assumptions is not independent. A maker's measured curve or another team's data is.

### B4. Plant the fault and the wrong setting

- **Source says it:** yes. ODrive's `TestRegenProtection` runs the three cases and checks the named error.
- **Detail to correct:** in the disabled-resistor case the test slows only from 15 to 10 turns/s, not to a stop.
- **Condition:** the energy must be low, and the test must state the expected end state, as A1 does.

### B5. Replay every failure

- **Source says it:** yes. The code has ten recordings, about 20 % headroom, and fails below half the limit. Yuan's 77 % (Finding 9) is independent support.
- **Counter-example:** Atkeson's team did not believe more simulation or regression tests would have made "a substantial difference" at the challenge. Their losses came from the messy real world.
- **Condition:** use it for firmware and logic. Do not use it as evidence that the joint works. The limit below half suits error measures, not every number.

### B6. Re-measure after an update

- **Source says it:** yes for both cases. The changelog lists the x1, and the offset fix is still unreleased in our copy.
- **B's own list would partly miss the example.** The wrong gate-drive table slightly *reduced* heat, so a temperature check could look better, not worse. Only the switching-edge check would show it.
- **Condition:** measure the edge at full voltage, and compare gate-drive settings by reading them back before and after. At 37.8 V we are above the 36 V where most damage was seen, but that bug was on the n1.

### B7. Weak and hot motor

- **Source says it:** yes: 2 of 12 motors, cured with glue. In the same thread another user's magnet was firm and the fault stayed.
- **Why it moves:** it is a diagnosis for one fault, not a testing rule. The useful part is one line: "mark the magnet and shaft with paint, and compare the saved angle offset".
- **Missing danger:** beyond 90 electrical degrees the torque reverses (geometry). At 20 pole pairs that is 4.5° of shaft, so a slipped magnet can push the joint the wrong way. That belongs in the safety chapter.

### B8. Torque sensor and known weight

- **Source says it:** yes. The author reports worse than 0.2 N·m with the old sensor. The known weight is B's own method; the MIT guide suggests a torque wrench.
- **Independence:** A9 and B8 use the same two sources, so their agreement counts once.
- **A useful find in the same code:** `ValidateCurrentMode` expects 0.1 N·m in some steps, but accepts an error of 0.15 N·m. A reading of zero passes those steps. Only the 0.2 N·m steps can fail on a dead torque output (code reading, `dynamometer_drive.cc`, lines 1176 to 1253). A separate check on current still applies.
- **Condition:** add "the expected signal must be larger than the allowed error".

### B9. Life test

- **Source says it:** yes, with a caution. The paper did not measure play directly. It inferred it from the growing angle difference across both actuators (56 to 82 mrad), assuming the stiffness did not change.
- **Second case agrees:** Berkeley Humanoid Lite's efficiency also dipped and recovered over 60 hours, and play grew. Both use printed plastic gears.
- **Does it hold at our size?** Not the 10 hours. No opened source gives a run-in time for a metal 15:1 planetary gear at 17 N·m.
- **Q8bot's gearboxes** were in tiny servo motors, in a robot dropped on a hard floor. It shows that smooth cycling misses impacts, no more.
- **Condition:** set the length by cycles, not hours (M2).

### B10. Stages, and braking energy

- **Source says it:** yes. The MIT guide says reverse current can damage many lab supplies (section 3.1.4) and calls a protection unit a must when testing braking (3.1.3). ODrive's manual adds that some supplies simply shut down.
- **At our size:** a 35 J stop is large for the drive's capacitors. Into 1000 µF at 37.8 V with no losses: √(37.8² + 2 × 35 / 0.001) = 267 V. In reality the brake and motor take much of it, and the drive would trip. The sum only shows that capacitors cannot be the plan.
- **Condition:** none on the idea. The six-step order is B's synthesis and should be labelled so.

## Strong rules both missed

### M1. Time every stop. Do not only count passes

- **Rule:** record the stopping time of about 20 stops. Require mean + 3.3 × standard deviation to be inside the limit.
- **Why it works:** a measured time carries more information than a pass. NIST's one-sided tolerance formula gives, for 20 tries, a factor of 3.27 for 99 % of stops at 95 % confidence ([NIST 7.2.6.3](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm)).
- **Hand sum:** a = 1 - 1.645² / 38 = 0.929. b = 2.326² - 1.645² / 20 = 5.275. Factor = (2.326 + √(5.410 - 0.929 × 5.275)) / 0.929 = 3.27. A pass-or-fail test needs about 300 clean stops for the same share.
- **This rescues a rule A rejected.** "Ten stops plus 3 standard deviations" has a meaning: for 10 tries the same formula gives 2.88 for 95 % of stops. So it supports about 95 %, not 99.9 %. NIST warns that the formula is rougher at 10 tries or fewer.
- **When it fails:** times must be bell-shaped and from one condition. It says nothing about a brake that does not close at all, for example with a switch stuck on. Repeat for warm, cold and worn.
- **Strength:** strong as statistics, medium for brakes.
- **Affects:** [brake timing procedure](../procedures/brake-time.md), which plans ten closings per circuit.

### M2. Run the life test to at least twice the expected life, in real motion

- **Rule:** test one joint to 2 times its expected cycles, with the final drive, load, speed and range. Include small back-and-forth motion.
- **Why it works:** small motions can wipe grease away and be harsher than full sweeps. Goddard also warns that different drive electronics can give a false pass.
- **When it fails:** one joint shows one sample. A hobby robot may not have a defined life; then choose a number of cycles and state it.
- **Strength:** medium to strong. One agency's rule, which refers to a wider NASA standard.
- **Source:** GSFC-STD-1000 Rev I, rule 4.23, page 74 ([PDF](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf)).
- **Check in an hour:** estimate cycles per day × days × 2.

### M3. Prove the brake holds 1.3 times the load, every shift

- **Rule:** with the brake closed and the arm supported, let the motor push slowly to 1.3 times the load. Do it after 8 hours or a shift at the latest.
- **Why it works:** a brake that is worn or oily can still click and still time correctly.
- **At our size:** 1.3 × 17.3 = 22.5 N·m at the joint. Through 15:1 that is 1.5 N·m at the motor, and 1.5 / 0.083 = 18 A with no losses. The motor is rated 40 A, so the drive can do this test itself.
- **When it fails:** a fast push slips the brake and wears it. mayr says to build torque slowly, and only up to the brake's lower tolerance limit (page 25). The test does not show stopping time. A motor-side brake test also says nothing about a gear that later breaks.
- **Strength:** strong: an insurers' expert sheet, and the brake maker describes the same kind of test.
- **Source:** DGUV sheet FBHM-005 on gravity-loaded axes, items 2.2 and 2.3 of its category 2 measures ([PDF](https://publikationen.dguv.de/widgets/pdf/download/article/4334)). It is written for factory machines. Our [STOPBOARD](../../topics/STOPBOARD.md) page already uses it; the guide should too.

### M4. Repeat a passed test with small changes

- **Rule:** after a pass, change supply voltage, load, temperature or friction a little, one at a time, and test again.
- **Why it works:** robots that worked in the lab failed on small differences: a slightly longer drill bit, changed friction, a 4 cm ground error.
- **When it fails:** the number of combinations grows quickly. Pick the two or three you expect to vary most.
- **Strength:** medium. Several teams, but reported by one paper ([Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf), section 2.2).

## Suggested set for the finished guide

1. Trigger every fault, plus one wrong setting, and check the end state (A1 + B4).
2. One new layer at a time, low voltage first, then again at full voltage, with a path for braking energy (A2 + B10).
3. Test switch-on and switch-off with the real switch, cold (B1).
4. Check every sign from end to end (A4).
5. Time about 20 stops and use the spread; keep 3/n for yes-or-no events (A3 + M1).
6. Prove the brake holds 1.3 times the load every shift (M3).
7. Tighten the limit by the error, and keep the expected signal larger than the error (A6 + B8).
8. Compare with an independent answer (B3).
9. Keep odd results open until explained (B2).
10. Life test to twice the expected cycles, measuring play on the way (M2 + A10 + B9).

Next in line: A5 with M4, B5, B6, A7 and A8.

## Rejected-rule tables: do the rejections hold?

- **Fixed burn-in hours (A and B):** the rejection holds. NIST's early period is weeks to a few months.
- **"Mean + 3 standard deviations of 10 stops" (A):** partly reversed, see M1. Its link to ISO 13855 is still unverified.
- **"Loose connectors cause most failures" (B):** the rejection holds. The ground-robot abstract names effectors (wheels, tracks, legs, arms) and the control system as the most common sources, not connectors.
- **I did not re-check** every other rejected rule.

## Limits

- I found no failure rate per hour for legged or humanoid joints. That was three general searches, in English only.
- Carlson's figures come from an abstract, not the full thesis.
- The 35 J, 18 A and 267 V sums leave out rotor energy, friction and losses.
- Nothing here permits a person near a powered joint. Follow the [bench safety page](../bench/safety.md) first.
