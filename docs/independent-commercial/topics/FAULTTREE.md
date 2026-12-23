# No custom motor drive is needed to prevent runaways. A small stop board helps, if it rarely stops a healthy joint

**In our model a bought drive needs two additions to match a proven Revision E on runaway joints: something separate that watches it, and a way to stop it.** The best way to stop it is a lead to each drive's reset pin. With that, a 24-joint robot has fewer runaways than Revision E's first build in 88% of trials, and fewer runaways and dropped loads together in 81%.

**It also needs a watcher that rarely stops a healthy joint.** Counting drops and runaways as equal harm, the reset lead pays off only below about 0.6 false stops per branch in 500 hours, and the card below 0.2. We assumed 1, so on that count bare drives come out ahead. The exact marks are 0.632 and 0.221, for 24 joints with the cheap steps already done. Under other assumptions they run from 0.6 to 2.0 and from 0.2 to 0.7 for 24 to 48 joints. For a single joint both run from 1.1 to 1.9.

**A simple watcher fails that test on an arm.** A [simulated count](WATCHER.md) ([code](../../../independent/commercial/studies/watcher)) gave 24 false drops per 500 hours (18.6 to 30.5), and 4.5 (2.3 to 7.9) with a calmer rule. A [better design](GUARD.md) took no torque from 1,400 simulated arms. Those arms had older motors. On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](FALSESTOP.md). That neither proves nor rules out that it meets the mark, so this stays open. *Added on 2026-12-22.*

**That result rests on hardware nobody has built.** The reset lead is known only from drawings. The other route, a card that cuts a whole supply branch, is also a paper design. If you use only modules you can buy today, the first Revision E build has fewer runaways on 24 joints in 81% of trials.

**Most of Revision E's penalty comes from writing new motor firmware, not from custom hardware.** With established open firmware ported to the custom board, the gap to the bought drive with a card falls from 42% to 13% on 24 joints.

**Read these as comparisons, not predictions.** 45 of the 53 inputs are our judgment. This is not a safety rating.

## Terms

- **Runaway:** the joint moves more than 10 degrees on wrong torque.
- **Drop:** motor torque goes away and the joint's brake fails to hold the load.
- **Watcher:** a separate processor with its own sensor on the joint output.
- **False stop:** the watcher stops a healthy joint.
- **Gate:** the control terminal of a power transistor. A **veto** or **Safe Torque Off (STO)** holds all gates off.

## The comparison

**Estimate.** Expected events in 500 powered hours at likely inputs. Every option has a brake on each loaded joint and the same $95 stop button. A 24-joint robot has 16 loaded joints on 6 supply branches; a 48-joint robot has 32 on 12.

| Option | Runaways: 1 joint | 24 joints | 48 joints | Runaways + drops, 24 joints | Electronics, 24 joints |
|---|---:|---:|---:|---:|---:|
| Bought drive alone, or certified STO drive alone | 0.029 | 0.16 | 0.31 | 0.17 | $3,247 or $12,900 |
| Bought + watcher + **reset lead** | 0.010 | 0.037 | 0.067 | **0.11** | $4,731 + $3,000 prototypes |
| Bought + watcher + supply cut **card** | 0.010 | 0.037 | 0.066 | 0.21 | $4,430 + $6,000 prototypes |
| Bought + watcher + contactor, from modules | 0.020 | 0.10 | 0.19 | 0.27 | $5,100 |
| Certified STO drive + watcher | 0.009 | 0.036 | 0.064 | 0.10 | $13,400 |
| Revision E, first build, new firmware | 0.025 | 0.052 | 0.082 | 0.12 | $5,279 + $50,000 prototypes |
| Revision E board, ported open firmware | 0.014 | 0.042 | 0.071 | 0.11 | same |
| Revision E, once as proven as a sold drive | 0.010 | 0.037 | 0.066 | 0.10 | $5,279 |

Prices leave out labour, brakes and motors, and the certified rows leave out a voltage clamp. The ranges are wide: for one joint, 90% of trials fall between 0.003 and 0.075 runaways for the card, and 0.009 and 0.13 for the first Revision E build.

**A branch cut drops more loads.** One false stop unloads every joint on the branch, about 2.7 here. On runaways plus drops, Revision E's first build beats the card in 83% of 24-joint trials if its veto stops one joint. If it also stops whole branches, the card wins 74%.

**Some of this is built in.** A watcher can only reduce runaways here. A proven Revision E ties because we gave every watcher equal skill. STO gets no benefit because the model has no event it would help with. That says nothing about STO's real value, which is keeping a motor still while someone works on the robot.

## Do the cheap steps first

**A $60 stand with hard stops, low limits and a written test of every sign is the best buy with any drive.** At likely inputs it removes 40% of one-joint runaways. On 24 joints it removes about two thirds. After that: a clamp ($89), a brake where a load can fall ($350), and a stop button ($95).

**The drive's own encoder-fault settings add little, and nothing in current mode.** moteus checks those limits only when it controls position. On 24 joints with the stand and test done, they take runaways from 0.054 to 0.052. In current mode it stays at 0.058.

With these steps, and the settings on, in position mode, on every option:

| Runaways | Bare bought | Bought + reset lead | Revision E, first build | First build beats bare |
|---|---:|---:|---:|---:|
| 1 joint | 0.017 | 0.005 | 0.020 | 53% of trials |
| 24 joints | 0.052 | 0.012 | 0.027 | 81% |

On one joint, a carefully set up bare drive is about as good as a first custom build.

**A watcher must rarely cry wolf.** Count a drop and a runaway as equal harm. With the cheap steps done on 24 joints, the reset lead pays off only below about 0.6 false stops per branch in 500 hours, and the card only below 0.2. We assumed 1, so on that count bare drives come out ahead of every watched option, Revision E included. Run the watcher with motor power off until its false alarms are rarer than this.

## What dominates

| Share of runaways | Bought alone, 1 joint | Bought alone, 24 joints | Revision E first build, 1 joint |
|---|---:|---:|---:|
| Wrong setting | 29% | 85% | 7% |
| Operator command | 37% | 7% | 27% |
| Firmware bug | 31% | 6% | 52% |
| Hardware design flaw | 2% | 0.4% | 14% |

Published part failure rates explain under 1% of the trouble. TI's reports set electrical overstress to zero, so handling damage is not in them.

## Shorted transistors and frozen processors

**Our simulation** of the heavy example joint: 7 pole pairs, 8:1 gears, 37.8 V.

| Fault | What the joint does |
|---|---|
| One shorted transistor, all gates off, 12 rad/s | Brakes with 24 N·m. Still 26 N·m after the supply is cut |
| Two shorted across the battery | Swings up to 4.9 degrees and locks at about 400 A until a fuse or cut opens |
| Processor frozen, no load | Swings up to 2.5 degrees and settles |
| Processor frozen while holding 19.2 N·m, load then falls 20% | Moves under 1 degree |
| The same, load rises 15% | **Slips and falls 32 degrees in 0.3 s**, gear friction included |

- **No stop path removes the drag of a shorted transistor.** The robot must tolerate it.
- **A frozen drive is not safe under load.** The stuck current holds only what it held before. Gear friction adds about 11%. Beyond that the load falls. A frozen encoder, which is a different fault, also let a held load slip on two of three boards in the [emulator](../../../independent/commercial/emulator/README.md).

## How far the joint moves

**With gravity helping, no stop path keeps the heavy joint inside our 10 degrees.** Full wrong torque from rest, until the joint has stopped. **Our calculation.** We assume 10 ms to notice and a 30 N·m brake landing 20 ms after that. **The brake on our [stop board](STOPBOARD.md) needs 24 to 32 ms. The first column then becomes 13–17° for the reset lead, 14–18° for the veto, 20–32° for the card and 59–137° for the contactor.** The order stays the same. 10 ms is near the best case for a watcher alone, which needed 9 to 65 ms in [Protection](../PROTECTION.md). A drive that reports its own fault takes about 1 to 3 ms. Our first version left gravity out.

| Stop path | 17.28 N·m of gravity helping | Level joint |
|---|---:|---:|
| Reset lead, 0.04 ms | 11° | 2.6° |
| Gate veto, 1 ms (assumed) | 12° | 2.8° |
| Certified drive, 6.3 ms | 16° | 4.3° |
| Supply cut card, 8 ms | 17–22° | 4.8–5.9° |
| Contactor, 42 ms | 53–116° | 15–33° |

- The higher figures apply when the brake is fed from the supply being cut.
- **Revision E's veto saves 6–11 degrees over the card with gravity helping**, 2–3 on a level joint, and nothing over the reset lead.
- **A joint already lowering moves much further.** From 4 rad/s downward, the reset lead takes 39° and the card 50°. Losing torque alone takes 19°.
- **A supply cut may not work at all while lowering.** A joint lowering its load keeps the gate driver awake from about 3.6 to 4.9 rad/s, depending on the driver chip. The card and contactor figures do not apply then. A joint only coasting does the same above about 7.3 rad/s. A veto or reset avoids the problem.
- The tree does not count this. It gives every watcher the same chance to act in time, so it is too kind to all of them on a loaded joint, and kindest to the slow supply cuts.

## What would change the answer

- **The reset lead failing a bench test.** The first Revision E build catches up on runaways if the lead is dead more than 14% of the times it is needed. We assumed 2.4% after start-up tests.
- **Better first builds.** Revision E comes within 10% of the card with 8 times fewer bugs and flaws on one joint, 4 times on 24 joints and 2.4 times on 48. Fixing bugs alone is not enough on one joint, but is on 24 (13 times fewer) and 48 (4 times).
- **Worse wiring.** Raising wiring, handling and freeze rates 136 times gives the 6–20 hours between failures published for field robots, but implies more than one wiring failure per joint. The reset lead and card still have fewer runaways than Revision E's first build. This is a sensitivity case, not a check against field data.

**Does this require custom hardware?** Not a custom motor drive. It requires a small watcher board with reset leads, a clamp, a backup contactor, and brakes.

## What review changed

An independent reviewer raised eleven objections. We checked each against the code and sources.

| Objection | Result |
|---|---|
| Frozen processor called harmless | Valid. Loaded cases added, and a slip now counts as a runaway |
| A branch cut unloads several joints | Valid. Drops recounted |
| Headline hid that the card is custom and modules lose | Valid. Said first. The card now has its own flaws |
| Penalty is firmware, not hardware | Valid. Ported-firmware row added with an allowance for porting bugs |
| STO comparison only measured a button | Valid. Same button for all; the STO value figure is gone |
| Movement ignored coasting | Valid. Table replaced, rotor inertia included |
| "8 times" applied to one joint only | Valid. All sizes given |
| Half the counted code is computer tools | Valid. 1,609 lines of C counted; low end now 1,600. The likely 7,000 is a guess |
| "Wiring is the top cause" followed from our choice | Valid. Withdrawn |
| 93% compared unequal set-ups | Valid. 81% with equal steps on 24 joints |
| Reset lead missing | Valid. Added |

**Corrected 2026-12-22 04:36 UTC:** gravity added to the movement table, 6.3 ms instead of 4.8 ms for the certified drive we priced, and $283 instead of $217 for the watcher board and its leads. No chance or ranking in this report changed. **Corrected 2026-12-23:** single-joint marks and the slower brake added.

We accepted two points only in part. The reviewer's ported-firmware figure assumed no porting bugs; ours assumes 1,000 changed lines. The 7.3 rad/s warning shows that the gates stay alive, not that the joint keeps accelerating.

## What this does not show

- That any stop path works. Nothing was built or measured.
- Faults while lowering a load. The table above only bounds them. [Protection](../PROTECTION.md) simulates them, and there the brake decides the distance.
- Injury. A drop and a runaway count the same, which may be wrong for your robot.
- True rates for builder errors, watcher skill, false stops or brake failures. These are our guesses, and brake failures are assumed independent.
- Shorted-winding torque with magnetic saturation, heating or a fuse. Ours is an overestimate. The frozen case leaves out gear play and a changing load angle.
- Failure data for the real drive chips. Similar TI parts stand in. MIL-HDBK-217F, MIL-HDBK-338B and FMD-91 refused automated reading, and FIDES was not used. Several human-error and defect figures are second hand; [sources.tsv](../../../independent/commercial/studies/faulttree/sources.tsv) marks them.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -B studies/faulttree/bridge.py
bin/light python3 -B studies/faulttree/tree.py
bin/light python3 -B -m unittest tests.test_faulttree
```

Inputs with ranges and sources are in [params.py](../../../independent/commercial/studies/faulttree/params.py). Results are in [results.json](../../../independent/commercial/studies/faulttree/results.json), [bridge.json](../../../independent/commercial/studies/faulttree/bridge.json) and [fmea.csv](../../../independent/commercial/studies/faulttree/fmea.csv). Project inputs come from `e77d0b5`; prices from the first-round architecture study and [MINCUSTOM.md](MINCUSTOM.md).
