# Four extra stop rules shorten the swing after a wild torque or a cut wire. They do not find bad current readings

The [virtual joint](VIRTUALJOINT.md) showed faults that its stop board did not notice, or noticed late. We tried seven extra rules that use only what the board already hears or measures, plus a running number in each order. Four are worth building as stops, one as a warning, two we dropped.

- **Nobody noticed: 144 → 126 of 304 fault runs** with the four stop rules, on 16 fresh machines and 19 kinds of fault. In 59 → 50 of them the hand was 2 mm or more off its path, 23 if you count the warning too. We watched each run for 0.45 s after the fault.
- **Current limit lost, drive makes a wild torque:** 58 / 98 → 11 / 55 mm past the plan (middle / worst).
- **Cut supply wire:** noticed after 56 / 281 → 20 / 199 ms (middle / worst).
- **Bad current readings are the gap that stays.** The four rules change nothing there: 11 of 64 runs noticed, as before. A force sensor could warn in 27 more, and 26 of 64 go unnoticed even so.
- **No false stop** of the four rules on 28 fresh machines in the full joint, now with late messages. In 975 simulated hours of a small model with 1000 machines the torque rule, the only one of the four it tests, stopped nobody.
- **Today's own board did stop healthy machines: 4 of 28,** mostly with a person pushing. That is a problem of its existing rules, not of the new ones.
- **The first version of one rule was dangerous.** It took one late message for a wrong order and let a healthy arm go. An independent review found that. The rule is repaired, and everything below was scored again on fresh machines.

Everything here is **our simulation**. In the full joint the maker's control code is executed. Nothing was built or measured. Written 2026-12-23 20:55 UTC.

## Words

- **Stop board, planned stop, health wire:** as in [VIRTUALJOINT](VIRTUALJOINT.md).
- **Order:** the angle, speed and torque the robot computer sends 500 times a second. **Answer:** what the drive reports back. The board overhears both.
- **Force sensor:** measures the torque in the joint after the gears, in N·m. Holding the arm level takes 17.3 N·m.
- **Past the plan:** how far the hand went outside every angle the plan still had to reach.
- **Wrong distance:** how far the hand went beyond a healthy stop of the same machine from the same moment, along the path too. It counts from the moment somebody noticed, if the hand was on its plan until then.

## The rules

| Rule | Acts when | Then | Needs |
|---|---|---|---|
| **Motor torque against plan** | The drive reports 60 N·m more or less than the order's own torque | drive off, brake | nothing new |
| **Drive volts against board volts** | They differ by 2.5 V in three answers in a row ([STOPBOARD](STOPBOARD.md)'s proposal) | brake, drive holds | ask the drive for its voltage as a 16 bit value |
| **Order number stands still** | Two orders in a row carry an old number | brake, drive holds | **a running number in each order.** Today there is none |
| **Order jumps** | An order is more than 0.02 rad from where the last one was heading | drive off, brake | **the same running number, as its clock** |
| **Force sensor against motor torque** | They differ by more than friction and the turning motor explain: 2.5 N·m + 30 % of the load + 0.12 × acceleration, summed up to 0.05 N·m·s. Friction can only take torque away, so the "wrong" side gets half that room | **warning only** | force sensor with a checked zero |

- **The number belongs to the plan.** The program that works out the angle must write angle and number together, one number for every 2 ms of the plan. If a hung planner sits behind a sending loop that goes on counting, no rule here sees it (last row of the score table).
- **16 bits:** the maker's client library asks for the voltage in steps of 0.5 V unless told otherwise. With those steps the rule still worked on the development recordings: at most 4 ms later or sooner, healthy work at 25 % of the limit instead of 19 %.

All limits were chosen on development machines, before any scoring.

**What each rule added there**, 8 machines and 16 kinds of fault. "Nearest healthy approach" is how close healthy work came to the limit, where 100 % is an alarm. The force rule adds up only what is over its limit, so 0 % means "never over", not "far away":

| Rule | Fault runs noticed sooner, of 128 | Of these, never noticed until now | Only this rule, or 5 ms before the next | Nearest healthy approach, full joint | Small model, 1000 machines |
|---|---:|---:|---:|---:|---:|
| Order jumps | 5 | 2 | 5 | 0 % | - |
| Order number stands still | 8 | 8 | 8 | 0 % | - |
| Motor torque against plan | 8 | 0 | 8 | 53 % | 98 % |
| Drive volts against board volts | 8 | 0 | 8 | 19 % | - |
| Force sensor against plan | 2 | 0 | 0 | 70 % | - |
| Force sensor against motor torque | 22 | 13 | 22 | 0 % | 45 % |
| Supply power against motor power | 2 | 2 | 0 | 51 % | - |

**Two rules were dropped.** *Force sensor against plan* saw nothing that motor torque against plan did not see sooner. *Supply power against motor power* was never first, and it needs a good current reading for the whole branch.

## Scored on fresh machines

16 machines, one random moment each. The board stops for the four rules; the force rule only writes a warning.

| Of 304 fault runs | Today's board | Four stop rules | Four stop rules and the warning |
|---|---:|---:|---:|
| Nobody noticed within 0.45 s | 144 | 126 | 99 |
| Of these, hand 2 mm or more off its path | 59 | 50 | 23 |
| Of these, hand less than 2 mm off | 85 | 76 | 76 |

Left of the arrow: today's board. Right: the same run with the four stop rules. Pairs are middle / worst. "Noticed after" covers only runs that somebody noticed, so new late catches can raise it.

| Fault | Runs noticed | Noticed after, ms | Past the plan, mm | Runs both boards stopped | Wrong distance in those, mm | Not noticed, but warned |
|---|---:|---:|---:|---:|---:|---:|
| One current sensor dead | 3 → **3** of 16 | 2.1 / 4.4 → 2.1 / 4.4 | 0.1 / 33 → 0.1 / 33 | 3 | 15 / 25 → 15 / 25 | 10 |
| One current sensor stuck | 7 → **7** of 16 | 3.1 / 167 → 3.1 / 167 | 1.4 / 32 → 1.4 / 32 | 7 | 4.0 / 123 → 4.0 / 123 | 5 |
| Current sensors read too little | 1 → **1** of 16 | 0.9 / 0.9 → 0.9 / 0.9 | 0.1 / 10 → 0.1 / 10 | 1 | 10 / 10 → 10 / 10 | 8 |
| One current sensor drifts | 0 → **0** of 16 | - → - | 0.9 / 14 → 0.9 / 14 | 0 | - → - | 4 |
| Current limit lost and wild orders | 16 → **16** of 16 | 19 / 26 → 8.5 / 11 | 58 / 98 → 11 / 55 | 16 | 76 / 99 → 20 / 51 | 0 |
| Drive supply wire cut | 13 → **16** of 16 | 56 / 281 → 20 / 199 | 11 / 57 → 0.0 / 6.9 | 13 | 14 / 38 → 0.0 / 2.3 | 0 |
| Wrong orders, heard by all | 14 → **16** of 16 | 2.4 / 61 → 1.8 / 3.0 | 12 / 37 → 11 / 33 | 14 | 20 / 56 → 11 / 25 | 0 |
| One order repeated for ever | 3 → **16** of 16 | 49 / 56 → 4.1 / 5.0 | 0.0 / 20 → 0.0 / 8.2 | 3 | 17 / 22 → 4.6 / 5.5 | 0 |
| Motor angle sensor slipped | 12 → **12** of 16 | 1.4 / 137 → 1.3 / 137 | 2.8 / 33 → 2.8 / 33 | 12 | 14 / 142 → 14 / 142 | 0 |
| Motor angle sensor frozen | 12 → **12** of 16 | 23 / 163 → 23 / 163 | 0.0 / 51 → 0.0 / 51 | 12 | 24 / 62 → 24 / 62 | 0 |
| Plan stands still, order number runs on | 3 → **3** of 16 | 49 / 56 → 49 / 56 | 0.0 / 20 → 0.0 / 20 | 3 | 17 / 22 → 17 / 22 | 0 |

**What still nobody sees:** of the 23 runs without even a warning, 14 are a current sensor fault, 6 are "plan stands still, order number runs on", 2 are "motor angle sensor slipped", 1 is "orders late".

- **Not changed at all, and no warning:** orders late, battery lost, wrong share of the voltage asked for, orders lost, drive repeats its last answer, battery sags, branch pulled down by a neighbour, winding hot.
- **1 run got more than 5 mm worse.** Past the plan, over all runs: wrong orders, heard by all, machine 7701: 6.7 → 18.2 mm. There the wrong order pointed up, and an arm that is let go sinks until the brake grips. Wrong distance, where both boards stopped the arm: none.
- **No rule fired before its fault struck.**
- **Order number stands still** finds a repeated message because we built the fault that way: the whole old message comes again, number included.
- **A hung planner behind a running counter** stays hidden in 13 of 16 runs. The arm does not swing out, it just stops following: up to 399 mm from where it should be.

## How strong must a wild torque be?

In the fault above the drive puts 300 to 900 N·m, seen at the joint, in the place of the ordered torque. That is far over the 60 N·m limit, so the rule is bound to see it. The orders on the bus stay healthy. We also played smaller torques, on 4 development machines, today's board → four stop rules:

| Torque the drive makes instead of the ordered one, N·m at the joint | Runs | Runs noticed | Noticed after, ms | Past the plan, mm |
|---:|---:|---:|---:|---:|
| −150 | 4 | 4 → 4 | 16 / 22 → 7.7 / 8.5 | 77 / 94 → 32 / 44 |
| −90 | 4 | 4 → 4 | 23 / 24 → 7.7 / 8.5 | 70 / 81 → 31 / 43 |
| −60 | 4 | 4 → 4 | 26 / 26 → 8.4 / 26 | 63 / 68 → 32 / 63 |
| −45 | 4 | 4 → 4 | 26 / 30 → 26 / 30 | 51 / 56 → 51 / 56 |
| −30 | 4 | 4 → 4 | 28 / 32 → 28 / 32 | 37 / 44 → 37 / 44 |
| +30 | 4 | 1 → 1 | 189 / 189 → 189 / 189 | 4.3 / 12 → 4.3 / 12 |
| +45 | 4 | 2 → 2 | 117 / 189 → 117 / 189 | 14 / 23 → 14 / 23 |
| +60 | 4 | 4 → 4 | 34 / 37 → 34 / 37 | 12 / 18 → 12 / 18 |
| +90 | 4 | 4 → 4 | 26 / 29 → 26 / 29 | 23 / 26 → 23 / 26 |
| +150 | 4 | 4 → 4 | 23 / 24 → 7.7 / 10 | 40 / 45 → 9.9 / 14 |

**From −45 to +90 N·m the new rule changes nothing.** It compares with the ordered torque, which is about +17 N·m for a level arm, and the drive's own angle loop pushes back. So −60 can be 77 N·m away from the order and is mostly seen, while +90 is about 73 away before the angle loop pushes back, and is not. In that band only today's motion rules act, mostly after 20 to 40 ms. A tighter limit has no room: people pushing already reach 98 % of it in the small model.

## Healthy work and false stops

One order in a hundred came 2 to 8 ms late in the full joint, with the next ones queued behind it.

| Healthy work | Machines | Hours | Machines stopped by the four rules | Highest true share, 95 % | Machines warned by the force rule | Highest true share, 95 % |
|---|---:|---:|---:|---:|---:|---:|
| Full joint, maker's code executed, 2175 late orders | 28 | 0.121 | 0 | 10 % | 0 | 10 % |
| The same recordings, fresh sensor errors, 200 draws | 28 | 24.3 | 0 | no new machines | 0 | no new machines |
| Small model, new machines | 1000 | 975 | 0, torque rule only | 0.3 % | 0 | 0.3 % |

- **28 machines can show very little:** up to 10 % of machines could still be stopped in 16 s of such work.
- **Replaying a recording with new sensor errors** shows that sensor errors alone do not trip the rules. The people, the mechanics and the drive stay the recorded ones, so 24 replayed hours are not 24 new hours.
- **The small model** has new machines, new moves and people pushing with up to 20 N·m (50 N at the hand), hot, cold and with a low battery. On 111 recorded healthy runs it came as close to the limits as the full joint did (correlation 0.99 at two tighter limits). It has no supply, no message delays and no drive program. **So it tests only the force and torque rules.** The volts and order rules have only the 28 machines.
- **Today's own board stopped 4 of these 28 healthy machines** (0 of 28 in our first scoring, 1 of 28 in [VIRTUALJOINT](VIRTUALJOINT.md)): hard work (joint off its path), person lifts (joint moves faster than ordered), person pushes down (joint off its path), person lifts (joint moves faster than ordered). Each was stopped just the same with every order on time, so our late messages are not to blame.
- **In the small model** today's board ended 2754 of the 60000 one-minute pieces of that work, because a push moved the arm 0.1 rad off its path. This also caps the torque rule at 98 %: before a push gets stronger, today's board has stopped.

### The late message that stopped a healthy arm

The first version timed an order by its arrival. An order that comes 4 ms late or more in a fast move then looks like a jump of 0.02 rad, and the drive lets go of a moving arm. In the recordings above that version would have stopped 20 of 28 healthy machines. Our first healthy runs could not show it, because every order there arrived exactly on time.

Now the order's own number is its clock. Three rules go with it: one old message that turns up late is ignored, two in a row are an alarm, and so is a number that leaps 0.1 s ahead.

## The force sensor: a warning, not a stop

**It notices that the drive no longer knows its own current. It hardly moves the hand less.** We know from the first scoring, on 16 other machines, where this rule still stopped the joint:

| Fault | Runs where the force rule came first | Noticed before | Past the plan without it, mm | With it, mm |
|---|---:|---:|---:|---:|
| Current sensor dead, stuck, reads too little or drifts | 28 | 1 | 0.8 / 24 | 0 / 24 |
| Motor angle sensor frozen | 6 | 6 | 31 / 49 | 15 / 36 |

A bad current reading fools the drive's torque, but its angle loop still steers the arm. The frozen angle sensor gains more, but other rules catch it too.

**What makes it warn on healthy machines** (small model, 4 minutes each, 160 machines):

| Force sensor zero off by, N·m | Machines with a false warning |
|---:|---:|
| 0 | 0 of 160 |
| 1 | 0 of 160 |
| 2 | 12 of 160 |
| 3 | 93 of 160 |
| 4 | 156 of 160 |
| 6 | 160 of 160 |
| 8 | 160 of 160 |

| Total friction of the gear | Times our nominal value | Machines with a false warning |
|---|---:|---:|
| up to 0.6 N·m + 12 % of the load | under 1 | 0 of 123 |
| 0.6 N·m + 12 %, up to 0.9 N·m + 18 % | 1 to 1.5 | 0 of 160 |
| 0.9 N·m + 18 %, up to 1.2 N·m + 24 % | 1.5 to 2 | 0 of 160 |
| 1.2 N·m + 24 %, up to 1.5 N·m + 30 % | 2 to 2.5 | 14 of 139 |
| 1.5 N·m + 30 %, up to 1.8 N·m + 36 % | 2.5 to 3 | 72 of 99 |
| 1.8 N·m + 36 %, up to 2.4 N·m + 48 % | 3 to 4 | 94 of 94 |
| more than 2.4 N·m + 48 % | over 4 | 57 of 57 |

- **Measure your gear's friction first.** Expect false warnings once it takes more than about 1.4 N·m plus 26 % of the load. That was the lowest friction that caused one here, 2.2 times our nominal value. Our healthy machines already go up to 2.4 times nominal, cold grease included.
- **Check the zero at every start,** with the arm hanging or resting at a known angle, where you know the load. It must stay within about 1 N·m. In the full joint's recordings 2 N·m warned on 0 or 1 of 28 machines, 4 N·m on 28.
- **Can a sensor do that?** The product page of the 100 N·m flange we assume (ATO-DYJN-103, [ATO](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm), saved copy) gives a zero balance of ±2 % of full scale, so up to 2 N·m before you zero it. After that: creep 0.1 % in 30 minutes, under 0.05 % for 10 °C, 0.3 % a year. Over 60 °C and a year that adds up to 0.1 + 0.3 + 0.3 = 0.7 N·m. Possible, but tight, and the strain from bolting it on is not given.
- **A force sensor that freezes** gave a warning in 240 of 388 healthy runs. That is a real fault, but the arm need not stop for it.

**A better check for current sensors sits in the drive.** The three phase currents must add up to zero, whatever the friction. By a hand formula on the development runs:

| Limit | One sensor dead, found after | One sensor drifts, found after | One sensor stuck | All three wrong by the same share |
|---|---:|---:|---:|---:|
| 6 A | 0 to 8 ms, 8 of 8 | 62 to 136 ms, 8 of 8 | 7 to 158 ms, 5 of 8 | never, 0 of 8 |
| 8 A | 0 to 14 ms, 8 of 8 | 83 to 181 ms, 8 of 8 | 7 to 175 ms, 5 of 8 | never, 0 of 8 |

The limit must be 6 to 8 A, because healthy sensor errors alone can add up to 7.5 A ([FALSESTOP](FALSESTOP.md)). No answer of the drive carries the sum. We have a firmware patch for this check that has run in the emulator only, and it must be repaired before use ([TELEMETRY](TELEMETRY.md), [PATCHREVIEW](PATCHREVIEW.md)). The times are an **estimate**.

## After an alarm: hold or let go?

The brake needs about 28 ms to grip. Should the drive hold the arm until then? Wrong distance, middle / worst. For this test every rule stopped the joint, the force rule too:

| Fault, development machines | Runs | Drive holds until the brake grips, mm | Drive lets go at once, mm |
|---|---:|---:|---:|
| One current sensor dead | 5 | 4.3 / 311 | 12 / 352 |
| Current sensors read too little | 4 | 6.5 / 286 | 12 / 326 |
| Drive supply wire cut | 8 | 0.0 / 0.0 | 13 / 22 |
| One order repeated for ever | 8 | 0.0 / 1.0 | 13 / 21 |
| Motor angle sensor frozen | 6 | 14 / 32 | 20 / 34 |
| Motor angle sensor slipped | 3 | 7.1 / 15 | 20 / 24 |
| Wrong orders, heard by all | 5 | 26 / 43 | 13 / 18 |

**Holding is better, except when an order jumps.** Then the drive would chase the wrong order until the brake grips.

## Which rules to build

1. **Motor torque against plan** and **drive volts against board volts**: no new part, clear gain. Build these first.
2. **A running number in every order**, written by the planner, and with it **order number stands still** and **order jumps**. Do not build the jump rule without the number.
3. **Phase currents that must add up to zero**, inside the drive, once the patch is repaired. Not simulated here.
4. **Force sensor against motor torque**: a warning in the log, if the joint has a force sensor anyway.

## Two mistakes in the joint, repaired here

Both sides of every comparison use the repairs. The joint's own files are unchanged.

- **Behind a cut supply wire** the simulated supply went on charging the drive. The board saw that impossible current and stopped for it, so the fault looked easier than it is.
- **The drive's voltage answer** was a slowly filtered value. The maker's program answers with its latest reading. We also added a 1 % error, noise and 0.1 V steps (error and noise are estimates).

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_watchmore
    python3 -B -m independent.commercial.studies.watchmore.study score                                 # the fresh machines, 30 processor minutes, queues itself
    ... study wild | study letgo, then numbers wild | letgo | ontime | small | dev | agree               # the other tables
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.watchmore.numbers page       # the tables above

**Provisional:** the joint was still under review when this was scored (its files: checksum `d3d3c55db638`). If it changes, run `study score` and `numbers score` again: pieces are kept by that checksum.

## What this does not show

- **Real hardware.** Friction, stiffness, sensor errors and cable values are estimates.
- **That a stop is safe.** No false stop on 28 or 1000 simulated machines is not a safety claim. A rule that is quiet in our small model may not be quiet beside your people and your gear.
- **How late your messages are.** One in a hundred, 2 to 8 ms, is our choice. Longer gaps end the drive's permission to run, a rule that is already there.
- **Other loads and gears.** All limits belong to this one joint. A lighter joint needs its own.
- **Faults of the board that runs the rules,** or two faults at once. Four faults that no new rule helped on development machines (wrong voltage weak and strong, slipping gear, broken coupling) were not scored again.
- **Rare bad outcomes.** 16 machines with one moment each: even 16 of 16 still allows 17 % bad ones.
- **Anything for an arm whose gear or brake has failed.** These rules notice; they cannot hold.
