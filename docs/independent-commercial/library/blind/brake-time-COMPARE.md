# Compared: how fast the brake closes, blind value against ours

Written 2026-12-23. Reading and hand sums only. Nothing was built, simulated for this page, or measured.

**The two agree once they describe the same circuit. Keep 24 to 32 ms as the expected range for our brake, but stop treating 32 ms as a limit.**

- **The headline 20 ms (blind) and 24 to 32 ms (ours) are not rivals.** The blind value is a catalogue mean for a fast switch-off circuit. Ours adds the delay of our own 68 V clamp, and 20 % at the slow end.
- **Ours is better supported for our joint.** It uses the data of the brake we chose. The blind page used other brakes.
- **The blind page is right about the uncertainty.** Two 4 N.m brakes from one maker differ by 20 ms, so torque does not fix the time.
- **Change the label, add a stress case.** Test 45 ms as well. The 45 ms reset timer has almost no margin left.

"Ours" means [STOPBOARD](../../topics/STOPBOARD.md) and the joint model. "Blind" means [brake-time](brake-time.md). It was not fully blind: its task text quoted our 24 to 32 ms.

## Terms

- **t11:** from switch-off until the torque reaches 10 %.
- **t1 (grip time):** from switch-off until the torque reaches 90 %. mayr defines both this way for our brake (B.8981.EN, 2022 issue, p. 3). The blind page says "full rated torque", which is slightly too strong for a mayr brake.
- **Clamp:** a part that limits the coil voltage at switch-off. A higher limit makes the current die faster.

## They are different brakes

| | Blind | Ours |
|---|---|---|
| Brake | mayr ROBA-**stop-M** size 4, 4 N.m | mayr ROBA-**servostop** 8981 size 80, 4 N.m |
| Coil while open | nominal voltage. 24 V assumed in its sum | opened at 24 V, held at 8 V |
| Catalogue t11 / t1, fast circuit | 12 / 18 ms | 15 / 20 ms |
| Catalogue t11 / t1, slow circuit | 130 / 160 ms | 60 / 90 ms |
| Source | B.8.1.EN p. 14 | B.8981.EN p. 18 |

- The blind page's "largest trap" is a size 8 brake with weak springs. **It does not apply to us.** Size 80 is rated 4 N.m as standard (B.8981.EN p. 15).
- Both tables are maker's specifications, and both give means. Confidence: high that they are printed, medium that one brake meets them.

## Both values side by side

| Circuit | Blind | Ours | Agree? |
|---|---:|---:|---|
| Fast, as the maker tests | 20 ms, likely 18 to 35 | 20 ms, maker's figure for size 80 | Yes |
| **68 V clamp, mean** | **22 to 28 ms** (sum below) | **24.3 to 26.5 ms** | **Yes** |
| 68 V clamp, slow end with +20 % | 27 to 33 ms | 31.9 ms | Yes |
| Low clamp | 34 to 43 ms at 33 V, mean | 28 to 38 ms at 36 V, slow end with +20 % | Partly. Ours is faster |
| Diode | 200 ms, likely 100 to 300 | 90 to 108 ms | **No**, see below |

**The blind model at our 68 V, by hand.** It did not include this case, so we added it with its own numbers for size 4 at 24 V.

- k = 68 / 24 = 2.83.
- Release at 12.5 % of the current: 62.5 ms x ln(3.83 / 2.96) = 16 ms. Plus 6 ms torque rise = **22 ms**.
- Release at 30 %: 108 ms x ln(3.83 / 3.13) = 22 ms. Plus 6 ms = **28 ms**.

**Our value, by hand.** The mean is 20 ms plus 4.3 to 6.5 ms for the clamp. The slow end is 1.2 x (20 + 6.54) = 31.9 ms. The fast end is 20 + 4.28 = 24.3 ms, with nothing taken off.

Evidence type for both: estimate. The agreement is weak support, because both are simple coil models fed by tables from one maker.

## Which is better supported

**Ours, for the brake we chose.**

- It starts from the right data sheet, coil resistance and holding voltage.
- mayr says other voltage limiters make t11 and t1 longer than the table (B.8981.EN, 2023 issue, p. 18). Adding time for our clamp is therefore right in direction.
- The blind model does not carry over to size 80. It treats all of t11 as coil current dying. With Lenze's 3 V release level, size 80 would need a test clamp of only about 18 V:
  - time constant = 60 ms / ln(8.8 / 3.8) = 71 ms;
  - (8 + V) / (3 + V) = e^(15/71) = 1.23, so V is about 18 V.
  - Our 68 V clamp would then be *faster* than the catalogue. That does not fit mayr's warning. A fixed delay in the iron and moving plate is more likely, and our model keeps one.

**The blind page is better on two points.**

- It shows the spread between brakes: 28 and 48 ms for two Kendrion INTORQ brakes at 4 N.m.
- It calls its figures means, not guaranteed maximums. STOPBOARD's limits table calls 31.9 ms the "slow end", which reads like a limit.

## The diode case is the real disagreement

- For size 80, mayr's table gives 90 ms with AC-side switching. We used that as the diode time.
- The text of the same manual says a diode is about 6 to 10 times slower (p. 21). For 20 ms that is 120 to 200 ms.
- **mayr contradicts himself, and we took the faster figure.** The blind 100 to 300 ms covers the slower one.
- This also touches our main number, because we worked out the coil from the 90 ms. If the added diode time is longer, our clamp delay grows in proportion:

| Diode time assumed | Clamp adds, middle case | Mean grip | With +20 % |
|---|---:|---:|---:|
| 90 ms (ours) | 5.4 ms | 25.4 ms | 30.5 ms |
| 120 ms | 5.4 x 100/70 = 7.8 ms | 27.8 ms | 33 ms |
| 200 ms | 5.4 x 180/70 = 14 ms | 34 ms | 41 ms |

Evidence type: estimate. Confidence: low for each number, medium that 32 ms can be exceeded.

## Should our value change?

**The range stays. Its meaning and its use should change.**

1. **Keep 24 to 32 ms as "expected, estimated".** No outside source contradicts it for size 80 with a 68 V clamp.
2. **State the fast end honestly.** mayr calls +-20 % typical. We applied it only upwards. Downwards it gives 0.8 x 24.3 = 19.4 ms.
3. **Add 45 ms as a stress case.** It is our choice, not a maker's limit. It covers the 41 ms above. [The brake review](../brakes/REVIEW.md) reached the same number another way.
4. **Give the diode case as 90 to 200 ms,** not 90 to 108 ms. It applies when the minus-side switch sticks on.
5. **Do not adopt the blind 20 ms.** It would ignore our clamp.

## What that would move

**How far a held load drops.** Hand sum from the brake review, rigid gear, joint at rest, hand 0.4 m out: angle = 39.4 x t^2.

| Grip time | Drop at the hand |
|---:|---:|
| 19.4 ms | 6 mm |
| 28 ms (model default) | 12 mm |
| 32 ms | 16 mm |
| 41 ms | 26 mm |
| 45 ms | 32 mm |

- **The reset timer is the most exposed part.** It is set to 45 ms but spreads from 33.9 to 56 ms. Against 31.9 ms the smallest margin is only 2 ms. With a 41 ms brake the joint could be free for 7 ms, and with 45 ms for 11 ms.
- **The planned stop is exposed too.** The simulated board opens the stop wire after 45 ms without looking. A brake that is merely late would then behave briefly like one that does not grip.
- **The locked prediction stays as it is.** It drew grip times from 24.3 to 31.9 ms. Changing the draw would change every machine. Run 19 and 45 ms as separate cases.
- **The main advice does not move.** Buying drives does not depend on this number. A slower brake only strengthens the finding that these brakes are too slow for a landing leg.

| File | Suggested change |
|---|---|
| `topics/STOPBOARD.md`, brake drive table and limits table | "Expected, not a limit". Diode row 90 to 200 ms. Add the 45 ms case |
| `topics/STOPBOARD.md`, reset timer | Lengthen it, or wait for proof of grip. Longer means a frozen drive is reset later |
| `independent/commercial/joint/outside/data.py` | Leave the draw alone. Add 19 and 45 ms as extra cases |
| `independent/commercial/joint/outside/brake.py` | Note that mayr's own text allows a slower diode case |
| `independent/commercial/joint/outside/PARTS.md` | Its 20 ms is the maker's test figure. Add "24 to 32 ms expected with our clamp" |

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** what is the grip time of a real size 80 brake with our clamp and with a diode?
- **Why it matters:** it settles the diode contradiction, the coil estimate and the reset timer together.
- **Method:** bench fixture with no arm attached. Record coil current, coil voltage and torque from an 8 V hold. At least 3 brakes, 30 closings per circuit, cold and warm.
- **Expected by hand:** about 25 ms with 68 V, and 90 ms with a diode.
- **Would change our minds:** any closing above 32 ms with the clamp, or a diode time above 110 ms.
- **Load:** hardware. **Priority:** high.

## What this page did not check

- The Kendrion, KEB, Lenze and Miki Pulley figures were taken from the blind page and not opened again.
- mayr's tables and definitions were read again in the local PDFs, both issues of B.8981.EN and B.8.1.EN.
- No published measurement of a size 80 brake is known to either page. mayr does not state the actual clamp voltage of his test, only that it stayed below 1200 V.

Sources: mayr B.8981.EN, issues 2022-11 and 2023-11 (local copies under `docs/datasheets/`). [mayr B.8.1.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-stop-m/b.8.1.en.pdf). Our values: `independent/commercial/studies/stopspec/circuits.json` and `limits.json`.
