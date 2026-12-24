# Open robots, drives and licences: what survived the second review

**Six changes stand, all reworded. Buying moteus stands. Most important: 2.1 m is only a person's walk during the stop, so it adds to today's distance rule.**

Counted 2026-12-23: reviews [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md) of the [report](REPORT.md). A change needs two votes. Desk work. "Checked": I opened it.

**Limp:** no torque. **Pin:** our saved moteus source, commit `dfd74db`.

## Changes that stand

**1. Timer break: one warning line (2 of 3, finding 2).**
- Add: Do not use a timer break as the stop. It shorts the motor windings, and a short does not hold a load.
- FORK.md's circuit leaves the joint limp: close the brake too.
- *Evidence:* two reviewers read the same truth table for the n1's DRV8353. Checked: no main page proposes a timer break.
- *Affects:* `topics/FORK.md`.

**2. Firmware (3 of 3, finding 3).**
- Load nothing older than 1.2.1, and record the git hash. Joints with our patches need the pin.
- 1.2.1 still has the current step near zero.
- *Evidence:* checked: three pages still say "1.1 or newer". [Field](../field/SECOND.md) made the same rule.
- *Affects:* `EVIDENCE-DRIVES.md:57`, `ARCHITECTURE.md:212`, `topics/PACKAGE.md:24`, `topics/FIRSTJOINT.md`.

**3. Leg brakes: a test order, not a shopping list (2 of 3, finding 5).**
- Test knee and hip roll first. Every loaded joint keeps its brake.
- Count on a locked joint only with a walking program trained for it.
- *Evidence:* checked, [TOLEBI](https://arxiv.org/html/2602.05596v1) Table II. Untrained, a locked knee survived 15% and a locked hip roll 0%. Trained: 81% and 80%.
- *Clash settled:* reviewer 3 feared builders would skip other brakes. Checked, `dropconfirm.json` (our simulation, 48 trials each). Still up when limp: knee 0, hip roll 0, hip pitch 4, ankle pitch 14. This supports the order and the fear.
- *Affects:* `RECOMMENDATION.md:71` (keep it), `topics/ROBOTSTOP.md`.

**4. Distance (3 of 3, finding 6).**
- Keep "a body height plus an arm's length" for people standing still.
- For people who may approach, add (1.6 m/s + robot speed) × stop time, plus a sensor allowance.
- With another robot's 1.3 s, walking is 2.1 m. Our time is unknown. An estimate, not a safe distance.
- *Evidence:* two reviewers name missing terms. Checked: no main page uses 1.76 m.
- *Affects:* `topics/ROBOTSTOP.md:226`.

**5. Archive (3 of 3, finding 9).**
- Save the 1.2.1 program and bootloader with checksums. Copy the vendor folder to a second disk. Keep both private (owner's yes needed for the download).
- *Evidence:* checked: the pin is saved outside Git, without release 1.2.1.
- *Affects:* `topics/PATCHREVIEW.md`.

**6. Licence records (3 of 3, findings 10 and 11).**
- Do not hand out `libvesc*.so`. ODrive is MIT except nine ST files. Add ST's notice to the moteus row.
- Before a public board fork, replace the four SnapEDA connector drawings with KiCad's, checked against data sheets, or ask SnapEDA. Publish one board version.
- *Evidence:* checked: `NOTICE.md:14` allows handing out that library; `build.sh` compiles eight ST files; KiCad has footprints named for all four connectors. Legal effect: not judged.
- *Affects:* `independent/commercial/NOTICE.md`, `OPEN-HARDWARE.md:59`, `topics/FORK.md`.

**Cards (2 of 3 each)**
- **D, open each wire:** stands. Unloaded, it shows timing, not holding.
- **C, brakes in a fall:** test only, limp separate from powered damping. Merge with the [fall area](../fall/SECOND.md).

**Text repair (2 of 3):** `MARKET.md:89`: SOLO Pico has a torque-off input, "maker says hardware; not shown".

## Changes that fell

| Item | Why |
|---|---|
| Card A, clocks, high priority | One vote, for a smaller test. The stop board already passed in emulation |
| Card B, fail-safe reset lead | One vote. Checked: `STOPBOARD.md:204` and `decide.h:82` already cover a broken lead. `RESETSTOP.md:128` is out of date |
| Finding 12, harness and heat tests | One vote. No failure rates |
| Findings 1, 4, 7, 8 | Nothing new to build |

## Undecided

| Question | What settles it |
|---|---|
| How long does our robot take to stand still? | Saved stepping runs |
| Do three other counters survive overflow? | Light test |
| Is an open ground in the reset lead seen? | Card D |
