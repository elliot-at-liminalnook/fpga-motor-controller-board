# Brakes: second opinion 1, checking the sources

2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured.

**Conclusion**

- **All six design changes stand, five of them with a correction.** The numbers in the report are in the cited sources.
- **Two rows of its table of contradictions do not stand:** the "empty" tables in HOLDARM, and lowering the bench push to 3.2 N·m.
- **One thing is missing.** A newer Kendrion brochure guarantees a *minimum torque*, which mayr refuses to do. That matters when choosing the brake.

I did not read the other second opinions.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Start test at 1.3 times the load: 22.5 N·m at the joint, 1.5 N·m at the motor | **Uphold with correction** | DGUV p. 9 item 2.3 says 1.3. mayr's leaflet p. 1 says a factor "1 - 1.3". The machine's maker must choose it |
| 1 | Repeat after 8 hours or a shift at the latest | **Uphold with correction** | DGUV p. 9 item 2.2. It is guidance for industrial vertical axes, not a law for our robot |
| 2 | Measure a healthy brake's turning before setting the slip limit | **Uphold with correction** | Leaflet p. 1: 5° plus play plus twist. `hold.py` line 25: 0.004 rad × 15 = 3.4°. The limit ends a handover only when there is no second holder |
| 3 | Add 45 ms to the simulated brake times | **Uphold with correction** | It is a middle value, not a worst case. mayr's own texts allow 22 to 100 ms for the 70 V unit |
| 4 | Drops of 16 mm (32 ms) and 32 mm (45 ms) | **Uphold with correction** | Sums repeated and right. NEEDS line 55 is not wrong: it states a different brake |
| 5 | Seal between greased gear and brake | **Uphold** | B.8981.EN p. 13: torque "is lost" with oil or grease. p. 19 bans oily surroundings. The seal itself is our inference |
| 6 | Ordered stop: the drive stops the arm first | **Uphold with correction** | DGUV p. 9 item 1.6 and p. 3. Item 1.6 adds: only if the risk assessment permits it |
| 7 | Drop "buy a 20 ms brake" as a promise | **Uphold with correction** | Kendrion pp. 45, 46, 48 confirmed. The newer brochure adds guaranteed torque but no clearer time |
| 8 | Study a brake check before the reset | **Uphold with correction** | UR page confirmed in versions 5.24 and 5.26. It shows engagement, not torque |
| 9 | Keep the friction brake on the motor side | **Uphold** | Weights and torques confirmed. The patent does not claim both brakes together |
| Table | STOPBOARD 186: 1200 V is a limit, not a need | **Uphold with correction** | p. 18: peaks are limited to values "smaller than 1200 volts". At 200 V I get 1.5 to 2.4 ms extra, not always within 2 |
| Table | BENCHDAY 31 and 71: push to at most 3.2 N·m | **Not upheld** | B.8981.EN p. 25 allows a slow push up to the lower torque limit, 4 N·m |
| Table | PROTECTION 198: counterweight | **Uphold** | `compare.json`: the arm stays in 287 of 300 slipping gears and 28 of 300 broken couplings |
| Table | HOLDARM 46 to 101: tables still empty | **Not upheld** (out of date) | The tables are filled now. The page was saved again at 17:09 today, after the report was written at 17:01 |

## Details

**1. Start test.**
- The leaflet gives the test torque as load times *s*, with *s* from 1 to 1.3, and points to the insurers. It also wants the brake's minimum torque above 1.25 times the test torque.
- Sum: 1.5 × 1.25 = 1.87 N·m. The brake has 4 N·m cool and 2.8 N·m above 100 °C (minus 30 %, p. 15). So the higher test fits.
- Item 2.2 wants the test to happen by itself during normal running. A start test alone misses a robot that runs longer than a shift.
- I found no newer edition than 17.08.2021. My search was one query, so this is weak evidence.
- The torque per ampere of 0.0755 is our own estimate (BENCHDAY line 63), not a maker's value.

**2. Slip limit.**
- The 5° is the maker's figure for the rotor, to build up friction. The leaflet wants the permitted angle to be at least the whole sum. Our 3.4° is below its first term alone.
- `hold.py` measures the turn from the start of the ramp. With a second holder already closed, line 67 sets the turn to zero, so the limit then only changes the wording of the report.
- So the risk of rejecting good brakes belongs to the arrangement with one brake.

**3. Brake time.**
- Page 18 confirms: 20 ms on the DC side, mean value, typically ±20 %, for the nominal air gap. The table is for a coil held at reduced voltage before switch-off. Our model does the same.
- The same page calls the values both "warm brake" and "cold brake". The maker contradicts himself.
- 90 ms is the table's *AC-side* value. Our files treat it as the diode value. For a diode, p. 21 says 6 to 10 times slower than the DC side: 120 to 200 ms.
- The spark unit (DC modules p. 11) is 2 to 4 times faster than a diode. From 90 ms that gives 22 to 45 ms. From 120 to 200 ms it gives 30 to 100 ms.
- I repeated the sum for our 68 V clamp: 4.3 to 6.6 ms extra. With 20 % on top this gives 24.3 to 31.9 ms, as our files say. It rests on an assumed release current.
- Another 4 N·m spring brake, Kendrion INTORQ BFK458 size 06, is listed at 28 ms average (BA 14.0168, 06/2021, p. 29). That is with a 205 V coil, so it is a comparison and not proof.
- Correction: simulate 45 ms, and call 100 ms the slowest reading of the maker's text.

**4. Drop.**
- During the grip: 17.3 / 0.308 = 56.2 rad/s². Afterwards the arm slows at (60 − 17.3) / 0.308 = 138.6 rad/s². Together the angle is 39.5 × t².
- 32 ms: 0.040 rad × 400 mm = 16 mm. 45 ms: 0.080 rad = 32 mm.
- NEEDS line 53 names its 30 N·m brake. With its 0.2 kg·m² I also get 32 mm at 28 ms. The page needs a note, not a correction.

**5. Dry brake.** The text is clear. No source says that our gear leaks grease towards the brake, so the seal is a cheap precaution.

**6. Ordered stop.**
- The insurers give two reasons: less wear, and not relying on the brake for emergency stops. mayr p. 19 says the brake is not for cyclic stops.
- Page 3 speaks of a *slightly* longer stop after a passed test. The 0.43 m is our own sum for a much weaker brake. I get the same: (1.5 × 15 − 17.3) / 0.308 = 16.9 rad/s², 36 / (2 × 16.9) = 1.07 rad, times 0.4 m.
- STOPBOARD rule 3 says "brake first". That line is the one to change.

**7. Fast brake.**
- Confirmed: 20 ms (2.5 N·m) and 25 ms (5 N·m) are called maxima, with a varistor, and end when the brake has closed mechanically. No number is given for the time until the torque is there.
- Newer: Kendrion's High Torque brochure (file dated 12.11.2025, p. 8) repeats 20 and 25 ms, now under "coupling time". It does not call them maxima or define the end point.
- **Missing in the report:** the same page calls 2.5 and 5 N·m the minimum *guaranteed* static torque over the lifetime, once the brake is ground in. mayr p. 15 says his 4 N·m "cannot be guaranteed".
- 5 N·m × 15 = 75 N·m at the joint. That loads the gear harder than mayr's nominal 60 N·m, so this is a brake to study, not one to buy yet.

**8. Brake check.**
- I read the page through a tool that answers questions, not as raw text. Both versions say that the motors stay powered and hold the arm if a brake did not engage.
- Our researchers found that this robot uses a pin brake. A pin that has engaged holds. A friction plate that has closed may still slip. So the check does not carry over directly.

**9. Place of the brake.**
- mayr Classic size 120: 30 N·m and 2.66 kg (B.8980.EN p. 15). Size 80 on the motor: 4 × 15 = 60 N·m and 0.52 kg. The ratio is 5.1.
- The Kassow patent describes the toothed output brake as an addition. Claim 24 needs only an output brake. No claim needs both.

**Bench push.** The leaflet's factor 1.25 is for choosing a brake for a repeated test. BENCHDAY step 4 measures once how hard the brake holds. A cap at 3.2 N·m could not show whether the brake reaches its 4 N·m. Keep the slow rise, and stop when it slips.

## What I could not check

- The raw text of the UR page and of the patent. Both were read through a tool.
- Any measured grip time for this brake.
- Whether a standard for robots sets its own brake test. I did not open one.
