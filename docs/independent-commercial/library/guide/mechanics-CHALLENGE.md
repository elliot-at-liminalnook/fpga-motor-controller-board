# Mechanics rules, challenged

**Most of the 20 rules survive, but only four survive as written. Two sums are too kind to us, and one rule gives a reason that contradicts itself.** The strongest corrections are these:

1. **The bolt example (A1) uses more friction than its own source allows.** With NASA's default friction it needs 10 M5 screws, not 6.
2. **The end-stop number in B2 leaves out the impact.** 50 N·m is only the motor's slow push. A4's sum, with the peak factor printed in A4's own source, gives about 131 N·m.
3. **The cable figure in A7 does not cover our joint speed.** The cable's twisting limits are 180 °/s and 60 °/s². Our example joint reaches about 300 °/s.

Written 2026-12-23 by reading only. Nothing was built, measured or simulated here. Joint numbers come from [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) and `data.py`. They are makers' figures, estimates or our simulation, not measurements.

"A" is [mechanics-A](mechanics-A.md), "B" is [mechanics-B](mechanics-B.md).

## Verdicts at a glance

| Rule | Verdict | Condition or reason |
|---|---|---|
| A1 bolts carry load by friction | Keep with condition | Friction 0.10 unless faces are cleaned; add 5 % settling |
| A2 and B4 no split washers, use threadlocker | Keep, merge | Better evidence found |
| A3 and B9 measure play first | Keep, merge | Measure at two torques; the 10-hour interval is invented |
| A4 stop energy includes motor push | **Keep** | Add the 1.2 peak factor |
| A5 and B1 no bare set screw or key | Keep with condition | Size the brake hub for the brake, not the motor |
| A6 two bearings, three diameters apart | Keep with condition | First layout only; the 12 mm example needs a strength check |
| A7 and B6 twist per metre | Keep with condition | Use the cable's own limits, including speed |
| A8 fast loop on motor, slow loop on joint | Keep with condition | Belongs in the control chapter |
| A9 follow the clamp maker's recipe | **Keep** | Useful only if we buy such a clamp |
| A10 thread depth 2 diameters in aluminium | Keep with condition | Source calls it often insufficient |
| B2 stop on the moving link | Keep with condition | Its reason is backwards; its number has no impact |
| B3 trap loose screws and pins | **Keep** | Cheap; two single cases |
| B5 glue the magnet | **Keep** | The forum case is a guess, not a second proof |
| B7 support pulleys both sides | Keep with condition | Belts only; the repair was not tested on the page |
| B8 bolt the arm to the flange | Keep with condition | One case, and its shaft still carried torque |
| B10 print direction | Keep with condition | Only if we print loaded parts |

Nothing is rejected outright. Four pairs say the same thing, so 20 entries are really 16 rules.

## The corrections that matter

### A1. Friction bolts: right rule, wrong friction

- **Does the source say it?** Yes. [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf) p. 48 gives 25 % and 35 % preload variation. Page 51 adds 5 % for settling.
- **What A left out.** Page 35 of the same standard caps friction at 0.10 for ordinary surfaces, and at 0.20 for bare metal cleaned by a qualified process. Test data can justify more. A used 0.15 with no source.
- **Corrected sum (our estimate).**
  1. One M5 at 5,900 N, 25 mm radius and friction 0.10 holds 5,900 × 0.10 × 0.025 = 14.8 N·m.
  2. After 35 % and then 5 % are taken off, 9.1 N·m is left.
  3. The simulated 84 N·m brake stop needs 84 / 9.1 = 9.2, so **10 screws**. The hand figure of 105 N·m needs 12.
  4. Even with A's friction of 0.15, adding A's own 5 % gives 13.7 N·m per screw. That is 7 screws, not 6.
- **Counter-example.** A gear maker manages with fewer. Harmonic Drive's HPG catalogue (12/2014), p. 34, Table 34.2, lists six M4 screws on a 30 mm circle for 63 N·m. It asks for class 12.9 screws, a torque wrench and degreased faces (p. 32).
- **What to do with it.** Clean the faces and use strong screws, or use more screws, or fit dowel pins. NASA p. 36 says to use pins unless friction alone is adequate. A dowel pin is a hard, close-fitting pin that carries sideways load.
- **Second source is weak.** The [Sandia paper](https://www.osti.gov/servlets/purl/1642845) (p. 5) says its shaker was too weak to loosen bolts above 1 % of yield. "Only nearly loose bolts came undone" therefore describes the shaker, not bolts.
- **Strength:** strong for the method, on NASA alone.

### A2 and B4. Split washers: the evidence is better than either page says

- **Are the sources independent?** Both pages rest on the same NASA standard (pp. 83-84), so that counts once. Harmonic Drive (p. 32) is a second source.
- **Two more, opened here.**
  - [Izumi and others, PVP2008-61345](https://www.fml.t.u-tokyo.ac.jp/~izumi/papers/PVP2008-61345.pdf) modelled an M10 joint shaken sideways. The spring washer made loosening worse, because it pivots on two edges. This is a computer model.
  - [Bolt Science](https://www.boltscience.com/pages/helicalspringwashers.htm) says such washers go flat at about 10 to 20 % of target preload. It also reports that Junker's 1969 tests found they did not prevent loosening. We did not open Junker's paper.
- **Condition 1.** Threadlocker needs a proven process. NASA p. 38 requires the process to be tested first, because poor cure has caused failures.
- **Condition 2.** Do not put it on a friction clamp's gripping parts (see A9).
- **Strength:** strong.

### A4 and B2. End stops: use A4's sum, then multiply by 1.2

- **Does the source say it?** Yes. [HPC's sheet](https://shop.hpceurope.com/docTech/an/TechAmortisseurDeChocs%2Epdf) adds motion energy and motor push. It also prints a stop force of 1.2 × energy / stroke. A opened this sheet but wrote "before any peak".
- **Our size (our estimate, from A4's numbers).** 1.2 × 10.9 J / 0.1 rad = **131 N·m** at the stop. The motor's share through the gear is 1.2 × 67 = **80 N·m**. The rejected 50 N·m force flange is destroyed at 75 N·m.
- **B2's number is too low.** Its 50 N·m is a slow push with no impact. 131 N·m is 2.6 times as much. B2 says impact is excluded, but its headline does not.
- **B2's reason is backwards.** With the stop on the link, every shaft between gear and stop carries the motor's push. That is how the shafts in [its own thread](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014) twisted (post 19). Post 19 also says the shafts were mostly aluminium.
- **The better reason.** A stop on the link still limits the arm when a hub slips or a shaft breaks. A stop at the gear output cannot.
- **Merged rule.** *Put the stop on the link, and make every part from motor to stop survive the peak: 1.2 × (motion energy + push energy) / stopping angle.*
- **When it fails.** The 1.2 is for a hydraulic damper, which slows evenly. A rubber or plastic buffer can peak higher. A bare metal stop has almost no stroke, so the sum gives a very high force.
- **Strength:** strong for the energy, medium for 1.2 (one supplier).

### A7 and B6. Cable twist: also check speed

- **Does the source say it?** Yes. The igus CFROBOT9 sheet guarantees 5 million cycles at ±180° per metre between -15 and +70 °C.
- **What A left out.** The same sheet limits twisting to 180 °/s and 60 °/s². Its torsion test ran at about 80 to 120 °/s.
- **Our size.** 5.2 rad/s × 57.3 = 298 °/s, or 1.7 times the limit. The guarantee does not cover our joint at full speed. It does not show that the cable would fail.
- **One figure, two families.** B's ±180° (shielded) and ±360° (unshielded) come from a [distributor's article](https://www.digikey.com/en/articles/motion-performance-considerations-for-vfd-cables) on another maker's cable. So 180° per metre is common for shielded robot cable, but it is not a law for all cable.
- **Where it applies.** Only joints that turn about the cable's own line twist it. A knee or elbow can bend the cable instead.
- **Ten diameters.** B rejected this as a universal safe radius and is right. A uses it as igus's figure for its cable and is also right. The [igus page](https://www.igus.eu/flexible-cable/wiki/structure-and-shielding/bend-radius) calls it a rule of thumb.
- **B's "failures".** The [leg-cable post](https://blog-575.pages.dev/2020/10/22/new-leg-cable-management) supports it. The [printer notice](https://blog.bambulab.com/a1-heatbed-cable-callback) blames outside force, such as rough handling, not normal motion. It supports "protect the cable root", not the twist sum.
- **Strength:** strong for the sum, medium for any number.

### A5 and B1. Hubs: size the brake hub for the brake

- **Do the sources say it?** Yes. [Teknic](https://teknic.com/?p=41308) rejects set screws, and rejects keys as the only fixing. The [build log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue) and the [Loctite 680 sheet](https://datasheets.tdx.henkel.com/LOCTITE-680-en_GL.pdf) match B's numbers.
- **Independence.** In the [Machine Design roundtable](https://www.machinedesign.com/motors-drives/article/21832375/engineering-roundtable-proper-use-of-locking-devices-in-motion-applications) every speaker works for a company that sells locking parts. Count it as one interested voice.
- **What both missed.** B sized the glue for the motor's 3.3 N·m. The brake can give 4 N·m + 75 % = 7 N·m.
- **Corrected sum (our estimate).** 7 / 0.004 = 1,750 N over 377 mm² is **4.6 N/mm²**.
  - One fifth of 26 (steel, typical) is 5.2, so it just passes.
  - One fifth of 19.3 (steel, guaranteed after 24 h) is 3.9, so it fails.
  - One fifth of 16 (aluminium) is 3.2, so it fails.
  - Lengthen the joint to about 22 mm for aluminium, or keep a key as backup.
- **Counter-example.** Keys are not useless in reversal. The Kendrion INTORQ BFK458 manual (06/2021), p. 38, sizes its keyed hub for one million braking operations in reversing mode. The next page still says to glue the hub for reversing duty.
- **When it fails.** Heat. The sheet's hot-strength curve is a picture we could not read as numbers. A brake beside a hot motor needs that check.
- **Strength:** strong against set screws, medium for the factor of five (one builder's choice).

## The remaining rules, briefly

### A3 and B9. Measure play before tuning: keep

- Independent support is good. The [Berkeley paper](https://arxiv.org/html/2504.17249v1) measured at most 0.0229 rad on six new printed actuators.
- **Correction to B9.** The [other printed-actuator paper](https://arxiv.org/pdf/2202.12395) did not measure play directly. It saw the difference between two encoders grow from 56 to 82 mrad. It *assumed* stiffness stayed constant and called the growth play.
- **Condition.** That is why one push is not enough. Push at two different torques. Movement that grows with torque is twist, and the part that does not is play.
- **Our size.** Our model's play range, 2 to 30 mrad, is an estimate. At 0.4 m that is 0.8 to 12 mm, so this one measurement would replace a wide guess.
- "Again after 10 hours" has no source, as B admits. Write "after the first day of work and after any overload".

### A6. Bearing spacing: keep as a first sketch

- [Slocum](https://web.mit.edu/course/2/2.70/Lecture%20Materials/Documents/Week%2002/Topic%202%20Fundamental%20Principles.pdf) slide 3-8 does say more than three diameters. Below that he says "be careful", not "never".
- **The example misleads.** A solid 12 mm shaft with 84 N·m of twist sees 16 × 84 / (π × 0.012³) = 248 N/mm² of shear (our estimate). Compare that with the chosen steel before using this size. Choose the diameter for torque first, then the spacing.
- **Our size.** Most robot joints of 10 to 60 N·m are too flat for this. One bearing rated for tilt is the normal answer.
- [Schaeffler](https://medias-at.schaeffler.com/en/knowledge-center/rolling-bearings/design-of-bearing-arrangements) supports one fixed and one sliding bearing. It also shows two other valid layouts.

### A8. Two loops: keep, and move it

- [maxon's note](https://support.maxongroup.com/hc/de/article_attachments/360010514459) supports it, with bench plots. With play the gain is described only as "smaller error". The "one sixth" is for a springy coupling, as A says.
- The [trade article](https://www.machinedesign.com/machine-design/article/21812727/backlash-instability) gives the layout but no test.
- **When it fails.** maxon sells the dual-loop drive and compared it only with a single loop on the *load*. It did not test a single loop on the motor, which is the usual choice.

### A9. Clamp maker's recipe: keep

- Fenner's page says both things. It bans anaerobic glue, such as Loctite, on its clamps, and warns against polished shafts.
- **A conflict to flag.** Teknic suggests a little Loctite on a clamp's screw. The roundtable's R+W speaker wants a lightly oiled shaft. This proves A's point: follow the maker of the part in your hand.

### A10. Thread depth: keep as a first guess

- [Nord-Lock](https://www.nord-lock.com/insights/bolting-tips/2015/the-experts-thread-engagement-in-a-tapped-hole/) gives 1 and 2 diameters, but says these are often not sufficient. A's "guideline" is too mild a summary.
- For class 12.9 screws, repeated removal or soft alloy, calculate or fit a steel insert.

### B3. Trap loose parts: keep

- The [arm log](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023) confirms the axle that walked out. The [industrial-arm thread](https://forum.universal-robots.com/t/loose-screws-in-joints/16234) confirms a brake stopped by loose parts, by one user's account.
- NASA p. 37 gives lost fasteners as the reason for its locking rule. That is a third, independent voice.

### B5. Glue the magnet: keep

- [mjbots](https://mjbots.github.io/moteus/troubleshooting/calibration) is firm: no slipping at all, and glue at every joint.
- The [ODrive thread](https://discourse.odriverobotics.com/t/spinout-mechanical-power-issue/11666) is a helper's guess from symptoms. Nobody inspected the magnet. Strength is **medium**, not "medium to strong".
- **Our size.** With 20 pole pairs, 1° of magnet slip is 20° of electrical angle. Torque per ampere falls to cos 20° = 94 %. At 4.5° it is zero. High-pole motors make this rule more important.

### B7. Support both sides: keep for belts

- The [failure](https://blog-575.pages.dev/2019/05/22/results-from-maker-faire-2019) is well described.
- **The repair is not proven there.** The [new-leg post](https://blog-575.pages.dev/2019/06/03/first-assembled-full-rotation-leg/) reports no skipping test. It also changed belt pitch and width at the same time.
- [Katz](http://build-its-inprogress.blogspot.com/2016/02/planetary-gearboxes.html) supported his carrier both sides for compactness and bearing spacing. It was a design choice, not a cure for a failure.
- Our joint has no belt. The useful part for us is missed rule 2 below.

### B8. Bolt to the flange: keep

- In post 4 the bolts went through the sprocket, the arm **and the shaft**. The shaft was not relieved completely.
- The [15 to 20° play case](https://www.chiefdelphi.com/t/excessive-backlash-maxplanetary-intermittent/496363) has no confirmed cause.
- The [teaching guide](https://frcdesign-org.pages.dev/learning-course/stage2/2B/strength) supports fixed axles and limits turning shafts to low loads.
- **Our size.** The planned gear has a half-inch hex socket, which [failed at 250 N·m](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) in the maker's still-load test. Against 84 N·m that is a ratio of 3.0 to breaking, with no shock or life figure.

### B10. Print direction: keep only if we print loaded parts

- The split shell is real, and the printed-actuator paper explains the layer choice.
- The Berkeley paper does not state its print direction in the text we read. It supports through-screws and brass parts only.
- Strength is **medium to strong**. For a metal joint carrying 84 N·m stops, the better advice is not to print the load path.

## Strong rules both missed

### 1. Treat every gear overload as spending from a small budget

- **Rule.** Count hard stops and crashes. Each one above the gear's repeated-peak rating uses up life.
- **Number.** Harmonic Drive's HPG catalogue, p. 21, equation 21.9, allows 10^x momentary peaks, where x = 8.5 - 1.5 × (peak / repeated-peak limit).

| Peak ÷ repeated limit | Allowed events (by hand) |
|---|---|
| 2 | about 316,000 |
| 3 | 10,000 |
| 4 | about 316 |

- **Second source.** ABB's [IRB 1200 manual](https://www.manualslib.com/manual/2532790/Abb-Irb-1200.html?page=128) warns that hitting a mechanical stop can shorten gearbox life.
- **Third source.** REV, the maker of our planned gear, warns that shock can break it inside its static limits. It publishes no count.
- **When it fails.** The formula is for that maker's planetary gears. Do not apply its numbers to our kit.
- **Strength:** strong for the principle, medium for the formula.
- **Check.** Have the drive log every stop with its speed and current.
- **Affects.** `library/gears/failure.md`, PARTS.

### 2. Let a bearing carry the arm, never the gear's output shaft

- **Rule.** Give the arm its own bearings. The gear should see torque only.
- **Why.** REV's load page says a cantilevered (one-sided) load lowers the torque its gearbox can take. The belt failure in B7 is the same fault. Harmonic Drive builds a tilt-rated bearing into its output for this reason.
- **When it fails.** Two bearing sets that are out of line fight each other. Leave some freedom in the coupling.
- **Strength:** strong. Two gear makers and one diagnosed failure.
- **Check.** On the drawing, find where the arm's weight reaches the frame. If the path crosses the gear, change it.

### 3. After any hard hit on a stop, inspect it, and replace it if bent, loose or damaged

- **Source.** The same ABB page requires this, with power removed first.
- **Why.** A deformed stop has already used its stroke. The next hit gives a higher peak.
- **Strength:** medium to strong. One maker's manual opened; search results showed the same text for several of its robots.
- **Affects.** Any upkeep or restart procedure.

### 4. Follow the largest torque through every part, not the motor's torque

- **Rule.** List each part from rotor to hand. Beside each, write the largest of the motor push, the brake and the stop impact.
- **Why.** This page's largest corrections all come from using the motor's figure where the brake or impact was larger.
- **Our numbers (our estimate or simulation).** Load 17.3, motor 50, brake stop 84 to 105, end stop about 131 N·m at the link. The worst case is 7.6 times the load.
- **Strength:** it is arithmetic, not a finding from a source.
- **Check.** One table, under an hour.

## What to carry into the final guide

If only six mechanics rules fit, use these:

1. Trace the largest torque, including brake and impact, through every part (missed 4).
2. Clamp joints so friction holds with friction 0.10 and 35 % less preload, or add dowels (A1).
3. Size stops for motion plus motor push, times 1.2 (A4 with B2).
4. No bare set screws or split washers. Clamp or glue hubs, and trap every small part (A2, A5, B1, B3, B4).
5. Measure play at the output, at two torques, before tuning and after any overload (A3, B9).
6. Let a bearing carry the arm, and count every gear overload (missed 1 and 2).

## What was not checked

- **Not opened:** NASA RP-1228, Junker 1969, and the text of ISO 10218-1 on axis stops. A search summary says a stop must hold at full load and speed. Treat that as unverified.
- **Not readable as text:** the igus installation guide (A7) and the hot-strength curve of Loctite 680.
- **Read only in part:** the NSK sheet (A6), and the Tsubaki catalogue (A5, A9), by word search.
- **Read through a summarising tool:** all ordinary web pages, including Teknic, Nord-Lock, REV, ABB, the forums and the blogs. The NASA, Sandia, Slocum, maxon, HPC, Izumi and printed-actuator PDFs were read as text, at the relevant pages.
- One pattern to remember: many build stories in B come from one author's blog. They count as one source across B1, B6, B7 and B10.
