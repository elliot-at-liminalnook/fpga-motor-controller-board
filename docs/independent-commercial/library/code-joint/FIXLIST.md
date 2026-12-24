# Repair list for the virtual joint

**Do not quote any "beyond a healthy stop" or "within 25 mm" number until step 2 below is repaired and rerun.** One missing term makes our healthy stop too long: most likely by 8 to 15 mm, and by up to 23 mm in one report. That stop is the yardstick for nearly every distance. The counts of runs that stopped mostly stand. Two fault rows are hollow, because the fault was never planted.

This page merges the 14 code reports in this folder, their 14 reviews, findings 1 and 2 of [stopboards](../stopboards/REPORT.md), and [guesses](../guesses/REPORT.md). It was corrected after its own review, [FIXLIST-REVIEW](FIXLIST-REVIEW.md). The last section lists what changed.

- **Nothing was run for this page.** Every effect below is a hand estimate or a recount of stored rows by the reports.
- **All project numbers are simulation.** Nothing here was measured on hardware.
- **No repair has been made** in the code opened for this page (2026-12-23).

## Words

- **Yardstick:** the planned stop of the same healthy machine from the same moment. "Beyond" is the distance further than that.
- **Slow-down torque:** the extra torque needed to brake a moving mass, on top of holding its weight.
- **Deaf stage:** a drive output stage that goes on driving the motor although it was told "off".
- **Reset lead, stop wire, health wire, permission, clamp, branch:** as explained in [VIRTUALJOINT](../../topics/VIRTUALJOINT.md).
- **Level 1 / level 0:** the maker's source compiled for a PC / the compiled firmware on a processor model.
- **Light / heavy:** a run of a few joints, or a full table. The one stored time is 862 s for the full fault table.

File names below are relative to `independent/commercial/joint/`, unless they start with another folder. A star (*) marks a line taken from a report and not opened again for this page.

## 1. Which published numbers can be trusted

Verdicts: **stands**; **wait** (do not quote until rerun); **wrong** (known to be wrong now); **relabel** (number fine, words wrong).

### Headline

| Number | Verdict | Why |
|---|---|---|
| 771 of 992 stopped | stands as a count, relabel | 16 of the runs never had their second fault (F6). 16 more repeat another row exactly. "Stopped" can hide a motor that is still powered (F7) |
| 699 within 25 mm | wait | Yardstick (F3): up to 45 runs could cross the line if it gets 10 to 11 mm shorter, more if it gets shorter still. Slipped arms: -8 (F4b). Crash row: +1 (F5). A few more either way (F4c) |
| 103 unnoticed, 116 no effect | relabel | True only "within 0.45 s after the fault" (F16) |
| 295 of 320 stopped at top speed | stands | Yardstick does not enter |
| 44 and 249 within 25 mm | wait | F3 |
| 444 of 464 ordered stops worked | stands as a count, relabel | Seven rows (112 runs) are identical to the healthy stop and carry no information. One of them never had its fault |
| Broken part noticed in 285 | wait | F6, F9 |
| 94 of 96 falls | stands | Distances after a fall have no meaning, as the page says |
| Both boards gone 106, plain relay 1 | wrong as a comparison | The relay row hides motors still pushing. By the honest rule 1 becomes 8 to 29, and 106 becomes about 127 (F7) |
| 1 of 28 healthy machines stopped | stands as a run | No planned stop is in it, so F3 does not touch it. Current sensors were perfect and all clocks equal (F18) |
| Drifting orders and one-turn slip pass every layer | stands | No repair touches them |

### Table "Every fault, on fresh machines"

The columns "stopped", "not stopped", "unnoticed", "no effect" and "past the plan" stand unless named here. **Both columns "within 25 mm" and "beyond" wait for F3 in every row.** What each row needs on top:

| Row | Extra verdict |
|---|---|
| Nobody asked for a stop, all | See headline |
| Motor angle sensor | F3 only |
| Current sensor | Unnoticed 47 means "within 0.45 s". A sensor drifting at 20 to 100 A/s has then moved only 9 to 45 A |
| Wrong voltage | Peak currents about a quarter too high (F13). Distances F3 only |
| Drive program | Crash: noticed 0.7 / 8.9 ms is wrong, about 0.2 ms expected. Distances too long before F3 (F5) |
| Messages | "Orders lost, 16 of 16 no effect" is one random pattern played 16 times (F11) |
| Supply | The worst value 312 mm is mostly the plan itself (F4c). Three rows of "battery refuses while neighbours brake" sit close to a rule that fires on healthy work (F10) |
| Hot winding | Stands. Its resistance is raised twice in one combination only (F20) |
| Joint sensor slipped while off | **Wrong.** 8 within 25 mm becomes 0. The comparison began where the arm was not (F4b) |
| Brake closes or stays closed | F3 only |
| Two or three at once | 16 runs without their deaf stage, 16 duplicates (F6) |
| A planned stop was ordered, all | F4a and F6 |
| During a planned stop | Yardstick and fault run both change with F3, so the direction is open |
| Stop parts | F4a, F6, F9 |
| Joint sensors | F4a |
| Nothing left to hold the arm | Stands |

### Table "The worst moment is worse"

| Column or row | Verdict | Why |
|---|---|---|
| All "stopped" counts | stands | |
| Both "beyond" columns, all ten rows | wait | Too small where the drive lets go, by the same 8 to 23 mm (F3) |
| Drive supply wire cut, 244 at a random moment | wrong | About 46 mm by a fair count: 302.9 moved - 162 on plan - 95 healthy stop (F4c) |
| "Plan padding with the right-hand column" | **wrong advice, change it now** | Padding needs the *whole* movement after the fault. The stored worst is 413 mm, not 324. The column leaves out the 80 to 98 mm of the healthy stop itself |

### Table "Fault that nobody noticed"

| Row | Verdict |
|---|---|
| Slipped by one motor turn, 173 / 187 | Stands. This is the slip itself |
| Orders drift away, 104 / 169 | Relabel. The distance is set by our 0.45 s. At 0.9 s it would be about 2 x 169 = 338 mm |
| One order repeated for ever | Relabel: "for 0.45 s" |
| Brake never opened, 6 | Count stands. Nine more starts of this kind are left out of every table and only counted as "unrecorded" |
| All other rows | Stand with "within 0.45 s" |

### Table "Stops with a broken part"

| Row | Verdict | Why |
|---|---|---|
| Brake minus switch stuck, brake weak | wait for the distance | F3 |
| Health wire broken, stop wire broken, watcher dead, watcher program frozen, stop board loses power, brake plus switch stuck, joint angle sensor frozen / dead / slipped / noisy | counts stand, distances **wrong** | The healthy stop starts at the order, 50 ms after our boards had already reacted (F4a) |
| Reset lead broken, 0 noticed | relabel | True for a broken resistor. A broken *lead* should be found within 0.55 ms on all 16 (F9a) |
| Watcher decides nothing, 13 stopped, 13 noticed | wrong as a rate | The test question always comes at 1.000 s. With evenly spread phases 7 or 8 of 16 are caught (F9c) |
| Watcher program frozen | wait | A dead processor still sends a message (F9d) |
| Watcher limits far too large | relabel | Nothing in this row needs the limits, so it proves nothing |
| Output stage ignores off, 16 of 16 | **void** | The fault was never there (F6) |
| Health wire stuck, stop wire stuck, branch switch stuck, stop board stuck, force sensor frozen / dead | stand | But most equal the healthy stop, so they show only that the part was not needed |

### Table "Healthy work"

Both rows **stand**, as minutes of work with perfect current sensors. The text about limit codes stands.

### Table "Which layers earn their place"

| Row | Verdict | Why |
|---|---|---|
| Nothing taken away | wait | F3. It also hides that the complete system stopped 1 of 8 healthy machines (F2) |
| Drive's checks, permission, health wire, motion rules | wait | F3. The *mean* change in the detailed table is wrong today: permission reads -7.6 mm. Even its sign is wrong (F1) |
| Drive's own watchdog, reset lead, stop wire, clamp: 0 | stands, but says little | Few listed faults need them. Two of the 22 faults were empty |
| Supply cut: 0 | wait | The row took away the main contactor as well (F8) |
| Both boards, plain relay | **wrong as a comparison** | F7. The relay also gets planned stops for free (`outside/boards.py:107`), while the page says it cannot do them |
| Everything we added; both and everything | wait | F3, F7 |

### Table of the four quiet parts

| Row | Verdict | Why |
|---|---|---|
| Supply cut, 30 ms against "never" | "never" is **wrong** | The test disabled the contactor too. With the branch switch stuck the contactor should end it at about 43 ms (F8) |
| Reset lead, 3.8 against 30 ms | stands for one machine | 30 may become up to 5 ms shorter (F9a) |
| Stop wire, 45 against 134 ms | stands for one machine | |
| Drive's own watchdog, 0.2 against 20 ms | stands for one machine | |
| "About 27 A" against the closed brake | **wrong** | That is one of two current parts. Together about 77 A, so 262 W of heat and not 32 W (F8) |
| "Branch reaches 48 V without a clamp" | wait | Depends on an estimated diode voltage of 46.75 V, inside a range of 44.4 to 49.1 V. It also depends on the maker's flux braking from 44.8 V (extra motor current that only makes heat) |

### Tables "Parts that hurt each other", "Fast version", "Three joints"

| Row | Verdict | Why |
|---|---|---|
| All five clashes | stand in the model | "Contactor stays" needs a higher limit in hardware: the limit is 0.5 A, the sensing chip's own offset is 200 uV / 0.25 mohm = 0.8 A |
| Same outcome 52 of 52 | relabel to 44 of 44 | Eight "frozen" pairs compare a crash at level 0 with a frozen program at level 1 (F14) |
| Same part first 41 of 52 | wait | Four of the 11 differences come from that. The page's reason ("either may win") is wrong |
| Movement differs by 0.6 / 17 mm | stands with a note | The two levels also use different speed filters, 400 and 600 Hz (F15) |
| Healthy runs 0 and 0 of 14 | stands | |
| Three joints: 39, 14 and 10 mm | wait | F3. One report expects 54 to 62 mm for the frozen joint. With 8 to 15 mm it would be 47 to 54 mm |
| Three joints, row "branch never cut" | wait | F8 changes what this row means |
| Three joints: 46.4, 38.7, 46.8 V | wait | 38.7 V is below the clamp's start, so that row never tested the dead clamp (F17). Above 44.8 V the maker's program also burns braking energy in the motor, which the page does not say |

### Prediction table

The file is locked. **Keep it as it is and never edit it.** Make a new one under a new name (F21).

| Row | How far to trust it |
|---|---|
| Holding current 10.8 / 11.7 / 12.9 A | Only for an arm that arrives the same way. Friction allows about 11.4 to 15.6 A |
| Furthest behind the plan | Mixes "behind" with "ahead": the sign was dropped |
| Planned stop 58 / 65 / 71 mm | Too long, most likely by 8 to 15 mm (F3) |
| Brake coil off 0.15 / 0.20 / 0.25 ms | A little too narrow, 0.14 to 0.27 by hand |
| Brake grips after 25 / 28 / 32 ms | Low end too high. The maker's fast side is about 20 ms |
| Program frozen: moves 81 / 98 / 114 mm | Stands for this arm only. It is the furthest point, not the resting place |
| Further than the planned stop 24 / 32 / 44 mm | Too small, F3 |
| Silent: lets go after 18.5 ms | One value for 40 machines. By hand 18.3 to 20.35 ms |
| Silent: moves 115 / 131 / 148 mm | Up to 4 mm more |
| Highest voltage 40.4 / 40.8 / 41.1 V | Mostly returns the clamp setting we put in |

One more limit holds for the whole table: 17.28 N m with an inertia of 0.18 kg m2 describes a heavy mass close to the joint, not a weight in a hand at 0.4 m (F20).

## 2. Repairs, in this order

**Pairs that must land together**

| Together | Otherwise |
|---|---|
| F4a + F4b + F4c | They change the same lines, and each alone moves the same table again |
| F5: program stop + trace + scorer | The scorer credits "drive watchdog" for what the reset lead did |
| F6 + F7 | A deaf stage would be planted and still be counted as "stopped" |
| F9b + F10: clamp readings + clamp rule + voltage after a cut | Repairing only the reading leaves a rule that fires on a working clamp. Repairing only the rule leaves a false 0 V after a cut, which always counts as "below the clamp voltage" |
| F12: edge time + stop wire time | Today two 50 us errors cancel. One repair alone makes the result worse |
| F13: start time + centring | Same few lines, one set of results |

**Pairs that conflict**

| Conflict | Way out |
|---|---|
| F5 inside a shared function (`stop_gates`, or `jc_reset` with its four callers) against the older drive's stop wire, where only the outputs go off | A new door, called for the reset lead and the crash only |
| F6 "refuse value 0" against `../tests/test_wholeleg.py:176-182`, which plants 0 on purpose | Refuse it in the fault list and in `play.aim()`, not in the drive |
| F7 "stop" order against the recorder, which needs a joint angle in every order | The stop order carries the last angle |
| F8 against `leg.py:15`, which uses the same switch | Give that row the new switch and a new name in the same change |
| F9a: a broken reset lead that reads 0 V against `cases/layers.py:17`, which uses the same fault to remove the layer | Two fault names. The layer study keeps the old one |
| F3 against the "same digits" check of `report.patch` | A full rerun. Partial patching will refuse, and it should |
| F19 (new values per fault) against any row-by-row before / after comparison | Last, in its own rerun |
| F10, F18 (new *rules*) against the confirmation machines, which are already opened | Try rules on development and selection machines. A new final table needs fresh machines |
| F5 alone against F3 | F5 alone makes tables look better while the larger error stays. Publish nothing between F3 and F7 |

### Step 1: no simulation needed

**F1. Average over real pairs only.** `cases/report.py:166`
- **Change:** a wrong motion of exactly 0.0 counts as "missing" today, and the whole path is used instead. Test for "is None". Average only pairs where both runs have a wrong motion.
- **Print a second number beside the mean:** how many pairs were lost because nobody acted. A missing value means exactly that (`cases/play.py:231`), and the stored moving layer file has 102 such rows. Without the count, a layer that hides faults would look better.
- **Test first:** before = 0.0 with off-path 300; after = 10 with off-path 200. Answer: 10 - 0 = **+10 mm**. Today: 10 - 300 = -290.
- **Effect:** the signs turn. With only the zero repaired and the old fallback kept, permission goes from -7.6 to +3.2 mm and the relay from -8.7 to +1.9 mm, over all 154 pairs. **Do not quote +3.2 or +1.9 for the new rule:** its means are not worked out yet. Health wire (-5.3) and motion rules (-2.3) are suspect too. Not on the topic page, only in the detailed tables.

**F2. Show healthy machines that were stopped.** `cases/report.py:164`
- **Change:** add a column with healthy runs stopped, for every row, also for the complete system.
- **Test first:** two machines, one stopped in healthy work. The column must say 1 of 2.
- **Effect:** complete system 13 bad of 154 *plus* a false stop on 1 of 8 machines; relay 15 bad of 176.

**F22. `run all NAME` must not open the reserved machines.** `run.py:54`, `:38`
- **Change:** line 54 passes `sys.argv[3:4]`, so a name typed straight after `all` is ignored and "confirmation" is used. Accept only `--stream NAME`, and refuse anything else.
- **Test first:** `run all selection` ends with an error and starts nothing.
- **Effect:** no number moves. Do it before any rerun, because someone may open the confirmation machines by mistake.

**Text to correct at once in the topic page:** the padding advice (413 mm), "never" and "nothing replaces it", 27 A, the deaf-stage row, "within 0.45 s", the reason for the frozen-program difference.

### Step 2: the yardstick

**F3. Send the slow-down torque in a planned stop.** `host.py:40`, used by `host.py:41`
- **Change:** the last value of line 40 is the acceleration, and it is always 0. Send minus `d` while the arm is still slowing (`t - at` below `|v0| / SLOW`), and 0 afterwards. In the same edit give line 27 the 1e-9 s tolerance that line 31 has.
- **Test first:** planned stop of job "lower" at 0.75 s. Extra torque in the order, seen at the joint: 0.308 kg m2 x 100 rad/s2 = **30.8 N m**, upwards. At the motor: 30.8 / 15 = **2.05 N m**. After the slowing: 0 extra. Allow 1 %. Today: 0 throughout.
- **Can the drive do it?** By hand yes: about 34 to 39 A of its 60 A.
- **Effect:** the healthy stop (62.9 mm) gets shorter. **The reports disagree on how much:** 13 mm; 8.5 mm with 15 as ceiling; or a stop of 40 to 48 mm, which is 15 to 23 mm shorter. The last sum leaves out the twist of the gear, about 9.5 mm by [predict-REVIEW](predict-REVIEW.md), so 8 to 15 mm is more likely. **Accept anything from 8 to 23 mm:** 18 mm would not be a mistake. Only a paired run settles it. "Beyond" grows by the same amount for every drive that lets go. Up to 45 of the 699 runs could pass 25 mm. A false alarm "moves faster than ordered" on healthy leg joints should vanish. More braking energy returns, so voltage rows must be played again.
- **What would change our minds:** a healthy stop less than 3 mm shorter.
- **Line 27 alone:** worked out in binary, no effect at 0.75 s. Not worked out for 0.70 s, where one missed order would be up to 3.75 mm.

**F4. A fair healthy stop.** `cases/play.py:213-228`, `cases/scoring.py:11` and `:37`. Three parts, one change.

- **F4a. Start it at the first reaction.** `play.py:213`, `:226`. For ordered stops, start the healthy stop at the first reaction or at the order, whichever comes first.
  - *Test first,* with a made-up trace, because F3 changes every stored stop. The plan runs at 6.27 rad/s x 0.4 m = 2.51 mm/ms. The board reacts after 3.0 ms, 7.5 mm further on. A healthy stop begun there takes 87.7 mm more. The fault run ends 133.9 mm from the strike. Answer: 133.9 - 7.5 - 87.7 = **about 39 mm**. Today 0, because the healthy stop begins only at 50 ms.
  - *Where the numbers come from:* machine 0, joint sensor slipped, top speed. 87.7 mm is its healthy stop from the *strike* (129.3 moved - 41.6 beyond in the row "motor angle sensor frozen"). We assume that it is equally long 3 ms later.
  - *Effect:* ten rows rise. The same sum on all 16 stored rows gives about 26 to 55 mm. So top speed ordered stops within 25 mm still go from 48 to about 32 of 64, before F3. The nearest is machine 15: 34.0 - 7.6 = 26.5 mm.
- **F4b. Start it where the arm is.** `play.py:206-215`, `scoring.py:37`. When the arm stands elsewhere at power-up, play the comparison from that place with a good sensor.
  - **Move the job too.** Shift its start and all its targets by the same offset (minus the sensor error, as in line 215). Do it for the comparison runs only: the undisturbed run *and* the planned stop, stored under their own keys. With the job unchanged, the robot computer orders the job's own start angle (`host.py:39-42`). The healthy arm is then pulled across the same gap, and the free corridor is back.
  - *Test 1:* two arms stand 0.2 rad off, one above and one below. Both move 60 mm. Both must get the **same score**. This checks the scorer only.
  - *Test 2:* the healthy comparison moves **less than 10 mm** before the first ordered move. By hand the sag is about 6 mm, so the limit is our choice. See card 4.
  - *Effect:* "slipped otherwise while off", within 25 mm: 8 to 0 of 16 (the smallest stored movement is 34.8 mm). Middle / worst 35 / 90 to about 68 / 90 mm.
- **F4c. No jump at 2 mm, and none at 5 ms.** `play.py:226-228`, `scoring.py:11`. Today a deviation under 2 mm at the first action changes the whole method. So does a first action later than 5 ms (line 226), worth up to 6.3 rad/s x 0.4 m x 5 ms = 12.6 mm. Use one rule for all: distance off the undisturbed run at the first action, plus distance beyond a healthy stop started then.
  - *Test first:* two made-up runs, 1.99 and 2.01 mm off. Two more, first action at 4.9 and 5.1 ms. In each pair the scores must differ by **less than 1 mm**.
  - *Effect:* supply wire cut, machine 14: 244 to about 46 mm. This one makes us look better, so say so on the page.

### Step 3: faults that were not what they said

**F5. A drive in reset must stop thinking.** Called at `drives.py:65` and `cases/level1.py:47`; read at `image/level1.py:47-49` and `../studies/capstone/joint.hpp:78`
- **Change:** reset and crash only switch the outputs off today. The program runs on, toggles the health wire and reports errors. Add a separate "in reset" state that stops the program, the edges, the orders and the error codes.
- **Give it a door of its own** beside `jc_reset`. **Not inside `stop_gates`, and not inside `jc_reset` (`core.cpp:19`) either.** Four callers share `jc_reset`: reset lead, the older drive's stop wire (`drives.py:66`), crash, and stopped clock (`cases/level1.py:54`). Only the reset lead and the crash call the new door.
- **It acts at the ordered time,** 11 us after the call for the reset lead (`drives.py:13`), and at once for a crash.
- **Bind the new function** where the others are listed: `native.py:36` and `cases/level1.py:25`. Two studies keep their own lists (`../studies/reveinjoint/native.py:47`, `../studies/landcatch/on_joint.py:26`).
- **The older drive** answers nothing at all once its stop wire has switched it off (`core.cpp:27`, `drives.py:61`). An earlier version of this page said that it answers code 66. That was wrong.
- **Together with it:** record the reset lead and the stop wire in the trace. Let `cases/scoring.py:49-61` read them to name who acted.
- **Test first:** crash a loaded, holding drive. No health edge later than **50 us** (one control step) after the crash. No new error code. A crash and a stopped clock must be noticed within **0.1 ms** of each other. Today they differ by up to 8.7 ms.
- **Effect:** crash noticed at about 0.2 ms. Worst distance 25.2 to about 16 to 18 mm, before F3 adds its part. 31 rows lose a false "drive error check". "Stop wire first" falls from 37 to 5 rows. Level 0 already behaves (`image/joint.rs:103`*).

**F6. Plant the deaf stage.** `cases/faults.py:46`, used in `:92`, `:97`, `:100`; `cases/more.cpp:13`; `../tests/test_reveinjoint.py:170`; excused in `../tests/test_joint_cases.py:73`
- **Change:** the list gives this fault the value 0, and the code reads 0 as "not deaf". Give it 1. The leg study found this already and plants 1 (`../studies/wholeleg/study.py:23`).
- **Refuse value 0 in two places only:** when the fault list is built, and in `play.aim()`. Do it for the deaf stage and for a short of 0 ohm (`outside/supply.py:56`). Do not refuse it for every fault: for a current sensor, 0 is the number of the phase.
- **Not in the drive's `inject()`.** `../tests/test_wholeleg.py:176-182` plants 0 on purpose, to show that 0 means "healthy". That test must stay.
- **One test plants the hollow 0 by default:** `../tests/test_reveinjoint.py:170`. Give it the value 1. If it then fails, that is a finding, not a reason to go back. `../tests/test_joint_cases.py:73` needs no change: it skips this fault, because it shows only in a stop.
- **Test first:** strong wrong voltage plus the list's own deaf stage, both boards absent. The outputs must **stay on** until a trip or the end. Today they go off in 0.15 to 0.38 ms. Second test: a *list entry* with value 0 raises an error.
- **Effect by hand:** strong wrong voltage ends by the branch trip in 0.5 to 1 ms, or by the reset at about 3.5 ms. **Planned stop with a deaf stage: the motor never lets go, and the board says nothing.** Its limits are in `../studies/stopspec/walk.py:97-98` and `:119`. That is a finding about the design, not only about the model.
- **Not affected:** "frozen, output stage ignores off" stays equal to "frozen, own watchdog dead", because planting it also switches the guard timer off (`cases/level1.py:51`). Remove one of the two rows or say it.

**F7. "Stopped" must mean that the motor let go.** `cases/scoring.py:34`, `:35`, `:73`
- **Change:** add the outcome "held by the brake, motor still on". Judge it by the outputs in the last row. Take "motor let go" from the last switch-off that lasts, not from the first row with outputs off.
- **Test first**, three made-up traces with a still arm and a full brake:

| Outputs over time | Outcome | Motor let go |
|---|---|---|
| on to the end | held by the brake, motor still on | empty |
| on, then off | stopped | at the switch-off |
| off, then on to the end | held by the brake, motor still on | empty |

- **Effect:** plain relay 1 of 154 to 8 (frozen program only) or up to 29 (four faults x 7 machines = 28, plus the one already counted). Both boards gone: 106 to about 127.
- **Companion:** the robot computer never sends "stop"; it goes on ordering the last position. Let `host.py` send "stop" about 45 ms after it has heard of the stop. The relay count should then fall to about 7, or up to 21 with F6.
  - **A bare "stop" would crash the run, and the crash would be hidden.** The recorder reads the joint angle out of every order (`recorder.py:20`) and raises `KeyError`. `cases/play.py:217` books that as "not tested", so rows would vanish. The board would read a missing angle as 0 rad (`outside/boards.py:114`).
  - **So the stop order carries** the joint number, the last motor angle and joint angle, and speed 0 for both.
  - *Test:* the number of "not tested" rows stays the same.
- **Planned stops for the relay.** Take them away in `outside/boards.py:107`, or change the page. If the line goes, *nobody* carries out a planned stop: the robot computer learns of a stop only through the board's message or a drive's error (`host.py:27-28`). It must then be told of the planned stop itself, and order it.

### Step 4: models of the boards and messages

**F8. Remove only the supply cut.** `cases/backups.py:14`, `:23-24`; `outside/boards.py:143`; `cases/layers.py:19`
- **Change:** "cut taken away" must hold only the branch switch on, not the contactor. Add a second row without both. Compute the late current from both current parts. Print the distances that are stored already.
- **One more user:** `leg.py:15`, "corrected, branch never cut". Its log already says "branch switch did not open" 14.0 ms after the fault at 0.65 s. After F8 the contactor would really drop, 12 ms after that line. Give that row the version without both, and say so in its name.
- **Test first:** branch switch stuck closed, the three faults of that row. Cut ordered at 12.5 ms, failure noticed 13.5, contactor told 25.5, plus 17 ms to open: about **43 ms**, not never. Current: 2.27 V / 0.0295 ohm = **77 A**.
- **Effect:** "never" goes. The distances show the drive's watchdog as harmful (127.5 against 59.4 mm) and the reset lead too (86.7 against 28.6 mm) at that one moment. Play both signs of the voltage before saying more.

**F9. Model errors in the stop board.** In `outside/boards.py`, except where the table says otherwise. Parts a, c and d stand alone. **Part b lands with F10.** Part e changes the same line as F10.

| Part | Line | Change | Test first, answer | Effect |
|---|---|---|---|---|
| a | `:139` | The reading of the reset lead comes from the board's own order. Make two faults: "resistor open" (reading stays 2.94 V, also after a reset order) and "lead open" (0 V). "Lead open" exists already as the board fault `reset_open`; only the fault *list* lacks it. "Resistor open" is the new model work | Resistor open: supply cut **4 to 4.5 ms** after the reset order (the rules run each 0.5 ms). Fails today. Lead open: noticed within **0.55 ms**. Passes today (`../tests/test_joint_outside.py:126`) | Row "reset lead broken": 0 noticed for one, about 16 for the other |
| b | `:138` and `../studies/stopspec/walk.py:128` | After a cut the branch voltage is replaced by 0, and the clamp rule (`walk.py:114`) then uses that 0. See below the table | Battery lost, machine 1: **no** "clamp on without cause" at 219 ms. `../tests/test_joint_outside.py:108-114` must stay green | One false line in the log |
| c | `:76` | The test question always comes at 1.000 s. Give each machine its own phase | 16 phases, 62.5 ms apart, watched 450 ms: 450 / 62.5 = 7.2, so **7 or 8** caught | "Watcher decides nothing" 13 to 7 or 8 |
| d | `:51` | `message()` speaks although the processor is dead or frozen | Processor frozen: robot computer hears **nothing** | The *plan* runs about 37 mm further. The arm goes less far, because its brake begins to grip about 30 ms after the freeze |
| e | `outside/supply.py:61` | One signal means both "clamp told on" and "clamp transistor shorted". Split them | Shorted, gate low, over 20 A: found after **20 ms**. 37.1 V x 37.1 A x 0.02 s = **27 J** | "Clamp stuck" is noticed later than published |

**How to do F9b.** `rules()` gets one number, `branch_V`, and both the clamp rule and the contactor rule use it. Handing over the true voltage alone makes the main contactor drop after every good cut, because the capacitors hold about 37 V.
- Hand over the true voltage as `branch_V`. Add a second reading, "voltage that says the switch is still closed", used by line 128 only. `boards.py:138` fills it as it fills `branch_V` today.
- Let line 128 fall back to `branch_V` when the second reading is missing. The paper's own simulation calls the same rules without it (`walk.py:227`).
- It could be done in `boards.py` alone, by switching off the safeguard `switch_readback` while no current flows after a cut. That hides a rule instead of repairing it, so we advise against it.

**F10. Clamp rule that stops healthy work.** `outside/supply.py:61` and `../studies/stopspec/walk.py:114`. **This changes a rule of the design.** Do F9b in the same change.
- **Change:** take the neighbour's current as power / voltage, without its capacitor. Count "extra current" only while the branch is below the voltage at which the clamp switches off.
- **Widen the 0.1 V margin of the fast rule on the same line.** It fires when the clamp is on below 40.8 - 1.5 = 39.3 V. The lowest healthy clamp switches off at 40.4 - 1.0 = 39.4 V (`outside/data.py:41`). One standard deviation of the board's reading is 0.3 %, or 0.12 V. Three are 0.36 V, so a limit of about 39.0 V would fit. A shorted clamp holds the branch near 37.1 V and is still seen. This limit is our hand proposal.
- **Test for the margin:** clamp off at 39.4 V, reading 0.36 V too low: no stop. Today a stop.
- **Test first:** 20 A x 40.3 V = 806 W. With the old rule and an honest reading, 700 W causes no stop and 900 W a reset after 20 to 21 ms. With the new rule neither does. A shorted clamp is still found at 20 ms.
- **Effect:** three stored rows (835, 876 and 889 W) could change.

**F11. Lost orders.** `cases/play.py:94`, `:102`, and `:123`, which passes no seed
- **Change:** draw the lost orders from the machine's own seed.
- **Test first:** two machines lose **different** orders; one machine played twice loses the **same**.
- **Effect:** the row becomes 16 tests instead of one. The count probably stays: about 8 % chance of a stop on the worst machine.

### Step 5: timing inside the drive

**F12. Two 50 us errors that cancel.** `image/level1.py:48`; `image/build.py:61` with `image/shim/wires.h:6-7`
- **Change:** date the health edge at the step that made it. Let the program read the stop wire in the step in which it opened, not one later.
- **Test first:** edge number equals step number at 15 and 20 kHz. Stop wire opened 10 us after a step: code 66 after **exactly two** more steps.
- **Effect:** about 0.09 mm. Worth it only because each half alone misleads.

**F13. Planted wrong voltage.** `image/shim/doors.h:7-11`. The older routine `cases/level1.py:14-17` starts late too, but is centred already
- **Change:** it starts 25 to 75 us late and is not centred, so strong values are cut above 0.80 of full strength. Start at once, and centre the three phases.
- **Test first:** planted 10 us after a step, the current changes within **1 us**.
- **Effect:** peak currents, such as 251 A, are about a quarter too high. Distances hardly move.

**F14. "Frozen" at level 0 is a crash.** `image/chip.py:89`, `:96`; `image/joint.rs:55`, `:59`
- **Change:** let "frozen" block the interrupts. That fault exists already, under the name `masked` (`image/chip.py:96`), so the repair is small. Make the jump into nowhere its own fault, "crash".
- **Test first:** frozen at level 0: outputs off after **0.20 to 0.25 ms** (200 us guard plus up to one 50 us step). Today 0.05 ms.
- **Effect:** eight of the 52 pairs change.

**F15. One list of settings for both levels.** `../adapters/moteus/adapter.cc:163` and `:169`, `image/chip.py:54-58`, `:98-100`
- **Change:** the speed filter is 400 Hz at level 1 and 600 Hz at level 0. Level 0 also drops the angle offset, start angle and noise. Read both from one list. When a limit is replaced in the image, print how many places were changed.
- **Test first:** read the filter back at both levels: **equal**. Replacements: **exactly the expected number**.
- **Effect:** unknown size. It may explain part of the 17 mm.

Step 5 has one open question about the voltage delay. See the card in part 3.

### Step 6: after the first rerun

**F16. Watch longer.** `cases/play.py:13`, `:206`. Play the 219 unnoticed and no-effect rows (103 + 116) again and watch 1 s and 3 s. *Test first:* drift example, 169 mm at 0.45 s must be about **338 mm** at 0.9 s. *Effect:* fewer "no effect", more "unnoticed" or "stopped".

**F17. Three joints.** `leg.py:22`, `:26`. Three identical machines with identical noise move as one. Give each its own machine. Add a planned stop with a dead clamp, and strike when the branch really passes 40.8 V. *Test first:* the row "clamp dead" is refused if the branch never reached **40.8 V**. The published 38.7 V would be refused.

**F18. Rules and sensors, on development machines only.**

| What | Where | Test first, answer |
|---|---|---|
| Speed from one sensor step reads 0.307 rad/s, above the limit of 0.15 | `outside/boards.py:111`, `:139` | One step at rest: **not** "moving". Two steps in 20 ms: moving |
| Contactor limit of 0.5 A below the chip's own offset of 0.8 A | `outside/boards.py:138` | 0.8 A reading with an open switch: contactor **stays** |
| The watcher's own order to cut is ignored | `outside/boards.py:114-126` | First repair the sign of the current and the neighbours' share: 900 W is 24 A, above the 21.25 A limit |
| Sensors share the board's clock | `outside/sensors.py:20-26` | A slightly fast sensor clock: speed error of **18 to 20 %** for five samples |
| Current sensors are perfect | `outside/data.py:32` | Noise of the maker's simulator, 0.36 A, switched on: still no stop in healthy work |
| Tuning never met a soft gear with large play and a push | `outside/tune.py:13`* | By hand 62 to 69 mrad against a limit of 65 mrad: **may stop a healthy arm** |

**F19. Fault values.** `cases/play.py:194`. Values are drawn from the *name of the row*, so the same fault has other values in another row. Draw by kind of fault. *Test first:* "wrong voltage" alone and in a pair gets the **same value** on the same machine. *Effect:* every drawn value changes. Do it alone.

**F20. The estimated machine.**

| What | Where | Test or hand sum |
|---|---|---|
| Hot winding heated twice | `cases/more.cpp:11`, `outside/data.py:27` | From 110 to 150 deg C: 0.024 x 1.491 = **0.0358 ohm**. Today 0.0477 |
| Load and inertia do not fit an arm | `outside/data.py:21` | 17.28 / (9.81 x 0.102) = **17.3 kg** within 0.102 m of the joint. A weight in the hand gives 0.70 kg m2, a rod 0.47 |
| Brake range lacks the fast and the weak side | `outside/data.py:40` | Range must include 19.4 ms and 2.8 N m |

With a weight in the hand, falls grow by 31 to 48 % in the hand sums. The planned stop would ask about 73 A and pass the drive's 60 A. **Decide first whether this joint is an arm or a loaded leg.** F3 and this decision change the same tables.

**F21. A new prediction under a new name.** `predict.py:21`, `:23`, `:26-30`, `:43`. Vary the moment, keep the sign, store the resting place, and list all input files. *Test first:* play the pass mark against our own 40 machines. Today it rejects 7 of 40, so it is too strict or the range too narrow. Do it last.

### Upheld bugs without a repair number

The first version of this page left these out. None changes the count of 771 stopped runs. **The first is a hole in the design, not only in the model.**

| Bug | Where | Why it matters | What to do | Found in |
|---|---|---|---|---|
| The board's checksum does not cover the motion limits | `../studies/stopspec/walk.py:23` lists 13 numbers. Track, fast, over, cross, volts and amps are not among them | A spoiled motion limit goes unseen | One checksum over both tables, in the design page and the model | [boards-REVIEW](boards-REVIEW.md) E |
| The board is not told that the brake opens slowly | `outside/__init__.py`, `build()`; default in `outside/boards.py:44` | Real opening times give a false stop about 64 ms after release (1.45 A limit, by hand) | One setting for brake and board | [brake-REVIEW](brake-REVIEW.md) A |
| The answer counter has a silent default of 0 | `parts.py:33` | A guest drive without it is stopped as "silent" at about 0.16 s, by hand. That spoils comparisons of drives | No default, so that leaving it out is an error | [parts-REVIEW](parts-REVIEW.md) B |
| Repeated answers are caught only through that counter, and our question does not ask for it | `image/chip.py:17` | A claimed protection may not exist in hardware | Ask for it, or state the condition on the page | [parts-REVIEW](parts-REVIEW.md) 6 |
| The watcher ignores later findings once it has closed the brake itself | `outside/boards.py:120-121` | Strong evidence stays unused for up to 45 ms | Together with F18 | [boards-REVIEW](boards-REVIEW.md) 8 |
| The bench-day page does not state the brake's coil circuit | [BENCHDAY](../../topics/BENCHDAY.md) | A good brake on a plain relay would fail the first real test | Text only, before any bench day | [brake-REVIEW](brake-REVIEW.md) 8 |
| The recorder keeps old values without their age | `recorder.py:18-25` | The record misleads whoever reads it after a stop | Add the ages and the counter | [parts-REVIEW](parts-REVIEW.md) 3, 4 |

## 3. What to rerun, smallest first

**A. No simulation.** Recount outcomes and averages from stored rows (F1, F2, F7). Correct the text.

**B. Light, in this order.** Stop and think if an answer is far from the hand value.

1. One planned stop, job "lower", with and without F3. Then card 4, before F4 is coded.
2. Machines 11 and 14: planned stop, frozen, crash, with F3 and F5. Frozen today 17.5 and 14.5 mm beyond; by hand about 27 and 25.
3. Two planned stops with a real deaf stage: one still, one at top speed.
4. The two breaks of the reset lead.
5. The eight backup runs plus "branch switch stuck", both signs.
6. Crash, stop wire stuck and watcher dead: 48 runs.
7. Lost orders: 16 runs.
8. Three joints on one branch.

**C. Heavy, only after B agrees with the hand sums, and after F22.**

1. The eight frozen pairs at level 0, then the whole level comparison.
2. All faults on the 16 machines, and the top speed list. A full run: `report.patch` must refuse, because the yardstick of every row changed.
3. The seven moving machines of the layer study. **Leave the old three-machine column out**; today's program cannot make it.
4. The one fault on the older library.
5. The 219 rows watched longer (F16).
6. A new prediction (F21), then `run all`.

**Same machines or fresh ones?** Repairs of the model and the scorer may be played on the same 16 machines, if the page says that they were already open. A changed *rule* of the board needs fresh machines for its final table.

**Tests that will turn red, rightly.** `tests/test_joint_all.py` compares numbers in the page with stored rows. `SPEC.md:71-95` holds 62.87, 102.86 and 40.0 mm by hand. Change them only together with the new rows. Never loosen them.

**Other studies.** HOLDARM, WATCHMORE, WHOLELEG, LANDCATCH, BOARDFIRMWARE and REVEINJOINT also refer to this joint in their code. Each that uses its planned stop as a yardstick has the same error. We did not check which numbers move.

### Experiment card 1: how long is our healthy stop?

- **Question:** how much shorter is the planned stop with the slow-down torque?
- **Why it matters:** it moves almost every distance on the page.
- **Method:** F3 on and off, machine nominal, 11 and 14, job "lower" at 0.75 s. Then the same stops with 25 us steps.
- **Expected by hand:** 8 to 23 mm shorter than 62.9 mm, most likely 8 to 15 mm.
- **Would change our minds:** less than 3 mm. Then the distances may stay, with a note.
- **Load:** light. **Priority:** first.

### Experiment card 2: when does the drive write its new voltage?

- **Question:** at which processor cycle does our repaired program write the motor voltage?
- **Why it matters:** `adapter.cc:117-118` assumes 3,316 cycles, measured on the maker's image. Ours writes at about 4,088 to 4,424 by hand. The next load point is at 4,250. Later than that, every voltage acts 25 us later than modelled. Level 0 has no such delay at all.
- **Method:** log the write in the emulator for 1,000 steps. Change nothing yet.
- **Expected by hand:** on both sides of 4,250.
- **Would change our minds:** always below 4,250. Then level 1 is right as it is.
- **Repair afterwards:** delay new voltages only, never "off". Check the margin of the voltage rule, which assumes half a period.
- **Load:** light. **Priority:** high.

### Experiment card 3: does a deaf stage keep the motor pushing?

- **Question:** after a planned stop, does anything notice an output stage that ignores "off"?
- **Why it matters:** the page says 16 of 16 stopped. The fault was not there.
- **Method:** F6 and F7, planned stop, one still and one moving machine, watch 1 s.
- **Expected by hand:** brake closes, motor stays on, board silent.
- **Would change our minds:** the outputs go off, or the board names the fault.
- **Load:** light. **Priority:** high.

### Experiment card 4: does the repaired comparison stand still?

- **Question:** does the healthy comparison for "slipped while off" stay where it starts?
- **Why it matters:** if not, F4b changes the code and leaves the bug.
- **Method:** machine 0, arm 0.1867 rad from the job's start, good sensor, no fault. Once with the job unchanged, once with the job moved by the same offset.
- **Expected by hand:** job unchanged: the arm is pulled up to 0.1867 x 400 = 75 mm, or the board stops it as "off its path" (limit 0.10 rad). Job moved: under 10 mm.
- **Would change our minds:** under 10 mm with the job unchanged.
- **Load:** light, two short runs. **Priority:** high.

## 4. Not worth fixing now

| Item | Why not |
|---|---|
| Owed current booked as amperes, not charge (`outside/supply.py:44`) | At most tenths of a volt for 0.1 ms. No visible row |
| Guard timer 25 or 75 us late (`../studies/capstone/joint.hpp:78`) | Moves one peak current, no distance. Note it |
| Faults `supply_cut` and `gate_off` that undo themselves (`core.cpp:25`) | No published run uses them. **Make them raise an error** together with F6; do not build them |
| Short pulses on the health wire (`outside/boards.py:86`*) | Never happens in our runs |
| Dead force sensor not reported (`outside/boards.py:153`) | Advice only. One line, when somebody is there anyway |
| Only the first reason is logged (`outside/boards.py:120`) | Affects text, not action |
| "Limits far too large" leaves some limits alone (`outside/boards.py:163-165`) | The row shows nothing either way. Drop the row instead |
| Unsqueezed brake that lets go too early (`outside/brake.py:28-33`*) | Not used in this joint. Fix before the next bench-day study |
| Brake current reads 0 with a stuck switch (`outside/brake.py:43`*) | Harmless today. It could become a useful check: 0.83 A after 1 ms |
| Slip torque of the gear, 5 ns steps in `part.c`, solver guard, no switching loss | Smaller than the estimates of friction and play |
| Table modelled as a push; neighbours always quiet at one moment | A limit to state, not a bug |
| Loose 1 % energy check | Tighten it when the energy accounts are next opened |
| `patch` crashes for the layer study (`cases/report.py:197`) | Rerun the study instead |
| Per-hour limit assumes equal machines (`cases/scoring.py:87-92`) | The page uses the limit per machine |
| Clamp heat never reported | Not a wrong number, but add it soon: 14 of 16 rows pass 72 J |

## What this page cannot say

- **Exact new numbers.** The effects are hand sums, partly by different people with different answers.
- **That the list is complete.** The reports read the code; they did not run it.
- **Anything about a real joint.** After all repairs this is still a simulation with estimated friction, play and stiffness.

## Changed after review

[FIXLIST-REVIEW](FIXLIST-REVIEW.md) attacked seven repairs. We opened the code and the stored rows for each. **All seven objections hold in substance. Two were adjusted.** Nothing was run.

| Repair | What changed | Checked in |
|---|---|---|
| F4b | The job moves with the arm, for the undisturbed run and the planned stop. New test on movement, new card 4 | `host.py:39-42`, `cases/play.py:206-215`, 16 stored rows |
| F7 | The stop order carries angles and speed 0. Somebody must order the relay's planned stop | `recorder.py:20`, `cases/play.py:217`, `outside/boards.py:107`, `:114` |
| F9b | Needs a second reading in `walk.py`, together with F10. **Adjusted:** the review says it cannot be done in `boards.py`. It can, by switching a safeguard off, but that is worse | `walk.py:114`, `:128`, `:227` |
| F5 | A door of its own, for two of the four callers. The claim about code 66 is withdrawn | `core.cpp:19`, `:27`, `drives.py:61-66`, `cases/level1.py:47`, `:54` |
| F4a | 46 mm becomes about 39 mm, on a made-up trace. We redid the sum for all 16 machines: about 26 to 55 mm, so "32 of 64" stays | `cases/results/fastest-confirmation.json` |
| F6 | Value 0 is refused in the list and in `play.aim()`, not in the drive. The review also asks for a new value in `test_joint_cases.py:73`; that test skips this fault, so nothing is needed there | `../tests/test_wholeleg.py:176-182` |
| F1 | Two numbers instead of one. +3.2 and +1.9 mm belong to a smaller repair | `cases/report.py:166`, 102 stored rows without a value |

Smaller changes:

- **F3, adjusted:** the accepted range is now 8 to 23 mm. We keep 8 to 15 mm as the likely part, because the larger figure leaves out the twist of the gear.
- **F4c** also removes the jump at 5 ms. **F8** names `leg.py`. **F9a, c and d** have corrected answers. **F13 and F14** name code that was missing.
- **F10** now also widens the 0.1 V margin.
- **New:** F22 (`run all NAME`), a table of seven upheld bugs, and the maker's braking above 44.8 V beside the two voltage rows.

Not checked again: F2, F11, F12, F15 to F21, and the hand sums inside the other reviews. The bugs in the new table were confirmed at the lines named, but their times (64 ms, 0.16 s, 45 ms) come from the reviews. Other sessions edit this code, so check line numbers before use.
