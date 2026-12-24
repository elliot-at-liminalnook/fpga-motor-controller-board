# Identify: what stands after three second opinions

**Six changes stand, all to the bench plan, the kit, the replay rules or our texts. None changes what to buy.** The gentle sweep, the clamped push and the 1 N·m limit fell.

Counted 2026-12-23; a change needs two of three votes. Nothing was measured: figures are hand sums or simulation. Details: [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md).

**Words.** *Kt:* torque per ampere. *Kit:* the program in `studies/benchday/`. *Replay:* feeding recorded orders to the simulator and comparing answers.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Changes that stand

| # | Final wording | Votes | Evidence | Affects |
|---:|---|---:|---|---|
| 1 | **Save every order, its send time, the drive settings and temperatures.** Read the clock in `play`, just before each send. | 3 | 16 columns, no order. After a limit trips, the orders sent are not those in `steps.py` | `hardware.py`, `kit.py` |
| 2 | **Settle the Kt clash before the next prediction is locked.** A miss means "Kt differs from the label". Use the measured Kt only if the weighed-arm checks pass and the stop still fits the current limit. A clear fall since the same motor's earlier reading suggests damaged magnets. | 3 (earlier reading: 2) | Kit passes −7.5% to +2.5% around the label; the prediction draws ±10% | `marks.json`, `judge.py`, next prediction |
| 3 | **Fit on one day, score on another.** Start by repeating the strokes in a second folder. Note temperatures. | 3 | Walking robot: 7 of 36 joints failed with numbers from another day | `BENCHDAY.md` |
| 4 | **Read order delay from kit step 1,** the current pushes against the closed brake. Silence and brake tests stay before any raised arm. | 2 | 3 ms late makes the rotor read 38% heavy, only in fits from replayed orders | `BENCHDAY.md`; needs change 1 |
| 5 | **Trial rule: "changed" is outside 3 times the joint's own spread, twice, after at least five repeats.** | 2 | 2.776 × √1.2 = 3.0 for five repeats | Future replay command |
| 6 | **Correct two texts.** The "three MD-300 units" are three outputs of one module. `compare.py` runs the scenario, not recorded orders. | 2 | Module README; `compare.py`, `predict` | `EVIDENCE-MECHANICS.md` 126, `openstack/SPEC.md` 340, next prediction |

**Note for later (two votes):** do not trust single numbers from a whole-robot fit. The report quotes its source's worst row. Bare motor first was [already decided](../reality/SECOND.md).

## Clashes settled in our own files

- **Where does the send time go?** Not inside `Recorder.send`: an extra clock line there makes `Replay.send` raise `Differs` (`live.py`). A clock read in `play` replays in order.
- **Does the kit already check Kt with the weighed arm?** Yes (`judge.py`, mark `drive`). That confirms the number, not the cause.
- **Whom does the Kt mark accuse?** At the typical ±1.7% error, a cool motor over 6% *stronger* than its label gets STOP and "weak magnets".
- **Does the arm swing at 1.56 or 0.79 Hz?** Each fits its own arm: 0.18 kg·m² in the model, about 0.70 with the load at the hand. Calculate it for the arm built.

## Changes that fell

- **Gentle sweep:** one vote. It fills no known gap, and the slow strokes raise the arm anyway. The quick strokes stay.
- **Clamped push to find play:** no votes. The kit has an encoder on each side of the gear. One reviewer keeps it as an optional stiffness check.
- **"Good enough" is 1 N·m RMS:** one vote. No source sets it, and the report expects to miss it.
- **Delay as a separate first step:** replaced by change 4.

## Undecided

| Question | What would settle it |
|---|---|
| Lowest Kt for lifting. One reviewer proposes 0.073 N·m/A | The stop sum, redone for the arm built |
| How many ordinary motors miss the Kt mark? Half at an even ±10%, perhaps 10 to 25% otherwise | Kt of several equal motors |
| Does a sweep show a fault the strokes miss? | Card D, blind, load at the hand |
| Would replay notice a planted fault? | Card B, before relying on replay |
| Our real order delay | First recording with send times; good to about 1 ms |

**Not reopened here:** the outside papers. Their figures rest on the reviewers' reading.

**Order of work:** change 1 before the first bench day, because lost data cannot be recovered. Change 2 before the next prediction. The rest can wait.
