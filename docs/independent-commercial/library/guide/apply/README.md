# Applying the 20 wins: index

**Three cards are ready whole: 8, 11 and 20. Five more have a part that is ready: 1, 5, 6, 9 and 16. The other twelve wait for a yes. Eight answers below release all that waits for the owner.**

*2026-12-23. An index of proposals, read from the 20 cards that evening. Nothing has been applied, run, built or measured. Joint numbers are hand sums or our simulation. Where I found something that no card says, it is marked **new**.*

**Three things to know first**

1. **Apply win 7 last among the joint code.** It changes the start of every healthy run, so runs can no longer repeat the locked prediction digit for digit. Take every "same as before" check before it (clash 1, **new**).
2. **Put the way down in before the refusals.** Wins 2, 7, 14 and 15 can each leave a raised arm on its closed brake, waiting for a person. The only written way to lower a stuck arm is win 1, edit B1, step 3. It is untried, and it stops if the brake coil does not work (**new**).
3. **Copy files before editing.** The main pages and programs are in Git on the branch `independent-commercial`, not on the branch checked out today. This library is in Git on no branch. So "revert the commit" (win 11) and "restore from Git" (win 18) do not work for library files.

**Words.** *Desk*: text, a hand sum or a small check program. *Simulation*: joint or firmware programs must be run. *Hardware*: what only a real part can show later. *Locked prediction*: the stored forecast for the first heavy joint, protected by a checksum. *Replay*: playing its machines again to see whether today's programs give the same digits.

## The 20 cards

"D1" to "D8" are the owner's decisions below. "Step" is the place in the order that follows. Files are the main ones; guide status lines come on top.

| Card | What | Status | Main files touched | Kind | Step |
|---|---|---|---|---|---|
| [1](win-01.md) | Brake leaves with the motor; trapped person | Ready, except the rescue plan (B2): D4 | BENCHDAY, PATCHREVIEW | Desk. Hardware: dummy trial | 1, 2 |
| [2](win-02.md) | Test each brake at 1.3 times its load | D1 | STOPBOARD, RECOMMENDATION, BOARDFIRMWARE, HOLDARM; `stopspec/limits.py` | Desk. Hardware: the push, whose program is not written | 2 |
| [3](win-03.md) | Correct shoulder and knee brakes | D1 | PACKAGE, ROBOTPACK, RECOVER, BRIEF; `package/spec.py` | Desk. Hardware: masses, brake heat | 2 |
| [4](win-04.md) | Main fuse in the drawing | D6 | STOPBOARD, SHORT, RECOMMENDATION, lesson 9 | Desk. Hardware: its size | 2 |
| [5](win-05.md) | Label old stop tables; refuse impossible arms | Labels ready. Code: D8, and step 1 of the [joint plan](../../specs/virtual-joint-two.md) | VIRTUALJOINT, RECOMMENDATION, BENCHDAY, USEIT, HOLDARM, REVEINJOINT, SPEC, PARTS; new `outside/arms.py`; WHOLELEG | Desk, then simulation | 1, 4 |
| [6](win-06.md) | Battery charging rules | "Lead-acid" wording ready. Rules: D6 | FIRSTJOINT, MEASURE, STARTER, PACKAGE, RECOMMENDATION; `firstjoint/record.py`, `noise.py` | Desk | 1, 2 |
| [7](win-07.md) | First order is the measured angle | D2 | `joint/host.py`, SPEC, STOPBOARD, RESETSTOP | Simulation | 4, last |
| [8](win-08.md) | Worst torque on every part; hold the shaft | Ready. Releasing the shaft: D3 | PARTS, BENCHDAY, TORQUECELL; `benchday/report.py` | Desk | 1 |
| [9](win-09.md) | Three questions before a run | Corrections C, D, F ready. Rule: D8 | RULES, QUEUE, SIMULATIONS, ALREADY-KNOWN | Desk | 1, 2 |
| [10](win-10.md) | Loop speed beside gear-spring speed | D7 | New `studies/loopspeed/`, PACKAGE, VIRTUALJOINT; `package/spec.py` | Desk. Hardware: gear stiffness | 2 |
| [11](win-11.md) | Glue the magnet, mark the screws | Ready. Which magnet can wait | FIRSTJOINT, PARTS, BENCHDAY, service plan | Desk. Hardware: the glue | 1 |
| [12](win-12.md) | Motor temperature setting 15800 | D7 | `package/spec.py`, `settings.csv`, PACKAGE, lesson 12 | Desk. Hardware: resistor test | 2 |
| [13](win-13.md) | Cable holders at every moving joint | D6 | FIRSTJOINT, PACKAGE, PARTS, BENCHDAY | Desk. Hardware: hand check | 2 |
| [14](win-14.md) | Saved angle checked before a brake opens | D2 | `joint/host.py`, `core.py`, SPEC; STOPBOARD, VIRTUALJOINT, COMMISSIONING, WHOLELEG, ROBOTPACK | Simulation | 4 |
| [15](win-15.md) | Joint limits inside the drive | D2, and win 14 first | `chip.py`, `parts.py`, `host.py`, `boards.py`, `recorder.py`; PACKAGE, STOPBOARD, COMMISSIONING | Simulation, one heavy run | 4 |
| [16](win-16.md) | Only a new order restarts the deadline | Page step D ready. Code: D5 | New patch 0105, board program, test senders; PATCHREVIEW, BOARDFIRMWARE, VIRTUALJOINT, WATCHMORE | Desk, then simulation (heavy) | 1, 5 |
| [17](win-17.md) | Resistor at both ends of each data bus | D6 | FIRSTJOINT, FLEET, MEASURE, STOPBOARD | Desk. Hardware: two readings | 2 |
| [18](win-18.md) | Judge brake timing by its spread | D8 | `procedures/brake-time.md`, QUEUE, `prior-13.md` | Desk. Hardware: the timing | 2 |
| [19](win-19.md) | Write down Kv | D7 | FIRSTJOINT, MEASURE | Desk. Hardware: calibration | 2 |
| [20](win-20.md) | Two corner machines | Ready. Use of the result: D3 | New `studies/corners/`, VIRTUALJOINT | Simulation (light, eight runs) | 1, 3 |

## Order to apply

**Find the old text, never the line number. After each card, run the tests that it names.** If an old text is missing, stop and look at the clash list.

**Step 0. Prepare.** Check that no joint run is going. Copy every file to be edited.

**Step 1. Ready now, no answer needed.** In this order:

1. **Win 1:** B1, then A without its second sentence, then C.
2. **Win 8**, all but its guide line.
3. **Win 5, labels only.** Leave out its flange paragraph in PARTS, because win 8 is in.
4. **Win 20, page sentence (2b).** Change win 5's phrase "With the weakest brake" to "With a 4 N·m brake".
5. **Win 11.**
6. **Win 6, C and D together.** An existing test compares page and program.
7. **Win 9, C, D and F.** Leave F's two EASY-WINS rows for step 6.
8. **Win 16, page step D.**

**Step 2. Desk edits, after the answers.** Page by page, so that each page is opened once:

| Page | Order of cards |
|---|---|
| STOPBOARD | 4, 2, 17. Wins 14, 15 and 7 follow in step 4 |
| `package/spec.py` | 3, 10, 12. Regenerate `spec.json` and `settings.csv` after each, and check that only that card's entries changed |
| PACKAGE | 3, 13, 6, 12, 10. Win 15 follows in step 4 |
| FIRSTJOINT | 13, 17, 19, 6 (win 11 is already in) |
| RECOMMENDATION | 4, 6, 2 |
| MEASURE | 17, 19 |
| BENCHDAY | 13, then win 1's B2 with the second sentence of its edit A |
| No shared lines | 9 (A, B), 18 |

**Step 3. Run win 20's study.** It lives outside `joint/`. Doing it before step 4 compares it with today's joint.

**Step 4. One batch of joint code.** Any changed program file in `joint/` retires stored work, so do it once, together with step 1 of the joint plan.

1. Joint plan step 1, then win 5's `arms.py`.
2. Win 14, code and pages, with the shared WHOLELEG line.
3. Win 15, code and pages, with its switches off.
4. **Replay three machines of the locked prediction now.** Wins 5, 14 and 15 are meant to leave them alone. A repair from the joint plan may change a digit on purpose.
5. Win 7, code and pages. Then rerun what the pages quote.

**Step 5. Win 16's drive and board code, together.** Bare boards and unloaded motors only. Its page step E follows only after its tests pass.

**Step 6. The guide, once, at the end.** Change each status line only if its card is really in. Then:

- **Recount line 3 of the [field guide](../FIELD-GUIDE.md)** (**new**). It says 12 followed, 24 between, 16 missed. By my count, with every card in, it becomes 17, 25 and 10. Rules 13, 33, 41, 51 and 54 become "followed on paper". Rules 8, 30 and 47 leave "missed".
- **Re-sort [EASY-WINS](../EASY-WINS.md) once.** Win 20 raises its own score to 3.2. Win 9 suggests lowering its own to 2.4. Keep the item numbers, because other pages use them.

## The owner's decisions

**Yes or no, most important first. "Yes, except card N" is a fine answer.** Every card advises yes. The cards hold 20 questions; they are grouped here.

| | Question | A yes costs | Cards |
|---|---|---|---|
| **D1** | Must every brake, ankles aside, hold 1.3 times its worst load at its hottest, and prove 1.3 times before the first move and again within 8 hours or a shift? At other starts a small push is enough. | About 6.2 kg for 24 brakes. A deep crouch must end before the knee brake reaches 80 °C. A brake that weakens can stay hidden for up to 8 hours | 2, 3 |
| **D2** | May a joint refuse to start, brake closed, until a person has looked, when its angle does not match the saved one, the arm stands over 65 mrad (3.7°) from the plan, or the drive wakes outside its range? | More stops. After a power cut with a brake open, a person reads the arm's scale from outside its reach and types the angle | 7, 14, 15 |
| **D3** | Shall the first bench joint be held to 2.0 rad/s, with its board braking at 2.3, and its parts be sized for at least the weakest and strongest brake at that speed? | This bench cannot check the locked prediction at 4.7 rad/s, and bench steps 6 to 9 must be rewritten. A no keeps the shaft order on hold | 8, 20 |
| **D4** | For a trapped person, do we adopt: support the arm, push with a bar, then open the coupling, and practise once on a dummy with everything unplugged, before the first powered step? | A spoiled brake lining or a spare brake. Our reviews disagree: others would open the brake once the arm is supported | 1 |
| **D5** | May drive and board accept only new orders, on bare boards and unloaded motors for now? | A repeated order then lets a loaded arm drop 4 to 5 mm by hand, from rest, and more when moving. So no loaded joint yet | 16 |
| **D6** | Do we fix these build rules: main fuse drawn with its size left blank; finished lithium packs only, with the maker's charger; cable holders at every joint; a 30 cm data cable for the first joint? | About 24 hours of holder work for a whole robot (a guess), less choice of packs, and an adapter fixed near the joint but out of its reach | 4, 6, 13, 17 |
| **D7** | May these stand until hardware corrects them: 15800 for the M8325s sensor; Kp and Kd left alone until the gear is measured; a Kv 10 to 25% off may go on as far as step 12? | A real arm probably rings more than simulated. A motor with a doubtful Kv runs under a low current limit up to the weight test | 10, 12, 19 |
| **D8** | Do we adopt these working rules: three answers before a new simulation study; the old arm kept "for comparison only"; ten brake closings judged by mean plus 4.0 standard deviations? | A little writing per study. A good brake may often come out "cannot tell" | 5, 9, 18 |

**Can wait:** the 140 °C magnet instead of the 70 °C one (win 11). Its text is safe with either.

**A no to one card does not stop the others, with one exception:** without win 14, leave out win 15's pages and rig code.

## Edits that clash, and how to merge them

### Clashes that would break something

1. **Win 7 against the replay in win 5 (new).** Win 5 expects three replayed machines to be the same, and `test_joint_all.py` demands it of the stored replay file. Win 7 says that every healthy run then starts differently.
   - **Merge:** replay before win 7, as in step 4. Do not overwrite that file afterwards, and do not relock the prediction.
   - VIRTUALJOINT line 279 says that today's programs give the same digits. With win 7 in, reword it: they did so up to the change of the first order.
2. **`joint/host.py`, wins 7, 14 and 15.** Apply 14, then 15, then 7.
   - After line 6: both constant lines stay, `FIT, MOVED` and `START_OFF, FADE_S`.
   - Line 25: win 14 changes the start, win 15 follows directly after `self.why = [None] * len(machines);`, win 7 changes the end.
   - After line 38, from top to bottom: win 7's three lines, win 14's block C, win 15's block G. Win 15's block ends with `continue`, so nothing may stand below it that must always run.
   - Last line of `orders`: win 14's block D, with its first line replaced by win 15's edit H.
   - **Still open (new):** after win 7's own refusal the model's brake opens anyway, while the page says that it stays closed. Win 14 keeps the brake closed only for its own checks. Win 7's `refused` should also feed win 14's `start_fault`. No card has that text or a test for it.
3. **`topics/WHOLELEG.md:274`, wins 5, 14 and 15.** Each adds nearly the same line, and a test needs its words. Add it once, naming only what is in:
   - `- **Today's joint, file for file.** These runs were made with older files of the joint. Since then came a file for real arms, a start check and drive range limits, all unused here, and a new first order in the robot computer.`
   - If joint plan step 1 changes how the joint behaves, say that there too.
4. **`topics/PACKAGE.md`, after line 153, wins 12 and 15 (new).** Win 15 says that the order of the rows does not matter. It does: win 12 writes "only right with the next row". So the thermistor row comes directly after line 153, and the two limit rows below it.

### The same sentence, changed twice

5. **`topics/STOPBOARD.md:241`, wins 14, 15 and 7.** Apply in that order. Win 7's old text is then gone, so add only its two new sentences at the end of item 4. Win 2 moves the brake push into step 5, after these checks. If a check there resets a drive, all of step 4 is repeated.
6. **`topics/STOPBOARD.md:261`, wins 2 and 14.** With both in, write: `Our model now runs every check above from pin readings, except the two angle checks and the full brake push,`. Until win 14 is in, use win 2's own words.
7. **`topics/VIRTUALJOINT.md:118`, wins 14 and 7.** Win 14 replaces the last sentence. Win 7 rewrites "only once the brake was already open", but only after its rerun.
8. **VIRTUALJOINT, "weakest brake", wins 5 and 20.** Win 5 means 4 N·m, win 20 means 2.8. Write "With a 4 N·m brake" in win 5's section, and in `EASY-WINS.md:75`.
9. **FIRSTJOINT step 10, wins 13 and 17.** The first cell becomes: `10. **First check the cable holders, as above.** Tiny torque, then pull the data cable at the computer's end, out of the joint's reach. With a 30 cm data cable that means the USB plug at the computer. Try the supply switch`

### The same place, both texts fit

| Place | Cards | Merge |
|---|---|---|
| FIRSTJOINT, above `## Commands` | 6, 11, 17, 19 | Win 19 goes directly under the paragraph on step 11's helper. Then 17, 11, 6. Any order passes the tests, by reading |
| FIRSTJOINT, step 8 and rows 8a to 8c | 11, 17 | Win 17 changes the row of step 8. Win 11 adds rows below it |
| PARTS, line 18 and below | 8, 11, 13 | Win 11 extends the line. Then win 8's shaft paragraph, then win 13's holder paragraph. Win 8 deletes line 20 |
| PARTS, before `## Estimates that matter` | 5, 8 | Win 8's table, then win 5's section without its flange paragraph |
| BENCHDAY, between "Weigh the arm first" and "Each step has its own limits" | 11, 13 | Both bullets, either order |
| VIRTUALJOINT, around line 293 | 5, 10 | Win 5 above, win 10 below |
| RECOMMENDATION, lines 73 and 74 | 4, 6 | A new line after 73; 74 is extended |
| COMMISSIONING, robot leg, step 1 | 14, 15 | Win 14's sentences, then win 15's |
| Field guide, rule 18 | 2, 3 | Different lines: 182 and 183 |

### The same subject, different numbers

10. **Damping Kd, wins 5, 10 and 20.** Win 10 leaves the drive at 15.5 N·m·s/rad. Wins 5 and 20 use 25.5 for a real arm, in simulation only. Both can stand, but every run with a real arm must print its Kd.
11. **Speed limits, wins 3, 8 and 20.** Win 8's 2.0 rad/s is for the first bench. Win 3's 2.5 is for a robot shoulder. The 4.7 in win 20 is a test speed, not a permitted one. Name the joint each time.
12. **"Size 80", wins 2 and 3.** Two products share the size: Cobot, 4 N·m, and Lean, 5.5. Win 2's remark that size 80 is too small for the knee test (4.7 N·m wanted) is true of the Cobot type only. Always write the type.
13. **Magnet and Kv, wins 11 and 19 (new).** Win 11 sends a builder with a broken paint line back to calibrate again. Win 19 says that a new calibration after step 12 changes the torque. So after such a repair, repeat steps 9 to 12.

### Older proposals for the same lines

Several cards replace texts in `library/pages/` or `library/CONFLICTS.md`: wins 2, 3, 4, 6, 8, 12 and 14 name theirs. **Apply only one set.** Where a card names an older text, use the card, with one exception: if the cure for the board's start-up fault is accepted first, use its text for STOPBOARD line 234 and skip win 4's edit D.

## What this index does not show

- **I did not try the edits.** I opened the shared lines in STOPBOARD, PACKAGE, FIRSTJOINT, BENCHDAY, VIRTUALJOINT, PARTS, `host.py` and the two guide pages. For other places I rely on the cards.
- **The merged code order in `host.py` was read, not run.** Wins 7, 14 and 15 have never been together in one file.
- **The new count of 17, 25 and 10** assumes that every card goes in, including win 1's rescue plan.
- **None of this makes a joint safe to stand near.** Nobody may be within reach of a powered joint.
