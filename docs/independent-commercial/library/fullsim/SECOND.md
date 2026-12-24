# Count: full-robot simulation

**Six changes stand and two fell. No purchase changes.** Most urgent: the stop board's 0.10 rad limit very likely stops our own walk.

Written 2026-12-23 from [REPORT](REPORT.md) and checks [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md). Two of three votes needed. † = I opened our file. All numbers are simulation or estimates.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Stands

| Final wording | Votes | Evidence | File |
|---|---|---|---|
| **1. Give board and drive stop limits a second form for walking.** Until tested, 0.10 rad is for arms and standing. Do not just widen it | 3, corrected | Drive limit 0.22 rad (0.26 at the gear used): 5 of 12 robots finished. At 0.6: 12 † | STOPBOARD, WATCHMORE, PACKAGE |
| **2. Simulate the missing report.** Late reports and wrong names need no run: settled from page and code | 3, narrowed | 3 of 35 fell at 2 to 100 ms, 4 at 300 †. Today's rule never uses the joint's name † | ROBOTSTOP, its `study.py` |
| **3. Test the stop board alone first. Then, on the supported robot, check that each wire acts on its own joint and no other** | 3, corrected | Exchanged brake wires leave the failed joint free | STOPBOARD start test; `openstack/SPEC.md` 370 to 372 |
| **4. Arm A in new joint tables.** Beside 91 N·m (not 92), print the springy-gear 140 to 150 | 3; second figure 2 | 17.28 + 0.70 × 87.7 ÷ 0.828 = 91. [Earlier count](../followup/true-arm-COUNT.md) † | `data.py`, VIRTUALJOINT |
| **5. Treat floor stiffness as unknown. Press a real sole, then repeat the stop study. Never use 9.4 kN/m** | 3 | 2, 16, 23, 24 of 24 robots finished at 10, 14, 20, 30 kN/m † | STEPPING, ROBOTSTOP 259 |
| **6. Compare the short and detailed models in a brake stop** | 3 | 58 scenarios, none with the spring brake | ROBOTSTOP, twin README |

**Sole mark, settled from STEPPING †:** it asks for at least 20 kN/m, and 30 for room. At 56 N, up to 1.9 mm passes and over 2.8 mm fails. Not 4 mm.

**A rule, no work (2 of 3):** keep the brake inside our drive model. The code already does †. The creep belongs to MuJoCo's default settings. Add one line to ENGINE.

**Order kept (2):** MuJoCo stays after cards 1 to 5.

## Fell

- **"Exchange every 0.05 ms for wrist verdicts"** (0 of 3). The error is 6.2% at 0.05 ms and 5.8% at 1 ms †. Instead (2 votes), allow about 10% on wrist peaks.
- **"No stiff knee landing through a load motor"** (1 of 3). Its damping and delay come from different joints.

Also:
- **"The biggest hole is a wrong report"** (2 against). The drone study's sensors announced their failure.
- **"Two swapped wires pass every single-joint test"** (2 against). Not if somebody watches which brake closes.
- **"0.075 rad at our own 400"** (2 against). A carrying knee uses 0.0665 of that stiffness †.
- **OPEN-PATH 95 against SPEC 315.** Reviewers clashed. The report dropped SPEC's condition, "more than step size" †.

## One vote, but our texts do disagree †

- `STATUS.md` 44 names one environment; the stop study is a separate program.
- `openstack/SPEC.md` 267 says level 0 cannot freeze a program; `joint/SPEC.md` 85 reports it.
- FALSESTOP 186 and 187 go from arm to whole robot; SPEC 372 goes limb by limb.

## Undecided

| Question | Positions | Settled by |
|---|---|---|
| Which walking rule? | Compare reported torque with the ordered spring law. It trusts the drive, so it cannot stand alone | Card 4 |
| Card 1 gate | "Holds or falls", or 3 mm | Report both |
| Card 1's arm | A, or old then A | Old now: the [plan](../specs/virtual-joint-two.md) † changes the arm at step 2b |
| Card 3's floors | 10 to 60 plus 25 kN/m, or 20, 30, 60 | Card 5's sole |
| Knee delay limit | 0.1 to 0.5 ms, or 0.9 to 3.5 | Simulation |

**Do first:** cards 4 (our own walk) and 1. Light.
