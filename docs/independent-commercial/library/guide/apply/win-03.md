# Win 3: correct the shoulder and knee brakes on the parts list

**Status: ready after a named decision.** The edits fit the files as they stand. The owner must first accept the rule in [section 5](#5-the-owners-decision), because it adds weight and limits how long the robot may crouch.

**Proposal, 2026-12-23, corrected the same day after attack. No other file was changed, and nothing was run, bought or measured.** Loads are hand sums on estimated masses. Brake torques are the maker's.

**Answer:** list a mayr *Cobot* size 80 brake at both lifting joints of each shoulder, and a *Lean* size 60 at the elbow and upper-arm twist. At the knee list a *Lean* size 80 and keep it below 80 °C. Do not list the stronger Lean 90 at the knee until a gear is chosen that survives it.

**"Size 80" is two products.** The Cobot type on our bench list gives 4 N·m. The Lean type gives 5.5. The knee advice was worked out for Lean, but [EASY-WINS](../EASY-WINS.md) and [rule 18](../FIELD-GUIDE.md) quote Cobot's 42 N·m beside it. **A Cobot 80 fails at the knee above 60 °C** (sum below).

## 1. The change and why

**Replace "about 14 N·m at the shoulder" with a brake that still holds 1.3 times the load when hot. The listed one cannot hold the arm straight out with 1 kg, even cold.**

*Cold* here means a brake up to 60 °C. *At the joint* means after the gear: motor-side torque × gear ratio. Gear friction is left out. It helps a brake that holds, but nobody guarantees it.

**The load, repeated from `studies/robotpack/pack.py` 25 and 53 to 56.** Arm straight and level, mass × distance from the shoulder:

| Part | kg × m | kg·m |
|---|---|---:|
| Upper arm | 0.6 × 0.135 | 0.081 |
| Elbow unit | 0.83 × 0.25 | 0.208 |
| Forearm | 0.4 × 0.38 | 0.152 |
| Two wrist units | 0.83 × 0.47 + 0.83 × 0.49 | 0.797 |
| Hand | 0.3 × 0.56 | 0.168 |
| Load | 1.0 × 0.61 | 0.610 |
| **Sum** | | **2.016** |

- 2.016 × 9.81 = **19.8 N·m**. Real elbow and wrist brakes weigh more and make it **20.4** ([brake sizes](../../followup/brake-sizes.md)).
- Another count, with heavier gears and brakes in the arm, gives 23.2 ([second vote](../../cost/SECOND-2.md), line 38). The choice below still passes: 42 ÷ 23.2 = 1.81.
- Even with an empty hand it is (2.016 − 0.610) × 9.81 = 13.8 N·m. The 14 N·m brake gives 14 × 0.7 = 9.8 when hot, so it fails there too.
- The 14 came from a run with a bent elbow and 12.5 N·m of load. The run was right. The posture was too easy.

**The rule:** torque needed cold = 1.3 × load ÷ 0.7. The 1.3 is the test load for vertical axes. The 0.7 is what mayr leaves above 100 °C, up to 120 °C. **Above 120 °C the maker gives no figure.**

| Joint | Load, N·m | Needed cold | Listed now | Proposed, cold | Proposed, hottest | Hottest ÷ load |
|---|---:|---:|---:|---|---:|---:|
| Shoulder pitch and roll | 20.4 | 37.9 | 14 | Cobot 80: 4 × 15 = 60 | 42 | 2.06 |
| Elbow, upper-arm twist, 1 kg | 8.1 | 15.0 | 7.0 | Lean 60: 1.9 × 14 = 26.6 | 18.6 | 2.30 |
| Knee, deep crouch | 40 to 43 | 74 to 80 | 37.8 | Lean 80: 5.5 × 15 = 82.5 | 57.8 | **1.34** at 43 |

EASY-WINS says 37 for the shoulder. That is the same sum with 19.8. I use 20.4, so 38.

**The knee, product by product, at 43 N·m.** Our rule asks for 1.3. mayr's own test sheet asks for more: 1.3 × 1.25 = 1.625.

| Brake at 15:1 | Up to 60 °C | 60 to 80 | 80 to 100 | 100 to 120 | Verdict |
|---|---:|---:|---:|---:|---|
| Cobot 80, 60 N·m | 1.40 | **1.26** | **1.12** | **0.98** | Not for the knee |
| Lean 80, 82.5 N·m | 1.92 | 1.73 | 1.54 | 1.34 | **Choose.** Passes 1.3 throughout; passes 1.625 only below 80 °C |
| Lean 90, 118.5 N·m | 2.76 | 2.48 | 2.20 | 1.93 | Holds best, but see below |

In our simulation the knee's motor winding ends at 97 to 145 °C in a held deep crouch. Nobody knows how warm the brake beside it gets. So "below 80 °C" is a condition to measure, not a fact.

**Why not simply the stronger Lean 90 at the knee?** Four reasons, each checked:

| | Lean 80 | Lean 90 | Why it matters |
|---|---:|---:|---|
| Strongest unit (+75 %) at the joint | 144 N·m | 207 N·m | The bench gear's 5:1 stage **broke at 240** in a standing test. The swing of the limb adds to these values. If the gear breaks, the brake holds nothing |
| Closing time t1, direct-current side | 20 ms | 30 ms | Our "24 to 32 ms", and a reset that waits for the grip, are for size 80 |
| Coil current to open, 24 V | 2.5 A | 3.0 A | The stop board's switch Q5 is listed at 2.5 A and its supply at 3 A |
| Smallest shaft bore | 15 mm | 23 mm | The bench gear takes an 8 mm shaft, so either needs a stepped shaft |

**Evidence**

| Claim | Source, opened by me unless marked | Type, confidence |
|---|---|---|
| Cobot 80 is 4 N·m, 0.52 kg. Less 10, 20 and 30 % above 60, 80 and 100 °C | mayr B.8981.EN, 23/11/2023, p. 15 (`docs/datasheets/library/mayr-b.8981.en_23-11-2023.pdf`) | Maker's specification, high. The torque is "very likely", not guaranteed |
| Lean 60, 80 and 90 are 1.9, 5.5 and 7.9 N·m, +75 %, with the same heat loss. Bores and coil power | mayr servostop brochure, PDF p. 6 (`brake_mayr_cobot_brochure.pdf`, same folder) | Maker's specification, high |
| t1 is 15, 20 and 30 ms for sizes 60, 80 and 90, both types, ±20 % | Same brochure, p. 10; B.8981.EN p. 18 | Maker's specification, high |
| Test at 1.3 times the load, at the latest after 8 hours or a shift | [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), English part, table 2, items 2.2 and 2.3 | Guidance for vertical factory axes, high. For a robot it is our choice |
| Brake at least 1.25 times the test torque. This sheet gives a heat loss only up to 80 °C and says to ask mayr above that | mayr static brake test sheet, 04/26/2022, p. 1 (`brake_mayr_statictest_en.pdf`) | Maker's specification, high |
| 5:1 stage broke at 240 N·m; 8 mm shaft | `joint/outside/PARTS.md` 11 and 18 | Maker's test as quoted by our page; not reopened |
| Q5 at 2.5 A, supply 3 A | `topics/STOPBOARD.md` 315 and 198 | Our design page; chip sheet not reopened |
| Shoulder load 19.8 N·m | `pack.py`, table above | Estimate: geometry high, masses low |
| Knee 40 to 43, elbow 8.1, and 20.4 | [Brake sizes](../../followup/brake-sizes.md) and [its review](../../followup/brake-sizes-REVIEW.md). Sums read, not repeated from the model | Estimate, medium |

## 2. Every edit

Paths in A to E start at `docs/independent-commercial/`. Line numbers are from 2026-12-23. **Search for the old text, because other proposals may move the lines.**

**These edits replace three older proposals for the same lines. Apply only one set:** [CONFLICTS](../../CONFLICTS.md) item 30, [pages/PACKAGE](../../pages/PACKAGE.md) rows 28 and "43, 139", and [pages/PROTECTION](../../pages/PROTECTION.md) row 399.

### A. `topics/PACKAGE.md`, the parts list

**A1, line 28, choice cell.** Old:

```
37.8 N·m heavy, 7.0 N·m arm, **about 14 N·m at the shoulder**.
```

New:

```
**Changed 2026-12-23, by hand:** shoulder pitch and roll: mayr **Cobot** size 80 on the motor of a 15:1 gear, 60 N·m cold and 42 at its hottest. Elbow and upper-arm twist: mayr **Lean** size 60 at 14:1. Knee: mayr **Lean** size 80 at 15:1, kept below 80 °C. A Cobot 80 is too weak there. Hip roll is open. Other joints: [brake sizes](../library/followup/brake-sizes.md). Rule: a brake at its hottest must still hold 1.3 times the load. Buy none yet: masses, shafts and gears are not settled. Our runs used 37.8, 54 or 60 N·m on heavy joints and 7.0 or 14 on arms, not this set.
```

The next sentence, "Expect it to grip 24 to 32 ms after the order", stays true for size 80. Add after its link:

```
 That is for size 80. Size 90 takes about 10 ms longer by the maker's table, so never fit one without new stop times.
```

To place it, find `([stop board](STOPBOARD.md)). One shared wire closes them all` and put the new sentence between the two sentences.

**A2, line 28, reason cell.** Old:

```
Estimates, from [Protection](../PROTECTION.md). In the [whole-robot study]
```

New:

```
Torques are the maker's; loads are hand sums on estimated masses. An arm straight out with 1 kg needs 20.4 N·m, so the 14 we listed let it sink. In the [whole-robot study]
```

**A3, same cell.** Without this, one cell would hold two different sums for one brake. Old:

```
One 4 N·m motor brake gives 50.4 N·m through 14:1, by hand ([Architecture](../ARCHITECTURE.md)).
```

New:

```
[Architecture](../ARCHITECTURE.md) takes 10% off for the gear. We do not, because gear friction helps a brake that holds.
```

**A4, line 23, first cell.** Shoulder roll carries the same load when the arm reaches sideways, and the light motor gives only 17 N·m. Old:

```
| Arm shoulder, if the arm holds about 1 kg out in front |
```

New:

```
| Arm shoulder, pitch and roll, if the arm holds about 1 kg straight out |
```

**A5, line 23, reason cell.** Two joints now carry the large motor, so the price doubles: 356 − 278 = $78 a joint. Old:

```
About $78 more per shoulder, by the prices below
```

New:

```
About $78 more per joint, so $156 per shoulder, by the prices below
```

The clamp still fits. By hand, an arm branch with two heavy and four light joints returns 2 × 647 + 4 × 29 = 1,410 W at job speed. That needs less than 40.8² ÷ 1,410 = 1.18 Ω, and we list 1.0.

**A6, line 37, add one bullet below it.** Find:

```
- **It sits on the motor side.** If the gear slips
```

New bullet after that line:

```
- **A brake that holds is not a brake that stops quickly.** By hand, a straight arm with 1 kg at 4.7 rad/s still moves the hand 216 to 271 mm after its drive freezes, with a cold Cobot size 80. With a hot one it is about 420 mm. Plan on at most 2.5 rad/s ([true arm](../library/followup/true-arm-COUNT.md)). A limit in the robot's computer does not hold a runaway drive.
```

*The 420, by hand, with the method of [brake sizes](../../followup/brake-sizes.md):* braking (42 + 0.61 − 17.97) ÷ 1.01 = 24.4 rad/s². Travel 0.138 + 5.18² ÷ (2 × 24.4) = 0.688 rad. × 0.61 m = 0.42 m.

**A7, line 277.** Old:

```
15:1, the 14 N·m shoulder brake, the shared brake wire
```

New:

```
15:1, the brakes listed since 2026-12-23 (hand sums, never simulated as a set), the shared brake wire
```

### B. `topics/ROBOTPACK.md`, the study behind the 14

Lines 43 and 44 record what was simulated. Keep the numbers and add the warning.

**B1, line 43.** Old:

```
| Shoulder brake | 7 N·m | 14 N·m | Part | An arm that sinks with 1 kg |
```

New:

```
| Shoulder brake | 7 N·m | 14 N·m in these runs. **Too weak for a straight arm: list a mayr Cobot size 80, 60 N·m** ([package](PACKAGE.md)) | Part | An arm that sinks with 1 kg, elbow bent |
```

**B2, line 44.** Old:

```
so 37.8 leaves little |
```

New:

```
so 37.8 leaves little. *Added 2026-12-23:* with real brake weights the knee needs 40 to 43 by hand, and a hot 60 N·m brake gives 42. See [package](PACKAGE.md) |
```

**B3, line 139.** Old:

```
**Choose about 14 N·m.** Our first version said
```

New:

```
**Do not choose 14 N·m from this run.** The elbow was bent. Straight out, the same arm needs about 20 N·m by hand, and a hot brake loses 30%. List a mayr Cobot size 80, 60 N·m ([package](PACKAGE.md)). Our first version said
```

Keep the sentences "With 10 N·m it slips 6 degrees ..." and "sinks 37 degrees" word for word. `studies/robotpack/runs.py` 341 and 350 supply them to a test that checks the page.

### C. `topics/RECOVER.md`

**C1, line 399.** Old:

```
and brakes of 54 and 14 N·m. *Added 2026-12-23:
```

New:

```
and brakes of 54 and 14 N·m, as simulated. *Added 2026-12-23: do not choose brakes from these two figures; use [package](PACKAGE.md). Also,
```

The sentence then runs on with "do not close every brake on a robot that steps".

### D. `library/BRIEF.md`

**D1, line 13.** Old:

```
The 14 N·m shoulder brake should be at least 28 N·m.
```

New:

```
The 14 N·m shoulder brake should be at least 38 N·m cold. A mayr Cobot size 80 on 15:1 gives 60 ([brake sizes](followup/brake-sizes.md)).
```

### E. The guide itself

**E1, `library/guide/EASY-WINS.md`, item 3.** Old:

```
Keep its brake below 80 °C or fit size 90 ([brake sizes]
```

New:

```
The Cobot size 80 above is too weak there once it passes 60 °C. List Lean size 80, kept below 80 °C. Size 90 needs a gear that survives it ([brake sizes]
```

**E2, `library/guide/FIELD-GUIDE.md`, rule 18.** Old:

```
Keep that brake below 80 °C or fit size 90 ([brake sizes]
```

New:

```
That is the Cobot type. List Lean size 80, kept below 80 °C. Size 90 needs a gear that survives it ([brake sizes]
```

### F. `independent/commercial/studies/package/spec.py`

**Do not change `brake_nm` in lines 15 and 16.** Stored runs of several studies were made with 37.8 and 7.0. Changing them would cut the results off from their inputs.

**F1, line 71.** Old:

```python
    ('Brake', '37.8 N.m heavy, 7.0 N.m arm, closed 20 ms after the order. ESTIMATES', 'studies/faults/limits.py:14'),
```

New:

```python
    ('Brake', 'to choose: BRAKES below. The stored runs used 37.8 N.m heavy, 7.0 N.m arm, closed 20 ms after the order: ESTIMATES', 'topics/PACKAGE.md; studies/faults/limits.py:14'),
```

**F2, the shoulder line of the same list.** It must agree with A4. Old:

```python
    ('Arm shoulder holding about 1 kg out in front',
```

New:

```python
    ('Arm shoulder, pitch and roll, holding about 1 kg straight out',
```

**F3, after the closing `]` of `HARDWARE` (line 73), add:**

```python
# What to choose. The runs do not read this. joint: (load N.m, brake, N.m at the motor, gear ratio). Loads: hand sums, library/followup/brake-sizes.md. Hip roll is open
BRAKES = {
    'shoulder pitch': (20.4, 'mayr Cobot 80', 4.0, 15.), 'shoulder roll': (20.4, 'mayr Cobot 80', 4.0, 15.),
    'upper-arm twist': (8.1, 'mayr Lean 60', 1.9, 14.), 'elbow': (8.1, 'mayr Lean 60', 1.9, 14.),
    'knee': (43., 'mayr Lean 80', 5.5, 15.),      # keep below 80 C
}
```

**F4, `spec.json`.** Do not edit by hand. Run the command in `spec.py` line 3, which rewrites `spec.json` and `settings.csv`. From this win expect two changed entries in `spec.json`, brake and shoulder, and none in `settings.csv`. Wins 10 and 12 edit the same script, so check each win's changes separately.

### Checked, and left alone

I searched the Markdown pages of the main folder, `topics/` and `library/`, and the study scripts, for the old values.

| Place | Why it can stay |
|---|---|
| `topics/BALANCE.md` 82; `topics/GUARDPACK.md` 31 | They say what was *simulated* or *first listed*. Still true |
| `PROTECTION.md` 9; `STATUS.md` 25; `topics/RESETSTOP.md` 134; `topics/PACKAGE.md` 220 | They state the brake assumed in those runs |
| `ARCHITECTURE.md` 119; `topics/LEGRATIO.md` 59 | Sums for the example leg. `test_documents.py` demands ARCHITECTURE's 50.4. LEGRATIO already warns that 43 N·m is too little for the big robot. **ARCHITECTURE's $60 per brake was never a quote** |
| `library/QUEUE.md` 40 and 41 | A planned test that includes 14 N·m on purpose |
| `library/followup/`, `library/cost/`, `library/pages/`, `CONFLICTS.md` | Dated reviews. `true-arm-COUNT.md` 13 says "28": break-even when hot, without the 1.3 |
| `joint/outside/PARTS.md` 12 and the locked bench prediction | The bench joint, 17.3 N·m, Cobot 80. 42 ÷ 17.3 = 2.4 when hottest, so it passes. Nothing here touches the prediction |
| `pack.py` 25 | Brake masses 0.30 and 0.10 kg are too low. A separate job, because every run changes |

## 3. The test to write first

**In words.** For each joint on the list, take the maker's torque, multiply by the gear, take off 30 % for heat, and demand at least 1.3 times the load. Add the old list as a planted fault that must fail. Then demand that the page no longer offers 14 N·m.

Place: `independent/commercial/tests/test_package.py`, class `Document`. **Not run:**

```python
    def test_brakes_to_choose_hold_when_hot(self):
        """Failure seen: 14 N.m was listed for a shoulder that needs 20.4 with the arm straight out. mayr B.8981.EN p. 15: 30 % less above 100 C."""
        ok = lambda load, at_joint: at_joint * .7 >= 1.3 * load
        arm = .6*.135 + .83*.25 + .4*.38 + .83*(.47 + .49) + .3*.56 + 1.*.61        # kg m, robotpack/pack.py 53-56
        self.assertAlmostEqual(arm * 9.81, 19.8, delta=.1)
        for load, old in ((20.4, 14.), (8.1, 7.), (43., 37.8), (43., 4. * 15)): self.assertFalse(ok(load, old))      # planted: the old list, and a Cobot 80 at the knee
        for joint, (load, name, nm, n) in spec.BRAKES.items(): self.assertTrue(ok(load, nm * n), (joint, name))
        self.assertNotIn('about 14 N·m at the shoulder', DOC.read_text())
```

**Expected before the edits:** it fails, because `spec.BRAKES` does not exist. With only F3 added, it fails on the last line, because the page still says 14.

**Expected after, by hand:**

| Case | Hot torque, N·m | 1.3 × load | Result |
|---|---:|---:|---|
| Shoulder, old | 14 × 0.7 = 9.8 | 26.5 | Must fail |
| Elbow, old | 7 × 0.7 = 4.9 | 10.5 | Must fail |
| Knee, old | 37.8 × 0.7 = 26.5 | 55.9 | Must fail |
| Knee, Cobot 80 | 60 × 0.7 = 42.0 | 55.9 | Must fail |
| Shoulder, new | 60 × 0.7 = 42.0 | 26.5 | Pass |
| Elbow, new | 26.6 × 0.7 = 18.6 | 10.5 | Pass |
| Knee, new | 82.5 × 0.7 = 57.8 | 55.9 | Pass, by 3 % only |

**What it does not cover:** wear, oil, stopping distance, the gear's strength, hip roll, or whether the brake fits the shaft. The knee's 3 % disappears if its load passes 44.4 N·m.

**Other tests that read the edited pages:** `test_documents`, `test_robotpack`, `test_guardpack`, `test_recover` and `test_first_steps`. By reading, I found no check that these edits break: `test_guardpack` needs "Arm shoulder" and "24 to 32" on the package page, and both stay. Run them all the same.

## 4. What could go wrong

- **A stronger brake loads the gear harder.** The strongest Cobot 80 grips with 105 N·m at the shoulder, and a Lean 80 with 144 at the knee. The swinging limb adds more: for the bench arm our hand sum turns 105 into about 165 ([true arm](../../followup/true-arm.md), finding 7). No peak was worked out for the knee. **So choose the knee gear and brake together.** The gears of the 14:1 arm joints are not chosen either; they must take at least 1.9 × 1.75 × 14 = 47 N·m.
- **Fit.** The Cobot type has no hub: its rotor screws to a part we must make. Lean 80 needs a seat of at least 15 mm on a shaft that ends in 8 mm for the bench gear. By hand, the strongest Lean 80 twists a plain 8 mm shaft to 16 × 9.6 N·m ÷ (π × 0.008³) = 96 MPa, before the key slot weakens it.
- **Weight.** The full set of 24 brakes adds about 6.2 kg to the drawing: 6.4 in [brake sizes](../../followup/brake-sizes.md), minus 0.2 for the lighter Cobot type at four shoulder joints. Large motors at four shoulder joints add up to 2.6 kg more. That raises every load on this page a little.
- **Opening current.** One size 80 coil takes 60.6 W, or 2.5 A at 24 V. Open the brakes one at a time.
- **Coil checks.** The stop board's current limits were set for a size 80 coil. Size 60 draws less (42.6 W to open), so its limits must be worked out again.
- **False comfort.** Someone may read "holds" as "stops". Edit A6 is there for that reason.

**Undo:** both folders are outside Git's history today, so there is no commit to revert. **Copy the seven edited files, `spec.json`, `settings.csv` and `test_package.py` first.** No stored run or drive setting depends on these edits. Keep the test's planted cases even after an undo, because they record a real mistake.

## 5. The owner's decision

**Shall every listed brake, ankles aside, hold 1.3 times its worst load at its hottest, although the 24 brakes then add about 6.2 kg, and a deep crouch must end before the knee brake reaches 80 °C?**

I recommend yes. An ankle may slip, because the foot tips first. Hip roll stays open until its gear is chosen: a Lean 80 misses the rule there by a little (57.8 against 1.3 × 46 = 59.8).

If no, the list must state a lower load limit instead: with the 14 N·m brake, no straight arm at all once the brake is hot.

## 6. Unproven until hardware

- **The masses.** A scale and the finished arm replace the 20.4 N·m.
- **Brake temperature** beside a loaded knee motor. This decides how long the robot may crouch.
- **Torque after wear.** mayr publishes no figure. With our harsh guess for hot and worn, a Lean 80 at the knee has no margin left ([brake sizes](../../followup/brake-sizes.md)).
- **Stopping distance.** The 216 to 271 and 420 mm are hand sums. Card 4 in the [queue](../../QUEUE.md) can test it in simulation first.
- **Price and delivery.** Not looked up.
- **The knee load.** It scales a simulated 35 N·m. A crouch on one leg is not covered by any brake here.

A passing brake test shows holding on that day. It does not make it safe to stand under the arm: the brake does nothing if the gear or coupling breaks.

## Changed after attack

| Problem found | Correction |
|---|---|
| **The knee got a Lean 90, which could make the joint less safe.** Its strongest unit reaches 207 N·m against a gear stage that broke at 240, it closes 10 ms later than our stop times assume, and it opens at 3.0 A through a switch listed at 2.5 A | Knee is now Lean 80, kept below 80 °C. It passes the page's own 1.3 rule at every published temperature |
| The page said "size 80 is two products", then its edits wrote plain "size 80" | Type named in every edit |
| The price line would have been wrong: large motors at two joints, price for one | Edit A5, $156 per shoulder. Clamp checked by hand |
| `spec.py` kept the old shoulder wording | Edit F2 |
| One table cell would have held 50.4 and 60 N·m for the same brake | Edit A3 |
| "Our runs used 37.8, 7.0 and 14" left out the 54 and 60 N·m runs | A1 and A7 corrected |
| C1 said "do not buy those two sizes", but 54 N·m is a Cobot 80 with 10 % taken off | Reworded |
| Speed limit 2.6 rad/s | 2.5, as the later vote decided. The hot stopping distance, 420 mm, added |
| "Revert the one commit" | Impossible: the folders are untracked. Copy the files first |
| Three older proposals for the same lines were not named | Named in section 2, with "apply only one" |
| Weight left out the shoulder motors | Added, up to 2.6 kg |
| Hip roll was hidden behind a link | Marked open |

**Upheld:** the 19.8 N·m sum, the 1.3 and 0.7 factors, all brake torques and the old text of every edit.
