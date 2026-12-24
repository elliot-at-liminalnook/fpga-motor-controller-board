# Whole-robot rules, collector B: what teams learned when robots failed

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Collected 23 December 2026 from robot papers, build logs, competition reports and one nine-year repair diary.

**Conclusion.** Plan the robot around being repaired. Published figures put field robots at hours to days between failures. In the logs read here, wires and plugs fail again and again. The other repeated surprises are the supply (a pack or bench supply that cuts out), heat, and mass that grows after the motors are chosen. Most of these can be found on one finished leg or arm before the other joints are bought.

**How to read this page.**

- *Strong* means measured, or agreed by several independent sources. *Medium* means one good source or a few reports. *Folklore* means repeated without evidence.
- Failure stories show that something can happen. They rarely show how often.
- Most web pages were read through a tool that extracts and summarises text. The DARPA challenge paper, the Bruce hexapod paper and two team reports were read directly as text.
- mjbots posts were read on a mirror of the author's blog (blog-575.pages.dev). They count as one source.
- Sums marked **our estimate** are hand arithmetic. This project has built and measured nothing. Its 43.5 kg robot exists only in simulation.

## The rules

### 1. Treat every wire that crosses a joint as a wearing part. Clamp it on both sides, limit its bend, and cycle it 100,000 times before trusting it.

*Strain relief* means a clamp that takes the pull, so the plug does not.

- **Why it works.** Motion bends a wire most where it enters a plug or solder joint. A clamp moves the bending to a length of free cable.
- **What failed.**
  - A chain-driven quadruped lost motor connections while walking. Clamps at the hip, thigh and knee cured it in the prototypes. [Paper, sections II-C and IV-A3](https://arxiv.org/html/2503.14255v1)
  - On a biped, XT30 power plugs on moteus-family drives worked loose from leg motion. [Build note](https://lupusorina.github.io/blog/2024/connectors)
  - A hopping leg pulled its 48 V wire out of the plug twice in chained hops. [Log 10](https://hackaday.io/project/207264/log/252639-log-10-hopping-under-a-heavy-beam-november-2-2026)
  - The mjbots quadruped wore out several leg harnesses. Split nylon conduit, held by a printed guide at each joint, then ran about 100,000 leg cycles with no visible wear. [Post](https://blog-575.pages.dev/2020/10/22/new-leg-cable-management)
  - An iCub humanoid's diary for 2009 to 2018 has roughly 12 faults in electrical cables, wires or contacts, out of roughly 50 hardware faults. The count is approximate because many entries give no cause. [Diary](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook)
- **When it fails.** A clamp too close to the joint makes the bend tighter. 100,000 cycles is only 28 hours at one cycle a second (100,000 / 3,600), so it is an entry test, not a lifetime.
- **Strength.** Strong that it happens: five independent robots. Medium for the 100,000 figure: one builder, one design.
- **Check in under an hour.** Power off. Move the joint through its full range by hand and watch every plug. If a plug body moves, the clamp is wrong. Then tug each wire.

### 2. Give braking energy somewhere to go when the battery vanishes. A full pack can disconnect itself in the middle of a movement.

A slowing motor acts as a generator and pushes current back into the supply. A *battery management system* (BMS) is the pack's protection circuit. It can open its switch if charging current or voltage gets too high.

- **Why it works.** With the pack gone, only the capacitors are left to take the energy, and they hold very little.
- **The sum (our estimate).** Take 4,000 µF on the bus at 37.8 V. New voltage = √(37.8² + 2E/C). For 1 J: √(1,429 + 500) = 43.9 V. For 10 J: √(1,429 + 5,000) = 80 V. Lowering 1 kg by 1 m releases 9.8 J before losses.
- **What failed.** The 12-joint mjbots robot was testing a jumping gait on a nearly full pack. The bus voltage spiked, every drive faulted, and power was lost. The author's theory is that the pack's protection opened. He then made each drive burn energy in its own motor above a set voltage (*flux braking*). [Post](https://blog-575.pages.dev/2019/11/04/flux-braking-with-the-moteus-controller)
- **Same trap in fuses.** One fuse per drive can separate a braking motor from a shared *shunt* (a circuit that burns excess energy in a resistor). The advice is a diode across each fuse, or a shunt on the drive's side. [Robohub](https://robohub.org/where-to-place-fuses-and-how-to-protect-your-robot-and-motors)
- **When it fails.** Flux braking needs a working drive and a cool motor. It does nothing for a drive held in reset. A diode across a fuse or switch also passes current from that branch back to the bus, so check it against the stop design.
- **Strength.** Strong for the physics. Medium for the robot story: the cause was inferred, not measured.
- **Check in under an hour, on paper.** For each switch and fuse, ask where the energy goes if it opens while the joint is falling. "Into the capacitors" needs the sum above.

### 3. Build and abuse one complete limb before buying parts for the others. Test the riskiest item first.

- **Why it works.** A limb contains every kind of part and join. Finding a fault there costs one part instead of four to 24.
- **What one limb found.**
  - Belts slipped, bolts collided at the bottom of a squat, and laptop control was too slow. [Project Valor](https://www.rs-online.com/designspark/project-valor-phase-2)
  - Screws tore out of carbon tubes. [TOPS log](https://hackaday.io/project/192122/logs)
  - One leg on a bench found a weak foot, a half-seated plug, a slow current loop and a supply limit. [Logs 7 to 13](https://hackaday.io/project/207264/logs)
- **What skipping it cost.**
  - A builder bought 12 small servos and printed the parts without a torque sum. The servos could not hold the legs, and the robot was redesigned. [Luna](https://dev.to/nalinangrish/luna-my-journey-building-a-robotic-dog-and-learning-the-hard-way-6ja)
  - After critical integration failures, the Colorado underwater team began testing each component before adding it to a subsystem. [2016 report](https://robonation.org/app/uploads/sites/4/2019/10/CUBoulder_RS16_Paper.pdf)
- **When it fails.** One limb cannot show shared-supply dips, a crowded network, or balance. TOPS passed a single-leg jump test, yet its knee belts skipped on the full robot.
- **Strength.** Strong: five independent teams, though none ran a controlled comparison.
- **Check in under an hour.** List the five things most likely to kill the design. If the first purchase does not test number one, change the order.

### 4. Plan for a failure every 6 to 20 hours of field use until your own log says otherwise.

- **Why it works.** It turns spares, test time and access from hopes into numbers.
- **Evidence.**
  - A thesis covering 13 studies of field robots found 6 to 20 hours between failures. In one study, 94% of failures stopped the task until repair. [Abstract](https://digitalcommons.usf.edu/etd/980)
  - One team's Atlas humanoid ran "hours or, at most, days" between failures. Its two electric forearms rarely worked at the same time, so the team regretted relying on a plan that needed both hands. [Paper, section 2.2](http://chenggang-liu.com/publications/jfr-what.pdf)
- **The sum (our estimate).** 40 hours of use a month gives 40/20 to 40/6, or 2 to 7 stoppages a month.
- **When it fails.** The thesis predates modern legged robots, and only its abstract was read. A small lab robot may do better. The Berkeley Humanoid fell 38 times with only two hardware failures, put down to loose screws and glue. [Section 5.3](https://arxiv.org/html/2407.21781)
- **Strength.** Medium for our robot. Strong that early robots stop often.
- **Check in under an hour.** Start a fault log now, with date, hours run, part, cause and repair time. For each task, write what the robot does with one arm dead.

### 5. Budget actuators at about half the robot's mass, and redo every joint's torque sum each time the total grows 5%.

An *actuator* here means motor plus gears, and the drive where it is built in.

- **Why it works.** In a fixed pose, holding torque rises in step with the mass carried. Motor heating rises with torque squared. So 10% more mass means about 21% more winding heat (1.1² = 1.21).
- **Evidence, with shares worked out by us from published masses.**

| Robot | Actuators | Whole robot | Share |
|---|---:|---:|---:|
| [Chain-driven quadruped](https://arxiv.org/html/2503.14255v1) | 12 x 0.92 = 11.0 kg | about 25 kg | 44% |
| [Berkeley Humanoid](https://arxiv.org/html/2407.21781), no arms | 8.8 kg (Tables 2 and 3) | 16 kg | 55% |
| [TOPS](https://hackaday.io/project/192122/logs), printed parts | 12 x 0.935 = 11.2 kg | 13 to 15 kg, builder's estimate | 75 to 86% |

- **What failed.** The Bruce hexapod (50.5 kg with battery) had to change its thigh lever lengths during testing, because expected mass rose as the project matured. In walking tests that joint still peaked above its continuous rating. [Paper](https://arxiv.org/pdf/2011.00523)
- **For this project (our estimate).** The example motor (0.84 kg) and gear (0.581 kg) make 1.42 kg. If all 24 joints used them, that is 34 kg, or 78% of 43.5 kg, before brakes, drives and housings. Light joints must therefore be much lighter, or the total is wrong.
- **When it fails.** The share depends on how much structure is counted as actuator. Use it as an alarm, not a target.
- **Strength.** Medium: three robots. The 5% trigger is our judgement, with no source.
- **Check in under an hour.** Keep one table with estimated, weighed and allowed mass per part. Weigh every part on arrival.

### 6. Measure joint heat for an hour at the real holding torque. A copper-only heat model can be wrong by half.

- **Why it works.** Copper loss is only part of the heat. The drive and the motor's other losses share the same housing.
- **What failed.**
  - A builder's model predicted about 40 °C at 2.4 N·m. The motor reached 89 °C in an hour. It drew 9.3 W at standstill, about twice the copper loss alone. [Log 6](https://hackaday.io/project/207264/log/252635-log-6-heat-test-part-two-the-knee-housing-october-29-2026)
  - The sum agrees: 9.3 W x 7.5 °C/W = 70 °C rise, from a 14 °C start, gives 84 °C.
  - Knee drives overheated on the chain-driven quadruped. A better heat path raised running time from 10 to 30 minutes. [Section IV-A3](https://arxiv.org/html/2503.14255v1)
  - Atlas forearm motors overheated and shut down in the challenge. The team believed planning for heat would have avoided it. [Section 2.3](http://chenggang-liu.com/publications/jfr-what.pdf)
- **When it fails.** An open-bench test can mislead either way: the final housing may insulate the motor or help cool it.
- **Strength.** Strong that heat limits real robots: three independent cases. The factor of two is one small integrated motor.
- **Check in under an hour.** With the joint mechanically locked, hold a fixed torque at low power. Log input watts and case temperature. At standstill, all input power becomes heat.

### 7. Test on the real supply at the real peak. Write down the current limit of every supply on the bench.

- **Why it works.** A supply that limits or dips looks exactly like a drive fault.
- **What failed.**
  - Two leg motors shut off together during a hop. The likely cause was a bench supply set to 1 A, so 48 W at 48 V, while the knee alone needed about 70 W. At 4 A the leg made 10 hops. The leg was also rebuilt in between, so this is not proof. [Logs 11 and 13](https://hackaday.io/project/207264/logs)
  - The Colorado team's packs delivered much less power than expected, and it called this its most notable supplier failure. [Report](https://robonation.org/app/uploads/sites/4/2019/10/CUBoulder_RS16_Paper.pdf)
  - A DARPA challenge team had to change well-tested settings at the event. It suspected the cause was the robot's first time on battery. [Section 2.2](http://chenggang-liu.com/publications/jfr-what.pdf)
- **When it fails.** Starting on a battery is worse. A low-limit supply is the right first test, because it limits damage. Move to the pack once the joint behaves.
- **Strength.** Medium: three reports, two with uncertain cause.
- **Check in under an hour.** Record bus voltage at the drive during the hardest move. Sag = current x total resistance. For example, 40 A through 50 mΩ loses 2 V.

### 8. Give each limb its own data bus, and leave at least a third of it empty.

A *bus* is a pair of wires shared by several drives.

- **Why it works.** A damaged cable then silences one limb, not the whole robot. Separate buses also run in parallel, so each joint is updated more often.
- **Evidence.**
  - Berkeley Humanoid Lite uses [four buses, one per limb](https://arxiv.org/html/2504.17249v1). The [chain-driven quadruped](https://arxiv.org/html/2503.14255v1) uses four, one per leg.
  - The moteus author advises several independent buses for speed. One drive reached about 2,200 updates a second on his five-port adapter and about 800 over USB. [Post](https://blog-575.pages.dev/2024/05/16/optimizing-moteus-command-rate)
  - One builder reports about 15% load for six motors at 100 updates a second on a 1 Mbit/s bus. [Post](https://dev.to/infoslack/building-my-humanoid-robot-pdg)
- **The sum (our estimate).** From that figure, 24 motors at 100 a second need 4 x 15 = 60% of one bus. Six motors reach the same 60% at 400 a second. CAN-FD, which moteus uses, sends its data faster, so this is a cautious case.
- **When it fails.** Limb buses do not help if all share one adapter, one ground fault or one supply. This rule is about data only. For power, our own simulation found that cutting a whole limb makes more robots fall than cutting one joint ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- **Strength.** Strong as common practice. Medium for fault isolation: no measured comparison was found. The "third" is our judgement.
- **Check in under an hour.** Unplug one limb's data cable with the motors disabled. The others must keep reporting.

### 9. Stock a whole spare for any part that takes more than a week to replace, and make each joint swappable.

- **Why it works.** Downtime is mostly shipping, not repair.
- **What failed.** The iCub's arms went away for repair on 24 January 2013 and returned on 2 April, 68 days later. Two forearm repairs took 21 and 27 days. A broken waist cable, replaced by a new one, took 4 days. [Diary](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook)
- **A good example.** On the tiny Q8bot, a failed motor is swapped in under 2 minutes. [Section III-B](https://arxiv.org/html/2508.01149v1)
- **When it fails.** Swapping can create a new fault. After one rebuild, a hip and knee motor had traded places unnoticed, so their network numbers were crossed. The builder caught it by moving the joints by hand with the motors off. [Log 13](https://hackaday.io/project/207264/log/253162-log-13-hand-held-hops-up-to-11-ms-november-6-2026) After any swap, check identity, direction and zero before power.
- **Strength.** Medium: one long diary and two builders. The one-week line is our judgement.
- **Check in under an hour.** List delivery time for each part. Then time one joint swap, including recalibration. Using few joint types cuts the number of spares.

### 10. Keep the computer and sensors powered when motor power dips or is cut.

- **Why it works.** The computer can then record the fault, know where the joints are, and restart quickly.
- **What failed.** A RoboCup team's humanoid needed a full reboot each time it was picked up, which wasted match time. The same report says its circuits often failed after falls. [Section 2](https://hsl.robocup.org/wp-content/uploads/2026/03/ZJUDancer-tdp-69b9460e46882.pdf)
- **How others do it.**
  - The MEVITA biped has a separate 12 V battery for logic, and its emergency stop acts on the motor supply. [Paper](https://arxiv.org/html/2508.17684v1)
  - The FIRST robotics controller switches motor outputs off at 6.3 V to protect itself, and leaves that state above 7.5 V. [Manual](https://docs.wpilib.org/en/2022/docs/software/roborio-info/roborio-brownouts.html)
- **When it fails.** A second battery is one more thing to charge and to run flat. Live logic can also restart motion when power returns, so require a fresh enable.
- **Strength.** Medium: common practice, with one clear failure report, whose reboot cause is not given.
- **Check in under an hour.** With the motors disabled, switch motor power off and on. The computer must stay up, log it, and wait for permission.

## Rules rejected, and why

| Rule | Why not |
|---|---|
| "Wiring is the top cause of robot failure" | Not shown. In the iCub diary, electrical wiring is roughly a quarter of faults. The largest group is everything else. |
| "Use 120 Ω at both ends and everything works" | Needed, but not enough. One [report](https://community.st.com/stm32-mcus-products-25/can-bus-massive-noise-on-the-bus-when-a-power-converter-starts-134349) had correct termination and still lost its bus when a converter started. Small capacitors fixed it, and stubs under 10 cm helped. One case, not a robot. It belongs in the boards chapter. |
| "Add a twofold torque margin everywhere" | No source gave a tested number. Bigger motors add mass that other joints must carry. Rules 5 and 6 do the job better. |
| "Remove all wires by using circuit boards as structure" | Q8bot did it at 220 g. Nothing found shows it at 40 kg. |
| "Fuse every drive separately" | Sound for wire protection, but it can trap braking energy. Folded into rule 2. |
| "Route cables through hollow joints" | Berkeley Humanoid does this and argues for it. No comparison with outside routing was found. Good option, not a rule. |
| "Simulate enough and the robot will work" | The DARPA paper doubts that more simulation or regression testing would have made a substantial difference (its software section). |
| "Avoid late changes" | The same paper blames a late change of forearms for part of its software trouble. True, but too vague to use. |

## What was not found

- No paper listing hardware failures by type for an open robot of about 24 joints. Searches covered open humanoids, quadrupeds, RoboCup, DARPA challenges and student rovers.
- No published planned-against-final mass table for an open legged robot.
- No measured count of robot downtime caused by network faults.
- Not read, so not used: the underground-challenge team papers (files too large for the tool), the MIT humanoid battery thesis (only its abstract was read), a RoboCup report on worn servo cables (site refused connection), and a startup's lessons article (blocked).

## Experiment cards

**Card 1: joint cable life.**
Question: does our cable route survive 100,000 full-range cycles? Why: rule 1. Method: an unpowered dummy joint, turned by a small guarded motor, with resistance logged on every wire. Expected: no change; 28 hours at 1 cycle a second. Would change our minds: any break, or resistance up 10%. Load: hardware. Priority: high, before the second joint.

**Card 2: battery vanishes while a joint brakes.**
Question: what does the bus voltage reach in the virtual joint if the pack opens during lowering? Why: rule 2. Method: open the pack in the existing simulation at the worst moment, with flux braking on, then off, then with the drive in reset. Check [REGEN](../../topics/REGEN.md) and the [battery notes](../battery/fire.md) first, since part of this may be done. Expected by hand: about 44 V for 1 J into 4,000 µF, about 80 V for 10 J. Would change our minds: a peak below the drive's limit in every case. Load: light. Priority: high.

**Card 3: whole-robot mass table.**
Question: do 24 real joints fit in 43.5 kg? Why: rule 5. Method: add maker masses for motor, gear, brake, drive, housing, cable and battery, by joint. Expected: over budget if every joint uses the example parts, which already reach 34 kg. Would change our minds: a total under 43.5 kg with 10% spare. Load: light, paper only. Priority: high.
