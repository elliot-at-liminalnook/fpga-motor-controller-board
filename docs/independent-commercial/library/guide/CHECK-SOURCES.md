# Source check of the field guide

**Every cited outside source was opened. No quoted source figure was found to be invented. But 14 of the 52 rules need new wording, because the source says less than the rule, says something else, or conflicts with another rule. Another 11 need a small addition. 27 stand as written.**

Checked 2026-12-23 against [FIELD-GUIDE](FIELD-GUIDE.md). I checked the cited passages, not whole documents. I did not check the "Our status" lines or our own simulation figures, except where a hand sum is shown.

**How each source was read.** PDFs, vendor code and local datasheets were read as extracted text, and ISO 13854 as page images. Web pages were read through a summarising reader, so those keep the guide's † mark. They are marked "reader" below.

**Verdicts.** *Right*: the source supports the rule. *Add*: right, but a condition or an exact reference is missing. *Fix*: replace the wording or the source.

## Fix these first

1. **Rule 17 uses the arm that rule 2 rejects.** The 15 J comes from 0.308 kg·m² ([motors-A](motors-A.md), line 104), which appears to be the old 0.18 arm plus about 0.128 of rotor. With the corrected arm: ½ × (0.705 + 0.128) × 10² = 42 J. The braking energy is nearly three times larger.
2. **Rule 45 says "never", and its second source disagrees.** The OSHA manual lets a robot resume by itself after a safety-rated monitored stop, if nobody is in the space.
3. **Rule 5 cites a paper that argues against its first half.** Saltelli says changing one input at a time is a poor test unless the model is linear.
4. **Rules 42 and 49 cite sources that do not give the order they recommend.**
5. **Rules 12 and 15 each lean on a page that does not mention the point.**

## Replacement wording

| Rule | What the source really says | Replacement |
|---|---|---|
| 5 | [Saltelli](https://arxiv.org/abs/1711.11359), Figure 4 and the text before it: one-at-a-time changes leave most of the input space untested. The [patent](https://patents.google.com/patent/US8583285B2/en) (reader) uses the weakest braking profile for stopping distance; the strong-brake case is ours | "Use single changes only as a quick first ranking; they can miss inputs that act together. Then run bad values together, including the weakest and strongest brake." Strength: strong for combining, folklore for the ranking |
| 6 | The [MuJoCo page](https://mujoco.readthedocs.io/en/stable/computation/index.html) (reader) says a smaller step improves accuracy. We found no energy check and no halving test on it | Keep the rule. Write: "Source: MuJoCo manual for step size only. The energy check and the halving test are standard numerical practice, with no source opened." Strength: medium until one is |
| 12 | [REV](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) (reader) warns that a sideways load on the shaft lowers the torque a gearbox can take. The [build log](https://blog-575.pages.dev/2019/05/22/results-from-maker-faire-2019) (reader) describes a 1.5 mm printed housing that split under the robot's weight. It mentions no bearing or shaft | "Strength: medium; one gear maker. A build log shows a related failure: a thin gearbox housing split when it carried the robot's weight." |
| 15 | The [knee paper](https://arxiv.org/html/2603.01631v1) (reader) reports a knee overheating in 7 minutes with 3 kg. It treats each motor as one lump and says nothing about phases at standstill. [SEW](https://download.sew-eurodrive.com/download/html/33348626/en-EN/55360635147.html) (reader) says standstill current can equal the sine peak, but about the drive's transistors | "At the worst standstill angle one phase carries the sine peak (SEW), so by our arithmetic it makes twice its average heat. The knee paper shows only that a loaded knee can overheat in minutes." |
| 17 | [TI](https://www.ti.com/document-viewer/lit/html/SSZTCH8/GUID-DE5BCF99-20E7-4AEE-9B5E-6868089AF0F8) (reader) and the moteus lines are right. The 0.74 J sum is right | "By hand, 1,000 µF from 37.8 to 54 V takes 0.74 J; our corrected arm and rotor at 10 rad/s hold about 42 J." Correct [motors](motors.md) line 35 too |
| 19 | The [MIT paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), III-C, is about motor diameter. It ends by choosing the smallest ratio that meets the torque need. The heat and inertia trade is in II-B | "Use the smallest gear ratio that passes holding heat." Cite II-B for the trade and III-C for the choice. The two squares are our arithmetic |
| 21 | Errors were 18% ([ROHM](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf), p. 3, 2 mΩ), 22.8% ([Analog Devices](https://www.radiolocman.com/review/article.html?di=655891), reader, 0.5 mΩ) and 35% ([ODrive](https://discourse.odriverobotics.com/t/current-sense-scale-error/321), reader, 0.5 mΩ: the true current was 74% of the reading) | Replace "about as much as the shunt" with: "Solder and copper added 18 to 35% to shunts of 0.5 to 2 mΩ. Ours is 0.25 mΩ, so the same copper would matter more." |
| 28 | The [changelog](https://github.com/odriverobotics/ODrive/blob/master/CHANGELOG.md) resets the *target*: 0.5.2 for step mode, 0.5.3 for one planned-move mode, 0.5.5 on a change to position control. These entries do not clear old sums or add gravity torque | "Source: ODrive changelog, for resetting the target only. Clearing old sums and adding gravity torque first are our additions." |
| 34 | [Paper](https://ar5iv.labs.arxiv.org/html/2012.07548) (reader), 5.6: 224 mm is right. The [thesis](https://espace.etsmtl.ca/909/2/NUBIOLA_Albert-web.pdf), Table 7.7: 0.849 mm came from an 11-number fit of base, tool *and* joint zeros (Table 5.4), at 6 kg | "0.979 mm fell to 0.849 with base, tool and zeros, and to 0.329 with a 34-number model, all with 6 kg." |
| 40 | [NASA](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf), p. 10: the 15% is margin *on top of* a growth allowance for each part, and falls to 10%, then 5% | "Add a growth allowance to each guessed part, then keep 15% spare on the total early, 10% at preliminary design and 5% at final design." |
| 42 | NASA rule 1.08, p. 12, asks only for a test of the complete system in its final form. It does not say joint, then limb, then robot | "Source: rule 1.08 for the last stage only. The order is common practice, with no source opened." Strength: medium |
| 43 | [NIOSH](https://stacks.cdc.gov/view/cdc/230667) (reader): 78% of 41 US deaths, 1992 to 2017. [29 CFR 1910.217](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217) (reader) covers mechanical power presses. [FBHM-072](https://publikationen.dguv.de/widgets/pdf/download/article/5235) adds two more terms | "Distance = 1.6 m/s × total stopping time, plus 0.85 m if an arm can go unseen, plus the sensor's own error and detection size (FBHM-072, 2.3)." Its example: 1.6 × 0.3 s = 0.48 m, plus 0.85, 0.05 and 0.07, gives 1.45 m |
| 45 | [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraph 165, says a reset should not *normally* restart the machine. The [OSHA manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4) (reader) allows automatic restart in one case, above | "On our robot, clearing a stop never starts motion. This is stricter than the sources: factory robots may resume by themselves after a monitored stop, once the space is proven empty." |
| 49 | [TI](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86) (reader): motor off and at least 6 V, then program, then motor on at 8 V with a current limit. The [design](https://ti.com/document-viewer/lit/html/TIDUCL0) runs up to 21 V. The page has no full-voltage repeat | "TI's order: no motor at 6 V, then the motor at 8 V with a current limit. Repeating at full voltage is our addition." |

## Every rule

| Rule | Verdict | Source check |
|---|---|---|
| 1 | Add | Both right (reader). Machine Design is about stress and heat models, not control simulation |
| 2 | Right | Wensing states the physical limits; the one-joint form is ours, as the guide says. (17.3 ÷ 9.81)² ÷ 4.4 = 0.707, close to 0.705 |
| 3 | Add | 3.55 and 0.740 N·m are right, on validation data. On runs of the trained robot they were 5.74 and 0.966. Quote those: they are the harder test |
| 4 | Add | 2.88 and 4.54 mm are right, but are errors in *height only*. They began at 9.19 and 9.89 mm. Duclusaud kept 25% of its logs for validation |
| 5 | Fix | See above |
| 6 | Fix | See above |
| 7 | Right | Elite: 0.60 rad, 500 ms, 6 kg, full reach, downward (reader). Epson varies speed, load and reach (reader) |
| 8 | Right | GAM p. 5: 50, 70 and 170 N·m for the smallest 5:1 unit. REV warns of shock (reader); its figures are failure or test loads |
| 9 | Add | 35% is for dry screws; oiled ones use 25% (p. 48). 5% settling, 0.10 and p. 35 are right. The friction figures are *maximums* unless tested |
| 10 | Add | Case 8 and 1.2 are right. The maker calls the results approximate and says to add a safety margin |
| 11 | Right | NASA p. 84 is right on split washers. mayr p. 23 asks for coated screws. Build log: about 1 N·m (reader); its fix was retaining compound |
| 12 | Fix | See above |
| 13 | Add | The advice is right. The page has no "Magnet attachment" heading: cite the sense-magnet section, `docs/troubleshooting/calibration.md:25` |
| 14 | Add | Berkeley: 0.0229 rad was the worst of six new units (reader). Four-arm paper blames play for its weakest result (reader). KR30 only approached from one side to *avoid* play, so it backs the "Fails when" line, not the rule |
| 15 | Fix | See above. The quadruped's 10 to 30 minutes is right (reader) |
| 16 | Add | 130 °C in 25 s is right (reader), but at 4 times the torque and 16 times the heat. Say so: at twice the current it takes longer. REV: a small motor failed in 27 s at 40 A and survived 220 s at 20 A |
| 17 | Fix | See above |
| 18 | Right | Table 2, items 2.2 and 2.3 say 1.3 times and 8 hours or a shift. 17.3 × 1.3 = 22.5 N·m |
| 19 | Fix | See above |
| 20 | Right | 0.147 falling to 0.125 N·m/A at 20 A is right. The 13% sum is right: (1 ÷ 0.6 + 0.6) ÷ 2 = 1.13 |
| 21 | Fix | See above |
| 22 | Right | TI pp. 38 and 40 ask for a surge diode at the input and a diode at the output. ½ × 0.5 µH × 293² = 21 mJ |
| 23 | Right | UCC21330 gives 5.1 to 20 kΩ (reader). SLVAF66 6.2, p. 18, gives the reason |
| 24 | Right | 57.2 V from 24 V with 1 µH and 10 µF (reader) |
| 25 | Add | Vishay p. 2 gives 5 mm. The 8 of 40 boards most likely cracked when *separated from the panel* (reader). Add: "Ask for routed, not snapped, board edges" |
| 26 | Right | moteus: 0.1 s, then mode 12, which is damping only. ODrive user: kept moving after the link died (reader). DARPA paper p. 11: at least six minutes without a link |
| 27 | Right | A new reply is recognised by a changed number, and the timer restarts only after a valid one (reader) |
| 28 | Fix | See above. The moteus line is right |
| 29 | Right | Solo: a wrong segment gives exactly 40° at 9:1 (reader). It says nothing on sign; NASA rule 1.07, p. 11, covers that |
| 30 | Right | Beckhoff advises against bandwidth above the resonance (reader) and gives no safe fraction |
| 31 | Right | Printed p. 423 has the formula, with joint friction added to Kd. Zhao: damping suffers far more from delay than stiffness does (reader) |
| 32 | Right | Book pp. 425 and 432, and moteus lines 243-250, agree |
| 33 | Right | "Often within 5%, worst 40%" is right (reader). The average error was 7% |
| 34 | Fix | See above |
| 35 | Add | 5.11 to 8.14 mm is right, with 5 or 10 kg per arm. It includes the *waist*, which alone gave 2.2 to 5.1 mm. Do not read it as arm twist only |
| 36 | Right | ATI p. 1: 30 to 45 minutes. It says zeroing makes the present load the new zero, which is why contact matters |
| 37 | Right | 0.872 and 8.393 mm (reader) |
| 38 | Right | 0.0317 against 0.1638 N·m (reader). The second paper's reference is computed gravity torque, not a sensor |
| 39 | Right | Arithmetic: √(10,000 ÷ 300) = 5.8 |
| 40 | Fix | See above |
| 41 | Right | moteus lines 46-50 are right. The quadruped weighs about 25 kg and strain relief cured its disconnections (reader) |
| 42 | Fix | See above |
| 43 | Fix | See above. The guide's sum is not wrong, but it is too short |
| 44 | Right | L22 paragraphs 195 and 198, 1910.147 (reader) and DGUV table 1 agree |
| 45 | Fix | See above |
| 46 | Right | Ganssle, PDF pp. 13 and 15, supports an external timer and checking every task |
| 47 | Right | Table 1: finger 25, hand 100, head 300 mm. It also lists arm 120 and body 500, worth adding. Etherton asks that workers know how to free a trapped colleague |
| 48 | Right | Finding 10: 92% of 48 |
| 49 | Fix | See above |
| 50 | Right | WIRE p. 20: 150-200 ms hid a 2 ms pulse |
| 51 | Right | NIST's formula gives 3.27 for 20 samples. Zero failures at 95% uses a factor of 3.00. Ten clean tries: 1 − 0.05^(1/10) = 26% |
| 52 | Add | Both figures are right, but the pages are 8 (50% at the limit) and 9 (2.5% with the margin), not 7-8 |

## Confidential or private material

I searched every Markdown file in this folder by pattern; I did not read each one through.

- **Confidential sources: none found.** No mention of the MA600A, Molicel P45B or STPS500 sheets.
- **Home paths, email addresses and the owner's name: none found.**
- **Quotes of 15 words or more: none found from an outside source.** The long quoted lines in the CHALLENGE files appear to be our own proposed wording. The search covered quotes on one line only.

## Limits

- The reader can misreport a page. Read rules 7, 24, 43 and 45 directly before money or safety depends on them.
- For the web pages, page length sometimes cut the reader off. For the OSHA manual, the last quarter was not read.
- "Right" means the source says it. It does not mean the rule suits our joint.
