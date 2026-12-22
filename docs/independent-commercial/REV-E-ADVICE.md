# Advice for the Revision E team: the eight changes worth most now

**First, plant a wrong output voltage in your monitor tests.** It is the worst drive fault we found. `FORCED.md` covers full output, but nothing covers a weak one. Your newest loop and monitor caught ours on a falling joint.

Written 2026-12-22 14:03 UTC, from commits up to `6b1937fe`. All eight items are still open at `7cf471c6`. Nothing is measured. Run commands from the root, † from `independent/commercial`.

1. **Add a drive that puts out the wrong voltage.** Effort: small to medium.
   - *Why:* at 12 to 40% of full voltage, the hand moves up to 262 mm too far on moteus and 227 mm on Revision E ([current check](topics/CURRENTCHECK.md)). **That was your early loop, without monitor.** Your monitor, on your bench, noticed all 480 faults within 0.4 ms while turning. Still or creeping, at 5 to 20%, 20 of 240 went unnoticed for 20 ms, all on the D50 and D63.
   - *Falling joint, newest loop:* 960 of 960 noticed. Your early loop with the monitor missed 207 ([weak wrong voltage](topics/WEAKOUT.md)).
   - *Do:* add the fault. Test healthy hot motors: copper 20% above its set value stopped 7 of 20. Build the cut-off behind `permit`.
   - *File:* `reve/lab/disagree.py`, hook in `reve/lab/prepared_driver.hpp`.
   - † `bin/light python3 -B -m studies.latest.wrong_output`

2. **State the longest time allowed to end torque.** Effort: small.
   - *Why:* it decides if a reset wire (estimated 15 to 61 µs) is good enough. Your table shows 0 of 160 reversals at 20 µs, 1 at 50, 5 at 100, 27 at 500.
   - *File:* `docs/rev-e/WITHDRAWAL.md`
   - `git show HEAD:reve/evidence/intervene-groups.csv | cut -d, -f1,2,4`

3. **Price the reset wire as the x1's missing stop.** Effort: small.
   - *Why:* you show that an x1 leaves $72 for the missing functions. A candidate: hold debug pin 2 low ([reset stop](topics/RESETSTOP.md), untested on hardware). Price that wire and its card beside your $231 companion. Your job also needs 922 W; you list the x1 at 625 W.
   - *File:* `reve/lab/installed.py`, `docs/rev-e/PRICE.md`
   - `git show HEAD:docs/rev-e/PRICE.md | grep "outside companion"`

4. **Cut off one branch while it brakes, with its clamp on the motor side.** Effort: medium.
   - *Why:* your `BRANCH.md` opens an inlet during braking, and a trip that switches the drive off held 47.3 V. Missing: a group run in which the cut-off branch keeps its torque. A clamp (a resistor that burns braking energy) at the shared point cannot help it. 391 W lifts your 480 µF from 42 to 47 V in 0.27 ms. Size clamps from **peak** watts: ohms below volts² ÷ watts. Test them before motion.
   - *File:* `reve/lab/hub_trials.py`, `docs/rev-e/HUB.md`
   - `git show HEAD:reve/lab/hub_trials.py | sed -n '13,30p'`

5. **Do not stop on one bad angle reading.** Effort: medium.
   - *Why:* both drives do: moteus above about 0.8 rad at the motor shaft (0.35 at the elbow) with our settings, Revision E above 0.2 with our adapter's. Holding the last good angle briefly may help.
   - *File:* `reve/controller/track.h`
   - `git show HEAD:reve/controller/track.h | sed -n '66,88p'`

6. **Fix the false stops at start-up.** Effort: medium.
   - *Why:* 8 of 704 healthy runs. All eight are the polling reader on device group 6506, half M8325s, half D50. No fix given. (Our "8 of 2,024" mixed versions.)
   - *File:* `docs/rev-e/REPEATS.md`
   - `git show HEAD:reve/evidence/travel-events.csv | cut -d, -f1,2,8`

7. **Land at 10:1.** Effort: small.
   - *Why:* you favor 10:1, but your landings skip it. We get 549 N at worst.
   - *File:* `reve/lab/heat_sweep.py`
   - `git show HEAD:reve/lab/heat_sweep.py | sed -n '55p'`

8. **Run a bought drive's real code on your braking page.** Effort: small.
   - *Why:* at your braking point the maker's x1 code returns 398 W, yours about 391 W. Both need the same clamp size.
   - *File:* `docs/rev-e/HUB.md`
   - † `adapters/moteus/build.sh && bin/light python3 -B -m studies.latest.near`

**Leave alone:**

- **Do not slow the branch switch,** as we once advised. In `SHOCK.md`, 1 µs of extra delay reached 101.6 V on a 100 V switch.
- **Do not tighten the noise targets.** 10 mA is about 12 times tighter than a geared heavy joint near standstill needs. For one cable stage it is right.
