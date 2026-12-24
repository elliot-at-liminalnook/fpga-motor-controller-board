# Second review 2 of 3, area "bench": the sums hold, but four proposed settings need a correction before anyone uses them

2026-12-23. Lens: physics and engineering. **Hand sums and reading only. Nothing was run or measured.** Project numbers are simulation or estimates.

**Main corrections**

1. A 28 V clamp must never meet the 37.8 V step. It would conduct all the time and burn 1.4 kW.
2. One supply current limit cannot serve every step. The brake test needs about 4 A. Quick strokes need about 3 A with the light arm and 10 A with the heavy one.
3. 4 N·m suits a first acceptance test only. The brake maker's own test sheet gives at most 3.2 N·m for a repeated test, or 2.9 above 60 °C.
4. The stop button must open the coil on the side where the fast clamp works. On the wrong side the brake takes 90 to 108 ms, not 24 to 32.

## Verdicts

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

| Finding | Change | Verdict | Own evidence in short |
|---|---|---|---|
| 1 | BENCHDAY must say the arm is raised | **Uphold with correction** | 11.4 J and 3.4 or 2.1 m/s agree. `slow` and `fast` raise it; `close` normally stays within 23 degrees |
| 2 | Brake test at 4 N·m, not 4.3 | **Uphold with correction** | Two mayr documents. Repeated tests belong lower |
| 3 | One action cuts motor power and coil | **Uphold with correction** | The fall takes 0.23 to 0.38 s. The contact's place decides the brake time |
| 4 | Time a real brake before the stop boards | **Uphold** | All eight table rows and both heavy-arm values recomputed. They agree |
| 5 | Do not use the "plain relay" row for a mechanical relay | **Uphold** | 203 − 159 = 44 mm light arm, 38 mm heavy arm |
| 6 | Measure the winding without the drive | **Uphold with correction** | Cheap and sound. 32 mΩ alone does not reject 15:1 |
| 7 | Clamp needed; stated supply limit | **Uphold with correction** | Peak return 59 and 166 W. The limit must differ by step |
| 8 | Series diode, clamp near 28 V | **Uphold with correction** | Supply manual read. 28 V only while the supply is at 24 V |
| 9 | Doubt about the 7 % "advice overturned" mark | **Uphold with correction** | Both papers read. The rule can blame a good drive |
| 10 | Gear by lever, weights and ruler | **Uphold with correction** | 0.355 N·m, 362 g. Keep the lever within 10 degrees of travel |
| Answer 5, card E | Reset test on a bare c1 | **Uphold with correction** | Right first step. It does not clear the x1 |
| Contradiction, RECOMMENDATION 13 | Weaken "a failed reset wire means another drive" | **Not upheld** | A pushing drive can beat the brake |
| Contradictions, BENCHDAY 62 and 72 | Change the pass marks | **Not upheld as new marks** | The program already has newer marks. The page is old |
| Card B | Click near 15 ms | **Not upheld** | With our clamp expect about 19 to 27 ms |

## Details

Inputs, from `joint/outside/data.py`: load 17.28 N·m, gear 15:1, 0.083 N·m/A, 24 + 3.1 mΩ. Inertia at the joint: 0.18 + 5.69e-4 × 225 = 0.308 kg·m² (light arm). With all weight at the hand it is 0.704 + 0.128 = 0.83 (heavy arm).

### 1. Raised arm

- 17.28 × (1 − cos 70°) = 17.28 × 0.658 = 11.4 J.
- Light: √(2 × 11.4 / 0.308) = 8.6 rad/s, so 3.4 m/s at 0.4 m. Heavy: 5.2 rad/s, 2.1 m/s. Friction would take roughly 2 J off.
- `close` first goes to −0.4 rad. That stores 17.28 × (1 − 0.921) = 1.4 J. It releases the coil near the bottom.
- The software limits are wider than the plan: 1.35 rad in `slow` (13.5 J) and 1.5 rad in `close` (16.1 J). **Size the padded stops for 17.3 J at least,** not 11.4.
- The program's own text already says all this. Only the page is out of date.

### 2. Brake test

- The size 80 manual, mayr B.8981.EN (issue 2022-11) p. 25, asks for a slow rise to the lower tolerance limit. Page 15 gives 4 N·m, 10 % less from 60 to 80 °C. So 4.3 is above it.
- mayr's sheet on static brake tests (26 April 2022, p. 1) covers **repeated** tests. The lowest brake torque must exceed 1.25 times the test torque. So the test may be 4 / 1.25 = **3.2 N·m**, or 3.6 / 1.25 = 2.9 when warm.
- The same sheet asks for at least the load times 1 to 1.3. Ours is 17.28 / 15 = 1.15 N·m, so 1.15 to 1.5.
- **Correction:** one acceptance test at 4.0 N·m. Repeated tests between 1.5 and 3.2 N·m, held 1 to 5 s. The program now holds the top for only 25 ms.
- **What the lower test gives up:** 3.2 N·m proves 48 N·m at the joint, not 60. From 6 rad/s with a 28 ms brake, stopping then takes 115 mm instead of 83 after the grip.
- Asking the drive for 4.0 does not give exactly 4.0. A 3 % error in torque per ampere is ±0.12 N·m.

### 3. One stop action

- With motor power cut and the coil still fed, nothing holds the arm. A person needs about 0.5 s to press (the report's source), so the button does not catch a fall.
- [STOPBOARD](../../topics/STOPBOARD.md) gives 90 to 108 ms when only the plus-side switch opens. The current then circles through the freewheel diode.
- A button contact in the 24 V feed does exactly that. From rest the hand drops 184 mm instead of 12.
- **Correction:** the button must drop **both** coil switches, or open the wire between coil and clamp so that the clamp still sees the coil. Time that path in card D, not only "both off".

### 4 and 5. Brake time

- Acceleration when free: 17.28 / 0.308 = 56.1 rad/s². Braking: (60 − 17.28) / 0.308 = 138.7 rad/s².
- 28 ms from 6 rad/s: speed 7.57 rad/s. Falling 0.190 rad, braking 7.57² / 277.4 = 0.207 rad. Sum 0.397 rad = 159 mm.
- One millisecond costs about 4.4 mm at 6 rad/s and about 0.8 mm from rest. So the 24 to 32 ms spread is about 35 mm in fast motion and 7 mm while holding.
- That is larger than the 25 mm limit used in simulation. The test is worth doing first.
- A joint held still barely cares. **The result matters most for fast joints.**
- Limit: these sums use the brake's lowest usual torque and a level arm throughout. They are high-side values.

### 6. Winding

- 5 A through two phases: 5 × 0.048 = 240 mV, or 320 mV at 32 mΩ. Heat is 1.2 to 1.6 W, so warming in a minute is small.
- Bad-day check, resistance taken as measured: allowed current √(52.6 / (1.5 × 0.032 × 2 × 1.27)) = 20.8 A. Needed: 20.2 A. **32 mΩ still passes by 3 %.**
- It fails above 52.6 / (3.81 × 20.17²) = 33.9 mΩ, which reads **339 mV**.
- If the 30 % allowance must be added on top, it fails above 26.1 mΩ, or 261 mV. Decide what that allowance covers **before** measuring. The report's 275 mV mark belongs to neither case.
- The forum post gives 32.0 mΩ, 14.3 µH and 20 pole pairs, and names no motor. Long leads alone would raise resistance much more than inductance, so they do not explain both. That leaves the cause open.

### 7. Quick strokes and the supply

- Least-jerk move, 1.2 rad in 0.36 s: 1.875 × 1.2 / 0.36 = 6.25 rad/s. Correct.
- I stepped through the downward stroke by hand. Light arm: peak 59 W at 65 % of the time. Heavy arm: peak 166 W at 68 %. The report's 57 and 165 W stand.
- The drive alone: (166 − 23 W friction) = 143 W of heat needs √(143 / (1.5 × 0.0271)) = 59 A. That is at its limit, so a clamp is right.
- **The missing half: lifting draws as much as lowering returns.** Peak draw at 24 V:

| Step | Mechanical | Friction | Winding heat | Supply current |
|---|---:|---:|---:|---:|
| Winding step, 30 A at standstill | 0 | 0 | 37 W | 1.5 A |
| Brake test, 4 N·m = 48 A at standstill | 0 | 0 | 94 W | 3.9 A |
| Slow stroke, 2.6 rad/s at 69 degrees | 42 W | 7 W | 9 W | 2.4 A |
| Quick stroke, light arm | 59 W | 10 W | 5 W | 3.1 A |
| Quick stroke, heavy arm | 166 W | 23 W | 41 W | 9.6 A |

- The capacitors cannot bridge this. From 24 to 20 V, 2.4 mF gives 0.0012 × (576 − 400) = 0.21 J.
- A 4 A supply gives 96 W. With the heavy arm it would sag, and a sagging supply can drop the arm.
- **Correction:** state a limit for each step, just above its row in the table. For quick strokes use longer moves, or a supply that carries the peak. Twice the time cuts the inertia part of the power by 8.

### 8. Diode and clamp

- The EX354 manual says 40 V from outside, 3 A reverse, and that it cannot sink current. Our clamp turns on at 40.4 to 41.2 V, so it acts too late for that supply.
- 28 V leaves 4 V above the supply. 28² / 1 Ω = 784 W is ample against 166 W.
- **Danger:** the last bench step uses full voltage. A 28 V clamp on 37.8 V burns 37.8² / 1 = 1,430 W without pause. STOPBOARD rates the resistor for 50 to 72 J, so it would be used up in 35 to 50 ms.
- **Correction:** tie the clamp setting to the supply voltage. Check it before every power-up.
- Lowering `servo.max_voltage` to 32 V fits the maker's advice of at least 5 V above the supply (moteus `electrical-setup.md` line 104). It must also be put back for full voltage.
- The diode carries up to 10 A in quick strokes. At about 0.5 V (assumed) that is 5 W, so it needs cooling.

### 9. Torque per ampere

- [Lee 2019](https://par.nsf.gov/servlets/purl/10297861): 0.141 from stalled torque, 0.137 from voltage. Gap 3 %.
- [Urs 2022](https://arxiv.org/abs/2202.12365): 0.105 against 0.094. Gap 12 %.
- In both, one value came from torque and the other from generated voltage. Our kit also compares electrical readings with a weighed arm, so the gap can appear there.
- The [moteus author's own table](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus) shows a 10 % spread and 40 % worst error for the speed constant, after his improvement. A 7 % mark is tighter than that.
- The kit's next step is to swap in a second drive of the same type. **That cannot find the cause if the gap comes from the motor.**
- **Correction:** set torque per ampere from the weighed arm first. Then overturn the advice only if the error changes with current, direction or time, or if a second drive differs on the **same motor**.

### 10. Gear friction

- Friction 0.609 + 0.119 × 17.28 = 2.66 N·m. Up minus down at the input: 2 × 2.66 / 15 = 0.355 N·m, or 362 g on 0.1 m.
- Raising should read about 1.36 kg and lowering 0.99 kg.
- A lever turned 15 degrees off square misreads by 3.4 %, about 46 g. That is an eighth of the signal. A string on a drum avoids it.
- A stop 5 mm below the hand solves both problems. The input then turns only 11 degrees, and a drop releases 17.28 × 0.0125 = 0.2 J.
- **The stop is a condition, not a detail.** The person pulling the lever is near a 4.4 kg weight, which otherwise breaks the rule on hanging weights.
- Slow pulls show friction near standstill. Friction at speed can differ.

### Reset test, and why a failed reset stays decisive

- Three 10 Ω resistors at 0.6 / 0.5 / 0.5 and 12 V give 1.2 V / 15 Ω = 0.08 A. Harmless and readable.
- [RESETSTOP](../../topics/RESETSTOP.md) finds the same reset wiring on c1 and x1, but another driver chip. **Repeat the test on the x1.**
- The report cites 0 of 66 bad runs without the reset lead. The supply cut covered for it, at 30 ms instead of 3.8 ms in the single-moment test.
- At 60 A the drive makes 60 × 0.083 × 15 = 75 N·m. With gravity that is 92 N·m, against a 60 N·m brake. **The brake loses.**
- At 27 A it is 34 + 17 = 51 N·m, so the brake barely wins.
- Without reset, only the supply cut ends the push. Keep RECOMMENDATION line 13 as it is.

### Pass marks and card B

- `marks.json` now has 0.0235 to 0.038 Ω and 18.6 to 30.2 ms. The page still prints 0.025 to 0.0375 Ω and 12 to 33 ms. **Regenerate the page.** The 2 N·m and 90 % points are already reconciled there.
- A separate heat mark at 25 °C is still useful, because 35.1 mΩ passes.
- mayr's 15 ms delay holds for its own fast switch-off. Our clamp adds 4.3 to 6.5 ms (`circuits.json`). Torque needs about 5 ms more after the click. So the click should come at 24.3 − 5 = 19 ms up to 31.9 − 5 = 27 ms.
- **A click at 15 ms would mean our coil estimate is wrong,** not that all is well.

## Not checked

- The human reaction times, guard distances and stop-button ratings.
- What current limit, clamp resistor or brake will really be bought. None is chosen.
- Whether STOPBOARD's coil inductance is right. mayr does not publish it. Card B is the test.
- US patent 7047797, and whether the forum motor is an M8325s.
