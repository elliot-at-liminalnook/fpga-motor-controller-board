# What the newest Revision E work changes

**The buy advice stands, but several of our criticisms are now too harsh, and high gearing has a cost we had barely counted.** The project's 62 newer commits still never run a bought drive's real firmware on any task. They do narrow real gaps: a better fault monitor, a paper timing sum for the fast loop, and torque scored after the gears. Their landing test also shows what gearing costs. The 14:1 gears in our [package](PACKAGE.md) hit the ground 11 to 27% harder at worst than 12:1 or 10:1, the lower ratios that also passed our sizing there. Against 8:1, which does not pass, it is 50%.

Written 2026-12-22 07:10 UTC, corrected 08:52 UTC after an independent review ([what changed](#what-the-review-changed)). Pin: `0058b8ec1c68fe114283521ef4935cce0ad97ad7`, 62 commits after our last pin `e77d0b5`. Only committed files were read. Everything below describes that pin, not later work. Everything here is simulation or arithmetic, theirs or ours. Nothing was measured.

## What changed for us

| Topic | What they added | Effect on our conclusions |
|---|---|---|
| Bought drive on the same task | Nothing | Our main point stands |
| Fast 60 kHz loop | A version that does most sums before the last reading | "Nobody has shown it can finish" is out of date. It fits on paper, barely |
| Fault monitor | Extra current and shaft sensors, written as logic | "Rejects normal motion" is **improved, not solved**: in the newest set, 8 of 704 healthy runs were stopped, all at start-up. A freeze at rest is still missed |
| Wrong current scale | Four sensor arrangements. They hide 0, 77 and 658 of 912 planted errors: one hides 658, one hides 77 and two hide none | "Neither option solves this" is partly out of date for Revision E, in simulation |
| Torque after the gears | Now scored. One correction cut a heavy joint's error from 47% to 17% for large changes. It stopped a geared finger and made a direct-drive arm worse, 16% to 100% | They answered us on scoring. The correction suits heavy geared joints only |
| Landing | Impact against gear ratio | Weakens "just add more gearing" |
| Brakes and support | Seven real brake sizes on a falling leg | Supports us: the brake decides, on either drive |
| Heat and power | A test plan only at this pin | Later commits simulate heat. The kept power stage loses 25.5 W at 60 A. Going from 8:1 to 12:1 saves 117 W of winding heat, better transistors 38 W ([LATEST](LATEST.md)). Nothing is measured |

Of the 62 commits, we read 6 as changing something we said, 13 as answering us, 19 as agreeing with us, and 24 as neither. None contradicted a number of ours. That sorting is our judgment: [commits.csv](../../../independent/commercial/studies/revenew/commits.csv).

## Five results we worked out again

The first three are recounts of the project's own result rows with our code. The last two also use a falling-leg model we wrote ourselves.

### 1. More gearing makes landings harder

We dropped the project's 8 kg body on one leg in our own model. Over their 240 landings our peak ground force differed from theirs by 0.2% typically and 4.8% at worst. We then tried ratios they skipped, on their heavy motor (the M8325s we chose too).

| Gear ratio | Hardest landing | Settled below their impact mark |
|---|---:|---:|
| 8:1 | 466 N | 16 of 20 |
| 10:1 | 549 N | 13 of 20 |
| 12:1 | 627 N | 9 of 20 |
| 14:1 | 698 N | 7 of 20 |
| 16:1 | 762 N | 6 of 20 |

**Compare 14:1 with ratios we could really use.** 8:1 fails our own sizing check. [Package](PACKAGE.md) passed 10:1 with 2% to spare.

| 14:1 against | Hardest landing | Average landing |
|---|---:|---:|
| 12:1 | 11% more | 11% more |
| 10:1 | 27% more | 24% more |
| 8:1 | 50% more | 38% more |

Our newer [leg ratio](LEGRATIO.md) study starts at 15:1 and tries 12:1 only after two motor measurements. *Corrected on 2026-12-22:* this line used to say that it prefers 12:1, which that study has withdrawn.

Our simulation. Every row settled 20 of 20. The impact mark, 327.5 N, is four times the body's weight and is the project's choice, not a damage limit. The cause is the motor's spinning mass, which feels larger by the square of the gear ratio. **It is the same for a bought or custom drive.** At 14:1 the peak force was the same in all 20 landings when we switched the motor off entirely. So a softer foot may help, and a better controller would not.

If the motor's spinning mass is our higher [estimate](GEARING.md) of 0.00053 kg·m² rather than their 0.00032, the hardest 14:1 landing rises to 819 N.

**A slow command path did not hurt the joint we chose.** Landings settled, of 20, for the M8325s:

| Delay to the motor | 8:1 | 10:1 | 12:1 | 14:1 |
|---|---:|---:|---:|---:|
| 0.1 ms | 20 | 20 | 20 | 20 |
| 1 ms | 20 | 20 | 20 | 20 |
| 2 ms | 18 | 20 | 20 | 20 |
| 5 ms | 0 | 0 | 0 | 3 |

Over all twelve of the project's motor and gear pairs, 1 ms cut settled landings from 159 of 240 to 128, and 5 ms to 12. The losses at 1 ms come from smaller motors and from this motor at 6:1. **So we withdraw "a bought drive must run the leg's stiffness inside itself".** For our joint, a loop over the bus with up to 2 ms total delay was enough in this one drop. Light motors with low gearing need it inside the drive.

### 2. A brake that holds a load may not catch it

The project cut power during a landing with real brake data. Brake and motor could hold the load on paper in 73 of 112 cases, but caught it in 20. With no brake or support, 0 of 216 stayed within travel. That is true of every drive.

Our model agreed with all 24 brake and motor pairs where the project's four trials all gave the same answer. It then gave this for the heavy motor with a 4 N·m, 520 g brake: caught 0 of 9 at 8:1 and 9 of 9 at 14:1. **But that result sits on a cliff.** The nine cases vary only friction and foot clearance. Same brake at 14:1, catches of 9:

| Changed | Result |
|---|---|
| Approach speed 1.2, 1.3, 1.4, 1.6 m/s | 9, 8, 1, 0 |
| Brake torque 100%, 90%, 80%, 60% | 9, 9, 5, 0 |
| Power lost 5, 15 or 50 ms into the landing | 9, 9, 9 |

All nine are caught only up to 1.28 m/s. At 12:1 it is 4 of 9 even at 1.2 m/s. The project has no 14:1 brake case to check us against. **Do not use this as support for 14:1 or for the brake in our package.** A 9 N·m brake at 14:1 still caught 9 of 9 at 1.4 m/s, and 0 at 1.6.

**It also assumes a fast brake.** The table uses the maker's times: 15 ms to start and 20 ms to 90% torque for the 4 N·m brake, 20 and 30 ms for the 9 N·m one. Our [stop board](STOPBOARD.md) expects 24 to 32 ms. The same model at 1.2 m/s, with full torque arriving at a set time, catches of 9:

| Brake and gear | 24 ms | 28 ms | 32 ms |
|---|---:|---:|---:|
| 4 N·m, 14:1 | 1 | 0 | 0 |
| 4 N·m, 15:1 | 5 | 0 | 0 |
| 9 N·m, 14:1 | 9 | 9 | 8 |
| 9 N·m, 15:1 | 9 | 9 | 9 |

**So do not count on a 4 N·m brake to catch this landing.** *Added on 2026-12-23.* Run with `five.brake_case(when=...)`. No results file holds these numbers yet.

By hand at 8:1, 7.5 mm is already used, the leg falls 18.8 mm while the brake reacts and 44.1 mm while it stops. That is 70 mm, with 65 mm available.

Holding torque alone is therefore not enough to choose a brake. Our package should repeat this with its own loads.

### 3. The reset wire is fast enough, noticing is not

The project cut the transistors at nine delays in 160 fault cases. We compared that with our [reset wire](RESETSTOP.md) estimate for a moteus.

| Time to cut after the fault is noticed | Torque reversed | Current too high |
|---|---:|---:|
| Up to 20 µs. Reset wire, typical 15 µs | 0 of 160 | 0 |
| 50 to 100 µs. Reset wire, worst 61 µs | 1 to 5 | 0 to 2 |
| 500 µs | 27 | 23 |

These delays start when their monitor notices. It uses extra sensors. Half the 160 faults were noticed within 63 µs, but 6 took over 1 ms and the slowest took 18.2 ms. All six were frozen or lost position readings on two of the motors. An outside watcher on a bought drive takes milliseconds, so it often lets the bad torque through and relies on the brake. **This is Revision E's clearest advantage, though it is not always the faster one.** Whether it matters depends on how far the joint may move, and the project has set no limit.

### 4. The fast loop fits on paper with 1.4 µs to spare

| Case, 480 MHz processor | Time left over |
|---|---:|
| Middle cost guess | +1.4 µs |
| Middle guess, with message sending and the worst extras (their number) | +0.07 µs |
| Busy memory | −0.2 µs, too late |

The new version passed 965 of 1,008 torque trials, against 973 for the ideal one. Of its 43 misses, 41 are at very light load. The processor family in a moteus is too slow for it in the middle and busy guesses: the control sums alone need 8,787 and 13,135 clocks of 8,400. In the optimistic guess they need 5,383, and the project lists schedules that fit with 190 to 279 clocks to spare. Nobody has timed either chip. The project's own words are that a fast processor alone "still has no demonstrated timing margin". So this is progress, not yet a result, and our [fast loop](FASTLOOP.md) study found only one narrow task that needs it.

### 5. The hand test does not test the drive

The project tested a finger of cheaper bought parts running its older Revision D control. It kept 91.3% of the reference finger's successes over ten hand tasks (95% range 89.88 to 92.61%, their figures). **The project wanted the lower end at 90% or more, so this is a narrow miss.** It caught 34 of 60 slipping objects. The project asked for 45.

All 59 slips it acted on were noticed in 2 ms, so speed was not the problem. The grip force ceiling was: a cut at 0.33 N of spare grip sorts 58 of the 59 into caught or dropped. We picked that cut after seeing the data. This counts against that cheaper finger as designed. Neither Revision E nor a moteus ran in this test, so it cannot be used for or against them.

## Where we are now unfair or out of date

| Our words | Problem | Say instead |
|---|---|---|
| [Claims](../CLAIMS.md): impact "has not been scored on a leg task" | Wrong now | They scored it, and it counts against our 14:1 |
| [Claims](../CLAIMS.md): no test covers a frozen processor, gateway or supply branch | Partly wrong | Power loss, frozen readings and expired permission are tested. Later commits also simulate a failed shared branch, not yet as a whole-joint task. A frozen gateway is still not tested |
| [Claims](../CLAIMS.md): their checker "rejected normal motion" | Improved, not solved | The newest set stopped 8 of 704 healthy runs. All sets together last 87 seconds, but each used its own version of the monitor, so do not add them up. It also stopped 35 of 512 machines outside its design range |
| [Claims](../CLAIMS.md): "Neither option solves this" (wrong current scale) | Partly old | In simulation, one arrangement finds all 912, late in 166 of 768. It needs extra hardware. An error ahead of both readings still hides 658 |
| [Claims](../CLAIMS.md) and [Project evidence](../PROJECT-EVIDENCE.md): fast loop timing is open or unshown | Old version | Fits on paper in the middle case, untimed on a chip |
| [Fast loop](FASTLOOP.md): "may not be buildable" | Too strong | The half-microsecond limit was for the older sums |
| [Protection](../PROTECTION.md): never flagged a dead or half-gain current sensor or frozen encoder | True only of the first pin | Name the pin |
| [Status](../STATUS.md): asks them to score torque after the gears | Done | Drop it and credit them |

**Fixed on 2026-12-22:** every row above except Status, which the coordinator holds. "Our words" shows the old text.

Exact sentences and sources are in [claims.csv](../../../independent/commercial/studies/revenew/claims.csv).

**How we count the healthy runs.** Each set used its own version of the monitor.

| Set | Rule | Healthy runs stopped |
|---|---|---:|
| Logic | The one built | 0 of 88 |
| Adjacent readings | The chosen one, and all six others | 0 of 704 |
| Alarm | Rules without the repeated-word check | 0 of 528 |
| Alarm | With the repeated-word check | 9 of 528. Strictest version: 266 |
| Newest drives | The original monitor | **8 of 704** |

Our first version left out the last set. All eight were refusals at start-up, on 2 of 64 motor and device pairs (95% range 0.9 to 11%), both on the same simulated device number with a polling position reader. **One of them is the M8325s, the motor our package chose.** The project reports this openly in `docs/rev-e/REPEATS.md`. Counting its faulted, aged and shifted machines too, the same set had 75 unwanted or early stops.

**The scale check in full.** The reading of current can be wrong by a fixed factor. Of 912 planted errors, hidden ones were 658 if both readings share the error, 77 with a second, separately scaled reading, and 0 with that plus a slower added-up comparison. A known reference voltage also found all 912, when the fault reached the reference too. All these methods also refused 17 of 288 undamaged runs.

## Suggestions for the Revision E team

*Added on 2026-12-22:* what still matters most, in order, is in [Advice for the Revision E team](../REV-E-ADVICE.md). The list below is as it stood at this page's pin.

1. Run a bought drive's real firmware through your landing test (`docs/rev-e/LAND.md`). None of the 62 commits does. Our [bench](../../../independent/commercial/bench/README.md) already runs moteus code.
2. Add 10:1 and 14:1, and a rotor of 0.00053 kg·m², to `docs/rev-e/LAND.md`. We get 549 N, 698 N and, with the heavier rotor at 14:1, 819 N.
3. State the longest allowed time to end torque in `docs/rev-e/WITHDRAWAL.md`, and add 15 and 61 µs. Your own table shows no harm up to 20 µs and 27 reversals of 160 at 500 µs.
4. Fix the start-up refusals on polling readers in `docs/rev-e/REPEATS.md`, then give false stops per hour in `docs/rev-e/MONITOR.md`. 87 seconds of healthy running cannot rule out thousands of stops in 500 hours. Our first watcher failed exactly there. Showing fewer than 0.6 in 500 hours takes about 2,500 clean hours.
5. Add slow lowering and a 14:1 joint to `docs/rev-e/HOLD.md`. Our model says the 4 N·m brake goes from 0 of 9 caught at 8:1 to 9 of 9 at 14:1, and back to 1 of 9 if the leg lands at 1.4 m/s or the brake takes 24 ms.
6. Time the prepared loop on a real processor before more tuning (`docs/rev-e/DELIVERY.md`). The whole case rests on 32 spare clocks from a cost guess.
7. Raise the grip force ceiling before changing detection in `docs/rev-e/GRIP.md`. All 59 alarms came at 2 ms, and spare grip sorts 58 of 59 outcomes.
8. State in `docs/rev-e/SCALE.md` that light loads are the weak point, and what the 166 of 768 late cases do to a joint.
9. Set a smallest supply capacitor or a clamp as a requirement in `docs/rev-e/ARREST.md`. With 47 µF a stop reached 69.62 V. The same section reports 45.69 V with 470 µF. *Partly answered since:* later studies size a shared 1 Ω clamp. What is still missing is the rule: ohms below voltage² divided by the watts sent back ([LATEST](LATEST.md)).
10. Run `docs/rev-e/POWER-TEST.md` with a moteus x1 beside your stage at equal cooling. Simulated heat now exists. The side-by-side measurement does not, and heat is where we expect custom hardware to matter least.

## Later commits

**These are now read and checked, with five more, in [LATEST](LATEST.md).** *Corrected on 2026-12-22.* By 08:54 UTC nine more commits existed. When this page was written we had read only their titles. None names moteus, VESC or ODrive, so our main point is not affected.

- `ba4f725b` Measure 56.67 million commutation events, reconcile charge and challenge cooling against two EPC inverters
- `d54b405a` Separate voltage admission, overspeed, magnet refresh and passive generation during supply failure
- `de2431eb` Trace all six switch temperatures through repeated effort and challenge a conditional grant
- `be20efb9` Compare per-switch heat sharing with switched loads and replay the timing penalty on Arm
- `2ab03982` Link Revision E voltage, heating and pulse timing evidence to the reproduction sequence
- `5188e407` Simulate the feeder and link at carrier resolution and account for energy on both sides of a break
- `0a4d99d9` Keep fault authority independent of stepped requests and retain the new M83 rejection cases
- `d21a6fb5` Reproduce an inlet resonance and balance motor torque quality against cable current with one static profile
- `1a6bb999` Challenge branch isolation through transistor charge, suppressor placement, driver stress and cable overshoot

## What the review changed

| Objection | Outcome |
|---|---|
| "0 of 1,320" left out a newer set | Valid. We first wrote 8 of 2,024. That added up different versions of the monitor, so it is now 8 of 704, the newest set |
| "50% harder than 8:1" compares with a ratio we reject | Valid. 10:1 and 12:1 lead now, with averages |
| The brake's 9 of 9 sits on a cliff | Valid. Speed and torque limits added |
| "A bought drive must run the stiffness inside itself" | Valid. Withdrawn for our joint |
| "All 912 detected" hides its condition | Valid. All arrangements quoted |
| "47% to 17%" is the best case only | Valid. Failures added |
| "The moteus processor is too slow" uses one guess | Valid. All three given |
| Heat statement was out of date | Valid. Dated to the pin, later commits listed |
| 89.88% was rounded to 90.0%, and the monitor is not always fast | Valid. Both corrected |

We rejected none. *Added on 2026-12-23 after another reading:* the brake time, and what happens to the 9 of 9 with a slower brake.

## Run it again

```
independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.five landing
independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.five brakes
independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.five fingers fastloop stop
independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.notes
independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.review     # numbers added after the review, 40 s
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_revenew
```

Results and code are in [studies/revenew](../../../independent/commercial/studies/revenew).

## What this does not show

- **Whether either side matches real hardware.** A recount finds counting errors, not a wrong model.
- **That our leg model is right.** It agrees with theirs partly because we used their masses, floor, control rule and motor strength. It ignores motor voltage, heat, gear play and gear strength.
- **That 14:1 is wrong.** We tested one drop, straight down, on a hard floor. Lower gearing costs more motor heat. A softer foot was not tried.
- **How the brakes behave.** The 9 cases vary only friction and foot clearance, at one speed. The maker allows few emergency stops, and we did not check wear. A brake on the motor cannot hold a broken gear.
- **Processor time.** We added up the project's cost guesses. We timed nothing.
- **Every new file.** We read the main notes and sorted all 62 commits, but did not check every table or run their programs.
