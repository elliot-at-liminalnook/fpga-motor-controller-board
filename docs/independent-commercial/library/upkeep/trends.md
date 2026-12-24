# Which slow changes can drive data show before a joint fails?

> **Corrected later. The [report](REPORT.md) counts where this page differs.**
> - Play is the best *candidate*, not a proven sign. Stiffness should be measured with it.
> - The play test is not software only: the stop board's message holds no joint angle. Try the drive's second sensor input first.
> - F11 does not apply to the x1. It carries an MA600, whose register list shows no field strength.
> - The 35 mrad of play is one user's report. Our model uses 10 mrad.
> - F8: opening time doubles at the largest gap the coil can pull, which is not said to be the wear limit.

**Play in the gear is the best early sign for our joint, because we read an angle on both sides of the gear.** Friction comes second, and only at a known temperature. In one published test a cold gear dragged 70% more than a warm one. That can hide wear or look like it.

| Slow change | Can our drive data show it? | Best evidence found | Main trap |
|---|---|---|---|
| Play | **Yes, directly**, from motor angle and joint angle | Grew steadily for 57 h in a printed gear while friction showed no lasting trend (F1) | Needs the load to change side |
| Friction | **Yes, in a repeated slow test** | Wear tests on industrial arms (F3). Two other life tests saw no useful friction trend (F1, F2) | Temperature, load, grease |
| A brake that drags | **Yes, as extra torque** | One faulty wrist needed twice the torque (F6) | Looks like gear friction |
| Brake wear | **Probably, from the coil current at which the plate moves** | Two makers' patents, one maker's wear rule (F7 to F9). No open test data | Coil temperature, if you trend voltage |
| Winding or connector resistance | **Yes, at standstill and cold** | Physics, and one published simulation with a very large fault (F10) | 1 mΩ looks like 11 °C of copper |
| Weakening angle magnet | **The chip knows, but moteus does not read it** for the AS5047P (F11) | Chip data sheet, code reading | A slipped magnet gives no slow warning there |
| Bearing damage | **Not reliably** | Published successes mostly used vibration sensors (F4) | Needs an added sensor |

**Nobody has published how early such a warning comes on a small robot joint, or how often it is false.** We searched for legged robots, humanoids, cobots and small servos. FANUC says "several weeks" for its own arms, without a false-alarm rate (F5).

**A trend is a service hint. It does not replace the brake push test, the current checks or the stop boards.**

Written 2026-12-23. We have built and measured nothing. "By hand" means our arithmetic from the project's estimated joint.

## Words

- **Play (backlash):** free movement between gear teeth when the load changes direction.
- **Friction:** torque lost in the gear and bearings. *Viscous* friction grows with speed.
- **Trend:** the same measurement repeated over weeks and compared with that joint's own healthy value.
- **Release current:** the coil current at which a spring brake's plate starts to move.
- **mrad:** a thousandth of a radian, 0.057°.
- **Vibration sensor:** a small accelerometer on the gear housing.

## What it would change in our design

No new board and no custom drive. All of it is software, a log and a test routine.

1. **Add one short health test per joint,** at start-up when the robot has stood long enough to be at room temperature. Do it only with the arm supported or hanging:
   - **Resistance:** two current levels at standstill, at three electrical angles.
   - **Play:** push gently one way, then the other, at the same pose. Read motor angle ÷ 15 minus joint angle.
   - **Friction:** turn slowly both ways through the same range. Take half the difference in current. Gravity and a constant current error cancel.
   - **Brake:** record the coil current while it opens.
2. **Log temperature with every value.** Compare only values within about 5 °C, or repeat the test warm.
3. **Trend the brake's release current, not its release voltage** (F8). It needs faster sampling than 0.5 ms (F7).
4. **Ask moteus for full-precision numbers.** The two-byte forms move in steps of 0.1 A and 0.1 V. Gear friction without load is only about 0.49 A by hand, so one step is 20% of it.
5. **Ask for service only after several tests in a row agree.** See the false-warning sum below.
6. **Keep the healthy record with the joint, not with the drive.** After a drive swap, take a new one. A different current scale looks like changed friction.

**How many false warnings?** 24 joints × 5 values = 120 comparisons a day. If each is wrong 1% of the time, that is 1.2 false warnings a day. Three in a row would make it 120 × 0.01³ = 0.00012 a day, but only if the errors are independent. Temperature errors are not, so the real figure lies in between and is unknown.

## Findings

**F1. In a robot-like gear test, play grew while friction showed no lasting trend.**
- **Value:** play grew 250 ± 30 µrad per hour per actuator, almost straight, for 57 h. Efficiency fell 3.5% in the first 8 to 10 h, levelled off, then came back to nearly its first value. Damping showed no clear trend: 76 ± 12 and 41 ± 8 mN·m·s/rad at two speeds.
- **Conditions:** two 3D-printed 7.5:1 planetary actuators, back to back, replaying a walking robot. No failure.
- **Source:** [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), section 4.5 and figure 6.
- **Type:** measured. The authors assumed that stiffness did not change.
- **Confidence:** high for this gear, low for steel gears.
- **Affects:** `topics/TELEMETRY.md`. [Play](../gears/play.md) finding 7 has the play figure, but not that efficiency failed to show it.

**F2. Harmonic gears were run to failure, and friction gave no warning.**
- **Value:** the authors saw no trend in friction torque or starting torque. Play and angle error grew. Efficiency drifted down slightly, then dropped at failure.
- **Conditions:** five 75:1 gears. Three failed after 6.0 to 8.0 h at 100 N·m. Two had the load lowered in steps and failed after 8.33 and 166.9 h. Rated load is 50 N·m. Friction was measured without load.
- **Source:** [Machines 2025, 13(10), 918](https://www.mdpi.com/2075-1702/13/10/918), sections 3.3, 4.1, 5.1 and conclusion 4.
- **Type:** measured. The before-and-after values are only in figures, which we could not read.
- **Confidence:** medium. The gear type is not ours, the overload was heavy, and no statistics are given. The authors say the grease stayed good, so the test says nothing about lost grease.
- **Affects:** any plan to use friction as the only sign.

**F3. Friction does carry wear information, but temperature moves it as much.**
- **Value, wear:** wear tests at ABB and Linköping changed the friction curve. Their estimator could follow wear when load and temperature were in its model. In their simulated comparison of three detection methods, temperature and payload error disturbed the result most.
- **Value, temperature:** joint 3 of an EFORT ER3A-C60 had up to 70% more friction cold than warm. It settled after about 1.5 h. On a UR5, half an hour of warm-up cut viscous friction by 17% on average, from about 22 to 26 °C up to 33 to 40 °C. On a UR3 it was 20%.
- **By hand:** 17% over roughly 12 °C is about 1.4% per °C. A 5 °C mismatch moves viscous friction by 7%.
- **Sources:** [IFAC 2014 paper 1574](https://skoge.folk.ntnu.no/prost/proceedings/ifac2014/media/files/1574.pdf), abstract and section 6. [Bittencourt and Axelsson 2014](https://manuscript.isc.ac/inventory/49/26420.htm), abstract only. [ABB patent US10539499B2](https://patents.google.com/patent/US10539499B2/en), which calls the two effects comparable. [I-RIM 2022](https://zenodo.org/records/7531322/files/file.pdf), figure 1. [Robotics 2021, 10(3), 83](https://www.mdpi.com/2218-6581/10/3/83), table 4.
- **Type:** measured, except the comparison of methods, which is simulated.
- **Confidence:** high that temperature matters this much. Medium that wear can be separated on a small joint. No source gives the friction change from wear as a plain number.
- **Affects:** `topics/TELEMETRY.md` lines 148 and 160.

**F4. A half-year wear test on a real arm shows how weak the signs can be.**
- **Value:** one joint of a KUKA KR16 ran day and night for 28 weeks. After 12 weeks nothing had visibly changed. Around week 14 its gear leaked oil. Three days with about half its oil brought no significant change in performance. The final anomaly detector reached 98.5% accuracy with nine features. **Eight came from vibration sensors. The one current feature came from the other joint.**
- **Source:** [University of Sheffield AMRC](https://eprints.whiterose.ac.uk/213611/1/Equipment%20Health%20Monitoring%20for%20Industrial%20Robotic%20Arms.pdf), sections IV to VI and table III.
- **Type:** measured, one robot, no natural breakdown.
- **Confidence:** high for the story, low for the 98.5%. Features and threshold were picked by trial and error, and one robot's own slow drift can flatter such a score.
- **More of the same:** two ABB gear wear tests that ran three months and about a year also used only accelerometers ([Applied Sciences 2021, 11(21), 10403](https://www.mdpi.com/2076-3417/11/21/10403)). The papers give no warning time in days.
- **For motor current:** two studies on test equipment sorted good and damaged gears with 96.7% ([JCDE 2022](https://academic.oup.com/jcde/article/9/2/417/6537181)) and up to 100% ([PHM Europe 2026](https://papers.phmsociety.org/index.php/phme/article/download/4957/2855)). They compared known states. They did not follow one gear until it failed. The first used 12,800 samples a second and does not say that test units were kept apart from training units.
- **Affects:** `topics/TELEMETRY.md`. A 1 kHz log is not shown to be enough for bearing damage.

**F5. One large maker sells friction-type warnings, with a claimed lead of weeks.**
- **Value:** reducer faults notified "several weeks before" failure, from motor torque analysis.
- **Source:** [FANUC ZDT brochure](https://www.fanuc.co.jp/en/product/catalog/pdf/robot/ZDT(E)-05.pdf). A [Linköping press release](https://www.mynewsdesk.com/se/linkopings_universitet/pressreleases/han-kan-kolla-hur-roboten-maar-1058201) says weeks or even months for its method.
- **Type:** vendor claim and press release. Neither gives a false-alarm rate.
- **Confidence:** medium that it works on large arms that repeat one program. Low for a walking robot, which rarely repeats a motion exactly.
- **Affects:** supports a fixed test move instead of watching normal work.

**F6. A brake that no longer opens fully shows up as torque, not in its coil resistance.**
- **Value:** total torque of joint 5 was 119%, 119% and 100% higher than with a new wrist, at 0%, 15% and 90% load. The brake coil read 15.4 Ω in both the good and the bad brake.
- **Conditions:** ABB IRB 6400r. Its brake uses permanent magnets. The magnets had weakened, so the brake dragged all the time. The same study counted 57 failures of joint 5 in more than 600 robots over 15 years.
- **Source:** [Applied Sciences 2020, 10(21), 7883](https://www.mdpi.com/2076-3417/10/21/7883), table 2, sections 3.2 and 4.
- **Type:** measured, one bad wrist against one new one. No slow history was recorded.
- **Confidence:** high that drag is visible. Low that it transfers in size: our mayr brake uses springs.
- **Affects:** `topics/STOPBOARD.md`. A coil resistance check alone would have passed this brake.

**F7. The dip in brake current comes 4 to 8 ms after switch-on. It does not last 4 to 8 ms.**
- **Value:** drop of 0.15 to 0.37 A, 4 to 8 ms after voltage is applied. The patent calls this time "very short". Wear moves the drop later and to a higher current.
- **Source:** [Kawasaki US10994412B2](https://patents.google.com/patent/US10994412B2/en), description of figure 6.
- **Type:** vendor claim. The number of brakes was not visible to us.
- **Confidence:** medium. We read it through a summarising tool, asked twice, and got the sentence itself.
- **Affects:** [detect.md](../brakes/detect.md) lines 86 and 89. The width of the dip is unknown, so reading every 0.5 ms may miss it. Our brake is larger and opens in about 70 ms, so its dip will differ.

**F8. Our brake's wear limit is a voltage on a warm brake. The current is steadier.**
- **Value:** release voltage at most 90% of 24 V, so 21.6 V, on a warm brake. Opening time doubles by the end of the wear range. For size 80 that is 70 to about 140 ms. The published times carry ±20%.
- **Source:** mayr B.8981.EN (2023-11), pp. 18 and 26. Coil power 60.6 W at 24 V, p. 15.
- **Type:** maker's specification.
- **By hand:** the coil is 24² ÷ 60.6 = 9.5 Ω. We assume that this is at 20 °C. At 120 °C, copper gives 9.5 × 1.39 = 13.2 Ω. A brake at its limit then releases at 21.6 ÷ 13.2 = 1.63 A. The same worn brake at 20 °C releases at 1.63 × 9.5 = 15.5 V. **So 15.5 V cold and 21.6 V hot can be the same wear.** This assumes that the needed current does not itself change with temperature.
- **Confidence:** high for the maker's rule, medium for the sum.
- **Affects:** detect.md F5, `topics/STOPBOARD.md`.

**F9. Patents trend the brake's release point over months, but give no test data.**
- **Value:** one example rises from 24 to 25 V in six months, with failure set at 30 V. By hand: (30 − 25) ÷ 1 V per half year = 2.5 years, the 30 months that the patent states. It decides "released" from motor current, by checking whether the motor turns freely.
- **Source:** [US9933034B2](https://patents.google.com/patent/US9933034B2/en). mayr's own patent, [US11869713B2](https://patents.google.com/patent/US11869713B2/en), compares the coil's energy before and after the plate moves. In the text we read, it does not mention a temperature correction.
- **Type:** vendor claim, worked example, not a measurement.
- **Confidence:** high that the idea exists, low for any rate. Check patent rights before selling anything that uses it.
- **Affects:** `topics/STOPBOARD.md`.

**F10. Resistance can show a loosening connector, but only cold and at three angles.**
- **Published:** one paper separates a bad connection from a shorted winding, in simulation only. It adds 0.1 Ω to a motor of 20.8 mΩ, about five times the winding ([Hu and others, 2019](https://eprints.whiterose.ac.uk/id/eprint/147873/1/JOE.2018.8253.pdf)). That is far from an early sign. We found no paper with a smallest detectable value in milliohms for a small drive.
- **By hand, temperature:** our model motor is 24 mΩ, plus 3.1 mΩ of path. Copper adds 0.0943 mΩ per °C. So 1 mΩ of bad contact looks like 1 ÷ 0.0943 = 11 °C.
- **By hand, angle:** current along phase A sends half of it back through B and C. An extra r in phase A then reads as ⅔ r. In B or C it reads as only ⅙ r. moteus's own calibration tests one angle only, so it is four times less sensitive to two of the three wires.
- **By hand, three angles:** the difference between angles is ½ r. All three phases warm together, so temperature mostly cancels. For 1 mΩ at 20 A that is 0.5 mΩ × 20 A = 10 mV.
- **Why care:** 5 mΩ in one phase at 60 A peak makes ½ × 60² × 0.005 = 9 W in a small connector.
- **Source for the code:** moteus `lib/python/moteus/moteus_tool.py` lines 2054 to 2159, at `dfd74db`. It sends `d pwm 0`, a fixed angle.
- **Type:** code reading, estimate, and one simulated paper. **Confidence:** high for the code, medium for 10 mV being readable. Dead time and switch resistance disturb it.
- **Thermistor trap:** [the heat page](../heat/m8325s.md) says that this motor's sensor and moteus use different constants, so it reads low when hot. A hot comparison would show resistance that is not there. That is another reason to test cold.
- **Affects:** `COMMISSIONING.md`, `topics/FALSESTOP.md`.

**F11. The angle chip measures its own magnet, but stock moteus does not ask.**
- **Value:** the AS5047P adjusts its gain for temperature, gap and loss of magnetism. The gain can be read at register 0x3FFC, with "too weak" and "too strong" flags.
- **moteus:** `fw/as5047.h` reads only the angle. The status fields for gain and magnet strength are filled for the AS5048 on the I2C bus (`fw/aux_port.h` lines 676 to 697).
- **Sources:** AS5047P data sheet, "Automatic Gain Control" and "Diagnostic Features". Code at `dfd74db`.
- **Type:** maker's specification and code reading. **Confidence:** high.
- **Limit:** gain shows a magnet that moves away or weakens. One that slips round the shaft keeps its strength, so it stays invisible here. We found no published gain trend from a robot.
- **Affects:** `topics/FALSESTOP.md`, the firmware list.

**F12. Play can be found from the motor side alone, but not on every joint.**
- **Value:** tested on an industrial arm after play was added. It showed on joints 4, 5 and 6. It did not show on 2 and 3. Joint 1 turns about a vertical axis, so gravity gives no knock. On a bench joint the method gave 0.69 and 0.95 mrad at two times, but nobody could measure the true play.
- **Source:** [Giovannitti, doctoral thesis, 2024](https://iris.polito.it/bitstream/11583/2986743/2/conv_eliana_giovannitti_revised_thesis.pdf), sections 3.2, 7.1, 7.4 and 8.3.
- **A second bench:** 19.05 mrad true, 19.30 and 23.62 mrad found, with a 20-bit sensor and no gearbox ([arXiv 1802.06246](https://ar5iv.labs.arxiv.org/html/1802.06246)).
- **Type:** measured. **Confidence:** high.
- **Lesson:** keep the joint sensor. By hand, 35 mrad at our joint is 35 × 15 = 525 mrad at the motor. That is large against either sensor's step.
- **Affects:** `library/gears/play.md` card 4, which it supports.

## Evidence against our current advice

- **For added sensors:** the strongest long wear tests used accelerometers (F4). A bought drive without one may miss a failing bearing. A small sensor on the gear housing costs no change of drive.
- **For more brake sampling:** the stop board as designed may miss the brake's dip (F7).
- **Not for a custom drive:** nothing here needs current sensing better than a bought drive has, except perhaps bearing diagnosis from current. Nobody has shown that on a small planetary joint.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `library/brakes/detect.md` 86, 89 | The drop "lasts about 4 to 8 ms", so 8 to 16 readings fall inside it | 4 to 8 ms is the time **until** the drop (F7). The width is not given |
| `library/brakes/REVIEW.md` 121 | F3 "Upheld" with 4 to 8 ms | Same correction |
| `library/brakes/detect.md` 101 | Slowly raise the on-time to find the opening point | Works as an idea, but voltage alone mixes wear with coil heat, up to 39% by hand (F8). Record the current |
| `topics/TELEMETRY.md` 148 | Friction changes of −30% to +40% were covered | A cold gear reached +70% against warm (F3). The test range is too narrow |
| `topics/TELEMETRY.md` 160 | "Save one healthy recording per joint" | One is not enough. Save a cold and a warm one, with temperature |
| `CALIBRATION.md` 157 | No open data on gear wear and play | F1 gives a wear rate, F2 a life test. The raw data were not found |
| `RECOMMENDATION.md` 112 | "Slow wear is not seen at all" | True for the present checks. Play and friction could be seen with a repeated test (F1, F3) |

## What remains unknown

- **How early any sign comes before a small steel planetary gear fails.** No source gives this.
- **The false-warning rate of any joint monitor in daily use.** No maker or paper we opened gives one from the field.
- **Which way friction moves as our gear wears in.** It may fall first. F1 went down in efficiency and then recovered.
- **How well moteus repeats a resistance or friction reading** from day to day.
- **The release current of a new and a worn mayr size 80 brake.** mayr publishes neither.
- **Whether electrical noise rises before a sensor or connector fails.** We found no published trend.
- **Whether motor resistance changes before a small winding burns out.** We found none. Expect a temperature limit to act, not a trend.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card 1. Does wear or temperature win in our own classifier?**
- **Why it matters:** decides whether a warm-up rule is needed.
- **Method:** in the telemetry study, add a gear temperature that moves friction by up to 70%. Plant wear friction of 10, 20 and 40%. Compare with a healthy record at the same and at a different temperature.
- **Expected by hand:** 20% of wear equals about 14 °C at 1.4% per °C. So it hides when the records differ by more than that.
- **Would change our minds:** 20% wear found reliably with a 20 °C mismatch.
- **Load:** heavy. **Priority:** 2.

**Card 2. How well does the play test repeat?**
- **Why it matters:** play is our best candidate, and both sensors are already there.
- **Method:** in simulation first, then on the first joint, clamped behind a guard. Push ±2 N·m at the joint, ten times at one pose. Subtract the twist. Repeat at six poses.
- **Expected by hand:** play of about 35 mrad ([play.md](../gears/play.md)). Twist at ±2 N·m on 1,614 N·m/rad is 4 ÷ 1,614 = 2.5 mrad in all. Friction of 0.61 N·m is well below 2.
- **Would change our minds:** repeats that spread by more than 5 mrad.
- **Load:** light, then hardware. **Priority:** 1.

**Card 3. Can moteus see 1 mΩ in one motor wire?**
- **Why it matters:** warm connectors are cheap to prevent and costly to ignore.
- **Method:** motor clamped, low-voltage supply with a current limit. Test at 0°, 120° and 240° electrical, at 10 and 20 A, for under a second each. Then put a known 1 mΩ and 5 mΩ resistor in one wire. Repeat on five days.
- **Expected by hand:** 0.5 mΩ between angles for 1 mΩ, and 2.5 mΩ for 5 mΩ.
- **Would change our minds:** healthy day-to-day spread above 0.5 mΩ. Then only faults of several mΩ can be seen.
- **Load:** hardware. **Priority:** 2.

**Card 4. What does our brake's opening current look like?**
- **Why it matters:** decides the stop board's sampling rate, before the board is drawn.
- **Method:** brake alone on a bench, no load on the shaft. Record coil current and voltage at 20,000 samples a second for 200 ms. Repeat cold and at a warm housing. Shim the air gap to imitate wear only if the maker allows it.
- **Expected by hand:** full current 24 ÷ 9.5 = 2.5 A cold. A dip somewhere before 70 ms. The dip's current should stay nearly the same warm, while its voltage rises with resistance.
- **Would change our minds:** no dip, or a release current that moves by more than 10% with temperature.
- **Load:** hardware. **Priority:** 1.

**Card 5. Slow friction, both ways, cold and warm.**
- **Why it matters:** gives the only healthy band we can use later.
- **Method:** first joint, arm removed or hanging. Turn at 0.2, 0.5 and 1 rad/s both ways over whole motor turns. Repeat from cold every 10 minutes for 2 hours, on three days.
- **Expected by hand:** 0.61 N·m without load, or 0.61 ÷ (0.083 × 15) = 0.49 A. Up to 0.83 A if cold friction is 70% higher.
- **Would change our minds:** day-to-day spread above 20% at equal temperature. Then drop friction as a sign.
- **Load:** hardware. **Priority:** 2.

**Card 6. Does a cheap accelerometer add anything?**
- **Why it matters:** the best published wear tests relied on one.
- **Method:** if a gear is worn out on purpose, log one on its housing beside the normal drive data. Compare which changes first.
- **Expected:** no sound basis for a number.
- **Would change our minds:** the drive's own data change first.
- **Load:** hardware. **Priority:** 3.

## Sources opened

**Read as text, in the parts named:** the Giovannitti thesis (chapters 3, 7, 8, 9), IFAC 2014 paper 1574, I-RIM 2022, Sheffield AMRC, arXiv 2202.12395 (section 4.5), PHM Europe 2026 (abstract and set-up), Hu and others 2019 (test values), the FANUC brochure, mayr B.8981.EN, the AS5047P data sheet, moteus source. Also a [DLR rover paper](https://elib.dlr.de/207665/1/SkibbeMerkHolderried2024.pdf): motor current showed a blocked leg, but the limit has to change with speed, and gear friction depends strongly on temperature.

**Read through a web tool that answers questions about a page, not word for word:** Machines 918, Applied Sciences 7883 and 10403, Robotics 83 and [49](https://www.mdpi.com/2218-6581/10/1/49) (same 70% result, same group as I-RIM), JCDE 2022, arXiv 1802.06246, the four patents linked above, the Linköping press release.

**Opened, little used:**

| Source | What we saw |
|---|---|
| [Actuators 2022, 11, 305](https://www.mdpi.com/2076-0825/11/11/305) | Two worn strain wave gears lost 69% and 96% of stiffness near zero load. Measured on a bench with the input locked |
| [arXiv 2412.00538](https://arxiv.org/html/2412.00538v3) | Life prediction for arms. Simulation only |
| [arXiv 2604.03397](https://arxiv.org/pdf/2604.03397) | Finds a damaged leg on a four-legged robot. Not slow wear |
| [Aerospace 2021, 8, 75](https://www.mdpi.com/2226-4310/8/3/75) | Small planetary gears, 60-minute tests. No current before and after |
| [Robotica 2024 friction paper](https://www.cambridge.org/core/product/CD4267721DA981C622AFF64667A352A1/core-reader) | Abstract and part of the text. No detection figures visible |
| [humanoid.guide article](https://humanoid.guide/humanoid-joint-condition-monitoring/) | Secondary. Also found no published lead times for humanoids |
| [NIST UR5 data page](https://www.nist.gov/el/intelligent-systems-division-73500/degradation-measurement-robot-arm-position-accuracy) | Open joint currents and temperatures at 125 Hz. Short runs, no ageing |

**Could not open:** the full 2014 Bittencourt and Axelsson paper and both Bittencourt theses, the TU Munich thesis on robot gear monitoring (site refused automated access) and its paper comparing current with vibration, the journal version of Giovannitti's method, the Universal Robots page on gear wear prediction, a 2026 preprint on cracked encoder rings.

**Searches without a result:** wear trends on legged or humanoid robots, run-to-failure data for small servos or cobot joints, false-alarm rates from robot fleets, measured release current against brake wear, smallest detectable connector resistance, and angle-sensor gain over time.
