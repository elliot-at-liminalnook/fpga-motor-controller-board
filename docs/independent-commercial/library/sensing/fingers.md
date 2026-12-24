# Motor current alone has reached about 0.1 to 0.2 N on real fingers, not the 0.005 to 0.02 N our tests ask for

*Desk research, 2026-12-23. We measured nothing. "Our simulation" marks project numbers.*

## Answer

**Use motor current for touch and medium grips. Do not expect gram-level force from it.** The best published result we found for a finger with no force sensor is an error of about 10 grams (0.10 N) on one hand and 18 grams (0.17 N) on another. Both needed a fitted map from current and joint position to force. We found no published finger, geared or not, that showed 0.02 N from current alone.

**A sensor at the fingertip improved force on the same hand by 2 to 8 times.** On an Allegro hand the error fell from 0.46 N to between 0.06 and 0.25 N. That is the cleanest comparison we found.

**Published sensors do not reach our target either.** In the finger papers we opened, fingertip sensors were accurate to about 0.07 N at best, and often 0.2 N or worse. Our simulated tasks allow 0.005 to 0.02 N. No paper we opened demonstrates that level in a finger, with or without a sensor.

**Low gearing alone does not settle it.** The two best current-only results come from hands with high gearing, 108:1 to 288:1, and a fitted map. Meanwhile an 8:1 finger still lost light contacts in sticking friction. It also pushed four times too hard when nearly straight. That second error comes from geometry, so no motor drive can fix it.

| Finger or gripper | Gear | Sensed by | Published error or limit |
|---|---|---|---|
| Unitree Dex3 hand | 108:1 and 214:1 | current + position, fitted | 0.10 N RMS |
| LEAP Hand | 288:1 metal gears | current + position, fitted | 0.17 N RMS |
| DexHand 021, tendons | planetary and worm | current + 5 other signals, learned | 0.15–0.19 N mean, 0.73–0.90 N peak |
| Small humanoid robot | over 200:1 | current or voltage model | 0.69 ± 0.73 N |
| Soft-fingered gripper | not stated | straight-line current fit | 4.20 N mean, against 0.91 N from a camera |
| Two-servo gripper, XL430 | servo gears + belt | voltage command, calibrated | nothing below 0.45 N; up to 1.0 N low when unloading at 5 N |
| ARISTO finger | 8:1 | motor effort | 12.3 N applied when 3.1 N was wanted, at 15° |
| ARISTO finger | 8:1 | force sensor at the nail | ± 0.2 N at all angles |
| Allegro hand | not stated | torque command only | 0.46 ± 0.15 N |
| Allegro hand | same | magnetic touch sensor | 0.06–0.25 N |

These rows use different forces, contacts and error measures. Read them as sizes, not as a ranking.

*RMS* is a kind of average that counts large misses more. *Stiction* is the friction that must be overcome before a joint starts to move.

## What it would change in our design

1. **Decide what "gentle" means before buying fingertip sensors.** If 0.2 to 0.3 N is good enough, a low-friction finger with a fitted current map may do. If the job is 0.02 N, a sensor is needed, and its real accuracy must be measured too.
2. **Keep the advice to put a sensor in the fingertip for light touch.** Real hands support it.
3. **Do not buy a quieter drive to fix a finger without a sensor.** Where a source named a limit, it was mostly friction, geometry or calibration. One prosthetic hand did reject current sensing because its sensor chip was too coarse.
4. **Add two rows to the finger model:** much higher friction, and more leftover motor ripple. Our present values sit at the kind end of what was published (findings 3 and 6).
5. **Never compute fingertip force from current near a straight finger.** Limit the allowed angles, or trust only the sensor there.
6. **Calibrate while loading and unloading.** Loading alone hid a 19% error in one gripper.

## Findings

### 1. Current plus joint position reached 0.10 and 0.17 N

- **Claim:** a simple fitted map predicted contact force on two real hands.
- **Value:** RMS error 10.09 g on Dex3 and 17.75 g on LEAP Hand. By hand: 10.09 × 9.81 mN = 0.099 N, and 17.75 × 9.81 mN = 0.174 N. R² was 0.99 and 0.95.
- **Gears:** Dex3 joints use 108:1 and 214:1 reductions ([maker's page](https://www.unitree.com/Dex3-1)). A separate LEAP Hand paper names XC330-M288 servos ([arXiv 2607.03557](https://arxiv.org/html/2607.03557), Appendix A-A), which have 288.35:1 metal gears ([maker's page](https://emanual.robotis.com/docs/en/dxl/x/xc330-m288/)). The force paper itself names no motor.
- **Conditions:** reference was an outside force/torque sensor. The paper gives no force range. It does not say whether the error is on fresh data, so it may be flattering.
- **Source:** "Current as Touch", [arXiv 2607.03529](https://arxiv.org/html/2607.03529), Introduction and Figure 3.
- **Type:** measured. **Confidence:** medium, because range and test split are missing. The authors themselves avoid calling the signal a force estimate.
- **Affects:** `topics/FINGERS.md`, `RECOMMENDATION.md`.

### 2. Current feedback alone made one fragile task gentler

- **Claim:** useful gentleness does not always need a force number.
- **Value:** when stacking foam cups, plain hand-copying control crushed 25–43% of trials and failed to grasp in 13–15%. A learned controller that could see current crushed 0% and failed in 3–7%.
- **A trap in the table:** the same learned controller *without* current failed 72–77% of grasps. That is a weak baseline, so do not quote the drop from 77% to 7%.
- **Conditions:** two operators, 15 trials each. No tactile sensor was compared.
- **Source:** same paper, section 4.2 and Table 1.
- **Type:** measured. **Confidence:** low to medium: few trials, one group.
- **Affects:** `topics/FINGERS.md`. This is the best evidence *against* buying a sensor for every fingertip.

### 3. An 8:1 finger still hid light contact in stiction

- **Claim:** low gearing does not make current a good touch sensor at low speed.
- **Value:** at 0.05 rad/s stiction raised the motor torque reading to about 0.06 N·m and hid the contact. The sensor at the nail had a noise floor of 0.0004 N·m.
- **In fingertip force (our estimate):** the paper's fit is F = 20.13 u + 0.71. If u is joint torque in N·m, then 20.13 × 0.06 = **1.2 N**.
- **On steady pushes** the same finger was good: R² 0.982, error 4.41% of its range. The range is not stated beside the figure.
- **Source:** ARISTO Hand, [arXiv 2605.30508](https://arxiv.org/pdf/2605.30508), Joint-Level Characterization (Transmission Linearity) and section B.1, Figures 4 and 6.
- **Type:** measured; the 1.2 N is ours. **Confidence:** high for the hidden contact, low for 1.2 N because the unit of u is our reading.
- **Affects:** `topics/FINGERS.md`, line 97.

### 4. Geometry can fool a perfect current sensor

- **Claim:** near a straight finger, joint torque says little about fingertip force.
- **Value:** aiming for 3.1 N at 15°, control by motor effort applied 12.3 N. The fingertip sensor stayed within ± 0.2 N from 15° to 60°.
- **Hand check:** if torque = force × length × sin(angle), a calibration made at 60° is wrong at 15° by sin 60° / sin 15° = 0.866 / 0.259 = 3.3 times. They saw 12.3 / 3.1 = 4.0 times. The size fits; the exact geometry is our simplification.
- **Source:** ARISTO Hand, section B.2, Figure 7.
- **Type:** measured. **Confidence:** high.
- **Affects:** `topics/FINGERS.md`, which uses one joint and a fixed 35 mm lever, so it cannot show this.

### 5. On one hand, touch feedback cut force error by 2 to 8 times

- **Claim:** the sensor, not the drive, made the difference.
- **Value:** 0.46 ± 0.15 N with commanded torque only. With touch feedback, 0.06 ± 0.06 N at best and 0.25 ± 0.25 N at worst. 0.46 / 0.25 = 1.8 and 0.46 / 0.06 = 7.7.
- **Conditions:** 100 updates a second; reference ATI Mini45. The open-loop case used only the round test tip. The other cases used foam, a ball, a sponge and a bottle. On that same round tip the two sensor models gave 0.12 and 0.06 N.
- **Source:** [arXiv 2411.13335](https://arxiv.org/abs/2411.13335), Table III.
- **Type:** measured. **Confidence:** high for the direction, medium for the ratio. The paper names no gear type or friction value in the parts we read.
- **Affects:** `topics/FINGERS.md`, line 134, which reports it correctly.

### 6. Without gears, motor ripple is what remains

- **Claim:** a gearless finger swaps friction for *cogging*, the motor's own magnetic lumpiness.
- **Value:** four hobby and industrial motors kept 0.07, 0.10, 0.13 and 0.60 mN·m RMS after careful correction. Before it they had 0.44 to 2.30.
- **At a 35 mm fingertip (our sum):** 0.07 / 0.035 = 2 mN and 0.60 / 0.035 = 17 mN with no gear. Behind an 8:1 reduction multiply by 8: 16 to 137 mN, if the ripple passes straight through.
- **Conditions:** slow turning, about 1 turn a second, best switching frequency, outside torque sensor.
- **Source:** Piccoli and Yim, *Int. J. Robotics Research* 35, [author copy](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf), Table 1.
- **Type:** measured. **Confidence:** high for those motors, low for ours, which are not among them.
- **Affects:** `topics/QUIETHW.md` line 51, `topics/FINGERS.md`, and the model files `studies/tasks/tasks.py` and `studies/fingers/model.py`.

### 7. A gimbal motor's data sheet constant was wrong by up to 38%

- **Claim:** current-only force needs each motor calibrated on a torque sensor.
- **Value:** the GL60 made 0.326 N·m per ampere against 0.450 on paper. The GL40 made 0.1392 against 0.150. After a straight-line fit the leftover error was 9.8 and 2.3 mN·m RMS.
- **At 35 mm (our sum):** 2.3 / 0.035 = **66 mN**, and 9.8 / 0.035 = 280 mN. That is with no gear at all.
- **Conditions:** fits up to 0.5 and 0.3 N·m. The current is the one the controller reported. The robot used ODrive Micro drives. The bench controller is not named.
- **Source:** [arXiv 2609.29031](https://arxiv.org/html/2609.29031), sections I and II-B, Tables I and II.
- **Type:** measured. **Confidence:** medium. The cause of the leftover error is not separated.
- **Affects:** any page using the GL30, the smaller motor of the same family. A fingertip force loop corrects this kind of error; a finger without a sensor does not.

### 8. Servo gears set a floor and a memory

- **Claim:** friction sets both the smallest force and the error on release.
- **Value:** floor about 0.45 N, command steps about 0.2 N. After loading-only calibration, a 5 N command gave 4.06 N on the way down. Calibrating both ways brought the mean within 7%. Force drifted 9% in 20 minutes at 20% current, and under 4% with temperature correction.
- **Conditions:** two Dynamixel XL430-W250 servos with belts. The command was voltage (PWM), **not** measured current.
- **Source:** TF-Gripper, [arXiv 2602.10013](https://arxiv.org/html/2602.10013), section III-A and Table IV.
- **Type:** measured. **Confidence:** high.
- **Affects:** `topics/FINGERS.md`, line 134.

### 9. Fine command steps are not fine force

- **Claim:** a small step size is not accuracy.
- **Value:** an older two-servo gripper (AX-12A) reported 0.08 N steps. Its straight-line fit, force = 0.0316 × setting − 3.0194 N, crosses zero at 3.0194 / 0.0316 = 96 counts of 1023. Below that the fit predicts no force.
- **Source:** [arXiv 2402.06018](https://arxiv.org/html/2402.06018v1), section III. The authors also say one motor had more friction than the other, and blame manufacturing.
- **Type:** measured; the crossing is our sum. **Confidence:** medium. The paper does not discuss low settings.
- **Affects:** any page that quotes a drive's smallest current step as force resolution.

### 10. Tendon and worm drives can be learned to about 0.2 N, with large peaks

- **Value:** mean error 0.192 N (index) and 0.15 N (thumb). Peaks 0.899 and 0.729 N. Loads 0.05 to 1 kg, so 0.5 to 9.8 N.
- **How:** a learned model fed with current, motor and joint position and speed, and temperature.
- **Problem:** the paper also gives a mean squared error of 0.021 for the index. Its root is 0.145, which is *smaller* than the 0.192 mean error. If both describe the same data in newtons, that is impossible. It also does not state how test data were separated.
- **Source:** DexHand 021, [arXiv 2511.03481](https://arxiv.org/html/2511.03481), sections III-A and IV-C.
- **Type:** measured. **Confidence:** low, for those reasons.
- **Affects:** `topics/SHOWDOWN.md`, tendon finger.

### 11. High gearing does not forbid sensing, but the error is most of a newton

- **Value:** 0.69 ± 0.73 N at the hand of a small robot with servos above 200:1. An arm with gears near 10:1 gave 1.05 ± 1.60 N.
- **Why the lower gear looks worse:** the arm and the small robot differ in size and reach. The authors do not blame gearing. Do not read this as "more gears are better".
- **Source:** Minimalist Compliance Control, [arXiv 2603.00913](https://arxiv.org/html/2603.00913), section IV-B and Figure 3. The authors say stiction and backlash are not modelled.
- **Type:** measured. **Confidence:** medium; the pushing force is not stated.

### 12. Current lies most when the load is released

- **Value:** on a 5535:1 test arm, current tracked a rising 40 N load to within 5 N. Once the arm reversed, current "became uncorrelated" with the load. The authors blame stiction.
- **Source:** [JPL comparison of five force sensing methods](https://www-robotics.jpl.nasa.gov/media/documents/A%20Comparison%20of%20Force%20Sensing%20Techniques%20for%20Planetary%20Manipulation(ver.6).pdf), section 3, "Motor Current Sensors".
- **Type:** measured, on an arm. **Confidence:** high for the effect, low for its size in a finger.
- **Affects:** `topics/TORQUECELL.md`, which already treats friction at rest as uncertain.

### 13. At a low-geared joint, a strain gauge beat current by 5 times

- **Value:** 0.0317 against 0.1638 N·m RMS, over about 0 to 2 N·m. Ratio 5.2.
- **Source:** [arXiv 2510.10843](https://arxiv.org/html/2510.10843), section V-B, Figure 7. The test motor is only called quasi-direct-drive, meaning low-geared. The robot's hip uses a 6:1 mjbots qdd100, but the paper does not say that is the motor tested.
- **Type:** measured. **Confidence:** medium.
- **Affects:** `topics/TORQUECELL.md`; it supports that page's direction.

### 14. The sensors themselves are not gram-accurate

| Sensor in a finger | Error | Range | Source |
|---|---|---|---|
| Strain-gauge fingertip, $90 of parts | 0.07 N mean, per axis | 0–5 N | [2510.05382](https://arxiv.org/html/2510.05382), section IV-A |
| FORTE air-pressure finger | 0.19 N RMS | 0–8 N | [2506.18960](https://arxiv.org/html/2506.18960), section IV-A |
| MIT pressure fingertip | 1.4–1.7 N RMS | up to 25 N | [2209.11368](https://ar5iv.labs.arxiv.org/html/2209.11368), Table II |
| Joint torque sensors, DLR hand | 0.87 N, then 0.39 N after calibration | 3–6 N | [2612.06487](https://arxiv.org/html/2612.06487), section IV-B |

- **Claim:** accuracy includes direction, contact place and calibration. It is much worse than electrical noise.
- **Type:** measured. **Confidence:** high that these figures were reported, low for carrying them to our button sensor.
- **Affects:** `topics/FORCESENSOR.md` and the 0.01 N limit in `topics/FINGERS.md`. See also [tactile](tactile.md).

### 15. One friction-light design without a fingertip sensor felt ± 5 grams

- **Value:** pushing the fingertip by hand took at most ± 5 g (0.05 N) over the middle 10 cm of travel.
- **How:** sealed rubber diaphragms and fluid, with force read from fluid pressure. It is **not** motor current.
- **Source:** [arXiv 2004.01269](https://ar5iv.labs.arxiv.org/html/2004.01269), section IV-a.
- **Type:** measured. **Confidence:** medium. It is push-back force, not control accuracy.
- **Use:** it shows that removing friction pays, and that even a special design still sits near 50 mN.

### 16. The low-gear hands often cited here give no force error

- The gearless DDHand paper lists 0.3 N·m and 6 N at 10 cm. We found no force error in it ([paper](https://par.nsf.gov//servlets/purl/10105126)).
- The 2.57:1 belt hand gives a stiffness of 1.02 against 1 asked, on a scale. It gives no friction or force error ([arXiv 2405.18730](https://arxiv.org/html/2405.18730v1), section IV-A).
- A 1:2 differential gripper leaves force estimation from current to future work ([arXiv 2608.09198](https://arxiv.org/pdf/2608.09198)).
- **Type:** maker's or author's specification. **Confidence:** high. "Transparent" in a title is not a force measurement.

### 17. A plain straight-line current fit can miss by 4 N

- **Value:** 4.20 N mean error from motor current, against 0.91 N from a method that watches the finger bend with a camera. A load cell was the reference.
- **How it failed:** current showed substantial force when the real force was near zero, and read too high while loading.
- **Conditions:** three recordings, 442 frames, kept out of the fit. The gripper has soft Fin Ray fingers. Motor, gear and force range are not stated.
- **Source:** [arXiv 2610.04741](https://arxiv.org/html/2610.04741), sections IV-B and V-A, Figure 4.
- **Type:** measured. **Confidence:** medium. The authors were promoting the camera method, and the current model used no position or direction.
- **Affects:** `topics/FINGERS.md`. Set beside finding 1, it shows how much depends on the hand and the fit, not only on the current sensor.

## Contradictions with our pages

| File and line | It says | What the sources say |
|---|---|---|
| `topics/TORQUECELL.md`:22 | Low-friction cable finger: "Probably no sensor", 0.006–0.008 N·m | At 35 mm that is 0.17–0.23 N, which matches good published hands. It is 10 or more times too coarse for the light tasks in FINGERS. **The two pages answer different needs and should say so** |
| `topics/QUIETHW.md`:51 | Gearless, no force sensor: 22 of 24 pass | The model (`studies/tasks/tasks.py`:23) gives that finger no gear friction and 0.1 mN·m peak of leftover cogging. That is the *best* of the four motors in finding 6 (0.07 × 1.41 = 0.1). The worst had 0.60 RMS, 17 mN at the tip, against a limit of 5–20 mN. A real 46 mm gimbal motor left 66 mN over its full range (finding 7). **Treat 22 of 24 as a best case** |
| `topics/FINGERS.md`:97 | GL30 with 8:1 cable: friction hides ± 0.08 N | 0.08 × 0.035 = 0.003 N·m. The real 8:1 finger showed about 0.06 N·m, some 20 times more. It has gears of a kind we did not identify and a different motor, so this is a warning, not a correction. FINGERS tested only 1.5 times more friction |
| `topics/FINGERS.md`:134 | "A two-servo gripper could not go below 0.45 N" | Correct. Add that it was commanded by voltage, so it is not a test of current sensing |
| `topics/FINGERS.md`:134 | Our Fragile task allows 0.01 N, "so expect real scores to be lower" | Agreed, and stronger: the best closed-loop finger result we opened is 0.06 N, six times that limit |
| `topics/QUIETHW.md`:19 | With friction and no sensor, even perfect current passed 0 of 24 | Supported in direction. But current-only hands do useful gentle work near 0.1–0.2 N. The zero belongs to our 5–20 mN limits |

## What remains unknown

- **The smallest force a finger can control from current alone.** Nobody seems to have published it in millinewtons. We ran about 15 general web searches on finger, gripper and prosthetic force control, gear friction, cogging and calibration, then followed the leads. Subscription papers may hold it.
- **One finger, several gearboxes, one load cell.** We found no such test. So nobody has cleanly separated gear type from everything else.
- **A bought moteus c1 driving any finger.** No published force data found.
- **Real friction of a GL30 with an 8:1 cable.** Our value is from a model.
- **Whether a fitted current map lasts** as grease warms and gears wear. One gripper drifted 9% in 20 minutes.
- **Why current failed so badly in one gripper.** Finding 17 reports 4.20 N of error and names no cause or gear.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

### Card 1. Force up, force down, on a scale
- **Question:** how much force does friction hide in our own finger?
- **Why it matters:** it decides whether a fingertip sensor is needed at all.
- **Method:** clamp the finger with its tip on a load cell. Command slow current ramps from 0 to 1 N and back, ten times, at three angles. Plot force against current. Fix the tip so it cannot swing, and start it from a distance.
- **Expected by hand:** the gap between the up and down lines is twice the hidden friction. From FINGERS: XL330 2 × 0.49 = 1.0 N; GL30 with cable 2 × 0.08 = 0.16 N.
- **Would change our minds:** a GL30 gap under 0.04 N makes a sensorless finger worth trying. A gap over 0.5 N means the finger model is far too kind.
- **Load:** hardware. **Priority:** high, as soon as one finger exists.

### Card 2. Rerun the finger model with unkind parts
- **Question:** do our finger results survive published friction and ripple?
- **Why it matters:** "the drives tie" and "gearless needs no sensor" both rest on kind values.
- **Method:** repeat the gearless and 8:1 fingers with leftover ripple of 0.07, 0.13 and 0.60 mN·m RMS, and joint friction of 0.003, 0.01, 0.03 and 0.06 N·m. Search settings again for each drive.
- **Expected by hand:** gearless without a sensor fails at 0.60 mN·m, since 17 mN RMS fills the 5–20 mN limit. With a sensor, most survive slow ripple. At 0.06 N·m, friction is 1.7 N at the tip and one-gram steps should fail on both drives.
- **Would change our minds:** one drive clearly better at high friction. That would reopen the drive choice for fingers.
- **Load:** heavy. **Priority:** high.

### Card 3. A fitted current map against a button sensor
- **Question:** can $0 of extra parts get within 0.2 N?
- **Why it matters:** it could save about $111–130 per fingertip.
- **Method:** log current, position, direction and temperature against a load cell. Fit on one day. Test on another day, with other objects.
- **Expected by hand:** 0.1–0.2 N on the same day (finding 1), and worse later. A 9% drift at 2 N is 0.18 N.
- **Would change our minds:** under 0.1 N on the later day. Then sensors belong only on fingers that do gram work.
- **Load:** hardware; the fit is light. **Priority:** medium.

### Card 4. The straight-finger trap
- **Question:** at which angles does the current estimate fail?
- **Why it matters:** an error of four times breaks objects.
- **Method:** press a load cell at 15°, 30°, 45° and 60° with the same estimated force.
- **Expected by hand:** calibrated at 60°, real force is 1.0, 1.2, 1.7 and 3.3 times the target at 60°, 45°, 30° and 15° (0.866 / sin of the angle).
- **Would change our minds:** less than 20% error everywhere, which would mean our lever model is wrong.
- **Load:** hardware. **Priority:** medium. A two-joint simulation would be a light first step.

### Card 5. Ripple of a real GL30
- **Question:** how much torque ripple is left after correction?
- **Why it matters:** it is the floor for a gearless finger.
- **Method:** turn the motor slowly against a small torque sensor. Record before and after a cogging map.
- **Expected by hand:** 0.07–0.6 mN·m RMS after correction, or 2–17 mN at 35 mm.
- **Would change our minds:** under 0.02 mN·m, the limit [TASKS](../../TASKS.md) found for custom hardware to matter on its friction-free cable finger.
- **Load:** hardware. **Priority:** low, unless a gearless finger is chosen.

## Sources opened

**Read directly as text:**
- Allegro touch control, arXiv 2411.13335: abstract, setup, results, Tables I–III.
- ARISTO Hand, arXiv 2605.30508: actuation, linearity, contact and geometry tests.
- Piccoli and Yim, anticogging: introduction, Table 1, discussion, arm test.
- JPL force sensing comparison: motor current and conclusion sections.
- DDHand paper and arXiv 2608.09198: searched for current, friction, gear and force figures.

**Read through a page-reading tool that returns extracts, not the full page:** arXiv 2607.03529, 2603.00913, 2602.10013, 2610.04741, 2511.03481, 2609.29031, 2612.06487, 2510.10843, 2510.05382, 2506.18960, 2402.06018, 2405.18730, 2308.10409, 2004.01269 and 2209.11368. Check a figure in the paper before building on it.

**Opened, used only in passing or not at all:**
- [PMC10054555](https://pmc.ncbi.nlm.nih.gov/articles/PMC10054555), a soft prosthetic hand. It rejected current sensing because its 5 A sensor was too coarse for motors drawing under 0.1 A.
- arXiv 2408.13044, a tendon finger. Its tendon force came from load cells, so it is not a current-only result.
- arXiv 2606.21245, 2604.15013, 2410.17524, 2603.07040 and 2612.23672: no usable fingertip force error from current.
- [arXiv 2303.09346](https://arxiv.org/html/2303.09346), a tendon hand. For the same gentle grasp, the peak current needed varied by up to 200 mA with object size, shape and stiffness (section IV-A). It gives no error in newtons.
- arXiv 2607.03557 and the two maker's pages in finding 1, for gears and motor names.

**Limits of the search:** no source we chose to follow stayed closed, but the web search allowance ran out near the end, so some later leads were not looked for. Subscription papers were not tried.
