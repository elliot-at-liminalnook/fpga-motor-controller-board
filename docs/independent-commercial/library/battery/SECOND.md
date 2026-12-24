# Battery: what survives three second reviews

**Six changes stand. None sizes a pack or a main fuse.**

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built or measured. Project numbers are simulation or estimates.

Votes: upheld / upheld with correction / not upheld.

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | At 15:1 on the bad day, two heavy joints leave 19 to 20 mΩ for battery **and** wire; eight leave about 5. State pack resistance, wire resistance and lowest resting voltage together. | 0/3/0 | 1.55 V / 77.9 A = 19.9 mΩ | `topics/LATEST.md:112` |
| 1 | Buy no pack yet. Start from stored battery peaks, then log heating (RMS) current and a harder motion. | 1/2/0 | `robotpack/results/`: at most 41.6 A drawn, 8.5 A returned | `topics/ROBOTPACK.md` |
| 2 | Battery, main fuse, contactor, branch fuses. Leave the fuse size blank. | 3/0/0 | Mersen guide pp. 12, 13 | `topics/STOPBOARD.md:34` |
| 3 | Rate each 1.0 Ω clamp resistor for about 165 J in 0.2 s, 1.8 kW peak. TE HSC100 is first candidate, unproven. | 1/2/0 | 154 J stored at 14:1, plus 6 to 8%. TE graph: about 360 J | `topics/PACKAGE.md:26` |
| 8 | Write "sealed **lead-acid**, not lithium", in the programs too. | 3/0/0 | Accident report: a lithium replacement for a lead-acid battery burned | `MEASURE.md:75`, `:127`; `topics/FIRSTJOINT.md:7`, `:188`, `:243`; `firstjoint/record.py:21`, `noise.py` |
| 9 | On smoke, leave. Do not walk the robot out. Put this in the pack buying and charging rules too. | 2/1/0 | About 10 s in the worst tests | `topics/ROBOTSTOP.md` |

`record.py` accepts one exact sentence, printed at `FIRSTJOINT.md:243`. Change both together.

## Text corrections, nothing to build

- **Finding 4** (0/2/1): clamp margin at 15:1 is 14%, not 23%. `topics/PACKAGE.md`.
- **Finding 5** (1/2/0): "battery refuses charge" is normal. The robot computer, not the stop logic, reads cell voltage and temperature and limits work. Ask for this reporting when buying. `topics/REGEN.md`.
- **Finding 7** (0/2/1): a thermal cut-out is no protection for a stuck clamp. The 20 ms check, branch switch and contactor are. `ARCHITECTURE.md:155`.
- **Finding 10** (0/2/1): the regeneration limit stays off, as already set. The reason is wrong: it adds heating current, about 130 W cold at 60 A, and leaves the braking request alone. `topics/PACKAGE.md:139`.
- **Finding 6** (2/0/1): both charging arrangements stay open. No new work; the clamp start test exists.

## Changes that fell

- **"Two joints need 8 strings; four fail."** Eight strings are 18 mΩ, leaving 1 to 2 mΩ for wiring. With an empty limit near 3.1 V a cell, four strings pass.
- **JJN-200** (0/0/3). It was sized from 358 A, a sum of all peaks. Behind a small pack it may not melt.
- **Battery signals into the stop logic.** Two reviewers moved them out. The clamp is already sized with the battery absent, and extra trips cause false stops.
- **0.82 Ω and an urgent 15:1 rerun.** `supply.json` holds 1,593 W a branch at 1.0 Ω: 42.3 V. We expect 1,465 W at 15:1. A stuck 0.82 Ω clamp burns more.

## Settled at the source

- **Battery current is stored,** but only its lowest and highest values. Stored RMS figures are motor current.
- **TE does give a pulse length.** Sheet 1773035 Rev F2 (09/26) titles both pulse graphs "PULSE LENGTH 200MS".

## Undecided

| Question | What settles it |
|---|---|
| Does a stuck clamp overheat in 0.25 or 1.75 s? TE's graphs disagree. The 20 ms check beats both | Ask TE: pulse shape, start temperature, pulse count |
| Is 165 J enough? One reviewer cites a hard landing with 196 J over four clamps | Rerun with one low threshold |
| Strings and empty limit | Logged current; pack resistance cold and nearly empty |
| Main fuse size | Pack, cable, RMS current, then melting **and** clearing curves |
| Does the stuck-clamp check work on an empty battery? 23.6 A against a 20 A limit | Light study of current-report error |
