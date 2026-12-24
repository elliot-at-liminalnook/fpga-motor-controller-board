# True angle at start: second review, consequence lens

*2026-12-23. Reviewer 3 of 3. Reading and hand sums only. Nothing was run, built or measured. Joint figures are simulation inputs or estimates. The other second reviews were not read.*

## Verdict

**Build the two checks, but not as written.** Four corrections change what a builder does:

1. **Not every stop may write a "clean" record.** As written, a slip that the board caught while running is stored as the new truth. The next start then accepts it.
2. **Fix the set-up reference, not the start limit.** Take it in the middle, from readings with the load both ways. The 65 mrad limit then fits, and no twist needs subtracting.
3. **Ask the person for a number, not a yes.** An angle scale across the joint replaces the painted mark, and also the slow stop touch.
4. **Pin the whole chain:** magnet to cup, cup to shaft, and chip board to housing.

**Leave out of the first build:** the stop touch, the second joint sensor and the turn counter.

**Take finding 9 off the page now.** One of its two sources is marked confidential. See [below](#finding-9-a-confidential-source).

## Table

| Finding | Change | Verdict | Main reason |
|---|---|---|---|
| 1 | Run both checks before the brake opens, inside STOPBOARD step 4 | **Uphold with correction** | It fixes the fault and needs no new part. It must also run after every drive reset, not only at power-on |
| 2 | None of its own | Supports 3 | Shows that the method is ordinary. Says nothing about our limit |
| 3 | Memory check, 100 mrad | **Uphold with correction** | Needs a rule for when a record may be written, and a safe way to write it |
| 4 | Subtract the expected twist from the 65 mrad fit check | **Not upheld.** Cheaper change instead | The problem comes from a set-up reference taken under load. Fix that once |
| 5, 6 | Memory only refuses. Confirm by a mark or a stop | **Uphold with correction** | Right rule. A single painted mark works at one pose only. Use a scale |
| 7 | Without a record, touch the lower stop slowly | **Not upheld** for the first build | Opens the brake while the angle is in doubt. A scale does the same job without motion |
| 8, mount | Magnet holder fits one way only | **Uphold with correction** | A keyed cup does not stop a round magnet from turning inside it |
| 8, parts | Second sensor on its own hub, or a turn counter | **Not upheld** now | Buys cover for a double fault of unknown rate. The scale covers it free |
| 9 | Name the output chip exactly | **Could not check** | Source not usable. A start test of the pulse rate is enough |
| Table row, WATCHMORE 161 | Prove the angle before the force zero | **Uphold** | Only an order of steps, and free |
| Table row, COMMISSIONING 106 | Say that an output encoder alone does not show its own slip | **Uphold** | One sentence. Stops a builder from relying on it |
| Card A | Simulate both checks first | **Uphold with correction** | Add the two cases below |
| Card B | Turn the holder by 24° and 12° | **Uphold with correction** | Clashes with a holder that fits one way. Needs a plain test holder |

## Details

### Finding 1: does the change fix the fault?

**Yes, for a single slip with a good record.** The board and the robot computer both round to the nearest motor turn and drop the remainder (`joint/outside/boards.py:112`, `joint/host.py:38`). Nothing else in the start list of STOPBOARD (lines 236 to 259) looks at the joint angle first.

**The slot exists already.** In STOPBOARD step 4 the drive is out of reset and answers. The brakes open only in step 5. Both sums fit between the two.

**Gain for slips that are not a whole turn.** Today the simulated board notices them 151 ms after the start, with the brake open. The hand had then moved up to 90 mm wrongly (`joint/cases/results/level1-confirmation.md`, row "slipped otherwise while off"). The fit check before opening should bring that to zero.

**Correction: "start" must include every drive reset.** Each reset makes the drive forget its turn, and nearly every fault stop ends in a reset. The rounding therefore happens many times a day, not only at power-on.

**Already handled on the first bench day.** The bench kit takes the hanging arm as its zero at each session (`studies/benchday/kit.py`, step `look`). It refuses if the force flange reads more than 2 N·m. By hand that is asin(2 / 17.28) = 6.6° from vertical, well inside half a motor turn (12°). So the first joint does not wait for this change. Cheap extra: print a warning when the hanging reading differs from the last session by over 100 mrad.

### Finding 3: the record can store the fault

**The hole.** The report says to store the angle and a "clean" mark "once the brake grips". It names no condition. Follow a whole-turn slip that happens while the joint runs:

1. The board sees motor and joint disagree, closes the brake and resets the drive.
2. The brake grips. The slipped angle is stored and marked clean.
3. The drive has forgotten its turn. At the next start the rounding takes in the slip, so the fit check passes.
4. The angle equals the record, so the memory check passes.

**That turns a fault we catch today into one we accept.** We searched REPORT, procedure, practice and REVIEW for a condition on writing and found none.

**Write a clean record only if all of these hold:**

- the drive kept its turn count since the last passed start check, and the last comparison was within the fit limit;
- the stop was not for "motor and joint angle disagree", "angle sensor bad", "joint outside its range" or "joint still moves after the stop";
- the joint has been still for a moment after the brake closed. The model waits 60 ms (`settle_s`).

**Never refresh the record while the brake stays closed.** Otherwise a magnet that slips while parked is stored as well.

**When to write.** At each brake closing, not at switch-off. The board takes its power after the main contactor (STOPBOARD, the block drawing). If somebody pulls the main switch, there may be no time left to save. A joint that was already parked then has its record.

**How to write.** A flash page erase takes up to 24.47 ms (ST DS12288 Rev 6, p. 123, Table 47). The board's alive timer lets go after 2.25 to 3.75 ms (`studies/stopspec/limits.py`). If the erase stalls the program, all joints on the board stop. So erase only at power-up with every brake closed, or keep the record in the other flash bank. Writing 32 bytes takes 4 × 83.35 µs = 0.33 ms, which fits.

**Wear is no obstacle.** A 2 KB page holds 64 such records, and the maker guarantees at least 10,000 erases (Table 48). At two records per brake cycle that is 64 / 2 × 10,000 = 320,000 cycles for one page.

**The motor angle is optional.** The drive is silent in reset, so the only figure is its last answer before that. It cannot tell zero turns from one. Keep it for the person who looks, not for the decision.

**The limit of 100 mrad stands.** Healthy worst case 83 mrad. Smallest whole-turn slip that passes the fit check: 419 − 65 − 42 = 312 mrad, less 83 = 229 mrad.

### Finding 4: fix the reference once

**The 78 mrad appears only if the set-up reference was taken with the gear loaded to one side.** Our model takes the middle of the play with no load (`openstack/twin/twin.cpp`, `place`: half the play, with the sign of the load). From the middle, the worst case is the same in both directions:

17.28 / (0.5 × 1,614) = 21.4 mrad twist, + 15 half the play, + 5.5 sensor = **42 mrad**.

**That fits under 65 mrad with 23 to spare.** Subtracting twist from a one-sided reference gives 57, with 8 to spare.

**Subtracting has three faults of its own:**

- It must know the load. A leg on the ground carries an unknown share of the robot.
- It computes the load from the angle it is testing. That error is small (7.19 / 1,614 = 4.5 mrad), but it is needless.
- It repairs the start only. The running check uses the same 65 mrad and the same reference, so a healthy joint could still be stopped in motion.

**The fix is almost free.** COMMISSIONING, extra step 3, already loads each joint both ways and reads both sensors. Store the average of the two readings as the reference. Add that sentence to step 1, which today only says "at its zero mark".

### Findings 5 and 6: a scale, and a typed number

**"Memory may only refuse" is right.** Keep it.

**A painted mark is not enough.** It lines up at one pose. A braked arm usually stands somewhere else, and moving it there means opening the brake by hand. That is how a cancelling pair starts.

**Cheaper and better:** a printed angle scale between housing and arm, with a line every 5°. At 30 mm radius one motor turn is 30 × 0.419 = 12.6 mm, so nobody can miss it. The person reads the angle from outside the arm's reach, for example by camera, and **types the number before the computer shows its own**. Accept within 100 mrad (5.7°). A typed number cannot be clicked away like the yes in thread 18694.

**It covers** the cancelling pair, the missing record, a slipped gear and a refitted sensor. It must sit on the housing and the arm, not on the magnet's shaft.

**What it does not cover:** a careless reading, and slips below the limit.

### Finding 7: leave the stop touch out

- **New risk.** It opens the brake and moves a load while the angle is in doubt. The board's range check uses the same doubtful angle, so it can stop the search or allow too much.
- **It is not possible** for a leg that carries the robot. The procedure page says so itself.
- **It needs parts and rules that do not exist:** a stop on every joint, a contact rule and a board exception.
- **The report's own correction** says a failed touch does not show that the arm is down.

Keep it as a later option for robots without a person nearby. If anybody builds it, the "watch the change in torque" correction applies.

### Finding 8: what to pin, and what not to buy

**A slip can happen in three places:** magnet in cup, cup on shaft, chip board on housing. All three give the same wrong angle. A flat on the cup closes only the second. Capture the magnet as well, for example with a clamped lid or a magnet that is not round, and pin the board. The magnet field must be checked afterwards, because steel near it bends the field.

**Second sensor or turn counter: not now.** Alone they help with a cancelling pair, a lost record and small slips. The scale covers the first two. The third is up to 107 mrad, 43 mm at the hand. That is a precision fault, and nobody has shown that it is dangerous here. The cost is a second hub, one more chip and more pins per loaded joint. The page's own confidence for our use is low.

**What would change this:** a robot that must restart with nobody present, or a measured slip on our own hub.

### Finding 9: a confidential source

**The MA600A sheet is marked confidential, with no copies or distribution allowed.** Our rule is to use nothing from such a document. The mark came up during this review's text search. Nothing from the sheet is used here.

- **Remove from REPORT, sensors, REVIEW and SOURCES** every figure and page number taken from it. Do this before the library is published. The pages in `library/stopboards/` and `library/guesses/` that name the MA600A need the same check.
- **The MA600 Rev. 1.0 sheet** carries a "proprietary" notice on its pages. STOPBOARD already cites it. The coordinator should decide whether the rule covers it. This review rests nothing on it.

**The consequence can be handled without either sheet.** The modelled board calls the angle sensor dead after 3.5 ms without a pulse (`boards.py`, `alive`). A chip that sends pulses more slowly than that is refused at start. That is a nuisance, not a danger. Add one line to the start test: measure the pulse period, and refuse any chip that is not at the expected rate.

## Card A: two cases to add

1. **Slip by one motor turn while running, then restart.** Expected by hand: accepted with the report's rule, refused with the writing rule above.
2. **Main switch pulled while one joint moves and another is parked.** Expected: the parked joint starts, the moving one asks for a reading.

Also run the load reversal twice, with a one-sided reference and with a middle one. Expected largest healthy remainder: 78 and 42 mrad. **Would change our minds:** a healthy joint above 65 mrad with the middle reference. Load: light. Priority: 1.

## Not checked

- Whether a flash erase really stalls the board's program as it is laid out today.
- How long the board lives after the contactor opens.
- The brake maker's figure for movement of a closed brake.
- The Yaskawa, Siemens, Spot and forum pages. REVIEW opened them. This review looked at consequences.
