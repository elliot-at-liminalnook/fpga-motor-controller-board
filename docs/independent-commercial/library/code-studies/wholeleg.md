# Desk review: `studies/wholeleg`

Code reading and hand sums only. Nothing was run. Read on 2026-12-23: every file in the folder, its stored results, its tests, and the callers it needs in `joint/`. All project numbers here are **our simulation** unless marked "by hand".

## Verdict

**The mechanics look right. The bookkeeping around them has two faults that change published sentences.**

1. **The foot does not travel "0.7 m too far" when a gear slips.** The run behind that number left its plan by 0.0 mm. The score counted the rest of a healthy swing as error.
2. **"None of these 12 legs passed 40 A" counts only part of the current.** By hand, about half of the knee and ankle legs carry more than 40 A, some about 100 A. The heat is then hundreds of watts, not 42 W.
3. **"Stood" and "rocked" partly depend on when you look.** The same undisturbed motion changed class in 3 of 7 heavy legs when it was watched one second longer.

The main advice survives: brake the knee, keep balancing, cut the branch later. The falls and the distance to the edge of the foot do not use the faulty scores. Point 2 makes the case for a cut stronger, and it makes the one-second wait less free than the page says.

## Suspected bugs

### 1. The swing table counts healthy travel as overshoot

- **Where:** `study.py:61-63` (`gap`), `study.py:75`, `page.py:56`. Text: `WHOLELEG.md`, "While the leg swings".
- **What it does:** it measures how far the foot gets beyond a planned stop made at the moment of the *fault*. If nobody notices the fault, the foot finishes its healthy swing, and all of that counts.
- **What it should do:** compare with a planned stop at the moment of the *first action*. If there was no action, use only the distance from the plan. `joint/cases/play.py:224-228` already does this for the single joint and explains why.
- **Example from `faults.json`, "gear slips", ankle, today's stop:**

| Leg | Noticed | Foot off the plan, mm | "Past a planned stop", mm |
|---|---|---:|---:|
| 103 | never | 0.0 | 697 |
| 107 | never | 0.0 | 689 |
| 115 | never | 0.0 | 348 |
| 111 | never | 0.0 | 72.5 |

- **Cross-check:** leg 111 also shows 72.5 mm for "battery lost" (noticed after 310 ms) and 72.3 mm for an unnoticed ankle sensor slip. So 72.5 mm is simply the healthy travel that was left.
- **Result that moves:** the last column falls for every fault that is noticed late.
  - Gear slips: worst 697 mm. The worst distance off the plan is 207 mm.
  - Motor angle sensor slipped: worst 405 mm. That run was 38 mm off its plan.
  - "Up to 0.7 m too far" has to go. The largest real overshoot is probably the ungripped brake, about 0.4 to 0.5 m (estimate, see bug 2).
- **Confidence:** high. The stored rows show it directly.

### 2. "Brake does not grip" is compared with a stop 50 ms too early

- **Where:** `study.py:90` makes the healthy stop at `t0`. `study.py:94` orders the faulty stop at `t0 + c.ask_stop`, which is 0.05 s later (`joint/cases/faults.py:45,87`).
- **What it should do:** make a second healthy stop at `t0 + ask_stop`, as `play.py:213` does.
- **By hand:** leg 115 was struck at 0.781 s with 348 mm of swing left. The hip's move ends at 0.95 s, so the mean foot speed is about 0.348 / 0.169 = 2.1 m/s. In 50 ms the healthy foot covers about 0.1 m. The published 580 mm is then nearer 480 mm.
- **Counter-example:** leg 107 was struck 43 ms before its move began. Its 384 mm is almost all real.
- **Result that moves:** the "281 / 580" cell goes down. `below_stop_mm` and `tilt_beyond_deg` have the same flaw, but the page does not print them.
- **Confidence:** high for the code, medium for the size.

### 3. The current table leaves out the part that makes no torque

Motor current has two parts. The **q part** makes torque. The **d part** only pulls along the magnet and makes heat.

- **Where:** `study.py:49-50` and `page.py:49` use `iq_a` alone. `left_on.py:24,29` does the same.
- **What happens in the model:** the drive's program sees an error and says "off". The deaf output stage keeps its last duty (`joint/cases/level1.py:17`). The voltage then stands still instead of turning with the rotor. The rotor swings towards it, so q current shrinks and d current grows.
- **What it should do:** use the whole current, sqrt(id² + iq²), or the winding loss that the motor model already books as `copper` (`joint/drives.py`, `energy`).
- **Example, leg 110, knee, "never cut", planted value 0.225:**
  - Voltage: 0.225 × 0.95 × 36.1 / 1.732 = 4.46 V. Dead time takes at most about 0.84 V.
  - Resistance with leads: 0.027 Ω at 20 °C to 0.035 Ω at 110 °C.
  - Total current: between 3.6 / 0.035 = 103 A and 4.46 / 0.027 = 165 A. Stored: **23 A**.
  - Heat at 100 A and 0.030 Ω: 1.5 × 0.030 × 100² = 450 W. From the stored 23 A: about 21 W.
- **The model's own stop board agrees.** It logs "clamp on without cause" only after more than 20 A of unexplained branch current for 20 ms (`studies/stopspec/limits.json`). In these results that happens for planted values of about 0.25 and more. At 32.7 V, 20 A is 654 W. The largest heat on the page is 42 W, or 1.3 A of branch current, which could never trip that rule.
- **Result that moves:** "legs over 40 A" is published as 0, 0, 0. With the *lowest* hand estimate (full dead time, hot winding), any planted value above about 0.125 exceeds 40 A. Leaving out legs that the clamp rule cut early, that gives about **3 hips, 6 knees and 6 ankles of 12**.
- **Also moves:** "with up to 33 A", "For one second either is short", and the heat column. The motor's maker allows 80 A for 3 s (`joint/outside/data.py:10`), so one second may still be fine. The page has not shown it.
- **The explanation changes too.** The motor does not only push against its brake. It also holds the rotor like a stepper motor, which may be why these legs sink so little.
- **Confidence:** high that d current is missing. Medium for the sizes. A separate review of `joint/cases/backups.py` found the same fault in the single joint ([faults.md](../code-joint/faults.md), item 3).

### 4. "Stood" or "rocked" depends on the moment the run ends

- **Where:** `study.py:66-68` (`drift`) and `page.py:19`.
- **What it does:** it compares the mean lean in two quarter-second windows, 0.5 s apart, at the end of the run. A rocking leg can show little change if the two windows sit on either side of a turning point.
- **By hand:** the study's own test uses w² = 8 /s² for a locked leg, a period of 2.2 s. For a swing of ±A degrees the measured drift is at most 2 A sin(w × 0.25 s) × 0.98 = 1.27 A. With A = 1° the leg is called "stood" when |sin(phase)| < 0.5 / 1.27, which is 26 % of the time. With A = 3° it is 8 %. Below A = 0.39° it can never be "rocked".
- **Shown by the stored runs.** For a planned stop, "as the joint" and "cut later" should be the same motion as long as no cut comes. Only the end of the watching differs. From `load.json`, all of the body on the leg, no cut in either run:

| Leg | Drift, first run, ° | Drift, watched longer, ° | Class |
|---|---:|---:|---|
| 132 | 0.41 | 1.13 | stood, then rocked |
| 135 | 0.60 | 0.13 | rocked, then stood |
| 136 | 0.19 | 0.62 | stood, then rocked |

- **What it should do:** use the largest minus the smallest smoothed lean over at least one full period (2.5 s), or an energy measure. Print degrees, not only a class.
- **Result that moves:** every "stood / rocked" pair, in either direction. "9 rocked against 3" for the knee is a large gap and probably stays. Small gaps such as 9 / 3 against 7 / 5 mean little. "Fell" does not move.
- **Confidence:** high for the effect, medium for how many cells change.

### 5. A leg whose undisturbed run was stopped still counts

- **Where:** `study.py:87-88`. It checks the board of the parent process, which ends at `t0`. The undisturbed run lives in the copy, and nobody looks at its log.
- **What it should do:** mark the leg "spoiled" when the undisturbed copy was stopped, as `play.py:214` does.
- **Example:** leg 135 with the heaviest load. Its undisturbed run was stopped for no reason after 691 ms and fell. Its planned stop and both frozen-knee runs are still scored.
- **Result that moves:** the last row of the heavy table. Without leg 135, a frozen knee gives 0/0/5 today and 1/1/3 with the later cut, instead of 0/0/6 and 1/1/4. The main fault table is not touched: none of its undisturbed runs was stopped.
- **Confidence:** high. The effect is small.

### 6. The resistance in the text is not the one in the sum

- **Where:** `page.py:49` uses `data.heavy()`, whose winding is at 50 °C: 0.024 × (1 + 0.00393 × 25) = 0.0264 Ω. The page says 24 mΩ.
- **By hand:** 1.5 × 32.5² × 0.0264 = 42 W, as printed. With 24 mΩ it would be 38 W.
- **Also:** each machine has its own winding temperature, 20 to 110 °C. At 110 °C the winding has 0.032 Ω, 21 % more than the sum uses.
- **Result that moves:** a wording fix. Bug 3 matters far more.
- **Confidence:** high.

### 7. The other leg lets go even after a stop (no published effect)

- **Where:** `rig.py:137`. The body is released at `free_at` whatever happened before. `study.py:21` allows a strike from 0.50 s, but the release is at 0.55 s.
- **What it should do:** a real robot computer that hears of a stop would keep the other leg loaded.
- **Effect today:** none. The four step-down legs in the main table were struck at 0.567 s or later. A new draw could hit the gap and would then add falls that belong to the script, not to the stop.
- **Confidence:** high.

## Hidden assumptions

- **With half the body, the leg falls backwards.** (With more weight a few tipped forwards.) In the main table, all 16 falls after drive, sensor or message faults, under both ways of stopping, end past the heel. So do the four false stops that fell. The heel is 60 mm from the ankle and the toe 120 mm, but the plan keeps the weight only about 10 to 30 mm in front of the ankle.
  - By hand, a stiff leg with its weight 0.75 m up tips over the heel at (0.060 + 0.020) / sqrt(0.75 / 9.81) = 0.29 m/s.
  - With the weight in the middle of the foot (+30 mm) it takes 0.33 m/s, 12 % more.
  - The page should say that stance and heel length are part of the result.
- **At full weight the parts themselves are at their limit.** In the deepest crouch the knee carries, from the body alone, 29.6 × 9.81 × 0.212 = 62 N·m, and 76 N·m with the other leg. The brake's nominal 4 N·m gives 60 N·m behind the 15:1 gear, plus some gear friction. The motor would need about 76 / 15 / 0.081 = 63 A, above the drive's 60 A setting. A better balance program cannot cure that. The page suggests only the program and the limits as causes.
- **The gear-slip rows for hip and ankle mostly test nothing.** The planted limit is 4 to 14 N·m. A standing hip carries almost none. "12 / 0 / 0" for the hip means the gear had no reason to slip.
- **The floor hardly calms a rocking leg.** Its damping factor is 1.5 s/m (`openstack/robot/__init__.py:14`). At 10 mm/s that changes the force by 1.5 %. The page names low gear damping, but not this.
- **The robot computer has a small gift.** The balance program reads the joint angle sensors directly (`rig.py:53-55`, `joint/core.py:68`). They are 1 ms old, but no bus delay is added. The tilt sensor has noise, a fixed error and 2 to 4 ms of age, but no drift or shock error.
- **The branch is quiet.** The neighbours take a constant 12 W (`play.py:108`, `play.py:118`), although each machine carries a "working neighbour" setting. The three locked joints of the same leg draw nothing.
- **The motor's rotor does not twist its own housing.** The missing term is 1/15 of the reflected rotor inertia, 0.0085 against 0.128 kg·m². At 4 rad/s a braked rotor leaves out 0.034 N·m·s. Tipping the leg takes about 22 kg × 0.29 m/s × 0.75 m = 4.8 N·m·s, so this is below 1 %.
- **No energy check on runs with a fault.** `study.py:71-77` drops the audit. Only healthy runs report it.

## Checked and right

- **Signs and axes** in `leg.c`: speeds (line 23), forces (24), gravity and turning terms (26-33), and end stops that push only one way (43).
- **The floor:** the force acts at half depth, friction is capped at 0.8 × load, and the friction spring is cut back when it slips (45-48).
- **Doubling for two contact balls:** stiffness and friction terms are doubled, the damping factor correctly is not (`body.py:58`).
- **Energy books:** the start energy leaves out the floor springs, and the floor's work includes them, so the balance closes. Healthy runs leave at most 2.6 parts in a million.
- **Balance signs:** more ankle angle moves the weight back, more hip angle brings a forward-leaning body upright (`rig.py:57,74`).
- **Units of the wait:** the board's memory is in ms and the wait in s, converted correctly (`rig.py:88`).
- **Random numbers:** machines, body, floor, moment, fault values and tilt sensor have separate seeds. All ways of stopping share one leg on purpose, which makes a fair pair.
- **Counting:** legs are counted, not runs. The limits are exact: 2 of 12 gives 44 %, 0 of 12 gives 22 %.
- **Errors count as falls**, so a broken run cannot look good.
- **Equal watching:** both stops are watched for 3 s after their cut.

## Test proposals

| Bug | Test | Must show |
|---|---|---|
| 1 | Swinging leg, plant a gear slip of 1000 N·m, which can never act | Overshoot 0 mm. Today it gives the whole remaining swing |
| 2 | Swinging leg, "brake does not grip" with a brake that does grip | Below 1 mm past the healthy stop. Today about 50 ms of travel |
| 3 | One drive on a locked rotor, planted value 0.2, stage deaf, reset broken | Reported heat equals the model's winding loss within 5 % |
| 4 | Made-up lean of ±1°, period 2.2 s, cut off at 20 different phases | The same class 20 times |
| 5 | A leg whose undisturbed copy is stopped by a planted limit | One "spoiled" row and no scored faults |
| 6 | Compare the resistance named in the text with the one in the sum | Equal |
| 7 | Stop the leg at 0.50 s in "step down" | A written rule: either the other leg stays, or the run is marked |

## Experiment cards

**A. Print the whole current.** *Question:* how much current flows in a leg whose stage ignores "off"? *Why:* it decides how long the cut may wait. *Method:* record d and q current and repeat the 36 "never cut" runs. *By hand:* 50 to 165 A for planted values above 0.125. *Would change our minds:* every leg below 40 A. *Load:* heavy. *Priority:* high.

**B. Score the swings again.** *Question:* how far does the foot really overshoot? *Method:* add a planned stop at the first action and repeat the swing runs. *By hand:* gear slips at most about 0.2 m, ungripped brake about 0.4 to 0.5 m. *Would change our minds:* a gear slip above 0.3 m. *Load:* heavy, but only four legs. *Priority:* high, because a published sentence is wrong. The sentence can be corrected before any run.

**C. Move the weight to the middle of the foot.** *Question:* does today's cut still drop legs? *Method:* plan the weight 30 mm in front of the ankle and repeat the frozen knee. *By hand:* 12 % more speed needed to fall backwards, so fewer falls with both stops. *Would change our minds:* no difference between the two stops any more. *Load:* heavy. *Priority:* medium.
