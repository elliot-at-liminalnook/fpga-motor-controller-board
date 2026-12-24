# Vote count: one drive shorts the battery

*2026-12-23. Counts [review](shorted-drive-REVIEW.md) (V1), [vote 2](shorted-drive-VOTE2.md) (V2) and reviewer 3 (V3, voted before reading them) on [shorted-drive.md](shorted-drive.md). Reading and hand sums. Wire and short resistances are guesses.*

**Keep the branch fuse and switch. Buy no joint fuses or joint switches yet. Work out the cable, then test ride-through firmware.**

## Stands

| Final wording | Votes | Evidence | File |
|---|---|---|---|
| 1. No fast switch per joint yet | 3 of 3 | Our switch breaks its driver's 60 V/µs limit (our simulation) | STOPBOARD |
| 2. Add a joint fuse only where a tap is too thin for the branch fuse, or the fast branch trip is dropped | V2, V3; V1 backed the broader form | Switch opens in 1.6 µs; JJN-30 melts in about 0.5 ms | SHORT, STOPBOARD |
| 3. A joint fuse does not replace the branch trip for a frozen drive | V2, V3 | At 160 A a JJN-30 needs about 46 ms (curve estimate); the brake takes 24–32 ms | WHOLELEG 217 |
| 4. Slowing the branch switch is not shown to be safe | V1, V2 | 278 A per transistor for 0.5 ms; the 400 A rating ends at 100 µs | WHOLELEG 217 |
| 5. Check real wiring: the bad drive's path needs 0.36 times the shared resistance (full battery), 0.68 (empty) | 3 of 3 | 10 ÷ 27.8; 10 ÷ 14.8 | SHORT |
| 6. An x1's gate driver trips at 6.1–6.8 V, before the firmware's 4 V limit | 3 of 3 | TI SLVSDY6A; moteus code | switch/failures 5 |
| 7. Test ride-through firmware in the emulator. Resume only if the chip's fault bits show low supply and no overcurrent | Test 3 of 3; fault bits V2, V3 | Low supply clears itself; overcurrent stays latched | ROBOTSTOP |
| 8. Still joints hardly notice; fast joints may lose current control. Ampere figures: low confidence | V1, V2 | 12 rad/s generates 10.0 V; 9.0 V is available | shorted-drive, card 2 |
| 9. The kick may pass 47.8 V, perhaps 54 V | V1, V2 | 47 V with 1 µH, about 60 V with 2 µH, one neighbour | shorted-drive sum 5 |
| 10. Do not cite the saved blade-fuse file | 3 of 3 | It is an "Access Denied" page | datasheet library |

V3 also wants row 7 limited in time and number of tries.

**A factual correction, not a vote.** V2 found that the x1's "51 V" diode does not lower the kick. V3 then checked the Vishay sheet: SMBJ51D starts to conduct at 57.6 to 61.8 V. The page and V1 should drop it.

## Fell

**"Put a fuse at each heavy joint", as a general instruction** (V2, V3 against). Behind today's fast switch it acts only if that switch has failed. The branch fuse already covers that. A blown joint fuse also cuts a braking joint off from its clamp.

## Undecided

| Question | Votes | What settles it |
|---|---|---|
| Scale output by the 1 ms supply reading? | V1 test, V2 no, V3 undecided | Card 2, also with the unfiltered reading. V2: after 0.5 ms at 15.6 V it still reads 29.1 V |
| Resume by itself after an overvoltage reading? | V1 handle it, V3 not yet | Kick height from card 1 |
| Diode across a joint fuse? | V1 sound, V2 unchecked, V3 no: a shorted diode bypasses the fuse | Only matters if joint fuses are used |
| Is JJN-30 the right part? | Ratings agreed, fit open | Joint's heating-average current; Eaton's ratio table |
| Reject 80 V blade fuses? | V1 likely, V2 no vote | Maker's sheet |

**Next:** card 1 (dip map, light), then card 2 (emulator, heavy).
