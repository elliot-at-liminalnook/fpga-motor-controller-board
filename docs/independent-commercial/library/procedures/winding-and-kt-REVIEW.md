# Review of winding-and-kt.md: low danger, but a wiring mistake can be read as a bad motor

2026-12-23. Desk review of [the procedure](winding-and-kt.md). Nothing was powered or measured. Sums are by hand.

**Verdict**

- **Danger is low.** No drive, battery or arm is connected, and 2 V at 5 A is at most 10 W. We found no route to a fire and no supply back-feeding hazard.
- **Wrong answers are the real risk.** Two "Fail" rows also catch common set-up mistakes. One of them can wrongly reject the motor or the 15:1 gear.
- **Fix the three "must" items first. Even then the page is not approved for use.**

## Must fix

**1. "Fail" above 349 mV has no check for a bad connection.**
- Every error of this kind reads high: the voltage clips touch the current clips, or sit on the wrong side of them.
- Example: 11 mΩ of extra contact and lead turns 240 mV into 5 A × 59 mΩ = 295 mV. 22 mΩ gives 350 mV, which the page calls "15:1 fails".
- The pairs can still agree, because the same mistake is made three times. The "pairs differ" row then stays silent.
- *Fix:* first measure a known resistor of about 50 mΩ, 1 % or better, with the same clips and current. Accept the set-up only if it reads right within 3 %. Repeat the motor at 2 A: the millivolts must fall to 0.4 times. Give no "Fail" verdict without both.
- *Limit:* the 2 A repeat does not catch a clip in the wrong place. Only the known resistor does.
- *Confidence:* high (circuit reasoning).

**2. "Fail" below 0.0725 N·m/A catches reading mistakes too.**
- The integral must be read from its lowest to its highest point. Read from the middle to the top, it gives half: 0.083 becomes 0.042, "Fail".
- Using RMS in the "second look" gives 0.059, also "Fail".
- A probe on 10× with the scope on 1× gives 0.0083, also "Fail". The page looks for a probe mistake only **above** 0.091.
- *Fix:* below 0.0725, say "suspect the set-up first". Require three things before blaming the motor: the area and the peak method agree within 3 %, the scope check is repeated, and part 4 agrees.
- *Confidence:* high (arithmetic).

**3. The scope check in step 3.2 can build in an error of about 4 %.**
- The scope's offset may be 0.1 division + 2 mV. At 200 mV per division that is 22 mV, or 4.4 % of the 500 mV test voltage. Source: [Rigol DHO800 data sheet](https://static.rapidonline.com/pdf/10-4762_v1.pdf), "DC Offset Accuracy", printed p. 7 (maker's specification).
- The page says "swap and repeat" but not what to do with the two readings. One reading alone breaks the stated ±3 %.
- *Fix:* read both ways round, keep the signs, and use correction = (difference of the two meter readings) ÷ (difference of the two scope readings). The offset then drops out.
- *Confidence:* high.

## Should fix

**4. Set the scope channel to DC coupling, in writing.** AC coupling, which removes slow signals, is a normal menu choice on this scope (same data sheet, p. 7). At only 10 cycles per second it could lower the wave. The size is unverified: we did not find the cut-off figure.

**5. 100 ms per division may start ROLL mode, a scrolling display.** The data sheet offers it from 50 ms per division (printed p. 8). Whether the integral works in it is unverified. *Fix:* say "stop the recording, then read", and try it on the 0.5 V test first.

**6. The twitch is up to twice as large as stated.** The rest position is at most 9 degrees away, but the shell swings past it. Without friction it could travel almost 18 degrees, or 14 mm at the rim, not 7 mm. The energy is at most 2 × 0.48 N·m ÷ 20 = 0.05 J, so this is a surprise, not an injury.

**7. A second twitch is normal, but the page says "stop at once".** Swapping the leads reverses the pull, so the shell may jump again. Changing to the next pair does the same. The shell may also rock a few times before it settles. *Fix:* expect one short jump at every "output on". Stop only if it keeps moving or moves later.

**8. The 40 °C stop cannot be watched with one meter.** The meter is reading millivolts, and hands must stay off. *Fix:* use a second meter on the sensor, or read it between runs and limit each run to 60 s. At 1.2 to 1.6 W the risk is small.

**9. Lead length is missing from the ±3 %.** Copper of 3.3 mm² has about 5.2 mΩ per metre (1.72 × 10⁻⁸ Ω·m ÷ 3.3 × 10⁻⁶ m²). Two leads of 0.2 m would add 2.1 mΩ, or 4.3 % of 48 mΩ. The real length and thickness are unverified. *Fix:* write down where the clips sit and the lead length. State whether the maker's 24 mΩ includes leads: it does not say.

**10. Warn about screw depth on the turning side too.** Knob and bar use M3 screws in the shell's top face. The page's depth warning stands only beside the mounting screws. No published depth was found for either side. *Fix:* measure the depth there too, and pick screws that stay shorter.

**11. The scope's ground clip is tied to earth.** Step 3.2 swaps plus and minus. If the supply's minus is also earthed, through a link or a USB cable, the swap shorts the supply. At 0.1 A this is harmless, but the reading is wrong. *Fix:* no earth link and no USB cable on the supply. Whether this Korad's output floats is unverified: its manual could not be opened.

**12. Part 4 has no lower stop except the scale.** If the scale slides out, the bar drops. *Fix:* add a second fixed peg a few millimetres below the lowest bar position.

**13. Check the voltage setting before every "output on".** At 1 V a clip that falls off is harmless. After a wrong button it may not be 1 V. *Fix:* read the set voltage each time, and do not use the supply's memory buttons.

## Wrong or incomplete numbers

| Place | Says | Should say |
|---|---|---|
| Safety, rim movement | up to 7 mm | up to about 14 mm, with overshoot |
| Uncertainty of H | 7 % | 7 % only if voltage and torque agree. "Agree" in part 4 allows 6 % in Kt, which is 12 % in H |
| H marks 3.79 and 4.93 | the 30 % question is open | The same question is open for the 10 % taken off Kt. If a measured Kt replaces it, the marks become 4.68 and 6.08 |
| H, use of Kt | from a slow turn, no current | The joint needs about 20 A. Torque lost at that current is not in H |
| 52.6 K | "the heat allowance" | 70 K of real rise, 40 to 110 °C, already reduced for warm copper: 70 ÷ (1 + 0.0039 × 85) = 52.6 K. So a 25 °C resistance is the right input |
| "One user's drive", 320 mV | reads as this motor | The post names no motor. It is a drive's own reading, so cables and transistors may be included ([heat/m8325s](../heat/m8325s.md), finding 3) |

*The two new marks:* 52.6 ÷ (3.81 × 1.507²) = 6.08, and 6.08 ÷ 1.3 = 4.68.

## Checked and found right

- 240, 261, 320 and 339 mV; 3.48, 4.65, 3.79 and 4.93; 1.507 N·m; 20.8 A against 20.2 A.
- The factors 8.66, 2.757, 8.27 and 1.155; 9.58 mV·s; 293 g; the sensor table.
- Fluke 115: 0.5 % + 2 counts on millivolts, 1.0 % + 3 counts on amperes, 10 A without a time limit ([users manual](https://intranet.ee.ucl.ac.uk/facilities/teaching-lab/flukedmm.pdf), printed pp. 12 and 22 for current). 5 A is well inside.
- moteus uses the same meaning of rpm per volt: speed over peak voltage between two leads (`moteus_tool.py:2667-2670`). `--cal-force-kv` does limit the set-up to one turn each way (`calibration.md:38-44`).
- DE-5000 at 10 kHz: accuracy is given for the 200 µH range and not for the 20 µH range, as the page says.
- Turning the motor by hand makes about 0.3 V and the supply is away, so nothing is back-fed.

## Not checked

- Prices, stock, and the Brymen figures.
- The Korad manual (three copies refused or timed out) and the full Rigol manual (its link now leads to the home page).
- The shop page (refused us). The screw circles therefore rest on the procedure and a search listing.
- Whether the steps work in practice. Nobody has tried them.

## Experiment card

- *Question:* does the four-wire set-up read a known resistor correctly? *Why:* without it, a clip mistake looks like a bad motor.
- *Method:* 50 mΩ, 1 % resistor rated for at least 3 W, in place of the motor, 5 A. *By hand:* 250 mV, 1.25 W.
- *Changes our minds:* outside 242 to 258 mV. *Load:* hardware, no motor. *Priority:* 1, before part 1.
