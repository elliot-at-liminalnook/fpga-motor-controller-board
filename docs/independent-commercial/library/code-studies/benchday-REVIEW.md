# Attack on the code review of the bench-day kit (`studies/benchday`)

**The bench day reviewed here is a proposal. It is not an approved procedure, also after the listed repairs.**

**Verdict: all eight reported bugs exist in the code. Six are upheld as written. Two are upheld with a corrected explanation or fix (2 and 8).** I found seven more. The most useful one: the rehearsal and the real-drive link send different motion orders, so the kit's safety damping was never rehearsed as a real drive would do it.

Written 2026-12-23 from reading, searches in stored results and hand sums. **No code was run.** All project numbers are simulation. Reviewed page: [benchday.md](benchday.md). Paths are relative to `independent/commercial/`; bare file names are in `studies/benchday/`.

**No published count changes.** The new bugs concern the first real day, or what a printed sentence means.

**Words.** *Play:* free movement before the gear teeth touch. *Flange:* the torque sensor between gear and arm. *Ramp limit:* the drive's own cap on how fast its speed target may change.

## The eight reported bugs

| # | Reported bug | Verdict | Confidence |
|---|---|---|---|
| 1 | Rest position taken as exactly hanging | **Upheld** | high for the gap, medium for the size |
| 2 | Error in the brake switch blocks the last stop order | **Upheld, but the proposed fix is incomplete** | high |
| 3 | Brake torque ignores torque loss at high current | **Upheld** | high in the model; the real motor's loss is an estimate |
| 4 | A drive trip in the last step is not reported | **Upheld, and wider** | high |
| 5 | "Loose magnet" is the default answer | **Upheld** | high |
| 6 | Almost no play can never pass | **Upheld**, minor | high |
| 7 | Slow brakes near 60 ms read from the program's own step | **Upheld**; the size of the step was overstated | medium |
| 8 | Inductance fit has the wrong shape for the delay | **Upheld**; its test needs another expected value | high for the shape, medium for the cause |

### 1. Rest position: upheld

- `fits.py:80` has no `cos(q)` column, and every rehearsal starts at exactly -90 degrees (`rig.py:17`, `:72`).
- I repeated the sum with five points from -0.35 to 1.2 rad. The slope of cos on sin is -0.4485 / 1.0616 = -0.42, as reported.
- For 0.116 rad the fitted weight is 0.9933 - 0.42 x 0.1157 = 0.945. That is 5.5 % low.
- The quick strokes are in the same fit and were not in this sum. So the size is approximate.
- **A cheap alarm exists.** An arm resting 0.116 rad off puts 17.28 x 0.1157 = 2.0 N·m on the flange in step 0. This works only if the flange was zeroed without the arm's load.

### 2. Brake switch error: upheld, fix incomplete

- `hardware.py:56` calls `self.coil(False)` before the stop. If that raises, neither the stop nor `return` is reached. `kit.py:69` then stores only "broke down".
- **"Send the stop first" is not enough.** If the relay failed with the coil still fed, the brake is open. A stop then lets a raised arm swing.
- `player.py` already has the better answer for a passed limit: brake off, then 60 ms of damping, then stop. The error path skips the damping even when the brake works.
- **Better:** guard each action on its own, damp first, then stop, and return the rows in every case. If the switch call failed, say loudly that the brake may be open.

### 3. Torque loss: upheld

- Machine 7015: 4.153 / 0.07949 = 52.25 A. Loss factor 1 / (1 + (52.25 / 258)²) = 0.961. True torque 0.07909 x 0.961 x 52.25 = 3.97 N·m.
- Machine 7080: 0.08156 x 0.961 x 51.85 = 4.06 N·m. Both match the review.
- So about 4 of the 6 to 7 % are lost torque. The stated 8 % range still covers it, so no pass or fail moves.
- Machine 8057 is a different matter: see new bug N5.

### 4. Trips: upheld, and wider

- `tripped` is used once, at `judge.py:144`, and never stored or printed. One trip in "full" with a good peak voltage prints "stands so far".
- **Correction:** a reading that breaks down ("refused") counts in all five recordings. Only drive faults are limited to three (`judge.py:131`).
- A drive fault in "stop" or "silent" is ignored even before 0.75 s, when nothing has been stopped yet.
- See N4 for the same weakness with missing readings.

### 5. Default suspects: upheld

- The stored rows agree. All ten loose-magnet machines show only "step slow ended: fault" (5) or "step fast ended: fault" (5).
- Couplings 8063 and 8135 show only "step slow ended: apart". That sign does point at a coupling or a magnet, so it is better evidence than "fault".
- All five swapped leads show only "first move ended: behind", which names three suspects by default.
- So of 64 "named", 5 magnets rest on a bare fault. Two couplings and five swapped leads rest on a sign shared by three suspects.

### 6. Play: upheld

- `kit.py:19` needs the whole range inside, and the lower mark is 0. With a floor of 1.5 mrad, less than 1.5 mrad of play can never pass.
- The one healthy "cannot tell" of round three (8139) came from the brake, 3.73 ± 0.21 N·m, not from play.

### 7. Slow brakes: upheld, size corrected

- The older sets support it. True and read values in ms: 59.4 → 62.7, 60.3 → 62.7, 61.8 → 63.2 (machine 5043). Outside the gap: 51.0 → 51.1, 54.0 → 53.4, 68.8 → 69.4.
- **The push does not flip by 2.4 N·m.** In "tap" the shaft is told 1.5 x 15 = 22.5 rad/s. The damping gain is 0.434 N·m per turn/s, or 0.069 N·m per rad/s.
- By then the brake has slowed the shaft to roughly 16 rad/s (my estimate). The push is about 0.069 x 6.5 = +0.45 N·m and goes to about -1.1. The step is near 1.5 N·m.
- That is still enough to hide a 2 N·m crossing for 2 to 3 ms.
- On a real drive the step would be a ramp (N1), so this error would look different there.

### 8. Inductance: upheld, expected value corrected

- With delay τ, the needed voltage must be turned ahead by speed x τ. The flux-direction part becomes -ω·i·(L + R·τ) - ω²·τ·λ.
- The second term keeps its sign when the direction changes. The column `-w * |w|` changes sign. So the review is right about the shape.
- **What it missed:** the delay also adds R x τ to the inductance itself. With 0.030 ohm and 75 µs that is 2.25 µH.
- So a correct fit reads about 9.9 + 2.2 = 12.1 µH, not 9.9. The review's pass band of 9 to 12 µH could reject its own right answer. Use 11 to 13.5 µH, or subtract R x τ.

## New bugs

### N1. The rehearsal sends other motion orders than the real link (important)

- **Simulation:** `openstack/twin/twin.cpp:31` turns every position order into the adapter's "impedance" order. `adapters/moteus/adapter.cc` then sets both limits to -1, which means no limit.
- **Real link:** `hardware.py:40` sends "not a number" for both limits. The maker's program then uses the drive's own setting (`vendor/moteus/fw/bldc_servo_control.h:283-292`; registers 0x028 and 0x029 in the maker's register list say the same).
- So the comment "no reshaping of the path by the drive" is wrong.
- **Sizes at the joint:**
  - Our setting is 100 rad/s² (`joint/outside/data.py`). The maker's default is 50 turns/s² (`bldc_servo_structs.h:624`), which is 50 x 6.283 / 15 = 21 rad/s².
  - The quick strokes need 5.77 x 1.2 / 0.36² = 53 rad/s². They fit under 100, but not under 21.
  - The damping after a passed limit asks for speed zero. The speed target falls only at the ramp limit. From 6 rad/s that takes 60 ms with our setting and 290 ms with the maker's.
- **Meaning:** on a real drive the 60 ms of "damping" starts softly. With settings not loaded, the drive mostly keeps pushing onwards while the brake closes.
- Step 0 asks a person to load and read back the settings. The kit does not check it.
- **Fix:** send -1 for both limits, and add a test on the bytes. Confidence: high for the difference, medium for the effect on motion.

### N2. Sensor times "from any clock" break the fits (important)

- `hardware.py:9` and `player.py:22` allow any clock for the two sensors.
- `fits.py:32` places the sensor readings on the drive's time axis using those times. So both must share one clock.
- **Example:** sensors stamped with time of day, drive with time since boot. Every joint angle becomes one constant value. The ratio fit returns nothing.
- Step 3 then ends with "the joint does not follow the motor". The suspects are swapped lead, brake and magnet. All three are innocent.
- A small offset is worse, because nothing stops. 10 ms at 6 rad/s is 60 mrad of false angle. The gear fit can absorb a delay, but the friction and inertia fits have no such term.
- **Fix:** require the link's clock, and let step 0 refuse readings whose time is more than about 20 ms from the answer's. Confidence: high.

### N3. Old steps stay valid after a part is changed (important)

- `kit.py:57-71` stores each step's result on its own. Repeating a step does not cancel the later ones.
- **Example:** the advice says to swap in a second drive. The owner repeats only the slow strokes. "Silence" still counts as passed, from the first drive.
- `may_lift` then prints "yes" for a drive whose silence was never tested. Step 9 is refused on hardware today, so this is a wrong sentence, not yet a lifted arm.
- **Fix:** repeating a step clears every step after it, and a changed part means a new day. Confidence: high.
- **Related, data loss:** a new session with the same folder starts empty. Its first save replaces `steps.npz` (`kit.py:73-79`). After a crash of Python, a restart with `folder='day1'` erases the day.

### N4. One good reading is enough for "the advice stands"

- `judge.py:148` asks for a clean verdict and `r`, meaning at least one reading. It does not ask for all six.
- **Example:** four of five recordings are missing and only the holding current was read. The kit prints "The advice to buy stands so far".
- It prints the same when one reading is outside its range and the prediction line says "repeat the reading outside".
- **Fix:** require all six quantities, and no reading waiting for a repeat. Published numbers: none, all five were always recorded. Confidence: high.

### N5. A likely cause for machine 8057

- Brake 2.91 N·m, stated 3.32. At 40.0 A the true torque was 0.08276 x 40.0 x 0.976 = 3.23 N·m.
- The brake plus gear friction holds about 2.95 N·m. The normal delay of the rule adds about 0.05. So some 0.23 N·m, or 15 ms of the ramp of 15.4 N·m/s, is unexplained.
- `fits.py:104` takes the **last** slow moment before 0.05 rad of motion, not the first slip.
- **Possible course:** the shaft slips, crosses its play, meets the teeth and sticks again. The arm then helps to hold it, and it slips for good later. The rule sees only the second slip.
- 0.23 N·m at the motor is 3.5 N·m on the flange. The knock alarm needs 5 (`fits.py:16`), so it would stay quiet.
- Confidence: low to medium. It fits the numbers, but I did not look at the recording.

### N6. The supply alarm has almost no room for a real bench

- The mark is 0.40 V of sag (`marks.json`). The highest value among the 130 machines without a noisy supply was 0.395 V (8090). The highest healthy one was 0.269 V.
- The simulated path has about 0.04 ohm: 0.03 for the supply (`rig.py:72`) and 0.01 for the lead (`joint/outside/supply.py:26`). Sag grows with that resistance.
- So a healthy joint reaches 0.40 V at about 0.04 x 0.40 / 0.269 = 0.06 ohm.
- Copper of 1.5 mm² has 0.0172 / 1.5 = 11.5 mohm a metre. A 2 m pair is 46 mohm and a 3 m pair 69 mohm. The fuse that step 0 asks for, plugs and the supply itself come on top.
- The kit would then say STOP, "noisy supply", for an ordinary cable of 2 to 3 m. It would also withhold resistance and brake torque.
- **Fix:** measure the supply's resistance in step 1, where the current is known, and judge what is left. Confidence: high for the margin, medium for a real bench.

### N7. The silent step accepts any fault

- `kit.py:85-87` passes when the drive reports mode 0 or 1 after the pause. It does not look at the fault number.
- A drive that trips for another reason in those 25 ms counts as "let go by itself". The right number is known: `kit.py:47` calls it error 67.
- **Fix:** ask for 67. Confidence: high for the code, low for how often it matters.

## What the first review said that I checked and accept

- A drive that reads 10 % too much voltage gets its magnets blamed. Torque per ampere reads 0.088 ± 0.0015, outside. The drive number reads 1.10 ± 0.037, only "cannot tell".
- Swing-back: 11.0 J into 0.308 kg·m² is 8.5 rad/s, and 11.1 rad/s without the rotor.
- 0 of 5 allows 45 %.

## Final ranking: what to fix

| Rank | Fix | Why here | Work |
|---:|---|---|---|
| 1 | **2**, error path: guard, damp, stop, keep rows | A raised arm and a failed relay | small |
| 2 | **N1**, send -1 for both limits | The rehearsed damping is not what the drive would do | small |
| 3 | **N3**, clear later steps, never overwrite a day | A new drive could inherit the old drive's silence test | small |
| 4 | **N2**, one clock, checked in step 0 | False blame, or quietly wrong values | small |
| 5 | **4 and N4**, print trips, require all readings | Decides whether "stands" means anything | small |
| 6 | **1**, cosine term or rest-angle alarm | First weighed arm | small |
| 7 | **N6**, supply resistance | Likely needless stop on day one | medium |
| 8 | **5 and N7**, use the fault number | Better names, less false certainty | small |
| 9 | **3 and N5**, brake torque at high current and first slip | Values and one page explanation | medium |
| 10 | **7, 6, 8** | No verdict depends on them | small |

Any change of a rule needs new hidden machines before new blind results are claimed.

## Experiment cards

| Question | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|
| N1: does the ramp limit change a trip? | Play "fast" with limits sent as not-a-number, 100 and 21 rad/s². Trip at top speed | Path followed at 100, lost at 21. Damping comes later in both | No difference in arm travel after the trip | heavy | high |
| N2: do mixed clocks mislead? | Made-up strokes with sensor times shifted by 10 ms and by 1000 s | 1000 s: no ratio. 10 ms: inertia and friction move | Both refused or both harmless | light | high |
| N3: does an old silence test survive? | Made-up day, all steps passed, then "slow" repeated on a deaf drive | "may be lifted: yes" today | "NO" | light | high |
| N5: did 8057 slip twice? | Read the stored recording: shaft angle and flange during the push | A step of 0.01 to 0.03 rad near 36 A, then a stop of about 15 ms | One clean slip near 40 A | light | medium |
| N6: how much lead resistance is allowed? | Ten healthy machines with 0.04, 0.06 and 0.08 ohm in the whole path | None, some and most called noisy | All pass at 0.08 | heavy | medium |

## What this review does not cover

- The recordings themselves, the joint model's physics, and most of `report.py`.
- Whether a real moteus behaves as its source reads. Nothing here was measured.
