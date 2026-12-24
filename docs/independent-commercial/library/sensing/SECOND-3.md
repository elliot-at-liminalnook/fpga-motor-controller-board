# Second look 3 of 3: three changes are worth making, and each needs a correction

*Reading and hand sums only, 2026-12-23. Nothing was built, run or measured. Project numbers are simulation or estimates. I did not read the other second looks.*

**The question here:** if the finding is true, should a builder do something different?

**Yes, in three places.** Test one fingertip button before the c1 noise test. Buy one button, not two. Limit both torque and speed before a finger touches anything hard. The other proposals are already in the plan, or change no first step.

**The report missed one consequence.** If a moving button really scatters by 17 to 50 mN, the check that stops a runaway finger may fail at light grips ([below](#the-missed-consequence)).

## Verdicts

| Finding | Proposed change | Verdict | Why, in short |
|---|---|---|---|
| 1, 2, card A | Bench-test one padded FSS005 before choosing a finger drive | **Uphold with correction** | It is cheaper than the c1 test, and a bad result makes that test pointless. But it cannot choose between drives, and the stop rule in card A is too harsh |
| 6 | Price the fingertip at $193–230, not $111–130 | **Uphold with correction** | The mismatch is real. But the two-button tip is itself unproven, so do not plan to buy it. `FINGERS.md` line 114 already prices it |
| 5 | Keep force at the button below 15 N | **Uphold with correction** | No page states the limit. A torque limit alone does not stop an impact, and a fixed mechanical stop is hard to set |
| 3 | Measure a c1; its noise may fall either side | **Not upheld** as a change | Already step 2 of `RECOMMENDATION.md` |
| 3, contradictions table | Count fast noise 7.1 times less, not 9.7 or 5 | **Not upheld** as a first step | Today's rule can only err towards "unclear". The recording is kept, so it can be judged again later |
| Change 4 | Ask whether one-gram steps are needed | **Not upheld** | The noise program already judges the job mix unless told otherwise. Dropping one-gram leaves the staircase job, which fails at about the same noise |
| 4, 7, 8 | Do not rely on motor current for light force | **Not upheld** as a change | Already the advice. `FINGERS.md` found at most 16% without a sensor, and already cites the paper in finding 7 |
| 9, card D | Do not trust the firm-grip result | **Not upheld** as a change | The criticism is right. But `FINGERS.md` never reports that result, so nobody is misled |
| 10 | Avoid the digital FMA | **Not upheld** as a change | No main or topic page proposes it. I searched them for "FMA" |
| Card C | Re-run finger scores with sensor errors, priority 1 | **Not upheld** at that priority | It is a heavy run on guessed errors. Do card A first, then use its numbers |

## Upheld changes

### Findings 1 and 2: test the button first

**The order is right, for a reason the report does not give.**

| Result | What happens next |
|---|---|
| Button too poor for light touch | No drive can fix it. Skip the c1 test and save $298 and 12 hours (`RECOMMENDATION.md`, step 2) |
| Button good enough | Do the c1 test. The button is needed anyway |

A quiet c1 never saves the cost of the button. So the button, at $111–130 with its electronics, goes first.

**Three corrections:**

1. **It does not choose the drive.** Both drives read the same button. The test decides whether gentle fingers are worth pursuing. Arms and legs should not wait for it.
2. **"Over 10 mN wander: no drive passes" is too strong.** Our own stress test disagrees. The bought drive with helper gave these passes out of 48 units (`studies/fingers/sweep.json`, our simulation):

| Fixed zero error, up to | Fragile | Hold | Track | One gram |
|---:|---:|---:|---:|---:|
| 2 mN | 100% | 100% | 100% | 100% |
| 10 mN | 79% | 100% | 100% | 100% |
| 50 mN | 21% | 38% | 44% | 100% |

   So 10 mN is a warning, and 50 mN ends the light-touch plan. "Touch" and "Squeeze" were not in that stress test. A slow wander was not tested either; these are fixed errors.
3. **Turn the pad over during the test.** A pad has weight, and the button feels it. A 1 g pad, held lightly pressed against the button, adds 9.8 mN one way up and takes off 9.8 mN the other way. That is a 19.6 mN change, twice the "Fragile" tolerance. `FORCESENSOR.md` says to zero before each touch, which removes this only if the finger does not turn afterwards. The 1 g is my example, not a measured pad.

- Source: [FSS sheet](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf), Table 1 and note 9. It confirms ±0.2% of span, typical, from one direction.
- Confidence: high for the order. Medium for the thresholds, which are simulated.

### Finding 6: say what one button can do, and buy one

**The price is wrong for the simulated tip, but paying it does not buy a working one.** `FINGERS.md` line 114 already says nobody has shown that two buttons can sense sideways force in a fingertip.

- **Cheaper change:** keep $111–130 in `RECOMMENDATION.md` line 70. Add "measures pressing force only; it cannot feel slip".
- **Give $193–230 as the price of an unproven option.** Four tips would add 4 × $82 to 4 × $100.50, or $328 to $402.
- **Consequence:** the simulated slip reflex reads the sideways channel (`finger.c` line 99). With one button that score, 97%, does not apply.
- Confidence: high.

### Finding 5: 15 N needs a torque limit and a speed limit

**The limit is real and missing from our pages.** The sheet warns that higher forces may damage the button permanently (Table 1, note 10). The simulated GL30 finger is allowed 20 N (`model.py` line 73).

**A torque limit handles a slow push.** At 35 mm, 15 N is 0.525 N·m. A 10 N limit, which leaves some margin, is 0.35 N·m. That is half the project's 0.70 N·m peak job. **So this button and that job cannot share one load path.** Strong grips must press on another part of the finger, or use a stronger button.

**A torque limit does not handle an impact.** Peak force is about speed × √(moving mass × contact stiffness). `FINGERS.md` gives 0.13 kg at the tip for the GL30. `FORCESENSOR.md` gives about 0.5 m/s after lost contact.

| Contact stiffness in our model | Sum | Peak |
|---|---|---:|
| 2,500 N/m | 0.5 × √(0.13 × 2,500) | 9 N |
| 20,000 N/m | 0.5 × √(0.13 × 20,000) | 25 N |

To stay below 10 N on the hard contact, speed must stay below 10 ÷ 51 = 0.2 m/s. These sums ignore the soft pad, so they are on the high side. The speed comes from another simulated finger, so it is only a guide.

**The mechanical stop suggested in [tactile](tactile.md) is hard to make.**

- The ball moves only 26 µm at 5 N, typical. If it stays linear, that is 78 µm at 15 N. The linear part is my assumption.
- The ball height varies by ±100 µm between parts (Figure 2).
- So a fixed gap can close too early or never. Each finger would need its own shim or screw setting.

**Cheapest fix:** write numbers beside the existing advice in `FINGERS.md` line 140, "set a low speed limit and a low torque limit". Start at 0.35 N·m and 0.2 m/s for this finger. The 10 N version allows 30 N, but its typical repeatability doubles to ±20 mN.

- Neither limit protects against a blow from outside, such as the hand hitting a table.
- Confidence: high for the rating, low for the impact sums.

## The missed consequence

**A noisy moving button could defeat the lost-contact check.** That check stops the motor when the object vanishes.

- **How it works in our emulated helper:** force must read below a threshold without a break for 2 ms (`probe/src/main.rs` lines 257–258). One high reading restarts the count.
- **What was tested:** a 100 gf hold with a threshold of 10 gf, or 98 mN (`emulate.py` line 72; 0.03 N·m stands for 100 gf). There the check has room.
- **At a light 0.1 N hold,** the same 10% threshold is 10 mN. At 4,000 readings a second it needs 9 low readings in a row.

| Scatter with nothing touching | Chance one reading is below 10 mN | Chance of 9 in a row |
|---:|---:|---:|
| 2 mN, our model | nearly 1 | nearly 1 |
| 17 mN | 0.72 | about 0.05 |
| 50 mN | 0.58 | under 0.01 |

These sums assume bell-shaped scatter, centred on zero and new at every reading. Real scatter from movement will be partly slow, so the true chances will differ.

**What to do:** do not let the force sensor be the only guard. The speed limit above must come from the motor's angle sensor. Then a missed loss of contact gives a slow finger, not a fast one. Card A should also record how long the moving button stays below the threshold.

- The scatter comes from finding 2, on another button in another mechanism. I did not reopen that paper.
- Type: code reading plus estimate. Confidence: high for the logic, low for the size.
- Affects: `topics/FORCESENSOR.md`, `topics/FINGERS.md`.

## Not upheld, with reasons

**The 7.1 rule (finding 3).** `studies/firstjoint/noise.py` lines 16–19 and 155–157 say "fine" only if the stricter weight (5) passes, and "change" only if the looser one (9.7) fails. A value between them, such as 7.1, can only turn some "unclear" answers into firm ones. With no slow noise, "fine" would reach 5.4 × 7.1 = 38 mA of fast noise, against 27 mA now. That loosens a safeguard on the strength of simulation. Record first, and revisit only if the answer is "unclear".

**One-gram steps.** `FIRSTJOINT.md` uses the 5.4 mA mix limit by default, and 2.7 mA only with `--job gram`. In `SHOWDOWN.md`, the staircase job loses 5 points at 6 mA on five objects and below 6 mA on the bare wall. So dropping one-gram alone moves no decision.

**The firm grip (finding 9).** The arithmetic holds. The normal grip is 1.3 times the need, and friction then falls so that 1.1 to 1.3 times more is needed: 1.43 to 1.69. The firm grip is 1.4 × 1.3 = 1.82, always more. A builder needs one caution only: gripping harder can pass the button's 5 N range. Card D is light and harmless, but nothing waits for it.

**The FMA (finding 10).** Its sheet confirms 0.42 ms typical, 0.84 ms maximum and ±8% total error. Those rule it out for the 0.25 ms loop. No page suggests using it there.

**Text fix only:** `FORCESENSOR.md` line 84 should say "repeatability", since the sheet gives no hysteresis figure for the button.

## What I did not check

- The papers behind findings 2, 4, 7 and 8. I assumed they are reported correctly, as my question was what follows from them.
- Current prices.
- Any claim by running code.
