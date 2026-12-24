# Second opinion 3 on upkeep: does each change help?

*2026-12-23. Lens: consequence. I assume each finding is true and ask whether the proposed change fixes it. Reading and hand sums only. Nothing was built, run or measured. The other second opinions were not read.*

## The answer

*Proposals only. No bench step here is approved for use. Each needs the owner's written yes first.*

**Three habits are worth adopting now. No new electronics are.**

- Update one drive alone on a bench cable, with the stop board's reset lead unplugged.
- Let one checksum name each program.
- Record a joint once cold and once warm.

**The stop board's "update" state should wait.** The recommendation says not to start on the stop boards yet (`RECOMMENDATION.md`, step 5). As proposed, the state would also switch off a check that must stay on.

**The joint angle needs no new stop-board message, if one sensor is wired to both boards.** The drive can already report it.

| Finding | Proposed change | Verdict | Main reason |
|---|---|---|---|
| 1, 2 | Until the board has an update state, update on the bench without it | **Uphold with correction** | Also unplug the reset lead, and have only one drive on that bus |
| 2 | Add an "update" state to the stop board | **Not upheld for now** | The bench rule removes the need. "Ignore the traffic" is safe only if the movement check stays |
| 3 | Own build number *and* program checksum, checked at start | **Uphold with correction** | One checksum does both jobs. The start check must not trip the stop board |
| 4 | Log the brake's release current, not only its voltage | **Uphold with correction** | Bench record only. The robot has no routine that finds the release point |
| 5 | Push-test within 8 hours | **Not upheld as new** | Already change 1 of the [brake report](../brakes/REPORT.md) |
| 5 | Add "rub in the lining, then push-test" | **Not upheld** | Our brake's maker says to contact him. No speed, time or torque is known |
| 6 | Stop board sends the joint angle | **Not upheld as written** | Reading it through the drive is cheaper and finer |
| 7 | Healthy recording cold and warm | **Uphold** | Costs one more recording and one more logged value |
| 8 | First spares: screws, cables, plugs | **Uphold with correction** | Cheap and sensible. The figures cannot size the stock |

## Details

### 1 and 2. Updating

**The chain in finding 2 holds in the source.** I followed it line by line.

- Any frame to a drive sets `poll` (`stopboard.c`, `hear`), even if the board cannot read it.
- Only an answer with mode, position, velocity, torque and fault clears the count (`need` in `hear`).
- The fifth unanswered millisecond makes `quiet >= 4`. That gives K_GRIP, and "ready" then goes to reset (`decide.h`).
- Type: code reading. Confidence: high for the logic. Nobody has replayed it.

**The bench rule is enough for now, with two additions.**

- **Unplug the reset lead.** An unpowered stop board holds the drive in reset (`topics/STOPBOARD.md`, block table, Q1). "Without the board" must mean "lead off, drive fed from a steady bench supply". Otherwise the drive never answers.
- **One drive on the bus.** A new moteus has bus number 1 (`micro_server.h:126`). Two new drives would both obey `--target 1`. A cable with one drive on it prevents this and a forgotten `--target` alike.
- `topics/PATCHREVIEW.md`, "Updating a real board", already asks for a programmer, steady supply, `--target 1` and a comparison afterwards. These two lines belong there.

**The update state brings new risks.**

- **It must keep the movement check.** In "ready" the board resets a drive that moves its joint against the closed brake. That hole was found and closed once (`topics/BOARDFIRMWARE.md`, "What failed"). Only the silence rule and the 10 s limit should be paused.
- **It cannot protect the update completely.** A fault on a neighbour cuts the whole branch, and so does a stuck clamp. The drive then loses power in the middle of writing. So the neighbours must be off anyway.
- **It is one more way to leave a drive awake.** Entry would need the person's start button. Leaving it should need a power cycle.
- **It costs proof.** Every stage is in the solver, the search and the bit-flip test. All would have to run again.
- **If a plain relay on the health wire replaces the board,** nothing resets the drive, and this problem disappears.

**Would change my mind:** the boards are built, and drives must be updated inside a closed robot.

### 3. Knowing what is loaded

**The danger is smaller than the report suggests, on joints with our wires.** A stock drive sends no health pulses. The board then closes the brake again about 20 ms after ordering it open (`decide.h`, `T_TRUST`, W_NEVER). The start test also checks the pulses and the stop wire (`topics/STOPBOARD.md:252`). So a completely unpatched drive should be caught.

**What remains:** two different patched programs, and joints without a stop board. For those an identity is worth having.

**One value is enough.** A checksum over the program changes with every build. A build number changes only if somebody remembers. Our build scripts already store a SHA-256 of each file (`studies/faultwire/build.py`), so the list can come from there. The settings area must be left out of the sum.

**The start check can trip our own stop board.** This follows from the same rule as finding 2, and the report does not mention it.

- A question that asks only for a serial number or checksum gets an answer without the five normal values. The board counts it as silence.
- Reading the `git` record uses the tool's message type, with the same result.
- A stock drive answers an unknown register with an error. The board rejects that whole answer.
- **Cure:** add the identity register to the normal question, or send normal questions in between. Any calibration or logging tool needs the same care.
- Type: code reading. Confidence: high for the rule, medium for the effect, because it was not replayed.

### 4. Release current

**The rule is right, and the sum is right.** 9.5 Ω × (1 + 0.00393 × 40) = 11.0 Ω, and 21.6 V ÷ 11.0 Ω = 1.97 A. At 120 °C: 13.2 Ω and 1.63 A.

**But nothing in the robot logs a release voltage today.** It is an idea in `library/brakes/detect.md`, F5. Finding the release point needs a slow voltage rise, a drive holding the load, and a way to see the plate move. That is a new routine with the brake half open.

**It would not replace the push test.** Coil values cannot judge braking torque ([brake report](../brakes/REPORT.md), finding 5).

**Better change:** on the bench, with the brake alone, write down release current, voltage and coil resistance, cold and warm. Never use 21.6 V as a pass mark on a cool brake. Add it to the brake-time procedure as a baseline.

**Do not mix it up with the other 21.6 V.** The [standards report](../standards/REPORT.md) proposes 21.6 V as the lowest *rail* voltage. That is a different limit and stays.

### 5. Push test and rubbing in

**The 8 hours are not new.** The brake report has them, with 1.3 times the load and the trap of testing with a level arm. `topics/STOPBOARD.md` still lacks both, so apply that correction once, from there.

**Rubbing in should not become a routine.**

- mayr B.8981.EN, p. 25, says the brake "may have to be run in". For linings that slipped in the test, it asks the user to contact mayr.
- The regular rubbing in comes from manuals for other brakes.
- By hand: slipping at 4 N·m and 100 turns a minute makes 4 × 10.5 = 42 W in the lining. The 15:1 joint would move at 0.7 rad/s, so a mounted arm soon runs out of travel.
- A brake that fails the push should stay out of use until it is inspected. Rubbing it until it passes could hide oil on the lining.

**Keep** the question to the maker about an interval. That is for the owner to send.

### 6. Joint angle to the robot computer

**The need is real, and larger than the report says.** Our simulated robot computer reads the joint angle at every start to find which motor turn the drive is on (`joint/host.py`, `orders`). The [angle report](../angle/REPORT.md) also wants two comparisons before the brake opens. The stop board's program sends no angle. So the path is missing for every start, not only for a play test.

**A cheaper path exists.**

- moteus reports a second sensor in register 0x052, "Encoder 1 Position", when that sensor is set up in slot 1 (`docs/protocol/registers.md`).
- Our start-angle procedure already connects an MA600 to the drive's aux2 plug.
- The same chip can also give the pulse signal that the stop board reads. Its table 29 has settings with PWM on pin IO5, and the main data bus uses other pins (MA600 Rev. 1.0, p. 36).
- By hand, 16 bits would give 6.283 ÷ 65,536 = 0.1 mrad a step, against 1.5 mrad for the pulse. Real error is larger than either.

**What it brings:** one sensor cable now joins two boards. Its supply and ground must be decided, and a short on one side must not blind the other. The stop board still judges by its own pulse signal, so its independence stays if the wiring is right.

**Better change:** state in `topics/STOPBOARD.md` how the robot computer gets the joint angle. Try the drive path first. Add a board message only if sharing the sensor fails.

**The play test itself stays a bench experiment.** Reported play is 35 mrad when new, and no growth rate exists for our gear. A limit in the robot would be a guess.

### 7. Friction and temperature

**Upheld.** `topics/TELEMETRY.md:160` asks for one healthy recording per joint, and line 216 admits that temperature was not varied. Friction up to 70% higher when cold is outside the −30% to +40% that the page tested.

- **Do:** one cold and one warm recording, with the temperature stored beside each.
- **Detail:** the maker's default question returns the board temperature, not the motor's (`moteus.py`, `QueryResolution`). Ask for motor temperature too, if a sensor is fitted.
- **Limit:** neither value is the gear's temperature. Note the running time as well.

### 8. Spares

**Upheld as a shopping line, not as a ranking.** `topics/SUPPLY.md:131` names three spare drives and nothing else. Screws, plugs, cable ends, one sensor and one brake cost little beside a stopped robot.

- **The ticket counts cannot size the stock.** They come from a robot with tendons, and tickets are not failures.
- **The plug life is unsettled:** 100 or 1,000 matings, and the x1's own plug sheet was not read. At five openings a day, 100 is reached in 20 days.
- **Cheaper than swapping a drive's plug:** leave a short extension lead on the bench drive and wear that out instead. It adds one more contact, so do not use it in the moving robot.
- **Paint marks across screws** cost minutes and show a loose one at a glance.

## Corrections to pages

| Page | Correction | Judgement |
|---|---|---|
| Four pages that say "record the git hash" | Keep it for the maker's releases. Use the checksum for our builds | Agree |
| `library/brakes/detect.md:86`, `:89` | 4 to 8 ms is the time until the dip | Matters only if the dip is ever used. Patent not reopened here |
| `library/patches/whole.md:100` | `servo` group from release 1.2.1 | Could not check: the 1.2.1 source is not in our copy. The comparison after an update covers it |
| `topics/STOPBOARD.md`, start test | "and within 8 hours" | Agree, already asked for by the brake report |

## Experiment card

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **Does a start check trip the stop board?** | It could make healthy starts fail | Replay to the board's program, in "ready": normal questions, identity-only questions, then both mixed | Identity-only: reset at the fifth. Mixed: no reset | A reset with mixed questions | Light once built, 2 |

It can share a run with card A of the report. Card A itself drops to priority 2 if updates stay on the bench.

## What I did not check

- Papers, tickets and web pages behind findings 5 to 8. I took them as true.
- The search for the hash inside the built files.
- Whether the MA600 board brings out both the data bus and the pulse pin.
- Whether a programmer fits beside the reset lead.
