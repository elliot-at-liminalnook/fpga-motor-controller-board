# Win 8: list the worst torque on every part, and hold the shaft order

**Status: ready.** The table and page edits need no decision. The output shaft stays on hold until the owner decides the speed limit in section 5.

**Proposal only. Nothing here has been applied, built, run or measured.** Written 2026-12-23. Item 8 of [EASY-WINS](../EASY-WINS.md), rule 8 of the [field guide](../FIELD-GUIDE.md). All torques are hand sums or our simulation.

## 1. The change

**Add a table to `independent/commercial/joint/outside/PARTS.md` with one row per part that carries the joint's torque: worst torque, rating, or "unknown". Do not order the output shaft until the bench's top speed is decided.**

Why:
- The parts list stops at 84 N·m (simulated) and 105 N·m (by hand). With a real arm the hand sum reaches **165 N·m**.
- At 165 the advised steel would start to stay bent. The aluminium shaft in the kit would do so much earlier.
- **Speed decides the shaft.** From 2.3 rad/s the upper hand sum is 117 N·m. From 4.7 rad/s it is 165.

**Words.** *Yield*: the stress at which metal stays bent. *Stub*: the short output shaft between gear and arm. *Flange*: the torque sensor there. *Frozen stop*: the drive hangs, the motor lets go, and the brake grips about 28 ms later.

## 2. What to edit

Line numbers were read on 2026-12-23. Other sessions edit these files, so search for the old text.

### A. `independent/commercial/joint/outside/PARTS.md`

**A1. Line 13, the flange row.**
- Old: `| Force flange | ATO-DYJN-103, 100 N.m | $135 | 0.3 % bend, last limit 150 % |`
- New: `| Force flange | ATO-DYJN-103. The model uses 100 N.m; choose 200 N.m for a real arm | $135 for either | 0.3 % bend, safe to 120 %, last limit 150 % |`
- Keep the last cell of the row as it is.
- The [seller's page](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm), opened today, gives 120 % and 150 %, and one price, $134.92, for 2 to 200 N·m.
- Cost of the larger size: its error is a share of full scale, so it doubles in N·m. The 0.3 % bend becomes 0.6 N·m.
- **Do not order it yet either.** One end is a square plug, which is loose unless clamped. The seller's two-flange type may fit better ([clamp page](../../followup/creeping-clamp.md), finding 8).

**A2. After line 18, a new paragraph.** Line 18 itself stays, because win 11 searches for its last words.
- New: `**Also a short steel output shaft,** because the kit's own is aluminium. **Do not order it yet:** see "Worst torque on every part".`

**A3. Delete line 20 and put the section below in front of `## Estimates that matter`.**
- Line 20 starts: `**The 50 N.m flange is too small.** A brake stop at full speed`
- The paragraph on the hot brake (line 22) stays where it is, above the new heading.

```markdown
## Worst torque on every part

**No complete chain below is cleared for a brake stop at 4.7 rad/s.** Hand sums without damping, not measurements. Bench arm: 4.65 kg, 0.70 kg m2, 17.3 N.m when level. Strongest brake the maker allows: 7 N.m.

"At 4.7" is a frozen stop from the model's top speed. It is a best estimate, not a ceiling: a rougher sum gives 180. "At 2.3" is for a bench held to 2.0 rad/s whose board brakes at 2.3. That limit is proposed, not built.

| Part, from motor to arm | At 4.7, N.m | At 2.3, N.m | Rating, N.m | Verdict |
|---|---:|---:|---|---|
| Motor screws, M3 on a 31 mm circle | about 7 | about 7 | unknown: screw count and depth not found | open |
| Brake, mayr size 80 | 7, then it slips | 7 | 4 very likely, not guaranteed; up to 7; less when hot | slips by design |
| Shaft we make, and its 2 mm key | 11 | 7.8 | unknown: the gear's maker gives none | open; key side pressure about 420 and 300 MPa |
| 5:1 stage, next to the motor | 55 | 39 | broke at 240, standing load | no shock rating |
| 3:1 stage | 165 | 117 | held 290, standing load | no shock rating |
| Output socket | 165 | 117 | broke at 250, standing load | no shock rating |
| Gear housing and its plate | 154 | 109 | unknown: plate not drawn | open |
| Output shaft in the kit, aluminium | 165 | 117 | stays bent from about 92 to 107, if temper T6 | **too weak** |
| Output shaft, steel with 690 MPa yield | 165 | 117 | stays bent from about 147 | **too weak at 4.7**; 1.26 times at 2.3 |
| Clamp from output shaft to flange | 165 | 117 | unknown: not drawn. Ask for at least 215 | open |
| Force flange, 100 N.m | 165 | 117 | safe to 120, last limit 150 | **too weak at 4.7**; no room at 2.3 |
| Force flange, 200 N.m | 165 | 117 | safe to 240, last limit 300 | passes, the sensor body only |
| Flange's own screws and square plug | 165 | 117 | unknown: screw count and fit not stated. Four M6 would hold about 143 by friction | open |
| Hub and screws to the arm | 165 | 117 | unknown: not drawn. Ask for at least 215 | open |
| Arm bearings | side load, not torque | same | unknown: none chosen | open |
| Gear and output shaft when the arm hits an outer end stop | up to about 190 | same | as above | **would bend the 690 MPa shaft**: replace it after a hard hit |

- **A standing load that broke a part once is not a rating.** REV warns that shocks can break the gear within its limits, and that a sideways load on the shaft lowers them.
- **The older figures were for a lighter arm.** 84 N.m is our simulation with 0.18 kg m2 and a nominal brake. 105 is only the torque at which the strongest brake slips, 4 x 1.75 x 15.
- **Do not order the output shaft yet.** At 4.7 rad/s with a margin of 1.3 it needs steel of about 1,000 MPa yield. At 2.3 rad/s a certified 690 MPa bar keeps 1.26.
- **No brake stop with the kit's aluminium shaft.** Weighing and play tests up to 17 N.m are fine.
- **The 50 N.m flange is too small for a brake stop.** Its last limit is 75 N.m; even the lighter arm reached 84.
- Sources, under `docs/independent-commercial/library/`: `followup/true-arm.md` finding 7; `specs/joint-mechanics.md` sums 1 to 3; `followup/steel-shaft-or-other-gear.md`; `followup/creeping-clamp.md` sum 2; `guesses/mechanics.md` finding 13 (the 180). Gear: [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings).
```

### B. Pages that would then contradict it

**B1. `docs/independent-commercial/topics/BENCHDAY.md:6`**
- Old: `A planned stop can load the coupling with 84.`
- New: `A brake stop at full speed loads it with 84 in simulation, and by hand with up to 165 for a real arm.`

**B2. `BENCHDAY.md:7`**
- Old: `**So prove the coupling to 84 N·m by other means before the arm is ever lifted.**`
- New: `**So 84 N·m is not enough proof.** Prove the coupling, by other means, above the largest stop you allow, before the arm is ever lifted ([worst torques](../../../independent/commercial/joint/outside/PARTS.md)). For a bench held to 2.0 rad/s the proposal is 128 N·m, unpowered and behind a shield. Do not load the kit's aluminium shaft or the 100 N·m flange that far.`
- The 128 is card D of the [mechanics spec](../../specs/joint-mechanics.md). It is above 117 and below the steel's 147.

**B3. `BENCHDAY.md`, new bullet after line 43** (starts `- **Steps 6, 7 and 8 raise the arm,**`)
- New: `- **Do not run steps 6 to 9 as written with a real arm.** Any fault in them ends in a brake stop. The program orders up to 2.6 rad/s in step 6, about 6 in step 7, 3 in step 8 and 4.7 in step 9. By hand, a stop from 2.6 can reach 124 N·m, from 3 it is 138, and from 4.7 it is up to 165. A 690 MPa steel shaft stays bent from about 147. The proposal is to start at 1.0 rad/s and stay at or below 2.0. The program does not do that yet. **Step 5 already closes the brake at 1.5 rad/s:** fit the steel shaft before it.`
- Do not edit the step table (lines 29 to 40) by hand. It lies between `<!-- plan -->` and `<!-- end plan -->`. `studies/benchday/report.py`, `plan()`, fills it from `steps.py`, and a test compares the two. `steps.py` is one of the frozen rules, so new speeds need new test machines.

**B4. `BENCHDAY.md:274`**
- Old: the whole bullet that starts `- **That the coupling holds a brake stop.** A planned stop can put` and ends `safe way to load it to 84.`
- New bullet: `- **That the coupling holds a brake stop.** The hanging steps reach 55 N·m at most. A stop reaches 84 in simulation and up to [165](../../../independent/commercial/joint/outside/PARTS.md) by hand with a real arm. We have not worked out a safe way to load it that far.`

**B5. `docs/independent-commercial/topics/TORQUECELL.md:62`**
- Old: `one at full speed put 84 N·m on gear and flange`
- New: `one at full speed put 84 N·m on gear and flange, and by hand a real arm reaches up to 165`

**B6. `docs/independent-commercial/library/guide/FIELD-GUIDE.md:109`, only after A is applied**
- Old: `**Our status: missed.** The parts list stops at 105 N·m,`
- New: `**Our status: listed, not solved.** The parts list now shows up to 165 N·m and names the unknown ratings,`

**B7. `independent/commercial/studies/benchday/report.py:100`, the sentence printed on the bench**
- Why now: it tells a person to prove the coupling to 84, which is too low.
- Old: `A planned stop can put {STOP_NM} N.m on the coupling: prove it to that before the last step.`
- New: `A brake stop at full speed can put {STOP_NM} N.m on the coupling in simulation, by hand up to 165 with a real arm: prove it above the largest stop you allow before the last step.`
- `STOP_NM` stays 84, the simulated value. The test's words, "84 N.m on the coupling", survive.
- By reading, `report.py` is not in the frozen list (`score.py:54`). Stored results hold its old hash, but the tests compare only the `joint/` part.

### C. Leave these alone, on purpose

| Place | It says | Why not now |
|---|---|---|
| `joint/outside/data.py:19` | "a brake at +75 % puts 105 N.m on the gear" | **The file's hash is stored in the locked prediction** (`joint/predictions/first-heavy-joint.json:128`). Even a changed comment would break the match. 105 is right as the slip torque |
| `joint/outside/data.py:14` | The kit's shaft is steel, 3,100 N·m/rad | Wrong, but same reason. It belongs in a new, named set of parts |
| `tests/test_joint_outside.py:177` | 105 on the gear | A correct sum of the slip torque |
| `library/gears/SECOND.md:13` | At least 650 MPa | A dated vote count. The later [shaft count](../../followup/steel-shaft-or-other-gear-COUNT.md) asks for 690, and this page puts both on hold |
| `library/procedures/gear.md:11` | Stops of 84 simulated, 105 to 128 by hand | Out of date, but its limit of 17.7 N·m still holds by hand. The procedure is not approved for use. Correct it when that page is next edited |

**How I searched.** `grep` for 84, 105, 120, 128, 148 and 165 N·m, "output shaft" and the flange's part number, in the main pages, `topics/`, and the project's joint, study and test folders, without vendor, build and result folders. Outside `library/`, only the places in B and C gave the old stop torque. Dated reviews in the library keep older figures.

**A clash to know about.** [CONFLICTS](../../CONFLICTS.md) item 31 proposes other words for BENCHDAY lines 39 and 274. Use the words here: line 39 is made by a program.

## The sums, so they can be checked

1. **165 N·m.** The brake slips when the gear carries (105 + 0.6) ÷ 0.881 = 120. The arm swings on: 102 + √(18² + 59²) = 164, which the source page rounds to "about 165". The gear's spring, 1,614 N·m/rad, is borrowed from another machine.
2. **117 N·m.** Falling for 28 + 4 ms at 19.6 rad/s² adds 0.63 rad/s to 2.3. Then 17.3 + √(13.8² + 0.702 × 1,614 × 2.93²) = 117. It assumes that the rotor locks at once.
   - **A stiffer gear changes it little.** Gear at 1.5 × 1,614 = 2,421, in line with a 40 mm steel shaft of 5,960, gives 1,722 N·m/rad. Then 17.3 + √(13.8² + 0.702 × 1,722 × 2.93²) = 120, and the shaft keeps 147 ÷ 120 = 1.22.
   - **From 2.6 rad/s,** 28 ms of falling: 3.15 rad/s at the grip, so 17.3 + √(13.8² + 1,133 × 3.15²) = 124.
   - **From 1.5 rad/s,** the same sum gives 88. That is for a level arm; step 5 stays near hanging.
   - **Speed ordered in step 7:** 1.2 rad in 0.36 s, smooth: 1.875 × 1.2 ÷ 0.36 = 6.25 rad/s.
3. **Motor side, friction left out.** 165 ÷ 15 = 11.0 N·m, and 117 ÷ 15 = 7.8. The 5:1 stage carries a third of the output: 55 and 39. The housing holds the difference: 165 − 11 = 154, and 117 − 8 = 109.
4. **Motor screws.** The brake sits between motor and gear. The screws carry the motor's push, 60 A × 0.083 = 5.0 N·m, or the torque that stops its rotor, at most about the brake's 7.
5. **Key.** 11.0 N·m ÷ 4 mm = 2,750 N. Over 1.0 × 6.5 mm that is 423 MPa. At 7.8 N·m it is 300.
6. **Steel shaft, half-inch hexagon.** 387 mm³ × 0.577 × 690 MPa = 154 N·m. An undersize bar (× 0.976) and an end hole (× 0.979) leave 147.
   - No margin at 165: 165,000 ÷ 387 ÷ 0.577 ÷ 0.976 ÷ 0.979 = 773 MPa.
   - Margin of 1.3 at 165: **1,005 MPa**. EASY-WINS gives 920 to 1,010, because an older sum used 402 mm³ and no losses.
   - Margin of 1.3 at 117: 713 MPa. So a 690 MPa bar just misses 1.3 and keeps 147 ÷ 117 = 1.26.
   - The kit's aluminium: 96 to 112 before losses, × 0.976 × 0.979 = 92 to 107.
7. **Clamp and arm screws.** 1.3 × 165 = 215 N·m.
8. **Flange screws.** Four M6 on 45 mm: 4 × 1,593 N × 0.0225 m = 143 N·m. The count of four is a guess, and 1,593 N needs class 12.9 screws on clean steel.
9. **Outer end stop.** The rotor runs on into the gear: √(0.128 × 1,614) × 13.3 rad/s = 191 N·m. This is the spec's worst padded hit, 73 J. A battery runaway can be worse.

**Sources opened today:** REV's ratings page (3:1 held 290, 5:1 failed at 240, socket failed at 250; static, at stage output). The flange seller's page. mayr B.8981.EN p. 15 (4 N·m, +75 %, less when hot). REV drawing 21-2108 (2 mm key, 8.5 mm long). Steel strength comes from the shaft page; I did not reopen its seller.

## 3. The test to write first

The change is text, so the test guards the table. Put it in `independent/commercial/tests/test_joint_outside.py`, class `Numbers`.

**In words:** every part in the torque path has a row. The derived numbers agree with 165 and 117. No row says "passes" when its safe rating is under 1.3 times the "At 4.7" torque.

```python
# SKETCH, NOT RUN
def test_every_part_in_the_torque_path_has_a_worst_torque(self):
    text = (Path(data.__file__).parent / 'PARTS.md').read_text()
    self.assertIn('## Worst torque on every part', text)      # fails today
    part = text.split('## Worst torque on every part')[1].split('\n## ')[0]
    rows = [[c.strip() for c in l.strip('|').split('|')]
            for l in part.splitlines() if l.startswith('| ')][1:]
    row = lambda name: next(r for r in rows if r[0].startswith(name))
    for name in ('Motor screws', 'Brake', 'Shaft we make', '5:1 stage', '3:1 stage',
                 'Output socket', 'Gear housing', 'Output shaft in the kit',
                 'Output shaft, steel', 'Clamp from output', 'Force flange, 200',
                 "Flange's own screws", 'Hub and screws', 'Arm bearings', 'Gear and output shaft when'):
        self.assertTrue(all(row(name)), name)                 # no empty cell
    for col, top in ((1, 165), (2, 117)):
        self.assertAlmostEqual(float(row('Shaft we make')[col]), top / data.RATIO, delta=.1)
        self.assertAlmostEqual(float(row('5:1 stage')[col]), top / 3, delta=.5)
        self.assertAlmostEqual(float(row('Gear housing')[col]), top - top / data.RATIO, delta=.5)
    for r in rows:
        if r[4].startswith('passes'):
            safe = float(re.search(r'safe to (\d+)', r[3])[1])
            self.assertGreaterEqual(safe, 1.3 * float(r[1]), r[0])
```

- **Expected today:** it fails at the first `assertIn`, because the section does not exist.
- **Expected after A:** it passes. By hand: 11.0, 55.0 and 154.0; 7.8, 39.0 and 109.2. The only "passes" row has 240 ≥ 214.5.
- **Planted fault:** write "passes" in the 100 N·m flange row. It must fail, because 120 < 214.5.
- The test file needs two more imports: `re`, and `Path` from `pathlib`.
- **It does not show that 165 is right.** That needs the simulation with the real arm, then hardware.
- After B, run `test_benchday.py` and `test_documents.py`. The first looks for "8 of 45 passed", "52 to 66 N·m" and "84 N.m on the coupling", which the new texts keep. The second checks every link.

## 4. What could go wrong, and how to undo it

- **Someone reads 165 as measured.** The table's second sentence says it is not.
- **Someone reads "2.3" as built.** Today the board model trips at 10 rad/s (`PARTS.md:37`). The table calls the limit proposed.
- **The limit fails to hold.** The 117 leaves out a motor that keeps pushing while the brake closes. A runaway can pass 2.3 rad/s before the brake grips.
- **A slower limit stops the present test day.** A board that brakes at 2.3 rad/s would trip in steps 6 to 9. That is the safe direction, but those steps then give no result until the program is changed.
- **Holding the shaft delays the brake tests.** That is intended: the kit's aluminium shaft should not take a hard stop.
- **Wins 1, 5, 11 and 13 touch the same pages.** Win 5 also puts a section in front of `## Estimates that matter`; either order works. Search for the old text again after each.
- **Undo needs a copy.** Today both folders, `docs/independent-commercial/` and `independent/`, are outside Git's history, so there is no commit to revert. Copy the six files first, or commit them if the owner agrees: PARTS.md, BENCHDAY.md, TORQUECELL.md, FIELD-GUIDE.md, report.py and the test file. One printed sentence changes in code. No setting or stored result does.

## 5. The owner's decision

**May the first bench joint be limited to 2.0 rad/s, with its board braking at 2.3, so that a certified 690 MPa steel shaft is enough?**

- **Yes (my advice):** the shaft order can be released once that speed limit is written into the build. Its margin is 1.26 by hand, or 1.22 with a stiffer gear.
  - **This accepts less than the 1.3 asked of the screws.** The [mechanics spec](../../specs/joint-mechanics.md) chose 1.25; the [clamp page](../../followup/creeping-clamp.md) chose 1.3. Neither is a standard.
- **No:** keep the order on hold. A 4.7 rad/s stop needs about 1,000 MPa steel, a larger shaft or another gear.
- **What yes costs:** this bench then cannot check the locked prediction at 4.7 rad/s. BENCHDAY steps 6 to 9 must be written and rehearsed again.

The table itself needs no decision.

## 6. Unproven until hardware

- **The real peak.** Damping lowers it. Play and a stiffer gear can raise it.
- **How the gear takes shocks.** Its maker publishes only standing loads.
- **The key, motor screws, housing plate, arm screws and bearings.** Each is "unknown" or not drawn.
- **The steel itself.** Only a certificate for the bar shows its yield.
- **Repeated stops.** Every sum is for one stop. Metal fatigue is not included.

First check on hardware: stops from 1.0 rad/s with the steel shaft and the 200 N·m flange, nobody within reach. By hand the peak should stay under 71 N·m. A higher reading means the sum is wrong, so stop there.

## Changed after attack

| Was | Now | Why |
|---|---|---|
| Warning covered BENCHDAY steps 8 and 9 | Steps 6 to 9, and steel before step 5 | `steps.py`: step 6 orders 2.6 rad/s, step 7 peaks at 6.25. A fault there also ends in a brake stop |
| Printed "prove it to 84" left for the next round | New edit B7 | It is unsafe advice at the bench. `report.py` is not a frozen rule |
| End stop "unknown" | Up to about 190 N·m | The mechanics spec already had the sum. It bends the 690 MPa shaft |
| One row from flange to arm | Three: shaft clamp, flange's screws and square plug, arm hub | The sensor's body passes; its fixings are not shown to |
| Aluminium 96 to 112 | 92 to 107 | The steel figure included losses, the aluminium one did not |
| Brake "holds 4" | "4 very likely, not guaranteed" | mayr p. 15, note 3 |
| 165 shown without a warning that it can be passed | "Not a ceiling: a rougher sum gives 180" | Guess register, mechanics 13 |
| 117 called an "upper figure" | 120 with a stiffer gear added | The gear spring is a guess of ± 50 % |
| A2 changed line 18 | New paragraph after it | Win 11 searches for the words A2 split |
| New section replaced line 20 in place | In front of "Estimates that matter" | Otherwise the hot-brake paragraph fell under the new heading |
| "Revert the one commit" | Copy the files first | `git ls-files` finds none of them |

**Held up:** the 165, 117, 773, 1,005 and 713 sums, REV's and the seller's figures, the hash of `data.py`, and the old texts in A and B. **Not checked:** no test was run; the steel and M6 figures come from library pages, not from their makers.
