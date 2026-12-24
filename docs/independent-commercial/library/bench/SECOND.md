# Bench, final count: eleven changes stand, most with corrected wording

2026-12-23. Three reviewers; two upholds needed. **Nothing was run or measured.** Project numbers are simulation or estimates.

**Nobody within reach of a powered joint or hanging weight, at any step.**

## Stands

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

The kit is `independent/commercial/studies/benchday/`.

| # | Final wording | Votes | Evidence | Affects |
|---|---|---:|---|---|
| 1 | **Routine brake test: at most 3.2 N·m delivered (2.9 at 60–80 °C), slow rise, hold 1–5 s.** 4.0 only as a rare acceptance test. Change the pass mark too | 3; 4.0 allowed by 2 | mayr B.8981.EN pp. 15, 25; static-test leaflet p. 1 | `steps.py`, `fits.py`, `marks.json`, BENCHDAY |
| 2 | **One stop action opens motor power and coil.** The coil contact must keep the fast clamp working: 24–32 ms, else 90–108 | 3; contact place 2 | `steps.py` 94; STOPBOARD 296 (simulation) | BENCHDAY, STOPBOARD |
| 3 | **Time a real brake before building stop boards** | 3 | mayr p. 18: 20 or 90 ms, by circuit | RECOMMENDATION step 5 |
| 4 | **Series diode in the bench supply lead** | 3 | MEASURE 68 requires it; kit omits it | BENCHDAY, `steps.py` |
| 5 | **28 V clamp only while the supply is 24 V.** At 37.8 V, 1 Ω burns 1,430 W nonstop. 28 V is our choice | 2 | `steps.py` 94; STOPBOARD 289 | BENCHDAY |
| 6 | **A numeric supply limit per step.** By hand at 24 V, coil excluded: brake test 3.9 A, quick strokes 3.1 A (light arm), 9.6 A (heavy) | 3; numbers 1 | `steps.py` 94: only "a fuse" | BENCHDAY |
| 7 | **Plan for 57 W returned (light arm), 165 W (heavy, not chosen).** No new part follows. Lower `servo.max_voltage` for 24 V; restore it later | 2 | `data.py` 34: 47.8 V | BENCHDAY |
| 8 | **"Plain relay" means timer and fast brake circuit, without relay delay.** Ten more ms cost about 44 mm at 6 rad/s | 3 | `layers.py` 22 | VIRTUALJOINT 12, 194, 200; RECOMMENDATION 44 |
| 9 | **Measure the winding without the drive.** 32 mΩ alone does not reject 15:1 | 3 | One user's drive read 32; maker prints 24 | PACKAGE, LEGRATIO |
| 10 | **A 7 % torque-per-ampere gap needs a second method before "advice overturned".** Swapping drives cannot expose a method error | 3 | Lee 3 %, Urs 12 %, other motors | BENCHDAY |
| 11 | **Reset test on a bare c1 first. A fail counts; a pass does not clear the x1** | 3 | Different driver chip (RESETSTOP) | MEASURE |

**Optional, 2 votes:** gear friction by lever and scale, about 360 g at 0.1 m. Card C's "output on a stop" leaves the load unknown. The weight must hang free during the pull, with a stop just below.

**Already done:** BENCHDAY, saved 17:13, now says the arm is raised, tests the brake first and prints the newer marks. The report's rows on lines 24–37 are out of date. The diode is still missing.

## Clashes settled

- **Forum motor:** post 1 names an M8325s; the same author posted the 32 mΩ file. The report's "names no motor" misleads.
- **3.2 or 4 N·m:** both are mayr's. The leaflet is not limited to repeated tests, so 3.2 is the safer default. Asking 4.0 also misses today's 3.6 mark with weak magnets: 4.0 × 0.95 × 0.92 = 3.5.
- **Card B's click:** mayr's 15 ms assumes fast switch-off. Our clamp adds 4.3–6.5 ms (`circuits.json`), so expect about 19–27 ms.

## Fell

| Change | Upholds | Why |
|---|---:|---|
| Soften RECOMMENDATION 13 (reset wire) | 0 | With other parts broken: 3.8 ms with reset, 30 without |
| Winding and brake-delay marks as reported | 1 | Newer marks exist |
| Allowed hand travel as a new question | 0 | MEASURE 15 asks it |
| Card F as priority 1 | 1 | The hand sum settles the wording |

## Undecided, one vote each

| Idea | What would settle it |
|---|---|
| **Coil switch that opens by itself if the computer freezes.** Gap confirmed: `hardware.py` 48, 56 | Second vote; card D, computer frozen, no arm. **Decide before raising an arm** |
| Winding mark corrected to 25 °C | Light test: planted cold 32 mΩ motor |
| Separate coil supply | Supply choice; coil draws 2.5 A opening |
| Always-on 10 Ω resistor instead of a clamp | Second vote; resistor rating |
| What the 30 % resistance allowance covers | Decide before card A: limit 339 or 261 mV |
