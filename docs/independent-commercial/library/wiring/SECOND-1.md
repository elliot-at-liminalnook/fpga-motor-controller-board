# Second look 1: do the sources say what the report says?

**Mostly yes. The five changes stand, four of them with corrections. High-strength wire at every plug is not proven for our cables, so test it before buying.** 2026-12-23. One of three independent reviews of [REPORT](REPORT.md), made without reading the other two.

We opened the data sheets, code, patches and result files in the project, and the public pages. Nothing was run. Web pages marked † were read through a converter that can lose details. "By hand" sums are ours.

## Verdicts

| Finding | The change | Verdict | Own evidence, in short |
|---|---|---|---|
| Change 1, finding 2 | Measure each drive's ground across the 10 Ω | **Uphold with correction** | `walk.py:165` does treat an open minus as "no power". The input must read both signs. With a CAN ground fitted it is blind at rest |
| Change 2, finding 1 | Move the health receiver's trip levels, or use a pair | **Uphold with correction** | Trip levels and pulse levels are right. The plug cited is not the one on the x1 |
| Change 3, finding 3 | Keep the CAN ground wire for now | **Uphold with correction** | The advice conflicts less than stated: TI and ODrive both attach conditions |
| Change 4, finding 6 | Clamp cables beside each plug | **Uphold**, with a better source | The drive's maker asks for strain relief himself |
| Change 4, finding 6 | High-strength alloy wire there | **Not upheld** as a rule | One patent owner's test of conductors. No plug, no crimp, no cable like ours |
| Change 5, finding 7 | Store the reset lead's voltage and warn on drift | **Uphold with correction** | Hidden only when the pull-up is below about 47 kΩ. The start test resets for real |
| 2, second part | With CAN ground, pulses end at 8 to 11 A | **Uphold with correction** | True for the x1 with contacts at their new limit. The range is wider |
| 4 | Do not rely on an r4.11 after a lost ground | **Uphold with correction** | ±14 V is right. The chip on the board is a TCAN334G |
| 5 | Compare real cable with 183 (or 151) pF per metre | **Uphold** | `circuits.json`, and TI's 10 to 50 pF per foot † |
| 8 | A short gap on the stop wire drops the load | **Uphold with correction** | "At latest 0.14 ms" can be about 0.17 ms |
| 9 | Halve the c1's pulse rate | **Uphold with correction** | The sum is right. The halved rate itself was never executed |
| Contradictions | Correct six lines in our pages | **Uphold** | All six lines say what the report says they do |

## Details

**Finding 1, health wire and ground shift.**
- TI SN74LVC1G17, SCES351Y, Table 5-1: the highest rising level is 1.92 V at 3 V and 2.74 V at 4.5 V. By hand at 3.3 V: 1.92 + 0.2 × 0.82 = 2.08 V. The report is right.
- `circuits.json` gives 2.54 V for a 66.7 µs step and 2.18 V for 33.3 µs. The firmware's default rates are 15 kHz (x1) and 30 kHz (c1), `bldc_servo_structs.h:505`. These match.
- **Wrong plug.** The sum uses the contact limit of the Amass XT60W-M and XT90PW-M. The x1 board file has an XT30PW-M.
- The number survives. An XT30U importer's sheet also gives at most 1.2 mΩ. It rates the plug at 20 A with 16 AWG wire. We did not open an XT30PW-M sheet.
- **The sum counts a little too much.** The drive's own plug carries one joint, 38.5 A, not 77 A. By hand: 77 × 4.04 mΩ + 77 × 1.2 mΩ + 38.5 × 1.2 mΩ = 0.45 V. The receiver sees 0.40 V, so 0.06 V is left instead of 0.02 V. The conclusion does not change.
- "Braking current as large as driving current" has no source. It is the assumption that matters most.
- The proposed 1.6 V and 1.0 V levels have no source and were not simulated. The shifted signal levels add up by hand.
- If a differential pair is chosen, its receiver has limits too. The SN65HVD35 works from −7 to +12 V and survives −9 to +14 V (SLLS665M, 7.1 and 7.3). A drive ground near 37.8 V is far outside both.

**Finding 2, open minus wire.**
- *No CAN ground, 12 W:* the report's 3.2 V ignores the voltage the resistor itself takes. By hand, V × (37.8 − V) ÷ 10 = 12 W gives 3.5 V. Same conclusion.
- *CAN ground fitted:* the 0.89 to 1.23 V of room is right for the x1. The **c1** pulse has a low level of 0.49 V, so it has 0.53 to 0.87 V of room. Its pulses end at about 5 to 8 A, or 180 to 300 W.
- *The 0.124 Ω is one point in a range.* JST's PH sheet gives 10 mΩ as the limit when new and 20 mΩ after environmental tests. With 20 mΩ contacts the x1 range is 6 to 8 A. With perfect contacts it is 12 to 16 A.
- **So the experiment's "change our minds" mark of 15 A is too close.** Good contacts alone could reach it. Record the wire's resistance with the result.
- *The new measurement:* at 5 W with a CAN ground fitted it reads about 16 mV. A 1 V limit trips near 8 A, no earlier than the accidental alarm. Its real gain is that it also works with a differential pair and while pulses are off.
- Braking reverses the sign, so the input must read below ground too.

**Finding 3, CAN ground wire.**
- *ODrive CAN guide* †: the two-wire advice is for an ODrive **Pro** whose isolation was removed by bridging R81. That is electrically like a moteus, but this step is our reasoning, not ODrive's. For the non-isolated S1 and Micro the same guide says the bus ground must join battery minus at the star point.
- *TI SLLA486C*, section 7: the question is about **isolated** nodes. It says two wires work while the common mode stays in range, and calls a third wire best practice in noisy systems. So TI is on both sides.
- *Sevcon Gen4, p. 31* †: asks for a common ground for all nodes. It does not say that this must be a wire in the CAN cable.
- *ST DS12288 Rev 6, Table 15:* −5 mA per pin. Right.
- *The 3.5 A in a healthy CAN ground wire* assumes that the far end of that wire sits at the star point. A wire between two drives on the same minus cable carries much less. State this.
- Keeping the wire until the test is done is still the right order, because removing it can put 0.37 A into a processor pin.

**Finding 4, r4.11.** SLLSEQ7F p. 5 gives ±14 V and p. 8 gives ±12 V working range. Both r4.11 schematics in the vendor folder name a **TCAN334G**, not the TCAN337G that the file name suggests. The same sheet covers both parts.

**Finding 5, coupling.** 183.2 pF per metre is in `circuits.json`, for three leads switching together over 2 m. 183 × 37.8 ÷ 45.8 = 151. TI's 10 to 50 pF per foot is for ribbon cable and similar wires. Its top end, 164, passes the 151 limit. The forum report † also says a two-stage filter helped noticeably, which the finding leaves out.

**Finding 6, clamp and alloy.**
- *For the clamp:* the maker's `docs/guides/electrical-setup.md`, line 50, says the XT30 is not rated for significant force and asks for strain relief wherever cables may flex. This is a direct source for our exact plug. Cite it instead of the patent.
- *For the alloy:* the numbers are in the patent † (20 and 21 for copper, 74 and 99, 400 and 413). They are in the table headed "Table 1". "Table 1.0" holds only the test settings.
- They are **cycles**, not bends. One cycle is 120° one way and 120° back, with 0.88 lb (0.4 kg) hanging on the wire.
- The samples are described as centre conductors, not finished cables. The patent's owner sells cable.
- We found nothing on how such wire crimps in a JST GH, PH or ZH contact. Clamp first. Try alloy wire on a bench before making it a rule.

**Finding 7, reset lead.**
- 10.7 and 42.6 kΩ are right for a 25 kΩ pull-up (`limits.py`, lowest healthy share 0.83; DS12288 Table 58, low below 0.3 × supply).
- By hand the hidden range shrinks with the pull-up: 17.1 to 27.6 kΩ at the typical 40 kΩ, and nothing above about 47 kΩ. The sheet allows 25 to 55 kΩ.
- "Can pass today's check" is true for the check **while running**. The start test pulls the reset lead and looks for a silent drive (`walk.py:287`, STOPBOARD "Test at every start"). A lead too worn to reset should be caught at the next start.
- The change is cheap and worth having. It is not urgent.

**Finding 8, stop wire gap.** The patch needs two high readings in a row, so 0.067 ms on an x1 is right. The latest moment depends on the longest step. `nuisance.json` has an x1 step of 0.103 ms on a busy bus with field weakening. By hand 0.103 + 0.067 = 0.17 ms. The contact gaps † are 1.23, 0.61 and 1.3 ms out of eight, on a high-speed board connector (Amphenol Paladin) shaken by 1 mm along its mating direction. We did not find "half-pulled" in the text. It says nothing about our plugs.

**Finding 9, half rate.** `nuisance.json` has 58.69 µs for the c1. 0.0587 + 0.0333 = 0.092 ms, against 0.17 ms for the fastest timer. Even two slow steps in a row give 0.117 ms. The report labels this "executed firmware", but only the present rate was executed.

**Contradictions table.** We opened STOPBOARD lines 98, 204, 205 and 220, GUARDPACK 289, FAULTWIRE 152 and `walk.py:165`. All read as the report says.

## Not checked

- Vertiq's bonding result was read only through the converter. It matches the report's wording.
- The Figure report, the FRC checklist and thread 9043 were not opened. No change rests on them.
- No measured ground shift, cable coupling or plug flicker exists for this robot. Every margin above is a hand sum or our simulation.
