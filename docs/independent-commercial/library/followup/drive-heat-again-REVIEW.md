# Review of "Drive heat again"

*2026-12-23. Checks [drive-heat-again.md](drive-heat-again.md). Reading and hand arithmetic only. Nothing was built, run or measured.*

**The sums are right, and most of the page stands. Four statements are too kind and should change:**

1. **A deep crouch and a one-leg stand are not just "unproven" on the x1. By the page's own rule they fail on a bad day.** They then need about 39 and 43 A. The board holds 28 to 36 A.
2. **The n1's 9.6 A is a turning figure, but the page uses it for holding still.** At an unlucky motor angle it may be nearer 8 A. The elbow holding 1 kg (9.1 to 9.3 A) is then a "No", not "No margin".
3. **The top of the x1's range, 36 A, is doubtful.** The maker's 36 A most likely belongs to the delivered settings. Our 60 A limit cuts earlier. A separate hand route gives about 31 A.
4. **Shortened tapers run the n1's board at 68 °C.** The maker's own calculator stops at 60 °C, which allows 11.6 A here, not 15.2.

*Terms.* **Taper**: the temperature range where the drive lowers its current. **Junction**: the hot spot inside a power switch. **Junction guess**: the firmware's estimate of it. **K/W**: degrees of warming per watt. **Bad day**: motor 10% weaker, 30% more winding resistance, twice the gear friction.

## Verdicts

| Finding | Verdict | In one line |
|---|---|---|
| Answer table, turning | **Upheld** | Redone from the maker's tables; within 0.3 A. The x1 row with shortened tapers is missing: 42 A with fan at 40 °C |
| Answer table, n1 | **Upheld as turning figures only** | Not labelled as such |
| "x1 holds every heavy joint" | **Too kind** | Two poses fail on a bad day |
| 1. n1 holds 9.6 / 16.9 A | **Upheld for turning** | Add a held-still figure |
| 2. No useful 10-minute rating | **Upheld** | Open air only, as the page says |
| 3. x1 held still 28 to 36 A | **Upheld with correction** | Plan on about 31 A; 36 is a ceiling |
| 4. Shoulder roll is a heavy joint | **Upheld** | Masses and 18 A repeated from the model file |
| 5. Hip yaw, ankle roll never logged | **Upheld** | The code logs eight joints, not these |
| 6. Bursts | **Board sums upheld** | The x1 junction is still open, as the page says |
| 7. Shortened tapers | **Sum upheld, advice incomplete** | Passes the maker's 60 °C planning limit |
| 8. Dead fan | **Upheld** | 95, 150 and 230 s repeated |
| 9. c1 on 37.8 V | **Upheld** | 1.8 and 3.3 A repeated |

## The four corrections

### 1. Bad-day columns are missing for the two hard poses

- **Claim:** both poses need more than the x1 can hold on a bad day.
- **Rule used:** current = (torque × (1 + twice the load loss) + twice the fixed loss) / 15 / (0.9 × 0.083).
- **Check of the rule:** the 17.3 N·m load gives (17.3 × 1.238 + 1.22) / 1.12 = 20.2 A. The page says 20.3.

| Pose | Torque | Expected | Bad day | Board, held still |
|---|---:|---:|---:|---:|
| Half crouch | 22.8 N·m | 21 A | **26 A** | 28 to 36 A |
| Deep crouch | 34.7 N·m | 32 A | **39 A** | 28 to 36 A |
| One-leg stand, hip roll | 38.3 N·m | 35 A | **43 A** | 28 to 36 A |

- **The half crouch passes, but by about 2 A** at the pessimistic end. The page says plain "Yes".
- *Source:* loads in `studies/robotpack/results/heat-2.json` (knee 34.66 N·m, 31.2 A) and masses in `studies/robotpack/pack.py:23-56`. The free leg is 8.64 kg and the rest 26.2 kg, as the page says.
- *Type:* estimate from our simulation. *Confidence:* high on the sum, medium on the loads.
- *Affects:* the joint table; `topics/ROBOTPACK.md`.

### 2. The n1's figure assumes the heat is spread evenly

- **Claim:** 9.6 A is right only if the sensor reads the board's average.
- **Why it matters:** the page splits "turning" and "held still" for the x1, but not for the n1. Every n1 hold in its joint table is a standstill.
- **The sensor is not in the middle.** The maker says the n1's switches sit in the order 0, 1, 3, 2, 4, 5, with the sensor next to 0 and 1.
- **Exact part:** each degree the sensor reads high costs 1.6 / (1 + 1.6 × 4.1 × 0.40) = **0.44 A**.
- **Rough part:** at 9.6 A and the worst angle, the phase beside the sensor makes about 0.5 W more than an even share. In the maker's still-air network that raises the sensor by about 4 °C, so about 1.8 A less. A fan should shrink this.
- **Result:** between about 8 and 9.6 A. One degree already removes the elbow's margin. At lucky angles the sensor reads low and the drive allows more.
- *Source:* `fw/moteus_hw.cc:432-505`. `studies/package/heat.py` says it assumes one sensor temperature, and that no better model exists for the arm drives.
- *Type:* estimate from code. *Confidence:* high that the label is missing, low on the 8 A.
- *Affects:* the answer table, finding 1, `topics/PACKAGE.md:23`.

### 3. The x1 held still: about 31 A by a second route

- **Claim:** 36 A should not be read as a likely value.
- **The maker's 36 A** is a code comment about a locked motor with a fan. The comment says the network was checked with the delivered taper, so I take the 36 A to belong to it. It gives no voltage, switching rate or air temperature.
- **Our limit alone lowers it.** At 36 A the delivered taper allows a junction guess of 130 °C. Ours allows 122.5 °C. With 25 °C air assumed, that scales to about 34 to 35 A.
- **Second route:** I solved the firmware's junction network by hand, with the peak current in the phase farthest from the sensor (37.8 V, 20 kHz, 40 °C, 12 V fan).

| At 36 A | |
|---|---:|
| Heat in the hottest switch | 5.7 W |
| Its junction guess above the sensor | 63 °C |
| Sensor, if it reads the board average | 85 °C |
| Junction guess | 147 °C. The drive faults at 140 |

- **Where the lines meet:** at 30.6 A the guess is 124 °C, and our taper allows 30.6 A there.
- **Limits of this route:** I tried one angle, not the worst of 36. A real sensor far from the hot switch reads below the average, which allows more. Our stored study models that, and gets the higher figures.
- **Verdict on the range:** 28 to 36 A stands as a range. Use **about 31 A** for planning. The deep crouch (32 A) is then just over it even on a good day.
- *Source:* `fw/moteus_hw.cc:576-655`, `fw/fet_thermal_model.h`. *Type:* estimate from code. *Confidence:* medium.
- *Affects:* finding 3, `topics/THERMAL.md:13`.

### 4. Shortened tapers pass the maker's planning temperature

- **Claim:** 15.2 A on the n1 means a board at 40 + 4.1 × 6.75 = **67.7 °C**.
- **The maker's calculator** uses 60 °C as the n1's default top temperature (`docs/mpat.html:2963`), and 60 °C for the c1. The x1's is 100 °C.
- **At 60 °C, 40 °C air and the 5 V fan** the heat allowed is 20 / 4.1 = 4.88 W, so **11.6 A**.
- **This is not a ban.** The firmware as delivered starts its taper at 50 °C and stops at 75 °C. The shortened taper never allows more than that. But it plans to live where the maker's own planning tool does not.
- **The c1 has the same problem:** 4.3 A bare means 67 °C.
- **For the elbow, 11.6 A is still enough** for 9.1 to 10.7 A. The "about 40% of room" in the page becomes about 8 to 27%, before correction 2. The motor limit comes first anyway.
- *Type:* maker's specification plus a sum. *Confidence:* high on the numbers. The maker does not say why it chose 60 °C.
- *Affects:* finding 7, "What this suggests" item 3, [SECOND-1](../heat/SECOND-1.md).

## What I tried to break and could not

- **The x1 at 40 A turning.** The page checks only the board sensor there. I feared the junction guess would act first.
  - By hand each upper switch makes 2.9 W and each lower one 2.2 W.
  - The hottest junction guess is about 12 °C above the sensor, so about 106 °C. Our taper starts at 115 °C.
  - **The board sensor acts first, as the page assumes.** The heat balance of my network closes: 15.33 W in, 15.33 W out.
- **The maker's published ratings.** The README gives 9 A bare and 26 A cooled for the n1, and 25 and 62 A for the x1. That looks far better than the page.
  - The same tables reproduce them at about 30 V, 20 °C air, the 60 and 100 °C board limits, and the *strongest* cooling listed (3.0 and 1.9 K/W).
  - Example, n1: 40 / 3.0 = 13.3 W gives 24.5 A at 36 V and 29 A at 24 V.
  - **So the ratings and the page agree.** The page's conditions are harder. It should say so, because a reader will compare them.
- **Table steps.** The n1's current-squared term does not rise evenly with voltage: 0.016 at 36 V, 0.011 at 48, 0.018 at 54 (20 kHz). It is a fit with scatter. Using 0.018 instead of 0.01525 moves 9.6 A to about 9.2 A.
- **The motor limits.** 8.4 to 11.9 A and 24 to 34 A repeat from the catalogue values. Both cooling figures are weak: the M8325s one is a guess from weight.
- **Ankle roll.** 14.9 N·m gives 19.4 A, and 2.5 W of average heat matches about 5 A.

## Contrary evidence searched for

- I looked for user measurements of an n1 or x1 held still for minutes, with two web searches on current, derating, fan and stall. **I found none.** The results were the maker's own pages.
- The maker's [fan post](https://blog-575.pages.dev/2025/07/22/moteus-cooling-fans) says a 5 V fan gives around double the current. The page's 20 °C figures (7.4 to 16.9 A) fit that.
- The maker's [first thermal post](https://blog-575.pages.dev/2025/06/19/thermal-modeling-for-moteus-and-motors-a-beginning) defines cooled ratings as the best documented cooling. As summarised by the reading tool, it gives no air temperature, sample count or accuracy.
- Both posts were read on a mirror of the maker's blog, through a tool that summarises pages.

## Changes I suggest to the page

1. Label the n1 and c1 rows "motor turning". Add "held still: about 8 to 9.6 A, rough" for the n1 with a fan at 40 °C.
2. Add a bad-day column for every x1 row. Mark deep crouch and one-leg stand "**No** on a bad day".
3. Change the elbow holding 1 kg to "**No**" with our present tapers.
4. Give the x1 as "about 31 A, range 28 to 36".
5. Show the board temperature beside every shortened-taper figure, and the 60 °C planning limit.
6. Add one line on why the README's 26 and 62 A are higher.

## Changes to its experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

- **Card 1:** add the n1 and x1 held still at 36 angles, and print sensor and junction guess separately. Expected by hand: x1 near 31 A, n1 8 to 9.6 A. *Load:* light. *Priority:* first.
- **Card 3:** "several rotor angles" should be exact. The sensor sits beside one phase, so three angles 120° apart show the spread. Expected spread on the n1: a few °C. *Load:* hardware. *Priority:* high.

## Not checked

- The stored simulations were not rerun. I read their inputs and results.
- The 10-minute motor column and the finger currents.
- Wind, housings and board-to-board spread.

## Sources opened

- moteus source at `dfd74db6`: `fw/fet_thermal_model.h`, `fw/moteus_hw.cc:432-655`, `fw/bldc_servo_structs.h:526-692`, `fw/bldc_servo_control.h:222-275, 985-1062`, `docs/mpat.html:1196-1622, 2507-2590, 2959-3140`, `README.md:12-26`. Repository: [mjbots/moteus](https://github.com/mjbots/moteus).
- Ours: `studies/package/heat.py`, `heat.json`; `studies/robotpack/pack.py`, `runs.py`, `results/heat-2.json`; `studies/gearing/catalog.py`; [THERMAL](../../topics/THERMAL.md), [PACKAGE](../../topics/PACKAGE.md), [ROBOTPACK](../../topics/ROBOTPACK.md) in part; [SECOND-1](../heat/SECOND-1.md); [true-arm](true-arm.md) and its [review](true-arm-REVIEW.md) in part.
