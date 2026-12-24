# Compared: pack short-circuit current, blind value against ours

**The 840 A on our pages is plausible but too low to call typical. Use about 1.25 kA, range 0.6 to 2.5 kA, for a small high-power pack.**
**Keep 7.6 kA for sizing.** The robot's own voltage budget asks for a pack that stiff, so it is not an exaggeration.
No part choice changes today. The blind page's 5 kA fuse minimum is too low for the whole robot.

Every pack current here is an estimate. No pack has been chosen or measured, and no code was run for this page.

## The two values

*Prospective current* is what would flow if the fuse were a plain wire.
All rows are for a full pack, 9 cells, 37.8 V.

| | Resistance, battery and wiring | Prospective current |
|---|---|---|
| **Blind, best value** | 30 mΩ (back-calculated: 37.8 / 1,250) | **1,250 A** |
| Blind, likely range | 63 to 15 mΩ | 600 to 2,500 A |
| Blind, extreme | 9.4 mΩ | 4,000 A |
| **Ours, headline** ([SHORT](../../topics/SHORT.md), [REGEN](../../topics/REGEN.md)) | 45 mΩ | **840 A** |
| Ours, sizing case (SHORT) | 5 mΩ | 7,560 A |
| Ours, [WATCHER](../../topics/WATCHER.md) line 185 | 45 mΩ, but from 42 V | 930 A |
| Ours, joint model, short at a drive | 20 + 10 = 30 mΩ | 1,260 A |
| Ours, joint model, dead short on the branch | 20 mΩ | 1,890 A |

- [PACKAGE](../../topics/PACKAGE.md) gives no pack resistance and no short-circuit current. Our value is in SHORT.
- The 45 mΩ is marked "ESTIMATE" in `independent/commercial/studies/short/branch.py` line 11, which also tries 5, 10 and 20 mΩ.
- The 30 mΩ is marked "[est]" in `independent/commercial/joint/outside/data.py`. `outside/supply.py` line 26 holds the 20 and 10 mΩ.
- The two joint-model currents are my division. The model opens its branch switch at 140 to 180 A, so it does not reach them.

## Do they agree?

- **Headline: partly.** 840 A is inside the blind range, at 840 / 1,250 = 67% of its best value.
- **Joint model: yes.** Its 30 mΩ gives 1,260 A. This is a coincidence of two estimates, not a confirmation.
- **Sizing case: no.** 7.6 kA is 1.9 times the blind extreme. The two answer different questions, as shown below.
- **Our own pages disagree with each other.** They use 45 mΩ, 30 mΩ and 42 V for the same battery.

## Which is better supported

**For a small pack, the blind value.** It starts from cell data sheets. Our 45 mΩ has no source.
I checked one of its inputs in the stored Molicel P42A sheet, p. 1: 10 mΩ at 1 kHz and 16 mΩ for 10 A over 1 s.
Two of those cells side by side already give 37.8 / (9 × 10 / 2 mΩ) = 840 A at 1 kHz resistance, before wiring.

The blind value has limits too:
- Its 10 Ah pack size is not a choice this project has made.
- Its 3 mΩ of wiring is assumed.
- Its best value is an average of four different packs, not a prediction for one.

**For the whole robot, our 7.6 kA.** The blind page could not see the voltage budget.
The [battery report](../battery/REPORT.md), finding 1, allows about 20 mΩ for two heavy joints peaking together at 15:1, and 5 mΩ for eight.
- 37.8 V / 20 mΩ = 1,890 A.
- 37.8 V / 5 mΩ = 7,560 A.

A pack that meets the budget must therefore be able to deliver at least that much into a short.
The first instant can be higher, because 1 kHz resistance is lower than the DC resistance used in the budget.
Example: 8 strings of P42A are 144 / 8 = 18 mΩ DC, but 90 / 8 = 11.25 mΩ at 1 kHz. That is 2,100 A against 3,360 A at the cells.
Confidence: high for the arithmetic, medium for the budget, which comes from our simulation.

## What a change would move

| Item | At 840 A | At 1,250 A | At 7,560 A | Change? |
|---|---|---|---|---|
| JJN fuse, breaks 20 kA DC at 160 V (15 to 600 A sizes) | fine | fine | fine | No. It needs only more than 37.8 / 20,000 = 1.9 mΩ |
| JJN-60 melting time | 2.3 ms | 1.0 ms | 0.03 ms | No. Faster is better here |
| Bel 0ACH fuse, breaks 1,000 A | passes | fails | fails | No. SHORT already rejects it |
| GV24 contactor, breaks 3,000 A | fine | fine | **too much** | No new limit. It still needs more than 12.6 mΩ |
| Branch switch peak, 0.1 µH of wire | 697 A | not run | 698 A | No. The input capacitors and wire set it |

- Melting times are 1,600 A²s / current², from our reading of the JJN curve (400 A for 10 ms). Below 10 ms that is an extrapolation.
- The JJN ratings were checked in the stored Eaton sheet 1025, p. 1.
- The 3,000 A was checked in the stored Sensata sheet, p. 1: one break at 400 V. The sheet also gives 4,000 A as its 20 ms short-circuit limit, so 7,560 A needs a fast fuse in front.
- Switch peaks are our simulation, from `studies/short/branch.json`, heavy branch.
- **The joint model needs no change** for this question. Its 30 mΩ already matches.

## Suggested edits, for whoever owns the pages

1. SHORT line 109: say "about 1.25 kA for a small high-power pack, 0.6 to 2.5 kA; 7.6 kA for the stiff pack that eight heavy joints need". Say that 840 A came from a guess.
2. REGEN line 11: the same two numbers.
3. WATCHER line 185: drop 930 A. It uses 42 V, and nine full cells are 37.8 V.
4. Use one battery resistance everywhere: 30 mΩ as the nominal estimate for one heavy joint, with the voltage budget beside it.
5. Do not copy the blind page's "at least 5 kA" for a fuse. It covers a small pack only. Keep 20 kA.

**What would settle it:** a chosen pack with a stated or measured resistance. The blind page's experiment card covers this (hardware, high priority once a pack is chosen).
