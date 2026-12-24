# Mechanics rules, collector B: what broke on real robots

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Collected 23 December 2026 from build logs, team write-ups, robot papers, two makers' manuals and one NASA standard.

**Conclusion.** Most of the breakages found here were not in the gear teeth. They were at the joins: a gear slipping on its shaft, a pin walking out, a screw dropping into a brake, a cable bent at its root, a printed shell splitting. Design the joins first. Then find the play and the weak part on the bench, with the power off.

**How to read this page.**

- *Strong* means measured, or agreed by several independent sources. *Medium* means one good source, or several user reports. *Folklore* means often repeated without evidence.
- Build logs are honest about failures, but they are single cases. They show that something can happen, not how often.
- Web pages were read through a tool that extracts and summarises text. The NASA standard, the Loctite 680 sheet and the 3D-printed actuator paper were read directly as text.
- mjbots posts were read on a mirror of the author's blog (blog-575.pages.dev). Several posts by one author count as one source.
- Numbers marked **our estimate** are hand arithmetic for the example joint. Nothing has been built or measured. That joint has a 15:1 gear, a 17.3 N.m load with the hand 0.4 m out, and a motor giving 0.083 N.m/A at up to 40 A ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)). So the motor makes about 40 x 0.083 = 3.3 N.m. The output could see 3.3 x 15 = 50 N.m before friction, or 2.9 times the load.

## The rules

### 1. Never let a set screw carry a motor's full torque. Glue or clamp the whole shaft, and keep the glue below one fifth of its rated shear strength.

A set screw is a small screw that presses sideways on a shaft.

- **Why it works.** Glue or a clamp spreads the load over the whole contact area. A set screw puts it on one small spot, which deforms and then lets go.
- **What failed.** A jumping robot's 4 mm motor shaft carried about 1 N.m. The gear's set screw kept loosening, with and without threadlocker. The builder changed to Loctite 680, a retaining compound (glue for close-fitting round parts).
- **The sum.** Shear stress = torque / (radius x area). The area is pi x 4 mm x 8 mm = 100 mm². The force is 1 N.m / 0.002 m = 500 N. The stress is 5 N/mm².
- **What the maker says.** Typical strength after 7 days at 22 °C is 26 N/mm² on steel, 28 on stainless and 16 on aluminium. After 24 hours the guaranteed minimum on steel is 19.3 N/mm².
- **For our 8 mm shaft (our estimate).** With 15 mm of glued length, the area is 377 mm², the force 825 N and the stress 2.2 N/mm². That is about one seventh of the aluminium figure.
- **When it fails.** Dirty or oily parts, large gaps, aluminium, or heat. The sheet's figures are for steady load, not millions of reversals. Taking 680 apart needs about 250 °C, which would harm a nearby magnet or brake. Plan the disassembly first.
- **Strength.** Medium to strong: one clear failure with a calculation that agrees with the maker's sheet. The factor of five is that builder's margin, not a standard.
- **Sources.** [Pinions, set screws, and glue](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue) (user report). [Loctite 680 sheet, August 2016](https://datasheets.tdx.henkel.com/LOCTITE-680-en_GL.pdf), "Typical performance of cured material" and "For disassembly" (maker's specification).
- **Check in under an hour.** Do the sum above for every hub. Draw a paint line across hub and shaft, and look at it after each test. A broken line means slip.

### 2. Put the end stop on the moving link itself, and make it survive the motor's full torque times the gear ratio.

An end stop is the solid block that limits a joint's travel.

- **Why it works.** The stop force then goes straight into the frame. If the stop is further along, every shaft and socket between gear and stop carries the full motor torque.
- **What failed.** In one thread, competition teams describe twisted hex shafts. One poster sees it almost every year, when a high-ratio gearbox drives a shaft past its stop. Another robot had no hard or soft limits. Both shafts holding its arm twisted and sheared under a new operator.
- **For our joint (our estimate).** Size the stop for at least 50 N.m, not for the 17.3 N.m load. A stop 50 mm from the axis then sees 50 / 0.05 = 1000 N, before any impact.
- **When it fails.** This covers slow pushing only. In a fast hit, the spinning rotor adds energy that current limiting cannot remove in time. A software limit is still needed before the stop, but it does not help if the position reading is wrong.
- **Strength.** Medium: several independent user reports, no measured torque. We found no published figure for how far before the stop a software limit should act.
- **Source.** [Twisted hex shafts thread](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014), posts 9 and 19 (user reports).
- **Check in under an hour.** On the drawing, trace the path from motor to stop. List each part and its torque limit. The weakest must hold more than the motor can make.

### 3. Assume every small screw and pin inside a joint will come out. Trap it, so that it cannot reach the gears or the brake.

- **Why it works.** Glue and friction can fail. A shoulder, cover or neighbouring part that blocks the way out does not depend on either.
- **What failed, 1.** A printed robot arm ran for two days at a fair. A planet gear's axle then slid out, the gear left its place, and the shoulder gearbox was destroyed.
- **What failed, 2.** A user of a new industrial arm reported a loose screw from the brake's solenoid. It rattled inside the joint and the brake stopped working. The user blamed too few threads engaged and no locking patch. The page shows no confirmation from the maker.
- **Why it matters here.** Our joint also relies on a brake inside a moving assembly. One loose screw could defeat it.
- **When it fails.** A trapped part can still rattle and wear. Trapping limits the damage; it does not keep the joint tight.
- **Strength.** Medium: two unrelated failures. NASA gives a similar reason for its locking rule: loose fasteners have become debris (rule 4).
- **Sources.** [Gearbox collapse in Prague](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023) (user report). [Loose screws in joints](https://forum.universal-robots.com/t/loose-screws-in-joints/16234) (user report).
- **Check in under an hour.** Go through the assembly drawing. For each pin and screw ask: "If this lets go, what stops it, and where does it land?"

### 4. Rely on bolt tension first and cured threadlocker second. Leave out split washers.

Preload is the stretch in a tightened bolt that clamps the parts together.

- **Why it works.** Friction from preload stops the parts slipping, and slip is what unscrews a bolt. Cured glue fills the thread gap and blocks turning.
- **What the standard says.** NASA requires at least one locking feature that does not depend on preload. It reports that properly cured adhesives keep preload comparatively well under severe vibration. It says split and tooth washers "provide minimal, if any, locking".
- **Exception: pivots.** If the bolt is itself the hinge pin, glue or a nylon-insert nut is not enough alone. NASA requires a mechanical lock, such as a cotter pin or safety wire.
- **When it fails.** Uncured or contaminated glue. In a blind hole, trapped air can push the glue out of the threads. NASA notes that some makers advise putting it in the bottom of the hole. Glue cannot rescue a joint that slips because it is too weak. In rule 1, threadlocker did not save the set screw.
- **Strength.** Strong: a public engineering standard based on test and flight experience. It is written for spacecraft, so take the principles, not the paperwork.
- **Source.** [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), sections 4.6.1 to 4.6.3 (pages 37 to 38) and B.2 and B.5 (pages 83 to 91).
- **Check in under an hour.** Draw a paint line across every bolt head. Photograph them. Compare after the first hour of motion.

### 5. Glue the encoder magnet at every join. Suspect it first if recalibrating "fixes" a motor.

The magnet on the rotor tells the drive where the rotor is.

- **Why it works.** The drive steers current by the magnet's angle. If the magnet slips, the current is wrong although nothing looks broken.
- **What the makers say.** mjbots requires a rigid mount with no slip and says magnetic attraction alone will not hold it. If there is a spacer, glue magnet to spacer and spacer to rotor. It gives a gap of about 2 mm, with 1.5 to 2.5 mm suitable, for its own magnets.
- **What failed.** An ODrive user's motor stopped at speed while current still flowed. Recalibration helped for a while. The answer pointed to a slipping magnet. No confirmed repair was posted.
- **When it fails.** Heat. mjbots rates the magnets supplied with the moteus x1 to 140 °C, and with the r4, n1 and c1 to 70 °C. The glue has its own limit, which we did not check. Glue can also run: in one case it fixed the magnet to the stationary bracket as well.
- **Strength.** Medium to strong: one drive maker's manual, and a separate forum case on another make of drive.
- **Sources.** [moteus calibration troubleshooting](https://mjbots.github.io/moteus/troubleshooting/calibration), "Magnet attachment", "Air gap" and "Temperature" (maker's guidance). [ODrive forum thread 11666](https://discourse.odriverobotics.com/t/spinout-mechanical-power-issue/11666) (user report).
- **Check in under an hour.** Mark magnet and rotor with one line. Record the calibration offset, and compare it after the first hot run. A changed offset means slip.

### 6. Work out cable twist in degrees per metre. If it exceeds the cable's rating, route the cable in a bend with a guide that sets the radius.

- **Why it works.** Twist per metre = joint angle / free length between clamps. A short free length puts all the movement into a few strands.
- **What failed, 1.** A walking robot's harness was replaced again and again once it began to run faster. The builder then put the wires in split nylon conduit held at each joint, so the conduit set the bend. It passed about 100,000 leg cycles without visible harm.
- **What failed, 2.** A 3D printer maker traced cable damage to sharp bending at the cable's root. Its life test had covered normal motion but not that abuse. The fix was a clip that limits the bend.
- **Rating to compare.** One cable family is rated ±180° per metre with a shield and ±360° without. Look for such a rating on any cable you choose.
- **For our joint (our estimate).** A joint turning ±90° needs 90 / 180 = 0.5 m of free shielded cable. With only 0.1 m free, the twist is ±900° per metre, five times the rating. So bend it; do not twist it.
- **When it fails.** Bend life depends on radius, speed and cable type. The two failures above give no safe radius, so use the chosen cable's sheet. 100,000 cycles is only 28 hours at one cycle per second.
- **Strength.** Strong for the principle: two unrelated failures and suppliers' guidance agree. Medium for the cycle figure: one test, no cable type given.
- **Sources.** [New leg cable management](https://blog-575.pages.dev/2020/10/22/new-leg-cable-management) (user test). [Heatbed cable notice](https://blog.bambulab.com/a1-heatbed-cable-callback) (maker's statement). [Robot cable guide](https://www.l-com.com/resources/blog/robot-cables-dress-packs-guide) (supplier's guidance, twist sum). [Cable article](https://www.digikey.com/en/articles/motion-performance-considerations-for-vfd-cables) (distributor's article, ratings).
- **Check in under an hour.** With power off, move the joint by hand through full travel. Look for any point where the cable goes tight, kinks, or bends right at a connector.

### 7. Support belt pulleys and loaded shafts on both sides, and check them under full tension.

- **Why it works.** A shaft held at one end tilts under side load. Gears and belts then touch over only part of their width.
- **What failed.** A robot's leg belts kept skipping teeth. New pulleys, belt tension and gait changes did not cure it. The shoulder was bending under belt tension, so the belt met half the pulley or less.
- **What fixed the design.** The next leg had a bearing on the far side of the pulley. The belt went from 3 mm pitch, 6 mm wide to 5 mm pitch, 15 mm wide. Its recommended tension was about 120 lb (530 N).
- **A second source.** Ben Katz's early planetary gearbox also holds its planet carrier in bearings on both sides.
- **When it fails.** Two bearings that are out of line fight each other. A third support on a stiff shaft can add load instead of removing it.
- **Strength.** Medium to strong: one well-diagnosed failure, plus an independent design with the same choice.
- **Sources.** [Results from Maker Faire 2019](https://blog-575.pages.dev/2019/05/22/results-from-maker-faire-2019) and [First assembled full rotation leg](https://blog-575.pages.dev/2019/06/03/first-assembled-full-rotation-leg/) (user reports). [Planetary gearboxes](http://build-its-inprogress.blogspot.com/2016/02/planetary-gearboxes.html) (build log).
- **Check in under an hour.** With power off, load the joint with a known weight. Measure the shaft's sideways movement with a dial gauge.

### 8. Bolt the arm to the output gear or flange. Let the shaft only locate it.

A dead axle is a fixed shaft that the arm turns on. A live axle turns and carries the torque.

- **Why it works.** Bolts on a wide circle carry torque at a large radius. A thin shaft carries it at a small radius, so it twists, and any gap at its flats becomes a large angle.
- **What failed.** One team twisted two steel hex shafts on a climber. They then bolted the sprocket straight to the arm, and it did not break again. Another arm, driven directly from a gearbox's hex output, showed a user-estimated 15 to 20° of play after overloads. The cause was not confirmed.
- **When it fails.** The bolts must clamp hard enough that friction carries the load. Loose bolts in large holes add play of their own.
- **Strength.** Medium to strong: user reports and a separate teaching guide agree. No torque was measured.
- **Sources.** [Twisted hex shafts thread](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014), post 4, and [gearbox play thread](https://www.chiefdelphi.com/t/excessive-backlash-maxplanetary-intermittent/496363), post 1 (user reports). FRCDesign course pages on [strength](https://frcdesign-org.pages.dev/learning-course/stage2/2B/strength) and [backlash](https://frcdesign-org.pages.dev/learning-course/stage2/2B/backlash) (teaching guide).
- **Check in under an hour.** Lock the motor. Push the arm both ways with a luggage scale and note the movement. Repeat at the gearbox output. The difference is play in your own hub.

### 9. Measure play at the output before tuning, then again after 10 hours and after any overload.

Play, or backlash, is the free movement when a gear reverses.

- **Why it works.** Play sets a floor on position accuracy that motor-side control cannot remove. Growing play is also an early sign of wear or a loose hub.
- **What was measured, 1.** Six new printed actuators showed at most 0.0229 rad of play. The authors call it the main source of steady position error in the actuator.
- **What was measured, 2.** Two other printed actuators ran 57 hours, about 420,000 strides. Play grew by about 13 mrad each, at a steady 0.25 mrad per hour. Nothing broke.
- **For our joint (our estimate).** Play of 0.0229 rad moves a hand 0.4 m out by 0.0229 x 400 mm = 9 mm.
- **When it fails.** Gravity can hold the gear against one side and hide the play until the load reverses. Those growth rates are for printed plastic gears, not steel ones. The 10-hour interval is our choice, not a published one.
- **Strength.** Strong for the size and growth in printed gears: two independent papers. Medium for our metal gearbox.
- **Sources.** [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1), sections IV-C and IV-E (measured). [3D-printed actuators for legged robots](https://arxiv.org/pdf/2202.12395), lifecycle results before section 4.6 (measured).
- **Check in under an hour.** Lock the motor and fix a pointer 0.4 m from the axis. Push gently both ways. Movement in millimetres / 400 = play in radians.

### 10. Print load-bearing parts so that the load runs along the layers. Clamp them with through-bolts where it cannot.

- **Why it works.** Printed plastic is weakest between its layers.
- **What failed.** The 1.5 mm printed shell of a gearbox carried a 20 lb (9 kg) robot. Its layers ran the wrong way for the load, and it split along them. That ended the robot's run. The stopgap was a 3 mm ring with the layers turned, glued on with epoxy.
- **What others do.** One actuator paper prints gears flat, adds metal pins where shear crosses the layers, and squeezes the carrier halves together with screws. The other uses through-screws and embedded brass parts for the same reason.
- **When it fails.** Layer direction does not cure heat or slow creep under a bolt head. We found no robot test that measured lost bolt tension in printed parts, so treat that as open.
- **Strength.** Strong: one clear failure and two independent papers.
- **Sources.** [Results from Maker Faire 2019](https://blog-575.pages.dev/2019/05/22/results-from-maker-faire-2019) and [Working around motor shroud failures](https://blog-575.pages.dev/2019/05/23/working-around-motor-shroud-failures/) (user reports). [Printed actuators paper](https://arxiv.org/pdf/2202.12395), design section (authors' experience). [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1), section III-C (authors' design).
- **Check in under an hour.** For each printed part, draw the load arrow and the layer lines on one sketch. Redesign any part whose layers are being pulled apart.

## What this changes in our pages

These are suggestions for the coordinator. No other file was changed.

| Finding | Page affected |
|---|---|
| The motor shaft hub and brake hub need a slip sum and a disassembly plan (rule 1) | [PARTS](../../../../independent/commercial/joint/outside/PARTS.md), "To make yourself" |
| An end stop sized for 50 N.m, not 17.3 N.m (rule 2) | PARTS, frame |
| A loose screw inside the brake is a fault worth listing (rule 3) | [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), [ROBOTSTOP](../../topics/ROBOTSTOP.md) |
| A slipped magnet as a cause of wrong position (rule 5) | VIRTUALJOINT |

## Rules rejected, and why

- **"Never use a key, because it adds play."** Too broad. A [Machine Design article](https://www.machinedesign.com/archive/article/21817552/sorting-out-shaft-connections) gives up to 0.015 mm of clearance. On our 8 mm motor shaft that is 0.015 / 4 = 3.75 mrad, but only 0.25 mrad after the 15:1 gear (our estimate). The better rule is: avoid a loose key on the *output* side. The article does warn that reversing loads widen keyways, so a key on the motor side still needs a tight fit.
- **"Split washers stop bolts loosening."** Contradicted by NASA-STD-5020B, B.2 (rule 4).
- **"Put the encoder as close to the motor as you can."** One [team's guide](https://howdybots.org/wp-content/uploads/2019/12/Dont_Break_Your_Bot_Whitepaper-V1.pdf) (page 5) advises this for easy tuning. It admits that this hides play at the arm. A stop board needs to know where the arm is, so the advice does not transfer.
- **"Build in a weak link, such as a chain, to save the gearbox."** The same guide (page 4) suggests it. If the weak link sits between the brake and the arm, its failure drops the load. Reject it for any joint that holds weight.
- **"Bend radius of ten cable diameters is always safe."** Search results gave different values for different cables, and we opened no cable datasheet that supports one figure for all. Use the sheet for the chosen cable.
- **"Let the joint go limp in a fall."** Interesting, but too narrow. In [Q8bot drop tests](https://arxiv.org/html/2508.01149v1) (Table III), gearboxes failed from 75 cm with torque on and survived with torque off. They failed at 100 cm with torque off. That is one miniature robot with small servos. It also conflicts with closing a brake at once. Passed to the fall and control chapters as a question.
- **"Test for an hour and it is good."** One builder's first feet snapped after about [an hour of walking](https://blog-575.pages.dev/2020/06/10/another-foot-failure/). The stronger replacement survived heavy use and then failed too. A short test finds only the worst mistakes.

## What could not be found or read

- **Failure rates.** About 15 searches on leg, arm and actuator failures found no count of failures per hour by mechanical part. The nearest is one team's statement that its Atlas robot went hours or, at most, days between failures ([paper](http://chenggang-liu.com/publications/jfr-what.pdf)). It covers the whole robot, not just mechanics.
- **The MIT Mini Cheetah actuator thesis.** The server refused the download. Its bearing-load section is worth reading by hand.
- **NASA's older Fastener Design Manual and a thesis on bolt loosening.** Neither could be opened. The newer NASA standard was used instead.
- **Shaft alignment.** We found no robot failure with a measured misalignment, so there is no rule here with a number for it.

## One experiment card

- **Question.** Does the glued or clamped motor hub slip under repeated reversals?
- **Why it matters.** The maker's strength figures are for steady load. A slip would separate the motor from the brake and the arm.
- **Method.** On a bench fixture with no arm fitted, apply ±3.3 N.m to a sample hub for 100,000 reversals behind a guard. Check a paint line, then measure the steady torque at which it slips.
- **Expected by hand.** About 2.2 N/mm² of shear against a typical 16 N/mm² on aluminium. No slip, and a final slip torque near 3.3 x 16 / 2.2 = 24 N.m.
- **Would change our minds.** Any movement of the line, or final slip below 10 N.m.
- **Load.** Hardware.
- **Priority.** High, before the first loaded arm test.
