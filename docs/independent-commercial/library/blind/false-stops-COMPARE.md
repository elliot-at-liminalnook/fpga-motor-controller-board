# Compared: false stops and noise edges, blind value against ours

Compared 2026-12-23. Blind page: [false-stops.md](false-stops.md). Ours: [FALSESTOP](../../topics/FALSESTOP.md), [FAULTTREE](../../topics/FAULTTREE.md), [GUARDPACK](../../topics/GUARDPACK.md). Nothing here was measured by this project.

## Answer

**The two pages do not contradict each other, but our target should get stricter and our noise guess needs a warning.**

- **Target:** ours is 0.632 false stops per supply branch in 500 h. On 6 branches that is 3.8 per robot. The blind page suggests 1 per robot, about four times stricter.
- **Expected rate:** we assume 1 per branch, so 6 per robot. The blind page gives 3 for a mature robot and 20 for a prototype. Ours lies between them.
- **Noise on a stop wire:** we assume one burst an hour. The blind page assumes 0.1 edges a second. Both are guesses, and they count different things.
- **No published rate:** the blind search found no false-stop rate for robot joints. Ours found none for bad angle readings or lost messages on a working robot.

**Advice:** keep 0.632 as the break-even point for harm. Add 1 per robot in 500 h as the design target. Change no simulation input until a real wire has been measured.

## Terms

- **False stop:** a stop with no real hazard.
- **Branch:** one switched supply line. Our false-stop pages put 4 watched joints on it, so 24 joints make 6 branches.
- **Pause:** the brake closes but the drive keeps its torque.
- **Edge:** a logic signal changing between low and high. A **burst** is a stretch of noise that contains many edges.

## The values side by side

All rates are per 500 h.

| Quantity | Blind | Ours | Ours per robot | Agree? |
|---|---|---|---:|---|
| Rate we may accept | 1 per robot (0.02 to 3) | 0.632 per branch with a reset lead | 3.8 | No: 3.8 times apart |
| The same, card that cuts the supply | same | 0.221 per branch | 1.3 | Yes |
| Rate to expect | 3 mature (1 to 10), 20 prototype (10 to over 100), per robot | 1 per branch (0.1 to 10), `studies/faulttree/params.py:65` | 6 (0.6 to 60) | Ranges overlap |
| Simulated, all checks together | none | 2.5 pauses per branch (0.5 to 7.3), 0 torque losses in 800 arm-hours | 15 (3 to 44) | Not comparable: our own noise guess made all three pauses |
| Winding check alone, new limit | none | 0 in 8,000 simulated arms, not a proven rate | – | Not covered by the blind page |
| Noise on a stop wire | 0.1 edges/s (0.003 to 144,000) | 1 burst per hour per wire. Most last 1 ms, 1 in 800 lasts 3 ms | – | Different units, see below |

Conversions by hand:

- 0.632 × 6 = 3.8. 0.221 × 6 = 1.3. 1 ÷ 6 = 0.167 per branch.
- Per joint, ours allows 0.632 ÷ 4 = 0.158, or one stop in 500 ÷ 0.158 = 3,165 h. The blind target allows one in 12,000 h.

## 1. The target: they answer different questions

- **Ours is a harm balance.** It is the rate at which dropped loads cancel the runaways that a watcher prevents. It counts only stops that take torque away.
- **The blind target is about living with the robot.** It counts every stop, pauses included. It equals one stop a quarter at 40 h a week.
- **Which is better supported?** Ours has a derivation, but it hangs on guessed brakes. [GUARD](../../topics/GUARD.md) shows it moving from 6.7 to 0.030 as brake failures go from 1 in 1,000 to 1 in 10. The blind target rests on one vendor's opinion and says so. Neither is strong.
- **Why 1 per robot is still the better design target:** at 0.167 per branch it lies below both our marks, 0.632 and 0.221. One number then covers both stop boards. It also puts a price on pauses, which our mark leaves free.

## 2. The expected rate: ours is fair, perhaps hopeful for a first build

- **Ours has no source.** The input file labels it our own estimate.
- **The blind values have measured counts behind them,** but not of false stops. They count all logged faults of a surgical robot and all ended runs of a service robot. Many were real faults or software crashes.
- **Spot check:** I reopened both sources. The surgical paper does give 61 errors in 1,228 cases, 16 of them communication and 7 encoder. The service robot paper does give 325 bumper events, 177 of them recovered. I did not recheck the hours.
- **Per branch:** 3 ÷ 6 = 0.5 mature, and 20 ÷ 6 = 3.3 prototype. Our 1 lies between.
- **Better supported:** the blind range, as an outside upper guide. It is not a watcher's rate, so it should not replace our 1.

What the prototype value would do, using GUARD's hand sum (a watcher saves 0.0063 harms per branch, and 1 brake in 100 fails):

| False stops per branch | Harm added | Net effect of the reset lead |
|---:|---:|---|
| 0.167, blind target | 0.0017 | saves 0.0046 |
| 0.5, mature robot | 0.0050 | saves 0.0013 |
| 1, our input | 0.0100 | costs 0.0037 |
| 3.3, prototype | 0.033 | costs 0.027 |

So the prototype value strengthens a conclusion we already have. An early watcher should run without power to stop anything until its false alarms are rare.

## 3. Noise: the edge count matters less than the burst length

- **The blind 0.1 edges a second is not a measured edge rate.** It is a middle value between bit errors on a data bus and bad encoder readings. The page calls it a placeholder.
- **Ours is a guess too.** `studies/guard/count.cpp:23` sets one burst an hour with a mean extra length of 0.3 ms. GUARDPACK says so openly.
- **They can both be true.** Suppose noise strikes at every switching event during a burst. At the blind page's 24 kHz that is 144,000 edges a second. One burst of about 1.04 ms an hour holds 149 edges, or 0.04 a second on average. That is inside the blind range. The match is partly luck.
- **Better supported:** neither. The blind page's lesson is the stronger part: the rate has no fixed value and must be measured on the real wire.

By hand, on a branch with 4 wires, our guess gives 500 × 4 = 2,000 bursts in 500 h:

| The board waits | Share of bursts that long | Pauses per branch | Against 0.167 |
|---:|---:|---:|---|
| 3 ms | e^(−2 ÷ 0.3) = 0.00127 | 2.5 | misses |
| 4 ms | e^(−3 ÷ 0.3) = 0.000045 | 0.09 | meets |

A Texas Instruments reference design ignores pulses under 1 ms and acts above 2 ms, according to the blind page. So a 3 ms wait is not unusually short. The guessed burst length decides the result, not the wait.

## 4. Two weak spots this comparison exposes

**The 3 ms result does not carry over to today's stop board.**

- GUARDPACK's card waits 3 ms. The [stop board](../../topics/STOPBOARD.md) closes the brake when the health pulses are missing for 0.23 ms (0.17 to 0.29).
- Noise that adds edges would not trip it. It would hide a dead drive instead, which is why the board has a filter.
- Noise that blocks the pulses for 0.23 ms would close the brake. If every burst in our guess did that, the count would be up to 2,000 brake closings per branch in 500 h, not 2.5.
- This is an upper bound by hand from a guessed input. Nobody has simulated it.

**Revision E's external stop input reacts to any low pulse the logic can register.**

- `reve/controller/rtl/rearm.sv:19-23` clears permission as soon as `hard_ok` goes low, without waiting for the clock. A new start is then needed.
- That is right for a real stop. The file says signal conditioning belongs elsewhere. We found no filter requirement in the Revision E pages searched.
- At the blind 0.1 edges a second this input would stop the joint about every 10 s. Meeting 0.158 per joint needs fewer than 0.158 ÷ 1,800,000 s = 9 × 10⁻⁸ false edges a second, about a million times fewer.
- **Confidence:** high for the code, very low for the edge rate.

## Should our value change?

| Item | Change? | What it would move |
|---|---|---|
| Mark of 0.632 per branch (FAULTTREE, FALSESTOP, GUARDPACK) | Keep it, named "harm break-even, torque-removing stops only" | Nothing in the fault tree |
| Design target | **Add: 1 per robot in 500 h, all stops, pauses included** (0.167 per branch, 0.042 per joint) | Clean proof time for 24 joints rises from 395 h to 1,500 h each. Stage 5 of FALSESTOP would show only "below 3.8 per robot" |
| Expected rate, 1 per branch (0.1 to 10) | Keep. Add the outside guide of 0.5 to 3.3 | Nothing now. At 3.3 the reset lead looks worse, as above |
| Noise, one burst an hour | Keep, but mark it as unknown over many powers of ten | GUARDPACK's 2.5 should not be quoted without its guess |
| Virtual joint inputs (`joint/outside/data.py`) | No change. We found no false-stop or wire-noise rate there | Nothing |

The proof times: 3.0 × 500 = 1,500 clean robot-hours for 1 per robot, and 9,480 joint-hours ÷ 24 = 395 h for our mark.

**The main advice does not change.** Buying drives does not rest on these numbers. Whether a stop board helps does: at 1 per branch or more it costs more than it saves in our fault tree. So count false alarms first and let the board act later.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**Card 1. What does a noise burst do to the stop board's health input?**

- **Why it matters:** the 3 ms count does not describe the 0.23 ms timer.
- **Method:** in simulation, add bursts of 0.1 to 5 ms that either block pulses or add edges. Count pauses and hidden faults.
- **Expected by hand:** blocked pulses close the brake above 0.17 to 0.29 ms. Added edges never close it, and hide a frozen drive for as long as they last.
- **Would change our minds:** a brake order from a blocked stretch under 0.17 ms.
- **Load:** light for one joint. **Priority:** high.

**Card 2. How long are real bursts?**

- **Why it matters:** burst length moves our result from 2.5 to 0.09 with one more millisecond of waiting.
- **Method:** Card A of the blind page, also recording the longest run of disturbed signal, not only the edge count. Bench motor, no joint attached.
- **Expected by hand:** under our guess, 1 burst in 800 reaches 3 ms.
- **Would change our minds:** more than 1 burst in 12,000 reaching 3 ms at one burst an hour. That alone uses up the 0.167 target, because 2,000 ÷ 12,000 = 0.167.
- **Load:** hardware. **Priority:** high.

## What this page does not cover

- It ran nothing. The simulated counts are copied from our pages.
- It rechecked two of the blind page's sources, and only their event counts.
- The search for a Revision E filter requirement covered a few named pages, not the whole folder.
