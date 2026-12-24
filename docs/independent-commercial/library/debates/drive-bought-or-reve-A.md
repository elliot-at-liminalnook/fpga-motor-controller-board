# The case for bought moteus drives with our additions, against Revision E

**Buy the open drive.** It exists, and with equal help it matched Revision E in 590 of 640 simulated faults. Revision E's real advantage is second sensors, which probably do not need a custom power board.

This page argues one side on purpose. Written 2026-12-23 from project pages and two of the maker's web pages. Project numbers are simulation or estimates. We have tested neither drive on hardware.

**Terms.** *Stop boards:* our designs that close the brake, reset the drive and cut the supply. *Monitor:* Revision E's second chip, which checks the drive against extra sensors. *Bad run:* the arm was not stopped, strayed unnoticed, or moved over 25 mm further than in a planned stop.

## The argument

**1. The drive does not decide whether the arm falls.**
- Value: without stop boards, 67 of 88 runs were bad with moteus and 68 of 88 with Revision E.
- Source: [same joint](../../topics/REVEINJOINT.md).
- Type: our simulation. Confidence: medium. Only 4 machines, but letting go never holds an arm up.
- Affects: RECOMMENDATION.md.

**2. With equal outside help, Revision E's control loop shows no gain.**
- Value: better in 16 runs, tied in 590, worse in 34.
- Source: same page.
- Type: our simulation. Confidence: medium. With 8 machines, 34 against 16 could be luck.
- Affects: WHERE-CUSTOM.md.

**3. Its monitor is not usable yet.**
- Value: it stopped 7 of 14 healthy machines, against 1 of 14 with moteus. With the right winding resistance it stayed quiet on all 7.
- With noisier readings it stopped 5 of 7, against 0 of 7.
- Source: same page.
- Type: our simulation. Confidence: medium. It looks repairable, but no repair is tested.
- Affects: `docs/rev-e/MONITOR.md`.

**4. Buying reaches real measurements with about a tenth of the work.**
- Value: about $430 and 100 hours to the first hardware result, against $3,200 and 1,000 hours.
- A tested two-joint arm takes 33 months (24 to 53) against 70 (52 to 95), at 15 hours a week. Both include stop boards.
- Source: [schedule](../../topics/SCHEDULE.md).
- Type: estimate. Confidence: medium for the order, low for the months.
- Affects: RECOMMENDATION.md.

**5. Revision E is far from hardware.**
- Value: it has no schematic, and all ten of its own hardware gates are open. A stopped monitor clock leaves permission on.
- Source: [electronics](../evboard/REPORT.md); [gates](../../../rev-e/VERIFICATION.md); [logic](../evlogic/REPORT.md), finding 1.
- Type: code and document reading. Confidence: high; three project pages agree.
- Affects: `docs/rev-e/MONITOR.md`.

**6. A sold board has other users who find its faults.**
- Value: the maker drove the n1's transistors too hard, published it, fixed it and emailed recent buyers about [refunds or replacements](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/). Release 1.2.1 fixed [cut-off replies](https://github.com/mjbots/moteus/releases).
- Type: maker's statement. Confidence: high. It also shows that bought boards have serious faults.
- Affects: EVIDENCE-DRIVES.md.

**7. Being wrong costs little.**
- Value: if custom proves necessary, 24 joints finish about 6 months later. If not, about 55 months sooner.
- Source: [schedule](../../topics/SCHEDULE.md).
- Type: estimate. Confidence: low for the numbers.
- Affects: RECOMMENDATION.md.

## The two worst facts for my side

**1. moteus misses its own bad current readings.** With both drives at their best, bad runs over all 640 were 66 for moteus and 20 for Revision E. For current sensor faults they were 26 of 40 against 0 of 40. Our firmware rules cannot see a dead sensor. Second sensors and a small checking chip beside the moteus might, but **nobody here has simulated that** ([same joint](../../topics/REVEINJOINT.md)).

**2. The moteus we argue for does not exist yet either.** It has no connector made for stopping it, so we would hold its reset pin through the debug connector, untested. Our firmware additions have never run on a real drive, and [none is cleared for a loaded joint](../../topics/PATCHREVIEW.md). A later review asks for [eight more changes](../patches/SECOND.md).

## Answers to the best objections

- **"Revision E has a stop input."** It saves about 40% of one stop board. The brake, second angle sensor and watcher remain ([where custom helps](../../WHERE-CUSTOM.md)).
- **"The price is the same."** I do not argue from price. Revision E's team estimates $269 a drive against $197 for an x1 with fan. With a full outside companion, they put the x1 joint higher: $1,365 against $1,204 installed ([price](../../../rev-e/PRICE.md)).
- **"moteus needs one scarce processor."** True: 52 weeks on 2026-12-21 ([supply](../../topics/SUPPLY.md)). Buy spare drives early.

## What would change my mind

- Holding the reset pin fails to stop a frozen drive on a bare board.
- The experiment below fails.
- Your hours are free. Then our what-if study favours bought drives in 59% of draws and Revision E in 21%, not 94% and 1%. These are shares of our guesses, not odds ([recommendation](../../RECOMMENDATION.md)).

## Experiment card

- **Question:** does a moteus with second sensors and a small checking chip match Revision E?
- **Why:** it tests the main reason left for a custom drive.
- **Method:** put the monitor's rules, corrected for winding temperature, beside the simulated moteus. Same faults, fresh machines, healthy work.
- **Expected by hand:** current sensor faults fall from 26 bad runs of 40 to about 2, Revision E's count without its cutoff circuit.
- **Would change our minds:** over 10 of 40 still bad, or more healthy machines stopped than today.
- **Load, priority:** heavy; high.
