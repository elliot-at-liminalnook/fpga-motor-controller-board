# Revision E's fault monitor catches most wrong outputs. Its supply work supports our clamp and exposes three gaps in our branch design

**Their monitor notices a drive that puts out the wrong voltage far better than the early files we had tested.** On their bench, with the shaft turning, all 480 planted faults were noticed within 0.4 ms. With the shaft still or creeping, 460 of 480 were noticed, the slowest after 10.8 ms. **The other 20 went unnoticed for 20 ms.** [Details](#a-drive-that-puts-out-the-wrong-voltage). *(our simulation with their code, added 2026-12-22 14:05 UTC)*

**At job speed, a neighbour that stops pulling during braking does not break our clamp.** We ran that case with our parts. The supply reached 41.6 V, and 41.8 V with one clamp dead. At 1.5 times job speed a dead clamp is too much for 1.0 Ω: the supply would reach 46.9 V. The drives let go at 46 V in these runs. The limit has since been raised to 47.8 V, which leaves too little room to rely on. It holds because we sized each branch's clamp for all the braking power on that branch, without counting on a neighbour to use it.

**The same check found three gaps on our side:**

1. **A leg on one branch needs a stronger clamp.** With four heavy joints on a branch that is cut off while braking, 1.0 Ω lets it pass 46 V after 0.2 ms. The drives then let go and the leg loses its torque. 0.5 Ω holds 42.4 V.
2. **Our branch switch is not shown to survive its own opening.** Its driver chip has a limit on how fast its pins may move. Our circuit breaks it.
3. **One clamp can receive its neighbours' energy.** It then takes more than the 50 to 72 J we rated it for.

**This page alone does not change our recommendation.** None of the 14 commits, nor the 36 after them, runs a bought drive's program, and nothing in them was measured. But "both drives share the weak-output hole" is true only of Revision E's early control loop.

Written 2026-12-22 09:51 UTC. Corrected after review 2026-12-22 11:42 UTC. We read commits after `0058b8ec` up to `173ec1f6`, the newest when we started. **Revision E has added 36 commits since, up to `6b1937fe`.** On 2026-12-22 14:00 UTC we read their pages that touch the suggestions below, and updated those. We have not recounted the numbers in them. Everything here is **our simulation** or a **recount of their stored results**, unless marked.

## Terms

- **Clamp:** a resistor switched across the supply to burn the energy that braking motors send back. Revision E calls it a sink or brake.
- **Branch:** one of the supply lines that split off from the battery, with its own switch and fuse.
- **Gross braking power:** the watts all braking joints send back, with nothing subtracted for joints that are pulling.
- **Volts per microsecond:** how fast a pin's voltage moves.

## A drive that puts out the wrong voltage

[Current check](CURRENTCHECK.md) found this the worst drive fault on a falling joint. Its Revision E rows used five early files, without the separate fault monitor the team added later. So we ran that monitor's rules on their own bench, with their second current and shaft sensors. We changed one thing: from one moment on, the motor gets a voltage we choose. Four motors, five simulated devices each, four motions, pushing with and against the request.

| Share of full voltage | Shaft turning: noticed within | Still or creeping: typical | Slowest noticed | Not noticed in 20 ms |
|---:|---:|---:|---:|---:|
| 5% | 0.17 ms | 1.5 ms | 10.8 ms | 9 of 80 |
| 12% | 0.17 ms | 1.4 ms | 10.8 ms | 7 of 80 |
| 20% | 0.20 ms | 0.6 ms | 10.8 ms | 4 of 80 |
| 30% | 0.28 ms | 0.4 ms | 0.8 ms | 0 of 80 |
| 40% | 0.37 ms | 0.2 ms | 0.5 ms | 0 of 80 |
| 70% | 0.20 ms | 0.1 ms | 0.3 ms | 0 of 80 |

- **None of the 80 healthy runs was stopped here. Later tests were less kind.** *Added on 2026-12-23:* on other machines, Revision E's newest loop with this monitor stopped 17 of 154 healthy ones at the lowest reading noise, and all 326 at noise above its design range. It also missed about half the faults in which the program believes its own wrong voltage ([weak wrong voltage](WEAKOUT.md)).
- "Noticed" means by the monitor or by the drive itself, whichever came first. At 30% and more with the shaft still, it was mostly the drive: the current left its 100 A range (60 A on one motor).
- **On M83, the simulated stand-in for the M8325s we recommend, every fault was noticed,** the slowest after 6.4 ms, on five simulated devices. No real M8325s was measured. All 20 misses were on two smaller motors, D50 and D63.
- **It works indirectly.** None of the monitor's twelve alarms compares the current with the request. By our reading of the code, the drive estimates movement from the voltage it believes it sent. When that voltage is wrong, the estimate no longer fits the shaft sensors.
- **For comparison,** our outside watcher took up to 20 ms at 20% and 60 ms at 12%, on a different bench.

**What this does not show.** Their bench turns the shaft at a set speed, so no joint ran away and we have no hand travel. We ran the monitor's rules in Python, not its chip logic. The angle it checks comes from the same processor that may be faulty. The runs share 20 simulated machines, so they are not independent. Their separate current trip, speed check and voltage check were left out, and could only help.

## The neighbour case

Revision E's finding (`docs/rev-e/HUB.md`): three joints brake while a fourth pulls, and the supply stays at 42.33 V. The fourth stops, and a 2 Ω clamp lets it climb to 48.76 V.

**One line explains it.** A clamp that is on all the time settles at the square root of watts times ohms. Three joints return about 1,170 W, and √(1,170 × 2) = 48.5 V. It finds 18 of the 20 runs of theirs that climb, with 6 false alarms among the 100 that hold. The false alarms are the runs where a pulling neighbour hides the problem. The two misses are within 0.4 V of our cut-off for "climbs".

**Do not read that as 112 of 120 independent successes.** Always answering "holds" would score 100. The 120 runs form only 32 groups with the same motor, case and resistor, and the line misjudges 4 of them.

Our circuit gives 48.6 V and 44.7 V for their 2 Ω and 1 Ω cases, against their 48.8 and 44.7.

**With our parts.** Battery full at 37.8 V and refusing current. Clamp 1.0 Ω, on at 40.8 V. A branch has two heavy and two arm joints and returns up to 1,352 W.

| Case, at job speed | Highest supply | Verdict |
|---|---:|---|
| Three branches brake, the fourth pulls | 41.2 V | Holds |
| **The fourth stops pulling** | 41.6 V | Holds |
| The same, with one braking branch's clamp dead | 41.8 V | Holds |
| All four brake, one clamp dead | 43.0 V | Holds |
| One braking branch loses its fuse or plug, clamp works | 42.0 V | Holds |
| The same, clamp dead | 52.6 V | **Drives let go** |
| The same two faults, but opened by our transistor switch | 43.0 V | Holds: an open transistor still lets current out |
| Only one clamp on the whole robot, neighbour stops | 52.3 V | **Drives let go.** Keep one per branch |
| Leg branch, four heavy joints, loses its fuse, 1.0 Ω | 50.0 V | **Drives let go** |
| The same leg branch, opened by our transistor switch | 42.1 V | Holds |
| The same leg branch, still connected | 41.3 V | Holds |
| The same leg branch without its fuse, 0.5 Ω | 42.4 V | Holds |

**Voltages above 46 V would not really be reached.** They are what the supply would do if the drives kept braking. With the 46 V limit used here the drives switch off about 0.2 ms after the fault in the three cases marked "let go", and the joints on that supply lose their torque. In our runs with that limit the supply stops at 46.0 to 46.6 V. *Updated on 2026-12-22:* the limit is now settled at 47.8 V ([PACKAGE](PACKAGE.md#why-478-v)). The leg branch at 50.0 V and the 52 V cases still make the drives let go, only slightly later. The 46.5 and 46.9 V cases below would then stay just under the limit. We did not run them again, and 0.9 V is too little room, so the clamp advice stays the same.

**Faster than the job, the margin goes.** At 1.5 times job speed, for the branch of two heavy and two arm joints:

| Case | 1.0 Ω | 0.75 Ω | 0.5 Ω | Largest that stays under 46 V |
|---|---:|---:|---:|---:|
| The fourth branch stops pulling | 42.2 V | 42.6 V | 42.8 V | 1.0 Ω or more |
| The same, one clamp dead | 46.9 V | 42.3 V | 42.8 V | 0.95 Ω |
| One braking branch loses its fuse | 46.5 V | 42.2 V | 42.2 V | 0.95 Ω |
| All four brake, one clamp dead | 52.4 V | 47.5 V | 44.3 V | 0.7 Ω |

**If joints can go 1.5 times faster than the job, use 0.7 Ω, not 1.0.** Otherwise limit their speed. A leg branch without its fuse needs 0.5 Ω and then has almost nothing to spare: 45.9 V.

By hand, a branch needs less than 40.8² divided by its gross watts: 1.23 Ω for two heavy and two arm joints, 0.63 Ω for a leg of four heavy and two arm joints.

These are hard cases: every joint brakes at its limit from job speed. Our [robot simulation](ROBOTPACK.md) returned far less in ordinary moves.

## Three gaps in our design

**1. Branches are drawn two ways.** [PACKAGE](PACKAGE.md) puts two heavy joints on a branch. [ROBOTPACK](ROBOTPACK.md) puts a whole leg on one. A leg branch needs 0.5 Ω, or two branches. By [SHORT](SHORT.md)'s sum, four heavy joints could also draw 154 A from an empty battery. The branch switch may trip from 140 A.

**2. The branch switch.** Its driver, the TPS4811-Q1, allows 60 V/µs on its supply-side pins (TI SLUSEE5E p. 7). Revision E found its own switch breaks this. Ours does too, at a heavy-branch short:

| Our switch opening into a short | Fastest pin movement, over 10 ns | Highest pin voltage |
|---|---:|---:|
| Ideal input capacitors | 196 to 381 V/µs | 37 V |
| Capacitors with 5 nH of inductance (estimate) | about 10,500 V/µs | 104 to 105 V, over the 100 V limit |
| The same, gate slowed with 100 Ω | 2 to 121 V/µs | 34 to 36 V |

**The 104 V depends on the board layout.** It assumes no small ceramic capacitor beside the switch. With 10 µF there, as a normal layout would have, the peak is 48 to 54 V. **The speed limit is still broken:** about 1,500 to 2,500 V/µs with that capacitor, and 82 V/µs at worst with the 100 Ω gate as well.

**A small filter cures the supply pin.** 10 Ω and 0.1 µF in front of it leave 6.7 V/µs, or 1.5 with the ceramic capacitor too. We had run this and not reported it. It does not protect the current-sense pins, which have the same limit and must follow the sense resistor.

Slowing the switch helps, but the short then reaches 464 to 1,131 A instead of 297 to 696 A. **Treat this switch as unproven.** The fuse and the reset lead do not depend on it. [SHORT](SHORT.md) left out the capacitor's inductance.

**3. Clamps do not share evenly.** The clamp with the lowest threshold switches first. If one sits 0.8 V below the others, about ±1% (our guess at part spread), it takes 57 J instead of 27 J in a full stop. In a slower stop at a quarter of the current it can take all 154 J. Rate each resistor for that, or make clamps come on gradually.

## Two smaller warnings for our package

- **A shorted drive can make its healthy neighbour brake hard.** If both share a branch, the moving motor feeds the short through its own drive. At 12 rad/s our heavy joint reaches 212 A, against the x1's 120 A peak rating (maker's `hardware.md`), for about 11 ms. By hand the steady value is 193 A. At 6 rad/s it is 110 A. The branch switch cannot help, because both drives sit on the same side of it.
- **Wiring resistance needs a budget.** Revision E's group went from 8 of 8 passing to 0 of 8 when shared resistance rose by 2 mΩ. On our bad day with an empty battery, two heavy joints peaking together allow 35 mΩ in the battery and shared wire. Eight allow 8.7 mΩ. [WATCHER](WATCHER.md) assumed 45 mΩ, enough for only one.

## What each commit shows

We rebuilt 116 quoted numbers from their stored rows. **109 of 116 match.** Six misses are one paragraph in `BEAT.md`; the seventh is a last digit. We did not rerun their simulations.

| Commit | What it really shows, all in simulation | Matches | For us |
|---|---|---:|---|
| `ba4f725b` Heat, 56.67 million switching events | Gearing 8:1 to 12:1 saves 117 W of winding heat. Better transistors save 38 W. The kept bridge loses 25.5 W at 60 A | 18 of 18 | Supports gearing first |
| `d54b405a` Supply loss, overspeed | A moving motor feeds a dead supply: over 72 A in 22 of 28 motions | 8 of 8 | Led to our shorted-neighbour check |
| `de2431eb` Temperature of each switch | Repeated 0.24 s bursts exceed 125 °C at 8:1, not at 12:1 | 10 of 10 | Supports gearing |
| `be20efb9` Sharing heat between switches | Hottest switch loses 3.88 W instead of 4.50 W | 3 of 3 | None |
| `2ab03982`, `ed8ea26b` | Links and instructions | none to check | None |
| `5188e407` Supply cable | A short 0.1 µH away reaches 639 A before a 50 A trip opens | 6 of 6 | Agrees with SHORT: short wires are worse |
| `0a4d99d9` Input filter | With an inductor and a 2 µs trip, faults open at 99 A at most | 6 of 6 | An option for our stop card |
| `d21a6fb5` Resonance | Motor ripple can excite the input filter: 45.6 A peak on a 27.7 A average | 12 of 18 | Our drives need the same check |
| `1a6bb999` Opening a branch | No complete protection design passes yet | 4 of 4 | **Our switch has the same problem** |
| `ce934366` Four live drives | The neighbour case above | 13 of 13 | Clamp holds. Leg branch does not |
| `7d192f31` Four-axis pushes | 10:1 works with the M8325s at 42 V. 2 mΩ decides it | 10 of 11 | Supports more gearing. Wiring budget |
| `4078c949` Giving up braking | With no clamp a drive can hold the voltage by hardly braking: 1.1% is left | 14 of 14 | Supports a clamp plus a mechanical brake |
| `173ec1f6` Clock | A tracking clock follows 9 of 9 fixed and 24 of 24 uneven rates | 5 of 5 | None |

## What we say that is now out of date

**Applied on 2026-12-22 to every page below except STATUS,** which its owner edits. Exact words and replacements are in [outdated.csv](../../../independent/commercial/studies/latest/outdated.csv).

| Page | Correction |
|---|---|
| [REVENEW](REVENEW.md) | Heat is no longer "a test plan only". A failed shared branch is now simulated. The later commits are read |
| [CLAIMS](../CLAIMS.md) | "None of its task tests covers a … supply branch" is partly wrong now |
| [SHORT](SHORT.md), [ARCHITECTURE](../ARCHITECTURE.md) | The branch switch is unproven. ARCHITECTURE listed a 1.5 Ω clamp |
| [PACKAGE](PACKAGE.md), [ROBOTPACK](ROBOTPACK.md) | Say which joints share a branch, and use 0.5 Ω for a whole leg |
| [MARKET](../MARKET.md), [SUPPLY](SUPPLY.md), [THERMAL](THERMAL.md), [NEEDS](NEEDS.md), [STATUS](../STATUS.md) | They quote older examples or an older commit |

## Suggestions for the Revision E team

**The short, ranked list is now in [Advice for the Revision E team](../REV-E-ADVICE.md).** This is what became of the eight suggestions first made here, checked at `6b1937fe`.

1. **State the clamp size as a rule: open.** Ohms below V² divided by gross braking watts. Use the **peak** watts and add margin. With the 30 ms average the rule finds 18 of their 20 climbing runs, but reads up to 3.9 V too low in them. Quote the worst motor too: `HUB.md` leads with 48.76 V, but the M83 at 8:1 reaches 51.65 V in the same case.
2. **Test the clamp before every motion: open.** While a neighbour pulls, the clamp burns 0 J in row 18, so a dead one looks healthy. When the neighbour stops, row 20 passes 47 V in 912 µs.
   `awk -F, 'NR==1||$1==18||$1==20||$1==21' reve/evidence/hub-cases.csv`
3. **Open one branch while it brakes, with its own clamp on the motor side: partly done.** `BRANCH.md` opens an inlet during braking, and a 47 V trip that switches the drive off held 47.3 V. Still open: a group run in which the cut-off branch keeps braking into its own clamp. By hand, 391 W into their newer 480 µF goes from 42 to 47 V in about 0.27 ms. Start in `reve/lab/hub_trials.py`.
4. **Put a moteus x1 beside their drive in `HUB.md`: open.** The maker's x1 code returns 398 W at their braking point, against about 391 W for theirs.
5. **Run the landing test at 10:1: open.** `HOT.md` covers 6:1, 12:1 and 16:1, and `LAND.md` adds 8:1. We get 549 N at 10:1 ([REVENEW](REVENEW.md)). Start in `reve/lab/heat_sweep.py`, line 55.
6. **Withdrawn: do not slow the branch switch's gate.** We suggested it for their older driver. In simulation their newer isolated driver removes the pin-speed problem. In their `SHOCK.md`, 1 µs of extra delay took the switch to 101.6 V, over its 100 V limit. Still open there: a separate power supply for that driver, and the surge path beside the switch.
   `git show 6b1937fe:docs/rev-e/SHOCK.md`
7. **Shared resistance: mostly done.** They raised the limit to 40.4 V at the drive. With short leads, 5 mΩ of shared wire passes all eight groups and 10 mΩ passes none. Missing is one line a builder can check with a meter: the most milliohms for each joint that pulls at the same time.
   `git show 6b1937fe:docs/rev-e/PAIRS.md`
8. **Recheck one paragraph of `BEAT.md`: open.** It says 52, 52, 54 and 55 of 66 runs passed, with 48 misses on the remote lead, at 12–27 rad/s. The stored `ok` column gives 43, 43, 43 and 43, with 54 misses, and speeds reach 32 rad/s. The text may describe an earlier run.
   `zcat reve/evidence/beat-tests.csv.gz | python3 -c "import csv,sys,collections; print(collections.Counter((r['mode'],r['ok']) for r in csv.DictReader(sys.stdin) if not r['scope']))"`

## Run it again

From `independent/commercial`. The first three take under ten seconds each, the others up to a minute:

```sh
bin/light python3 -B -m studies.latest.recount    # their numbers from their rows
bin/light python3 -B -m studies.latest.rail       # neighbour, branch and clamp cases
bin/light python3 -B -m studies.latest.near       # shorted neighbour, wiring, switch pins, x1 code
bin/light python3 -B -m studies.latest.wrong_output  # their monitor against a wrong output voltage
bin/light python3 -B -m unittest tests.test_latest
```

## What this does not show

- **No hardware.** Every number is a simulation, a hand calculation or a data-sheet limit.
- **A matching recount is not a correct model.** It catches copying mistakes only. We checked 116 numbers, not all of them.
- **How a drive really lets go.** We switch all drives of a branch off at 46 V and below 10 V, and keep them off. Heating the motor from 43 V is left out. A reviewer added it: it lowers the leg branch peak only to 49.5 V.
- **Our supply model is simple.** Joints brake at constant current and drives are power sources. It has no switching ripple and no resonance, so the `BEAT.md` problem is untested on our drives.
- **We do not know real clamp spread, capacitor inductance or wiring.** Those are guesses. The switch transistor model is fitted to a data sheet.
- **The shorted neighbour assumes a dead short and 0.8 V diodes.** Whether an x1 survives 212 A for 11 ms is unknown.
- **We did not test the slower gate for transistor heating** against the maker's limits.
