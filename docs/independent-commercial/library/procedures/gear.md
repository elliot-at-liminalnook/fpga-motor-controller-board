# Gear bench test: friction, play, stiffness and output shaft twist

**Not yet approved for use: desk study, never carried out.**

**One unpowered bench test can tell whether the $100 kit gear fits our joint model. It needs two levers, two scales and two dial indicators. No motor, no arm, no raised weight.**

Written 2026-12-23 from reading and hand sums, and repaired the same day after a [safety review](gear-REVIEW.md). Nothing was bought, built or measured. Joint loads are our simulation or estimates. Buying needs the owner's written yes. The last section lists what a second person must check first.

## Five rules that hold all the way through

1. **Never load the output above 17.7 N·m.** That is 3,600 g on scale A. This test does not show that the gear survives a brake stop (84 N·m in simulation, 105 to 128 by hand).
2. **Never loosen a post, clamp, hook or lock while a line is tight.** Let the load down only with the nut or the turnbuckles.
3. **Never hook or unhook a stretched spring.**
4. **Never press "on", "zero" or "tare" while a line is tight.** The scale could hide the load.
5. **Take the input lever and its stop pins off before anybody turns the output.** The input turns 15 times faster.

Never fit a motor. Turned through the gear it would make voltage and could feed a drive.

## What it decides

| Question | Decision it settles |
|---|---|
| How much play, and where? | Keep the kit for a bench joint, repair the hexagon fit, or drop the kit for arms |
| How stiff? How much is the shaft? | Whether a steel shaft is worth making; the stiffness in `joint/outside/data.py` |
| How much friction, fixed and with load? | The friction law in the same file; whether twice our friction is still a fair "bad day" |

It does not settle which drive to buy. Every drive would have the same gear.

## Words

- **Play:** how far the output turns freely before parts touch.
- **Stiffness:** torque needed to twist the output by one radian, after the play is used up.
- **mrad:** a thousandth of a radian, 0.057°. At 100 mm from the axis, 1 mrad is 0.1 mm.
- **Fixed friction** is there without load. **Load friction** grows with the torque carried.
- **Socket:** the six-sided hole in the gear's output. **Hexagon:** the half-inch shaft that sits in it.
- **Lean:** the shaft tilting in its socket. A pointer can mistake it for turning.
- **Free length:** shaft between the socket and the lever.
- **Turnbuckle:** a threaded sleeve that shortens a line as you turn it. It stays where you leave it.
- **Pulling rod:** a long threaded rod that passes through a post. A nut behind the post draws it in.
- **Square:** the lever at a right angle to its line.

## Why this rig stores little energy

- **The gear axis stands upright, so both levers move level.** Nothing is lifted, so nothing can fall. Lever weight also stays out of the readings.
- **Threads pull, not hands and not hanging weights.** Let go and nothing moves.
- **Without the spring:** ½ × 17.3 × (17.3 ÷ 700) = 0.2 J.
- **With the spring of part C,** at the highest planned load of 3,474 g: 34.1² ÷ (2 × 400) = 1.5 J. If the safety cord catches at 110 mm of stretch: 44² ÷ 800 = 2.4 J.
- **A broken line could still whip a lever.** So clear covers (3 mm polycarbonate, our choice, no source) go over the gear, both levers, **both scales and the spring**. Stop pins limit the levers. You wear eye protection.

## Parts and instruments

Prices were seen on 2026-12-23, without shipping or tax. "Extract" means seen only in a search result.

| Item | Needed | Price seen |
|---|---|---|
| REV base kit REV-25-2109, 3:1 and 5:1 cartridges | The gear under test, with its tapped output shaft | [$36](https://www.revrobotics.com/rev-25-2109/) + $32 + $32. Cartridges were [marked out of stock](../gears/kit.md) |
| Half-inch hexagon bar, 1144 steel, certified 100 ksi, 76 mm | Part D only. **Needs a #10-32 threaded hole in one end:** ask a machine shop | [Bar listed](https://www.mcmaster.com/products/carbon-steel-hex-bars/), price not readable; hole not priced |
| 8 mm shaft with 2 mm keyway, about 100 mm | Stands in for the motor shaft | [$37.79 for 500 mm](https://www.zoro.com/zoro-select-keyed-shaft-500-mm-1045-carbon-steel-zshkk-m08-m0500-104su/i/G712534388/) (extract) |
| Two dial indicators, 25 mm travel, on magnetic bases | ±0.025 mm; estimate the last 0.01 mm. Four would halve the work | [$47.95 each](https://www.penntoolco.com/igaging-digital-indicator-w-magnetic-base-set-34-101/). That page states no accuracy; [Grizzly](https://www.grizzly.com/products/igaging-1-dial-indicator-and-small-magnetic-base/t24803), $48.95, says within 0.001 in (extract) |
| Scale A, output, 5 kg | ±5 g. **Auto-off must switch off.** Avoid 50 kg scales: see below | [5 kg, ±5 g](https://www.mcmaster.com/products/digital-hanging-scales/), price not shown |
| Scale B, input, 2 to 3 kg | ±2 g; 10 g steps are too coarse for part A. Auto-off must switch off | [2.7 kg, ±2 g](https://www.mcmaster.com/products/digital-hanging-scales/), price not shown |
| Known weight, 1 kg | ±0.5 % (5 g) or better | [$86, class M2](https://www.ricelake.com/) (extract, seller's site). Free: a bottle weighed on a shop's checked counter scale |
| Two turnbuckles, about 75 mm of travel | One for the input line, one held in reserve in the output line. Rated far above 50 N | [$12.14 for two M6](https://www.walmart.com/) (extract) |
| Pulling rod: M6 threaded rod, washer, three nuts | **At least 130 mm of usable thread** | Not priced |
| Pull spring, about 0.4 N/mm, never above 0.5 | Must stretch 120 mm and carry 60 N | [$12.19](https://www.zoro.com/spec-extension-spring-carbon-steel-hm2802500189m/i/G512479759/) (extract). **Its load limit is unverified. Check before ordering** |
| Lines: steel wire rope or chain, with closed shackles | Marked working load of 500 N or more (our choice, about 11 times the cord's 44 N). No open hooks, no stretchy rope | Not priced |
| Safety cord across the spring: the same steel wire rope | Goes tight at 110 mm of spring stretch | Not priced |
| Hub with half-inch hexagon bore, for the output lever | 17.7 N·m | [$7.99](https://www.robotshop.com/products/servocity-1310-series-hyper-hub-1-2-hex-bore). No torque rating, bolt pattern not given |
| Two thin half-inch hexagon clamp collars | Carry the pointers | [$4.40 to $5.90](https://andymark.com/products/1-2-in-hex-collar-clamps) each (extract) |
| Output lever: flat aluminium bar 25 × 10 mm, 550 mm. Input lever: 130 mm, with a clamped and keyed 8 mm hub | Holes 500 mm and 100 mm from the axis, each true to 1 mm and 0.5 mm. One more hole at 200 mm in the output lever | Not priced |
| Frame, **steel** plate and **steel** rails, clear covers, stop pins, short output handle, caliper, eye protection | Magnetic bases do not hold on aluminium | Not priced |

**Cost: more than $430, total unknown.** An earlier sum of about $430 used two $32.99 scales with 10 g steps, which are too coarse for part A. It also left out the bar, frame, levers, covers, pulling rod and lines.

**Lever strength by hand:** 17.3 N·m ÷ (10 × 25² ÷ 6 = 1,042 mm³) = 17 MPa. That is low for any aluminium bar.

**Why the output line needs 130 mm of thread:**

| Part C, at the 3,000 g start | Line to take in |
|---|---:|
| Spring: 29.4 N ÷ 0.4 N/mm | 74 mm |
| Play, 35 mrad × 500 mm | 17 mm |
| Twist, 14.7 N·m ÷ 700 N·m/rad × 500 mm | 11 mm |
| **Together, before slack in the line** | **102 mm** |

**Why scales can hide the load.** One maker's [manual](https://cdn.shopify.com/s/files/1/1453/4146/files/HS_Manual.pdf) (HS series, sections 2 and 5 and the error list) shows three things:

- One key means "on", "zero" and "tare".
- Automatic switch-off comes after 4 minutes, but can be disabled.
- The starting zero range is ±10 %. If that means 10 % of capacity, a 50 kg scale could zero away 5 kg. Our whole load is 3.5 kg.

Your scale may differ. Read its own manual.

## Building the rig

There is no electrical wiring. These are the mechanical connections.

1. **Assemble the gear: input, 5:1, 3:1, output.** The maker wants the [highest reduction nearest the motor](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors). Two cartridges take 1½ in long #10-32 screws. No tightening torque is given.
2. **Stand the gear upright, output on top,** between two stiff steel side rails on a steel plate. Use the #10-32 holes in its sides (drawings [REV-21-2104](https://revrobotics.com/content/docs/REV-21-2104-DR.pdf) and [REV-21-2106](https://revrobotics.com/content/docs/REV-21-2106-DR.pdf), one page each). Leave about 100 mm below for the input lever.
3. **Clamp the plate to a heavy bench.**
4. **Fit the 8 mm shaft with its 2 mm key,** 8.5 mm long on drawing [REV-21-2108](https://revrobotics.com/content/docs/REV-21-2108-DR.pdf). Current kits ship a newer coupler, so measure the key you get. Support the shaft's lower end in a plain bearing so that it cannot drop out or tilt.
5. **Fit the output shaft** with its #10-32 screw. The screw is what keeps the shaft in the socket. The socket is 11.1 mm deep, so 65 mm of the 76 mm shaft stands free.
6. **Fit three pointers. Each is a straight bar with two ends, both 100 mm from the axis:**
   - **H, hub:** a thin strip with a hole for the shaft, fixed to the turning ring around the socket with removable glue. Keep glue off the bearing and the hexagon.
   - **N, near:** on a collar clamped to the shaft just above the socket.
   - **F, far:** on a collar 40 mm above N, centre to centre. Measure that distance to 0.5 mm.
   - Point all three **along the direction of the output line's pull,** clear of the rails.
7. **Clamp the output lever above F.** First check with the real parts that collars and hub fit on 65 mm.
8. **Output stop pins:** 50 mm either side of the lever tip. **Input stop pins:** 25° either side of square. Both sets must be easy to take out.
9. **Mount the dial indicators on the gear's own rails, never on the bench.** Then bending of the frame stays out of the reading.
10. **Make the input lock:** two screws that pinch the input lever, fixed to the same plate.

**The output line,** in order: lever tip, scale A, turnbuckle, pulling rod, post, washer, nut. In part C the spring and its cord go between scale and turnbuckle.

- **The nut sets the load.** Hold the rod with a second spanner so that it does not twist the line.
- **Start with this turnbuckle wound right in, and leave it alone.** It is the second way to let the load down if the nut jams.
- **Lock two nuts together on the free end of the rod,** so that the loading nut cannot run off.
- Without the spring, one full turn of an M6 nut (1 mm) adds roughly 300 to 650 g. Use quarter turns, and smaller ones near the top.

**The input line,** in order: input lever tip, scale B, turnbuckle, post.

**For both lines:**

- **Each scale's hook faces its lever.** The other way round, the scale also weighs its own rubbing on the board. For a 150 g scale and a friction coefficient of 0.2 (both assumed) that is 30 g, against 41 g to be measured.
- Lines pull level, and square to the lever.
- Nuts and turnbuckles sit outside the covers. Lines pass through slots.
- Mark each turnbuckle so that you stop with at least 10 mm of thread engaged at both ends.

**The safety cord:** with the spring unloaded, the cord is 110 mm longer than the spring, hook to hook. It must stay slack through every planned pass (85 mm) and go tight before the spring's own limit. If the bought spring cannot stretch 120 mm, it is the wrong spring.

**Side load:** the pull also pushes the shaft sideways with up to 35 N. REV warns that [sideways load lowers the torque](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) the gear can take, but gives no number.

## Check before any load

This takes the place of a check before power.

- [ ] Nothing electrical is connected. No motor is fitted.
- [ ] Plate, rails and posts do not move when pushed hard by hand.
- [ ] Every shackle is closed. The two nuts at the end of the pulling rod are locked.
- [ ] Weigh both shafts. By hand, 76 mm of aluminium is about 30 g and of steel about 84 g. The maker lists 27 g for its own.
- [ ] Measure the steel bar across all three pairs of flats. It may be up to [0.1 mm under size](../followup/steel-shaft-or-other-gear-REVIEW.md), which alone allows 28 mrad of free turning.
- [ ] **Switch automatic switch-off off** on both scales. If a scale cannot do that, use another one. Switch off "hold" and "peak" too.
- [ ] **Hang the known weight on each scale.** Write down the reading. Reject a scale that is more than 1 % off, or correct by the ratio.
- [ ] **Hook both scales in one level line, hook to hook, and pull to about 1 kg and 2 kg.** They must agree within 20 g. This shows whether they read correctly lying down, which their makers do not promise. Rest them on a smooth board and zero them there, with the line slack.
- [ ] **Stretch the spring slowly with the nut, under its cover, to 1,000 g and 2,000 g.** Measure its length at both. 1,000 g more should add about 25 mm. Under 20 mm means that it is stiffer than 0.5 N/mm: do not use it.
- [ ] Draw a paint line across every clamp, screw and hexagon joint. A broken line later means that something slipped.
- [ ] Covers on, stop pins in, eye protection on. Part A is the one exception, and says so.
- [ ] Slacken both lines. Both scales read zero.

**If a display goes blank at any time:** slacken everything, switch on, zero, and repeat the whole run.

## Part A: friction without load

The gear turns freely and stores nothing, so the covers may be off. **Only one lever is on at any time.**

**A1. Turning the output.** Input lever, input stop pins, input lock, output line and output stop pins are all **off**.

1. Hook scale B to the output lever, **0.2 m** from the axis.
2. Pull level and square, very slowly, about 10° in 5 seconds. The bare input shaft turns 150° meanwhile, so keep sleeves, hair and fingers away from it.
3. Read the pull that starts it, and the pull that keeps it moving.
4. Repeat in the other direction. Then turn the output on by 60°, lever and all, and read again. Six places round the circle, both ways: 12 readings.

**A2. Turning the input.** Take the **output lever off**. Then fit the input lever, still without stop pins.

5. Pull the input lever at 0.1 m with scale B, slowly, the same way. Take 12 readings at six places round its circle. Nobody touches the output meanwhile.

**A3. Running in.**

6. Take the **input lever off again.** Fit a short handle of about 100 mm to the output, not the long lever.
7. Turn the output 20 times, no faster than one turn in 5 seconds. The bare input shaft then makes 3 turns a second, 300 in all.
8. Repeat A1 and A2. New gears change as they run in.

**Expected by hand**

| Friction idea | To turn the output | At 0.2 m | To turn the input | At 0.1 m |
|---|---:|---:|---:|---:|
| Our law: 0.609 N·m + 11.9 % of load | 0.69 N·m | 352 g | 0.041 N·m | 41 g |
| [Blind check](../blind/gear-friction-COMPARE.md): 1.1 N·m + 5 % | 1.16 N·m | 590 g | 0.073 N·m | 75 g |
| Harmonic Drive HPGP size 14, 15:1 | 1.1 N·m | 561 g | 0.074 N·m | 75 g |
| The same, size 20 | 1.8 N·m | 918 g | 0.12 N·m | 122 g |

- Our law at the output: 0.609 ÷ (1 − 0.119) = 0.69 N·m. Then 0.69 ÷ 0.2 ÷ 9.807 = 0.352 kg.
- The Harmonic Drive values are maker's specification: [document 1019652](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Projektierungsanleitungen/ED_HPGP_1019652_2014_12.pdf) p. 22, tables 22.1 and 22.2.

## Part B: play, stiffness and shaft twist

Output lever and its pins on. Input lever on and locked. Output line without the spring. Covers on. Kit shaft first.

**Why every pointer is read at both ends.** The shaft can lean in its loose socket.

- By hand, 17.5 mrad of hexagon play is a gap of 0.064 mm. Over the 11.1 mm depth that allows 5.8 mrad of lean.
- Over 40 mm it moves F by 0.23 mm. Read on one side only, this could look like up to 1.15 mrad of twist, against 2.9 expected for steel. For a bar 0.1 mm under size it is up to 1.8.
- **Lean moves both ends of a pointer the same way. Turning moves them in opposite ways.** So the average of the two ends keeps the turning and drops the lean.

**One loop:**

1. Set both indicators near mid-travel. Then leave them alone for the whole loop.
2. **Watch the input lever.** Rest a finger-tight screw against it and look for a gap at full load. 1 mrad there is only 0.07 mrad at the output.
3. Pull one way until scale A shows 1,020 g. Slacken to zero. This seats everything. Do not count it.
4. Tighten in steps to **1,020, 2,040, 3,060 and 3,530 g**: 5, 10, 15 and 17.3 N·m. Wait 10 s at each, then read scale A and both indicators. **Stop at 3,600 g.**
5. Slacken through the same steps to zero and read again.
6. With the line slack, move it to the other post. Do steps 3 to 5 the other way.

**Four loops at each position of the gear:**

| Loop | Indicators on | End of the pointers |
|---|---|---|
| 1 | F and N | left |
| 2 | F and N | right |
| 3 | H and N | left |
| 4 | H and N | right |

At the first position, do loops 1 and 2 twice more. This shows whether the lean repeats.

**Three positions of the gear, 120° apart.** To change position:

1. Slacken everything. Check that the line hangs loose.
2. Take off the output lever, then the input lock, the **input lever and its pins.**
3. Turn the output on by 120° with the short handle. That is 5 whole turns of the input.
4. Refit pointers and output lever two flats back, so that they point as before. Measure the 40 mm again.
5. Refit input lever, pins and lock.

The input returns to the same angle each time. So these positions test other output teeth, but the same input teeth.

**Working it out**

- Count each end's movement as plus when it moves the way the twist would move it. Average the two ends. Angle in mrad = that average in mm × 10.
- Torque = kg × 9.807 × 0.5 m.
- Average the tightening and slackening readings at each step. That removes most of the friction.
- Plot angle against torque. Draw one straight line through each side's four points.
- **Play** is the gap between the two lines at zero torque.
- **Stiffness** is the slope: K = 12.3 N·m ÷ (angle at 17.3 − angle at 5).
- **Play in gears** comes from H. **Play in the hexagon** is N minus H, from loops 3 and 4.
- **Shaft twist** is F minus N, from loops 1 and 2, from one full side to the other, divided by two.
- **Lean** is half the difference between left and right. Write it down. If repeats of loops 1 and 2 give twists more than 0.5 mrad apart, the shaft twist is "cannot tell".
- **Whole joint at another free length L:** 1/K = 1/K at N + L ÷ (17.3 × 0.040 ÷ twist).

**Expected by hand,** both ends averaged, measured from the middle of the play, kit shaft. It assumes 35 mrad of play, half of it in the hexagon ([one user's report](https://www.chiefdelphi.com/raw/505971/154), two 5:1 stages, no method), and our borrowed 1,614 N·m/rad for the gear.

| Torque | Scale A | H | N | F |
|---:|---:|---:|---:|---:|
| 5 N·m | 1,020 g | 1.2 mm | 2.1 mm | 2.3 mm |
| 10 | 2,040 | 1.5 | 2.4 | 2.9 |
| 15 | 3,060 | 1.8 | 2.7 | 3.4 |
| 17.3 | 3,530 | 1.9 | 2.8 | 3.7 |

- Example, H at 17.3 N·m: 17.5 ÷ 2 + 17.3 ÷ 1.614 = 8.75 + 10.7 = 19.5 mrad.
- F moves about 7.4 mm from side to side. That is why 25 mm of travel is wanted.

**Expected shaft figures.** A half-inch hexagon resists twist with [2,993 mm⁴](../gears/SECOND.md). Shear stiffness 26.9 GPa for aluminium was seen only in a search extract, and 79.3 GPa for steel is a handbook value we did not open.

| Shaft | Twist over 40 mm at 17.3 N·m | Shaft alone | With a 1,614 gear |
|---|---:|---:|---:|
| Aluminium, 65 mm free | 8.6 mrad | 1,239 N·m/rad | 701 |
| Steel, 65 mm free | 2.9 mrad | 3,651 | 1,119 |
| Steel, 40 mm free | not measured apart | 5,933 | 1,269 |

The kit shaft's rounded corners make it a little softer than this.

## Part C: friction under load

Now the gear must really turn while it carries load. The spring lets it.

**The load rises during each pass.** The output lever moves 20° ÷ 15 = 1.33°, or 11.6 mm at its tip. With 0.4 N/mm that adds 4.65 N, or 474 g. So every load is set **low**, and is reached on the way:

| Set scale A before the pass | At square, about | At the end, about |
|---:|---:|---:|
| 170 g | 407 g, 2 N·m | 644 g |
| 780 g | 1,017 g, 5 N·m | 1,254 g |
| 1,800 g | 2,037 g, 10 N·m | 2,274 g |
| **3,000 g, never more** | **3,237 g, 15.9 N·m** | **3,474 g, 17.0 N·m** |

1. Everything slack. Fit the spring and its cord in the output line. Fit the input line so that it pulls **against** the output line. Take the input lock off. Covers and all pins on.
2. Set the input lever about 10° before square, with the input turnbuckle just tight.
3. Tighten the **nut on the pulling rod** to the first load in the table. Adjust the input so that the lever is again 10° before square, and bring scale A back to the table's value.
4. **Tighten the input turnbuckle slowly and steadily, taking at least a minute.** The input lever moves through square to 10° beyond. This is "raising". Film both scales and the lever. Scales may average their reading, and a fast pass would then make friction look too small.
5. **Loosen it just as slowly, back through square.** This is "lowering".
6. From the film, write down both scales at the moment the lever is square, **while it moves**. A resting gear can hang anywhere between the two values. Use the load that scale A really showed, not the table's.
7. Work up through the loads in order. **After the 1,800 g pass, look at the rise.** If scale A rose by more than 550 g, the spring is too stiff. Stop there and do not do the 3,000 g pass.
8. Take three passes at each load. Then change position as in part B, by **120°**, input lever and pins off first. Three positions, not six: at 60° the input lever would point the wrong way.

- If the spring has not begun to stretch at 170 g, skip that load. Some springs need a starting pull.
- If the input line goes slack while lowering, stop that pass. Friction then exceeds the load, and only "raising" counts.
- **If one scale climbs while the other stands still, stop.** A lever is probably resting on a pin, and a scale no longer shows what the gear carries.

**Working it out.** Up and down mean raising and lowering. T is input torque (kg × 9.807 × 0.1 m), L is output torque.

- **Friction** f = [(15 × T up − L up) + (L down − 15 × T down)] ÷ 2
- **Check, at the 10 and 15.9 N·m loads only:** the average of 15 × T up and 15 × T down must equal the average L within 3 %. If not, an arm length, a scale or the ratio is wrong. At 2 N·m small scale errors alone could fail a good rig.
- **Load share** = (f at 15.9 − f at 5) ÷ (15.9 − 5), with the loads really read.
- **Fixed part** = f at 5 − 5 × load share.
- **Friction at 17.3 N·m** = fixed part + 17.3 × load share. It is worked out, not measured.
- Trial with our law: (2.50 − 1.20) ÷ 10.87 = 0.119, and 1.20 − 0.60 = 0.61. It returns what went in.

**Expected on scale B, raising / lowering, in grams, at square**

| Load | Our law | Blind check | 2.4 N·m + 4 % ([maker's curve](../gears/friction.md)) |
|---:|---:|---:|---:|
| 2 N·m | 194 / 78 | 218 / 54 | 305 / slack: it will not return by itself |
| 5 | 422 / 258 | 432 / 248 | 517 / 163 |
| 10 | 802 / 558 | 789 / 571 | 870 / 489 |
| 15.87 | 1,249 / 909 | 1,208 / 950 | 1,285 / 873 |

Example: (15.87 + 2.50) ÷ 15 ÷ 0.1 ÷ 9.807 = 1.249 kg. **The gap between the two numbers is the friction:** 136 g for each N·m.

At the end of the top pass, scale B may reach about 1,390 g by the maker's curve: (17.03 + 3.08) ÷ 15 ÷ 0.0985 ÷ 9.807. Friction at the fail mark of 5.3 N·m would give 1,540 g. So its limit is **1,600 g**.

## Part D: steel shaft

1. Make everything slack. Swap the shaft, fit its end screw, and move the collars across, 40 mm apart again.
2. Repeat part B. Keep the bar 76 mm long for the comparison.
3. If the hexagon alone gives more than 10 mrad, shim or bond it and measure again.
4. Later, shorten the bar to 40 mm free and measure again with **one** pointer close under the lever. Compare only the whole stiffness, 1,269 N·m/rad expected. Two collars 40 mm apart no longer fit. At 20 mm apart the twist is only 1.5 mrad, too small for this rig.

**This cannot tell strong steel from weak steel.** All common steels twist alike below their limit. Only the mill certificate, or a separate proof load, shows the grade.

## Table to fill in

Date, room temperature, gear serial or mark, shaft, hours run: ______

| Quantity | Expected | Measured | ± | Verdict |
|---|---:|---:|---:|---|
| Start torque at output, new | 0.69 to 1.8 N·m | | 0.02 + spread | |
| Start torque at input, new | 0.041 to 0.12 N·m | | 0.003 + spread | |
| Both again after 20 turns | lower | | | |
| Play, whole (F) | 35 mrad | | 2.5 | |
| Play in gears (H) | 17 mrad | | 2.5 | |
| Play in hexagon (N − H) | 17 mrad | | 2.5 | |
| Stiffness of gears (H) | 1,614 N·m/rad, a guess | | 10 % | |
| Whole joint, kit shaft, 65 mm free | 700 N·m/rad | | 10 % | |
| Lean, left against right | up to 1.2 mrad | | – | |
| Shaft twist over 40 mm, aluminium | 8.6 mrad | | 0.5, if the lean repeats | |
| Shaft twist over 40 mm, steel | 2.9 mrad | | 0.5, if the lean repeats | |
| Friction at 15.9 N·m | 1.9 to 3.0 N·m | | 0.3 | |
| Friction at 17.3 N·m, worked out | 2.0 to 3.1 N·m | | 0.3 | |
| Fixed part | 0.6 to 2.4 N·m | | 0.2 | |
| Load share | 0.04 to 0.12 | | 0.03 | |

## Pass, fail and "cannot tell"

**A value passes only if its whole range lies inside.** If the range crosses a limit, the answer is "cannot tell". Repeat once with more passes. If it still crosses, treat it as a fail.

| Quantity | Passes | Fails | What a fail means |
|---|---|---|---|
| Play, whole | up to 32 mrad | over 32 | Not a bad gear by itself. Put the value into the model and predict again |
| Play, whole | – | **over 60** | Drop the kit for arms |
| Play in hexagon | up to 10 | over 10 | Shim or bond, then repeat part B |
| Whole joint stiffness | 650 to 2,900 N·m/rad | outside | Check clamps first, then shorten or change the shaft |
| Shaft twist over 40 mm, steel | 2.4 to 3.5 mrad | outside | Check the lean first. If left and right agree: a collar slipped, or the bar is not steel |
| Fixed friction | 0.17 to 1.05 N·m | outside | Widen the model's fixed part. The blind check and one maker both expect a fail here |
| Load share | 0.03 to 0.21 | outside | Change the model's load part |
| Friction at 17.3 N·m | up to 4.0 N·m | **over 5.3** | Above twice our law, the "bad day" no longer covers it. Size the motor again |

- The 32 mrad, 650 to 2,900, 0.17 to 1.05 and 0.03 to 0.21 marks come from [BENCHDAY](../../topics/BENCHDAY.md), "Pass marks". They are guesses about this gear, not a maker's limits.
- The 60 mrad limit comes from the [gear report](../gears/REPORT.md), card A, and 4.0 N·m from the [bench report](../bench/REPORT.md), card C. Between 4.0 and 5.3, change the model and keep the motor.
- The 10 mrad and 2.4 to 3.5 mrad limits are ours, set on this page.
- **Under 15 mrad of play** would mean that the present model can stay as it is.
- **Expect three awkward answers.** A play of 35 ± 2.5 mrad fails the 32 mark. A stiffness of 700 ± 70 crosses 650, so it reads "cannot tell". Steel twist of 2.9 ± 0.5 only just fits its window. All would fit a normal kit gear.

**One more sum with your own numbers.** Our stop rule trips when motor and joint angle differ by 65 mrad. At the 34.56 N·m peak, twist is 34,560 ÷ K in mrad. Add half the play if the sensors are matched at mid-play, all of it if not. For 700 N·m/rad and 35 mrad: 49 + 17 = 66, or 84. **We expect the kit shaft to break this rule either way.**

## Uncertainty, by hand

Independent errors add as the root of the sum of squares. The table above gives about twice these values.

**Friction at 15.9 N·m,** good scales (±2 g input, ±5 g output):

| Source | Effect on f |
|---|---:|
| Scale B: 15 × 0.1 × 9.807 × 0.002 × 0.71 | 0.021 N·m |
| Scale A: 0.5 × 9.807 × 0.005 × 0.71 | 0.017 |
| Lever 2° off square: 0.0006 × 18 | 0.011 |
| Tooth position, 10 % spread assumed, three positions: 2.50 × 0.1 ÷ √3 | 0.144 |
| **Together** | **0.15** |

- With 10 g scales the first two become 0.104 and 0.035, and the total 0.18 N·m.
- Wrong arm lengths mostly cancel in f. They show in the 3 % check instead.
- The three positions repeat the same input teeth, so the true spread may be larger.

**Play:** two line ends at 0.4 mrad each make 0.6. Leftover friction adds about 1 and the frame 0.3. Together √(0.6² + 1² + 0.3²) = 1.2 mrad. The 1 and 0.3 are our judgement.

**Shaft twist:**

- ±0.025 mm on each pointer is 0.25 mrad, so 0.35 for the difference. Side to side halves that to 0.18. With 0.15 for collar movement: 0.23 mrad for one end.
- Averaging both ends gives 0.23 ÷ √2 = 0.16.
- Lean that does not repeat between loops adds perhaps 0.2 (judgement, nobody has measured it). Together √(0.16² + 0.2²) = 0.26 mrad, or 9 % of the steel value.
- **Read at one end only, the error could be 1.15 to 1.8 mrad, and would look fine.**

**Stiffness:** 0.35 mrad over a change of about 17.6 is 2 %. Torque adds 1 % and leftover friction about 4 % (judgement). Together 5 %.

**Not in these sums:** one gear is not all gears. A second kit may differ by more than every error here.

## Stop at once if

- Scale A passes 3,600 g (17.7 N·m), or scale B passes 1,600 g while the output line is loaded.
- One scale climbs while the other stands still, or a lever touches its stop pin under load.
- A display goes blank, or shows zero while its line is tight.
- The safety cord goes tight.
- Something clicks, grinds or jumps, or a scale reading drops suddenly.
- A paint line breaks.
- A pointer does not come back within 2 mrad after the same load, twice in a row. Something is slipping or bending for good.
- A frame part moves, or a crack or metal dust appears.
- The nut runs out of thread. Do not stretch the spring by hand to gain length.
- You are tempted to reach under a cover to help.

Then follow the next section. Do not tighten a slipped clamp under load.

## Make it safe before touching anything

1. Stand outside the plane of both levers and out of line with both lines. Leave the covers on.
2. Loosen the **output** line by its nut until its line hangs slack. Look at the line, not only at the display.
3. Loosen the **input** turnbuckle until its line hangs slack.
4. See that the spring is back to its unloaded length and hangs loose in its cord.
5. Push the output lever with a stick. It must move freely through the play.
6. Only now lift the covers.

**If the input line has broken,** the output line is still tight. Start at step 2 as usual.

**If the nut jams under load,** lengthen the reserve turnbuckle in the output line, slowly, down to its 10 mm mark. That gives back about 75 mm and takes off most of the load. Then slacken the input line. Lengthen no further, and treat the spring as still loaded until it hangs loose.

**If both jam,** leave the covers on, keep everyone away, and get help from somebody used to loaded rigging. Do not cut the line. Do not loosen a post, clamp or hook.

| What fails | What happens | What catches it |
|---|---|---|
| Input line, part C | The gear turns back and the input lever hits its pin with up to about 0.6 J | Pins and covers. The output line stays loaded |
| Output line or spring | Up to 1.5 J is let go, 2.4 J if the cord was tight | Cord, covers, eye protection |
| Input lock, part B | About 0.2 J | Pins and covers |
| Scale blank or zeroed under load | The load is unknown | Rule 4, automatic switch-off disabled, a full restart of the run |
| Lever resting on a pin | One scale no longer shows the gear's load | Compare both scales; the 1,600 g limit |

## What this does not show

- **Strength.** It reaches 17.3 N·m, not a brake stop. That needs the guarded test in the [gear report](../gears/REPORT.md), card C.
- **Growth of play.** One user reports [about 15°](https://www.chiefdelphi.com/raw/505971/151) after about an hour near 75 N·m, cause unknown. Repeat part B after every block of loaded work.
- **Friction at every input tooth.** See part B, positions.
- **Speed and cold.** Everything here is slow and at room temperature.
- **The motor's own drag,** and the final coupling and bearings.

## Experiment card

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Friction, play, stiffness and shaft twist of the real gear? | Our model borrows all four from other machines | Parts A to D, after a second person's approval | 35 mrad; 700 N·m/rad; 2.0 to 3.1 N·m at 17.3 N·m; twist 8.6 against 2.9 mrad | Play under 15 or over 60 mrad; friction over 4.0 N·m | Hardware without power, 1 |

## Findings behind this page

| Claim and value | Source | Type | Confidence | Affects |
|---|---|---|---|---|
| Shaft and socket: 76 mm shaft, tapped; socket 11.1 mm deep; #10-32 screw | [Kit page](https://www.revrobotics.com/rev-25-2109/), reopened for this repair; drawing REV-21-2104 | Maker's specification | High | `joint/outside/PARTS.md` |
| 3:1 held 290 N·m, 5:1 failed at 240, socket at 250, still load | [Load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings), reopened | Maker's specification | High as a statement, low as a design limit | Load cap here: 17.7 is 7 % of 250 |
| Kit shaft yields from about 96 N·m | [Shaft page](../followup/steel-shaft-or-other-gear.md), sum 1 | Estimate; temper unknown | Medium | Load cap here: 18 % |
| New gear has about 35 mrad of play | Forum post 154 | User report | Low to medium: one person | `joint/outside/data.py` |
| Friction, play and stiffness of this kit are unpublished | Earlier searches in [friction](../gears/friction.md) and [play](../gears/play.md); not repeated today | – | Medium | This whole test |
| One hanging scale switches off after 4 min unless disabled; one key is on, zero and tare; starting zero ±10 % | [HS manual](https://cdn.shopify.com/s/files/1/1453/4146/files/HS_Manual.pdf), sections 2 and 5, error list; opened for this repair | Maker's specification | High for that scale; "10 % of capacity" is our reading | Rule 4 |
| Lean can look like 1.15 to 1.8 mrad of twist | Hand sum in part B and the [review](gear-REVIEW.md), point 5 | Estimate, upper limit | Medium: end screw and torque may centre the shaft | Part B |

**Could not open:** the spring's shop page (refused) and one hub maker's page (rate limit). The price links for the M2 weight and the turnbuckles lead to the seller's site only.

## What changed in this repair

| Before | Now | Review point |
|---|---|---|
| Part C started at 3,530 g and ended at 19.6 N·m, above its own limit | Starts at 3,000 g, ends at 17.0 N·m. Tables, sums and pass checks follow. Friction at 17.3 is worked out | Must 1 |
| 75 mm turnbuckle, too short for the spring | Pulling rod with 130 mm of thread; never hook a stretched spring | Must 2 |
| "Back off the clamp that holds the post" | Forbidden. A second, gradual release is built into the output line | Must 3 |
| Output turned by hand with the input lever on | One lever at a time; levers and pins off before turning, in every part | Must 4, should 5 |
| Pointers read on one side | Read at both ends and averaged; lean written down; wider error | Must 5 |
| Scales could switch off or be zeroed under load | Automatic switch-off disabled, no key pressed under load, blank display means restart, no 50 kg scale | Must 6 |
| Spring outside the cover, cord without a length, lines not named | All covered; cord 110 mm; steel lines with closed shackles | Should 1 to 3 |
| Scale B limit 2,000 g | 1,600 g, and compare the two scales | Should 4 |
| Six flats in part C, unclear position changes | Three positions at 120°, with the steps written out | Should 6 to 8 |
| Shaft twist split on a 40 mm free shaft | Whole stiffness only | Should 9 |
| Plain steel bar, unnamed rails, scale direction open | Threaded end, steel rails, hook toward the lever | Should 10 to 12 |
| 3 % check at every load; pass speed open | At the two highest loads only; a minute or more per pass | Should 13, 14 |
| Friction ±0.11 N·m; about $430 | ±0.15 N·m; more than $430, total unknown | Wrong numbers |

**Beyond the review,** and so not reviewed by anyone yet:

- the reserve turnbuckle
- the output stop pins off in part A, because a 10° pull moves the lever tip 96 mm and they allow 50
- pointers laid along the pull
- the spring check at 1,000 and 2,000 g, and the 550 g rise check
- the short handle for running in
- the 500 N line rating

## What a second person must check before anyone builds this

- [ ] **Redo the part C load table by hand** with the stiffness of the spring actually bought. No pass may end above 3,600 g.
- [ ] **Find the spring's load and stretch limit** in its maker's data. It is still unverified. The cord must go tight before it.
- [ ] **Walk through "nut jams" and "both jam" on paper.** Do nut and reserve turnbuckle together really let the spring go slack enough?
- [ ] **Find a torque rating for the output hub,** or test it apart from the gear. None was found. The collars' grip is also unverified.
- [ ] **Draw the rig to scale.** Do three pointers, two collars and the hub fit on 65 mm? Do pointers clear the rails, and do both covers close around levers, scales and a spring stretched by 110 mm?
- [ ] **Check the lean argument:** does averaging both ends, with pointers along the pull, cancel lean in every direction?
- [ ] **Read the manuals of the scales actually bought:** automatic switch-off, zero range, averaging, use lying down.
- [ ] **Check cover thickness against 2.4 J.** The 3 mm is our choice, without a source.
- [ ] **Read parts A to C aloud, step by step, and ask at each one:** which levers and pins are on, and is any line tight?
- [ ] **Then decide on approval in writing.** Until that is done, the line at the top stays.
