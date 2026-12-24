# Second opinion 1: are the sources right?

**The quoted numbers are nearly all in the sources. Three conclusions drawn from them need correcting before anyone acts:**

1. **Finding 4 blames the wrong pass mark.** A 12% gap like the published one would pass the torque-per-ampere mark. It would fail the flange mark instead, and the kit would then say "advice to buy overturned" about a healthy drive.
2. **Finding 5 partly counts motor drag twice.** Our borrowed friction already contains the drag of the motor it was measured with.
3. **Finding 6 leaves out a third robot in the same table.** Its fitted delay is 0.0 ms.

Reviewer 1 of 3, lens: source. Written 2026-12-23. Nothing was run or measured. I did not read the other second opinions. "Ours" means simulation or hand sum.

## Verdicts

| Finding | Change it asks for | Verdict | My evidence |
|---:|---|---|---|
| 1 | Empty the arm's whole reach; treat 81 to 114 mm as no clear space | **Uphold** | All three sums redone: 98, 145, 208 mm. Brake sheet p. 15 confirms 4 N·m, "very likely" but not guaranteed, −30% only from 100 to 120 °C |
| 2 | Ten cool and ten warm brake stops, not two | **Uphold with correction** | Tables confirmed. They support "more than two, in a row", not the number ten. "Warm" needs a stated temperature |
| 3 | Record how the arm arrived before reading holding current | **Uphold** | Sum redone; stored rows show 14.72 A and 13.02 A above the locked 12.9 A |
| 4 | Add a fixed error in torque per ampere; pass mark in line 63 is too narrow | **Uphold with correction** | Both papers confirmed. The mark at risk is line 70, not line 63 |
| 5 | Add motor drag; pass mark in line 67 is too narrow | **Uphold with correction** | Vendor lines confirmed. Range is selective, and part is counted twice |
| 6 | Add a delay for each machine | **Uphold with correction** | 7.5 ms on two robots, **0.0 ms on the third** |
| 7 | Keep our friction law; no neural network first | **Uphold with correction** | Numbers confirmed. One label is wrong: 4.98 mm already includes direction |
| 8 | Check the hand sum against the 40 machines | **Uphold** | 98 against 102.9 mm is 4.8%. It checks arithmetic, not reality |
| 9 | Do not call a brake stop short | **Uphold with correction** | Cobot table confirmed in two manuals. The arm paper also says its general behaviour was correct |
| Table | "Two or more outside mean the model is wrong" | **Uphold with correction** | The file says "an estimate **or** the model is wrong" |
| Table | `EVIDENCE-MECHANICS.md` 34 on separate test data | **Uphold** | Paper, section III-D: a separate moving test, 0.28 then 0.061 N·m |
| Table | Damping near 5 on ANYmal is probably real | **Could not settle** | The fit gives 4.3 to 5.5, but the authors lump several effects into it |

## Details

### Finding 1: the sums hold

- **Light example.** Free fall: (17.28 − 2.66) ÷ 0.308 = 47.5 rad/s² for 21 ms, 0.109 rad. Half grip 0.039 rad. Full grip 0.097 rad. Sum 0.245 rad × 0.4 m = 98 mm.
- **4.4 kg at the hand.** 0.103 + 0.035 + 0.224 = 0.362 rad = 145 mm.
- **The same, 2.8 N·m brake.** 0.103 + 0.035 + 0.383 = 0.521 rad = 208 mm. Before full grip: 0.138 ÷ 0.521 = 27%.
- **Brake speed is no extra penalty.** The motor reaches about 5.7 × 15 = 86 rad/s, or 820 rpm. Sheet p. 16 gives full dynamic torque up to 2,500 rpm for size 80.
- **Limit of the case.** 208 mm needs a brake at 100 to 120 °C. The sheet calls 0 to 60 °C the suitable range without reduction. It is a hot-brake case, not the normal one.
- Source: mayr B.8981.EN, 15/11/2022, pp. 15, 16, 18. A web search found no newer edition; that search was short.

### Finding 2: right direction, wrong picture of "warm"

- **The railcar numbers are exact:** 91.0, 100.0, 103.3, 101.0 m; model errors 0.1, −6.7, −8.1, −9.7 m ([Table 14](https://www.mdpi.com/2624-8921/7/3/101), read through a page tool).
- **The starting speeds differed:** 52.7, 53.5, 53.8, 52.7 km/h. Stops 1 and 4 had the same speed, and stop 4 was 101.0 ÷ 91.0 = **11% longer**. So "7 to 10%" is the model's miss. The drift itself is 7 to 11% after correcting for speed squared.
- **The cobot spread is right.** I recomputed all 21 cases: middle 6.4%, worst 59.24 ÷ 188.72 = 31%. These are category 1 stops, where the motor brakes ([manual](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/stopping_time_distance)).
- **Our brake will not warm up from the stops.** Card A's flywheel holds ½ × 8e-4 × 70² = 2.0 J. In a 0.52 kg brake that is about 2 ÷ (0.52 × 460) = 0.008 K per stop (460 J/kg·K is a textbook value for steel). The rubbing surface gets hotter for a moment, but the body does not.
- **So state a temperature.** The torque steps in the sheet start at 60 °C. A "warm" set below that tests nothing the maker describes. The heat must come from the coil or from outside.
- **Ten in a row is within the sheet.** Page 16 allows 200 J a stop for 1 to 10 stops in succession. Pause between the two sets.

### Finding 3: upheld

- (16.51 − 2.57) ÷ 1.225 = 11.4 A and (16.51 + 2.57) ÷ 1.225 = 15.6 A.
- `joint/predictions/first-heavy-joint.json`: the two highest of the 40 stored machines are 14.72 and 13.02 A.
- The locked text says only "while holding 0.3 rad above level". It names no way of arriving.
- This rests on our friction law. It is not a measurement.

### Finding 4: the gap is real in print, but it hits another line

- **Confirmed.** U8 motor: 0.141 N·m/A from torque, 0.137 from voltage ([Lee, section III-B](https://par.nsf.gov/servlets/purl/10297861)). RI50 with moteus r4.5: 0.105 ± 0.002 and 0.094 ± 0.002 ([section 4](https://arxiv.org/abs/2202.12395)).
- **Both gaps have the same sign.** The torque test read higher than the voltage test. The report's "±" is wider than its evidence.
- **The gap may be partly a measuring error.** The RI50 authors blame an imperfect voltage waveform. Their current came from the drive itself.
- **Why line 63 is not the problem.** The kit gets torque per ampere from electrical power while turning (`studies/benchday/fits.py`, `magnets`). That is the voltage kind of test. The 0.083 label also comes from the speed constant, 8.27 ÷ 100. Both sides of that comparison are the voltage kind, so this gap would not show there.
- **Where it does show.** The flange and the weighed arm see real torque. With 12% more real torque, motor torque through the gear ÷ flange torque reads 1 ÷ 1.12 = **0.89**. BENCHDAY line 70 passes 0.93 to 1.07.
- **What the kit would then say.** If magnets, ratio and flange pass, `judge.py` reports "drive reads current wrong", and the page says **ADVICE OVERTURNED**.
- **Corrected change:** before bench day, add a third explanation to that rule: the motor's two constants differ. Settle it with the weighed lever and an outside current probe. Do not widen line 63 on this evidence.
- Type: code reading and hand sum. Confidence: high for the route through the code, medium that a real M8325s has such a gap.

### Finding 5: drag exists, its size is overstated

- **Confirmed** in `vendor/moteus/docs/mpat.html`: 0.1272, 0.0300 and 0.01289 N·m, each marked as measured in July 2025. Speed part: 0.001829 × 15² ÷ 6.283 = 0.065 N·m·s/rad.
- **Four more motors in the file were left out.** Scaled the same way, by weight to 0.84 kg and × 15:

| Motor in the same file | Weight | At our joint |
|---|---:|---:|
| gbm5208 | 0.193 kg | 0.54 N·m |
| hoverboard350 | 4.26 kg | 0.26 N·m |
| dcws500 | 1.302 kg | 0.18 N·m |
| ht1105 | 0.008 kg | 0.10 N·m |

- So the file supports **0.1 to 2.5**, not 0.8 to 2.5. The nearest motor in size, the MAD 8318, does give 2.5.
- **Part is counted twice.** The AK80-9 authors fitted output torque against motor current ([Eq. 3](https://arxiv.org/abs/2110.01562)). Their 0.37 N·m therefore includes their own motor's drag. Adding a full motor drag on top of our 0.61 overstates the total.
- **Line 67 is still too narrow.** The kit fits one fixed friction for motor and gear together. 0.61 + 0.8 = 1.4 N·m, and even 0.61 + 0.54 = 1.15, are above its limit of 1.
- **Corrected change:** replace, do not add. Use one combined fixed friction, wide, until a bare-motor spin measures the motor's share.

### Finding 6: true for two of three robots

- [Table 5](https://arxiv.org/html/2509.06342v1), asked for twice through a page tool: Tytan 7.5 ms, ANYmal 7.5 ms, **Minimal 0.0 ms**. The paper describes Minimal as real hardware, small and mostly 3D-printed.
- The paper calls the delay "lumped". Robot control and logging ran at 400 Hz, so one step is already 2.5 ms.
- Our 0.3 ms is only the bus frame. `joint/host.py` line 6 also has 2 ms between orders. "Ours is 0.3 ms" understates what we model.
- 4.7 rad/s × 0.0075 s × 0.4 m = 14 mm is right.
- **Corrected change:** the card's range should start at zero, or at our 0.3 ms, and the report should name the third robot.

### Finding 7: numbers right, one label wrong

- [Table II](https://arxiv.org/abs/2606.15997) confirmed: 1.54 to 0.36 and 1.89 to 0.38 N·m. The reference is calculated gravity, not a torque sensor.
- [Table I](https://arxiv.org/abs/2612.10060) confirmed: 14.29, 4.98, 2.27, 2.08 mm, for one public servo arm.
- **The caption says the 4.98 mm model already has load friction by direction.** The step to 2.27 adds limits for sticking, also by direction. The report calls that step "direction".
- **The step does not always help.** On a second arm with weights, the same table gives 1.87 mm before it and 2.12 after.
- Our law is fixed plus load friction by direction. It matches the 4.98 model, so the table supports it and hints that sticking is the next thing to add.

### Finding 9: right number, one half of a sentence missing

- [Elite EC66, p. 63](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63), and p. 126 of [another edition](https://www.manualslib.com/manual/1928812/Elite-Ec66.html?page=126): shoulder 0.60 rad, 500 ms, category 0, 6 kg, full reach. The page prints "180" without a readable unit.
- The page does not say "brakes only". That is the usual meaning of category 0, not a statement on this page.
- [Dietz and Verl](https://search.isc.ac/inventory/49/3414969.htm): the abstract says the overall behaviour is correct, and the match "is still not satisfying". "Distrusted its own model" is too strong.
- An earlier paper from the same group compares a braking model with a KUKA KR 16. Its record refused access, so its error is unverified.

## Not checked

- The industrial-arm papers beyond their abstracts.
- Whether the M8325s has any gap between its two torque constants. No source found.
- The railcar, cobot and delay pages were read through a page tool, which is weaker than reading the page. The five papers under findings 4, 5 and 7 were read as text.
