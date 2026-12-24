# Review of "The two-step stop button": the idea stands, six details need repair

*2026-12-23. Attack on [stop-button.md](stop-button.md). Reading and hand sums only. Nothing was simulated, built or measured. Project numbers are our simulation or estimates.*

## The answer

**Keep the two-step button: ask first, then lock on a timer no program can touch.** The sources we reopened support it. Most sums are right.

**Repair these before anybody draws it:**

1. **The shortest allowed timer is too short by its own rule.** The page puts "settled" at 2.4 s at most. It took a normal step. Near the last step of the same plan the way back is longer, and the sum becomes **2.79 s**. The timer may end at 2.7 s.
2. **A broken request wire to one stop board locks that branch alone, 4 s later.** The failure table does not have this row. For a leg this is the "whole leg cut" case, which the page itself calls costly.
3. **The backstop timers have the fault the page warns about.** They may end 0.8 s apart. The page rejects separate main timers because they could end 0.6 s apart.
4. **The lock resets every drive without looking whether the brakes hold.** Our own stop board rule says to look first on a planned stop. The page does not list this contradiction.
5. **The floor limit is the wrong one.** "2.9 times softer" is where a *locked* robot tips. Our walking robot already fails on a floor 1.4 to 2 times softer, before any lock.
6. **The release box is under-specified.** 8 V only holds the brake open. The maker lists use without the stronger opening push as prohibited misuse.

## Verdict per finding

| # | Finding | Verdict | Our evidence |
|---|---|---|---|
| 1 | Spot: soft stop, later hard cut | **Holds. Raise to high** | The maker's own [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto) opened. It has the same two times and "typically 3-4 seconds" |
| 2 | Spot: question and answer | **Holds** | Maker's [E-Stop page](https://dev.bostondynamics.com/docs/concepts/estop_service): the answer is the question with its bits turned over. A wrong pair does not restart the time |
| 3 | The balancing step cannot be certified today | **Numbers hold. Heading too broad, bound inconsistent** | See A |
| 4 | Place the foot first in mid step | **Holds** | Paper VIII-A, and ROBOTSTOP's table: 34 of 39 and 11 of 37 |
| 5 | A timed stop does not check that it worked | **Holds. The link is dead** | The page's SEW address gives "404". [This one](https://download.sew-eurodrive.com/download/html/31986773/en-EN/4305895412355852494475.html) opens and has the quoted words |
| 6 | What the law asks | **Holds, two duties left out** | See B |
| 7 | A finished relay can do it | **Upper limit holds. Lower limit does not** | See C |
| 8 | The old timer chip is the wrong kind | **Half right** | See D |
| 9 | Free people one brake at a time, load first | **Holds** | ABB p. 10, Yamaha p. 1-10 and OSHA p. A-7 reopened. All say it |
| 10 | Our brake has no described hand release | **Holds, but the conclusion misses the opening push** | See E |
| 11 | Low battery fells humanoids | **Holds as a maker's warning** | UBTech's text reopened. It warns of a fall. It reports none, so "fells real humanoids" is too strong |
| 12 | A locked robot is easy to tip | **Holds** | 24 of 24 from at least one side. Counted by single bumps it was 50 of 96, which the page should add |

### A. Finding 3: certification

- **The measured times are right.** Lost link: 0.5 to 1.3 s, four methods, three trials each. Mechanical stop: 0.3 to 1.0 s. Source: [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), section VII and table III.
- **The paper does not say, in the parts we read, whether a foot was in the air.** So the 12 trials do not show that a robot in mid step stands.
- **The paper speaks about one robot,** whose computer is ordinary hardware. It does not show that no balancing robot can be certified.
- **Contrary evidence the page read but did not report:** Agility's Digit has a category 1 stop and an onboard safety controller. Its maker says so on [its own page](https://agilityrobotics.com/content/built-for-the-real-world). [Heise](https://heise.de/-10337270) adds performance level d, a grade for how rarely a safety function fails. *Type:* vendor claim and press. *Confidence:* medium. We found no certificate for the balancing itself.
- **"0 of 12 still allows 26%" uses another rule than the page's sum 9.** Sum 9 is one-sided: 1 − 0.05^(1/12) = **22%**. The 26% is the two-sided limit: 1 − 0.025^(1/12) = 26%. Use one rule.

**Better heading:** "The paper's authors could not certify the balancing step of their robot. The cut they could."

### B. Finding 6: the law

[EU 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230), Annex III, also asks:

- **1.2.4.3:** the button must stay engaged until somebody releases it on purpose. The page never asks for a latching button. Add it.
- **1.2.6 (d):** when power fails, no moving part or held piece may fall. The page's battery level 3 ends in "probably falls". That is an open conflict, and the page should say so.

*Type:* legal text. *Confidence:* high for the text. Whether it covers this robot is still open.

### C. Finding 7: the relay

All from Pilz 21397-EN-16.

- **Right:** 3 s is a listed step, ±1% ±20 ms, and at most 3.47 s with a broken part (pp. 11, 30).
- **Wrong use:** the page takes 2.53 s as the shortest time with a fault. The maker's fault section (p. 25) says the delayed contacts may open early after an error, and gives **no lower limit**. The ±15% on p. 30 is called "repetition accuracy".
- **One gap partly closed:** p. 29 lists 75 ms typical and 110 ms at most for "power failure". So a lost supply seems to end the delay. The sheet does not name the delayed contacts in that line, so test it.
- **Second press:** not in the timing diagrams on pp. 11 to 13. Card F stays.
- **Result:** the relay gives a safe *latest* time. It does not promise the robot its time to stand.

### D. Finding 8: the timer chip

- **The count is settled.** onsemi's sheet for the same type, [MC14541B](https://www.onsemi.com/download/data-sheet/pdf/mc14541b-d.pdf), prints it clearly: the output changes after 2^(n−1) counts. With n = 13 that is 4,096. So 3.05 s is right. Still measure it.
- **The "wrong kind" argument is weak.** TI's own sheet (SCHS085E, p. 5) calls the CD4541B circuit "retriggerable". A new reset pulse starts it again, like the old chip. **The latch prevents a restart, not the chip.** The page says half of this in its limits.
- **The real reason to change is the length of the time,** and that a counter needs no large capacitor.
- **Accuracy now has a source, for onsemi's part only:** about ±2% over temperature and ±3% between parts, below 10 kHz (p. 1). Add 1% for the resistor and 5% for the capacitor: 2 + 3 + 1 + 5 = 11%. Then 3.05 s becomes **2.71 to 3.39 s**, over the page's 3.3 s. With a 1% capacitor it is 7%: 2.84 to 3.26 s, which fits. TI gives no such number on the pages we read.

### E. Finding 10: opening a brake by hand box

mayr B.8981.EN, size 80:

- **To open:** 24 V, 60.6 W, for 140 ms (pp. 15, 18).
- **To hold open:** 8 V, 6.7 W (p. 15).
- **"No overexcitation" is on the list of prohibited uses (p. 19).** So is a wrong opening time. Overexcitation means this stronger opening push.
- **By hand:** 60.6 W / 24 V = 2.5 A. Energy: 60.6 × 0.14 = 8.5 J per opening.
- **So the box needs** a 24 V, 2.5 A source and a timed step down to 8 V. The page's sum 8 is right for ten minutes of holding, and leaves the opening out.
- **Without the push the brake may drag or stay shut.** The sister page [brake-low-supply](brake-low-supply.md) explains why.

## The larger attacks

### 1. The settling sum misses the first and last step

The page takes half of one normal step: 1.87 / 2 = 0.935 s. The code marks the moments with even weight. The first and last weight shifts are longer (`studies/stepping/__init__.py`, lines 116 to 126).

| Part of the walk | Time between two even moments | Longest way to one |
|---|---:|---:|
| Normal step | 0.911 + 0.959 = 1.870 s | 0.935 s |
| First step | 0.900 + 0.959 + 0.456 = 2.315 s | 1.157 s |
| Last step | 0.456 + 0.959 + 1.200 = 2.615 s | **1.307 s** |

- **Longest time to settled:** 0.1 + 1.307 + 0.3 + 1.08 = **2.79 s**.
- **Margin:** 3.0 − 2.79 = 0.21 s for the nominal timer. 2.7 − 2.79 = **−0.09 s** for the shortest allowed one. The page says +0.3 s.
- **How often:** few moments are affected. At 2.7 s the way may take 2.7 − 1.48 = 1.22 s. In the last step 2.615 − 2 × 1.22 = 0.18 s lies further away. The stretch in which our simulation strikes is about 17.7 s, so about 1% of presses.
- **"Not settled" is not "falls".** This is a missing margin, not a proven fault.
- **Two of the four terms are guesses:** 0.3 s for turning round and 1.08 s for settling. Card B must replace them.

**Repair:** allowed range 2.9 to 3.5 s, nominal 3.2 s, and move the backstop up. Or let the plan never make a step longer than 1.87 s. Then the longest time from press to no power grows from 3.4 to about 3.6 s.

*Type:* code reading and hand sum. *Confidence:* high for the step times, low for the two guesses. *Affects:* the page's "Times", sums 1, 2 and 7.

### 2. The request wire can lock one leg alone

- The page says a broken request wire reads as "request". It also sends this wire to every stop board, where it starts the 4 s backstop.
- **So one broken strand to one board starts one backstop.** The other boards and the robot computer see nothing. 3.6 to 4.4 s later that branch locks in the middle of a walk.
- A whole leg cut with a foot in the air felled 94 of 173 (ROBOTSTOP).
- The page's failure table lists only this wire stuck high.
- **Repair:** each board reports "I see a request" on the bus. If one board sees it and the latch did not send it, the robot computer puts the foot down within those 4 s. Add the row, and test the break in acceptance test 1.

*Type:* reading of the design. *Confidence:* high.

### 3. The backstops do not end together

- The page allows 3.6 to 4.4 s. That is up to **0.8 s** apart between two boards.
- Its failure table gives "1 s more" as the only cost of a dead main timer. The real cost is also a robot that is half locked and half balancing for up to 0.8 s.
- **Repair:** let the first backstop that ends pull the shared lock wire down for all. That needs an extra output on each board, and one bad board can then lock the robot. This is a trade, so write it down.

*Type:* hand sum. *Confidence:* high for the spread. Falls: unknown, not simulated.

### 4. The lock does not check the brakes

- [STOPBOARD](../../topics/STOPBOARD.md), rule 3 for a planned stop: close the brake, lower the drive's torque slowly, watch the joint. If it sinks, the drive keeps holding.
- The button page resets after 45 ms in every case. Its table admits a joint then goes limp: "expect a fall".
- **The robot often has time to look.** For a press in the middle of the possible range, "settled" comes at 1.48 + 0.47 = 1.95 s. About 1 s is left before the timer.
- **Repair:** in STANDING, close the brakes early while the drives still hold. Lower the torque joint by joint. Report a bad brake. The timer still ends it, so no program can lengthen the stop.
- **Limit:** a braked robot does not balance, so a bump in that second counts as in finding 12.
- Rule 3 itself is "not built yet", even in our simulation.

*Type:* comparison of two pages. *Confidence:* high for the contradiction, medium for the repair.

### 5. The floor limit is not the first to fail

- The page's sum is right: 2.9 times softer is where the *locked* robot tips forward.
- [STEPPING](../../topics/STEPPING.md) scanned the same floor number with the robot walking:

| Floor under each sole corner | Softer than assumed | Robots that finished |
|---:|---:|---:|
| 20 kN/m (assumed) | 1.0 | 23 of 24 |
| 14 kN/m | 1.4 | 16 of 24 |
| 10 kN/m | 2.0 | 2 of 24 |
| 5 kN/m | 4.0 | 0 of 24 |

- **So step one fails long before the lock does.** Acceptance test 9 and "What would change our mind" should use at least 20 kN/m per corner, not sum 4.

*Type:* our simulation. *Confidence:* medium: whole walks, not one stop.

### 6. Smaller points

- **Energy (sum 6) leaves out the brakes.** STEPPING says the 118 and 290 W exclude electronics, brakes and fans. At most 24 × 6.7 = 161 W more, if every brake were size 80. Then 290 + 161 = 451 W. One string: (26.1 + √(681.2 − 259.8)) / 2 = **23.3 V**, not 24.4. Eight strings: 25.8 V. The conclusion stays: one string is too weak.
- **Two times for one rule.** The summary says lock if not confirmed "within 100 ms". The table says 125 ms, range 100 to 150.
- **"Both contacts welded" is the less likely double fault.** Emergency buttons with direct opening force welded contacts apart. The known shared fault is a contact block that comes off the button, so both contacts stay closed. Self-monitoring blocks exist for this ([Rockwell 800E sheet](https://docs.rs-online.com/7a41/0900766b8010fdd8.pdf), read through a search extract). *Confidence:* medium. Specify both features.
- **During LOCKING the program can still order motion** for 34 to 56 ms while the brakes close. The drive's own time-out is 50 ms, so it does not help. Let the robot computer read the LOCK wire and stop sending.
- **Ten hours without a false alarm prove little.** By the page's own rule: −ln(0.05) / 10 h = 0.3 an hour could remain, or one in about 3 h. A false lock in mid step fells about 59% in our nearest simulation. Ask for far more hours on a robot that hangs from its stand.
- **The 1.6 m/s walking speed has no source on the page.**

## Sums we redid

| Sum | Result |
|---|---|
| Longest time, 3.4 and 4.5 s | Right: 3.373 and 4.473 s |
| 1, settling | Right for a normal step only. See attack 1 |
| 2, timer table | Right on its own inputs: 64%, 2%, 56%. The last row is about 95%, not 100%, with the first and last step |
| 3, sign of life | Right: 1.15 and 1.06 times, 92 ms |
| 4, locked robot | Right: 1.85 times, break-even 2.88 |
| 5, walking | Right: 5.4 m |
| 6, energy | Right on its inputs, brakes missing |
| 7, timer chip | Right: 1,342 Hz, 3.05 s |
| 8, freeing | Right for holding, opening push missing |
| 9, trials | Right: 29, 59, 299 |

## Experiment cards

**G. Does a press during the first or last step end settled?**
- *Why:* attack 1.
- *Method:* card A of the page, with a third of the presses placed in the first and last step.
- *By hand:* up to 2.79 s.
- *Changes our minds:* all settled under 2.5 s. Then 2.7 s is enough.
- *Load:* heavy, inside card A. *Priority:* 1.

**H. One leg's backstop fires alone, with and without a warning.**
- *Why:* attack 2.
- *Method:* our stepping simulation. One leg locks 4 s after its board saw a request. Compare a robot computer that hears of it with one that does not.
- *By hand:* unheard about 94 of 173 (54%) if a foot is in the air. Heard: near the 0 of 80 for a robot standing still.
- *Changes our minds:* no difference.
- *Load:* heavy. *Priority:* 2.

**I. Close the brakes early and look.**
- *Why:* attack 4.
- *Method:* standing robot, one brake that does not grip. Compare reset after 45 ms with a slow release that watches the joint.
- *By hand:* the slow release finds it before the reset.
- *Changes our minds:* the check takes longer than the time left.
- *Load:* heavy. *Priority:* 2.

## What this review does not cover

- We did not check the AgiBot, IEEE Spectrum or HRP-2 sources. mayr K.891 does list a hand release in its type key, as the page says.
- We read web pages through a tool that extracts text, so short quotes may differ in small ways.
- ISO 13850, IEC 60204-1 and ISO 25785-1 stay unread. They are paid or closed.
- One web search found no humanoid maker who describes an automatic safe stop at low battery. Unitree manuals for four-legged robots warn of the same fall (search extract only).
- No fall share for this button exists. Card A remains the first job.
