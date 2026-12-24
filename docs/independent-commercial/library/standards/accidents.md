# Real accidents: our stop boards answer the unexpected start, but miss two ways a brake loses its grip

> **Corrected later.** The [report](REPORT.md) wins where it differs. In particular: the maker *does* rule out liquid thread locker (2023 manual, p. 23); 0.67 A is more than a healthy hot coil gets, so it does not show the gap; magnet pull follows the current, so a hot coil really pulls less; the Kobe panel calculated the 1,968 N and presumed the cause; the relay comparison has [a hole](../stopboards/REPORT.md); service rules belong in BENCHDAY, not FIRSTJOINT.

**Two gaps matter most.** Both come from official accident reports, and neither is in our list of broken parts.

1. **A brake that drags.** In a Kobe hospital lift, the voltage that holds the brake open sagged to 80% of normal. The brake rubbed, overheated and kept only an estimated 20 to 30% of its friction. The brake is the same type as ours: a spring closes it, a coil opens it. Our board does have a low-current rule, but it acts only below 0.4 A. The same 80% sag would leave about 0.67 A, so the board would call the brake healthy.
2. **A brake that leaves with the motor.** In a Canadian theatre, workers set a motor's brake to hold 12 seats up, then took the motor off. The brake came off with it, the seats fell and one worker died. Our brake also sits on the motor side of the gear. Our pages do not warn about this.

**Most robot deaths we could count are a different kind.** A person was in reach when the robot moved under its own power. No board of ours is meant to prevent that. The rule "nobody within reach of a powered joint" does, and the accidents support it.

**Stopping is not the end of an accident.** In 1984 a stalled robot kept pressing on a trapped man, and freeing him took about 30 minutes. A closed brake can also hold a joint against a person. Our stop pages plan no way to free someone.

**Nothing here argues for a custom motor drive.** No accident we could read turned on how fast a drive switched off. They turned on the brake, its switches, the restart and the person's position. That is weak evidence, because we read few reports and most concern big machines.

*Written 2026-12-23. The accidents are real. Every statement about what our design would do is reasoning on paper: nothing of ours has been built or measured. This is not a safety assessment.*

## Words used here

- **Spring-applied brake:** a spring presses the brake shut. Current in a coil pulls it open.
- **Holding voltage:** the lower voltage that keeps such a brake open once it has opened.
- **Dragging:** the brake is meant to be open but still rubs.
- **Welded contact:** a relay contact that has melted together and stays on.
- **Stop board, reset lead, supply cut:** see [STOPBOARD](../../topics/STOPBOARD.md).
- **Pause:** our board closes the brake because of a doubt, not a proven fault.

## What would our design have done?

| What happened | What failed | Our design on paper | Verdict |
|---|---|---|---|
| Kobe lift, 2018 (F1) | Weak holding voltage, brake dragged and cooked | The low-current rule (0.4 A) is set for a broken wire, not a weak supply. The push test at the next start may find a brake that is already weak | **Gap** |
| Tokyo Harumi lift, 2018 (F2) | Tilted plate, dragging, broken lining. An inspection four days earlier missed it | Same gap. The start test pushes the brake but does not look for rubbing | **Gap** |
| Tokyo Minato lift, 2006, one death (F3) | Shorted coil turns, dragging, lining worn until the plunger hit its stop | A coil with fewer turns draws more current. Our 1.45 A alarm might see it, if enough turns short | **Partly** |
| Sendai lift, 2024, two badly hurt (F4) | Two contacts in series. One had welded unnoticed, then the other did | Two switches in line, and each is tested alone at every start | **Covered, if starts are frequent** |
| Theatre seats, 2011, one death (F5) | Motor removed, and the brake with it | Nothing. No board can help | **Gap in our instructions** |
| Universal Robots CB3 arms, 2020 notice (F6) | Encoder fault plus software error: sudden drop or motion | A second angle sensor and a separate board close the brake | **Covered in part** |
| Universal Robots, 2025 notice (F7) | Emergency stop did not fully remove motor power | Reset lead, then a supply cut that does not need the drive | **Covered on paper** |
| Ajin robot cell, 2016, one death (F8) | People inside the cell cleared a sensor fault, and the robot restarted | A person must press start *and* the computer must ask. That does not show that nobody is inside | **Partly. Distance is the real protection** |
| Surgical robot recalls, 2012, 2017 and 2026 (F9) | A brake that may let an arm sink at power-off; loose brake screws; a pin that can block a brake | The start push test finds a brake that slips that day, not one about to loosen | **Partly** |
| Patient lift recall, 2026 (F10) | Motor shaft may break, backup works poorly | Our brake sits before the gear and then holds nothing | **Known gap** |
| Two US robot deaths, 1984 and 1986 (F14) | The arm kept pressing on a trapped person | The board stops the push of the motor. The closed brake then keeps the joint where it is | **Gap: nothing planned to free a person** |
| Scanner brake recalls, 2010 to 2015 (F15) | Brake hub slipping off its key, wrong assembly, too large a brake gap | The start push test finds a hub that already slips | **Partly** |
| Patient-positioning arm recall, 2023 (F16) | Sudden short movement when motion was allowed again | The board decides *when* the drive may run, not where the computer sends it | **Gap in the restart rule** |

## What this would change in our design

**All nine are proposals. None is a request to buy or build now.**

1. **Raise the "too weak" limit of the brake, once we know the right number.** Today it is 0.4 A, about 48% of the healthy 0.84 A, and it stands only in the program, not in the table of limits. Measure the average holding voltage and the coil current. A lower limit on current alone would confuse a hot healthy coil with a weak supply (hand sum below).
2. **Look for rubbing at every start.** Turn the joint slowly both ways with the brake open and compare the motor current with the value saved when the joint was new. This also finds a brake that never opened, which [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) says is missed in slow work.
3. **Push the brake harder in the start test.** German accident insurers ask for 1.3 times the load, at least every 8 hours or once a shift. Our list says "at least the largest load".
4. **Write a service rule.** Before anyone loosens a motor, brake, gear or coupling, a stand or pin must carry the arm. Turning the power off is not enough, and neither is a closed brake.
5. **Write down that a pause never ends by itself.** STOPBOARD line 244 says so for a stop. In the program, a pause also needs a new start: the path back exists only as a planted mistake (`studies/boardfirmware/fw/decide.h:115`). The pages do not say it.
6. **Repeat the switch tests after a set number of hours, not only at a start.** Sendai shows that a second switch is worth little if nobody tests it.
7. **Plan how to free a trapped person before the first powered test.** Decide for each joint how to lift or release it without the computer. Releasing a brake by hand can also drop the arm, so the plan needs both steps. The sister page [numbers](numbers.md), finding 8, reaches the same point from the forces.
8. **After any stop, start from where the arm is.** The computer should read the joint angles first and plan from there (F16). Our own simulation met the same fault: see [CAPSTONE](../../topics/CAPSTONE.md) line 111.
9. **Say how the brake's rotor screws are secured, and check them after service.** The maker leaves these screws to the user (F15).

### Hand sums

**How little sag was enough at Kobe.** The brake spring pushed 2,169 N at a 0.3 mm gap. The coil pulled 2,185 N at 60 V and 1,676 N at 50 V.

- Slope: (2,185 − 1,676) N / 10 V = 50.9 N/V.
- Pull equals spring at 50 V + (2,169 − 1,676) N / 50.9 N/V = 59.7 V.
- That is 59.7 / 70 = **85% of the rated 70 V**. The measured 56 V was 80%.

Our brake is smaller and its margin is unknown. Its maker allows ±10% on the voltage. So 85% is a warning, not our limit.

**Why current alone misleads.** Our coil should carry 8 V / 9.55 Ω = 0.84 A when cool. Copper gains about 0.39% resistance per °C (textbook value, not checked here). At 100 °C warmer the current is 0.84 / 1.39 = 0.60 A, with a perfect supply. The Tokyo report gives a matching figure: about 40% less magnetism at 180 °C than at 20 °C.

**Could the drive feel a dragging brake?** Suppose the coil cancels only 90% of the spring, close to Kobe's 1,968 / 2,169 = 91%.

- Drag at the motor: 10% × 4 N·m = 0.4 N·m.
- At the joint: 0.4 × 15 = 6 N·m, against a 17.3 N·m load. That should be visible.
- Heat at 4 rad/s: 0.4 N·m × 4 × 15 rad/s = 24 W, against 6.7 W in the coil. A few minutes of this may matter.

This assumes that drag grows in step with the leftover spring force, and it ignores gear losses. It is an **estimate**.

**The harder push.** 1.3 × 17.3 = 22.5 N·m at the joint, or 1.5 N·m at the motor. The brake is rated 4 N·m, or 2.8 N·m after the maker's 30% cut for 100 to 120 °C. So the test should not make a healthy brake slip.

## Findings

### F1. Kobe, 2018: a sagging holding voltage destroyed the brake's grip

- **Claim:** An aged capacitor let the holding voltage fall. The brake plate no longer pulled clear, so the lining rubbed, passed heat to the brake and lost friction. The lift then rose with its doors open. One person was slightly hurt.
- **Values:** 56 V instead of 70 V DC. Coil pull about 1,968 N against 2,169 N of spring. Friction at the accident an estimated 20 to 30% of normal. The capacitor had served 18 years, against an 8-year replacement rule. A check of 108 sister lifts found the holding voltage out of range on **11**.
- **Detail that matters:** the last monthly check, three days earlier, found nothing. No record of the brake voltage existed for recent years.
- **Source:** Japan's infrastructure ministry, lift accident panel, May 2022, sections 2.4.2 to 2.5, 3.2, 3.3 and 6.3 (printed pages 3 to 13): [report](https://www.mlit.go.jp/report/press/content/001479933.pdf).
- **Evidence:** measured after the accident; the friction figure and the cause chain are the panel's estimate. **Confidence:** high for the lift. Medium for our brake, which has the same principle but another maker, size and duty.
- **Affects:** STOPBOARD.md (brake drive, limits, start test).

### F2. Tokyo Harumi, 2018: a brake inspected four days earlier still failed

- **Claim:** The brake plate sat at a tilt and rubbed. The lining came loose and broke, and the empty lift rose into the top of its shaft.
- **Values:** The emergency check measured the gap at one place, 0.42 mm, inside the allowed 0.3 to 0.5 mm. It did not look for dust all round and did not switch the brake on and off. A coil at 180 °C has about 40% less magnetism than at 20 °C.
- **Source:** same ministry, summary report, slides 1 to 5: [summary](https://www.mlit.go.jp/report/press/content/001578084.pdf).
- **Evidence:** inspection of the broken parts; the reason for the tilt stayed unknown. **Confidence:** high on the damage, medium on the order of events.
- **Affects:** STOPBOARD.md start test. A gap or a click is not proof that a brake is healthy.

### F3. Tokyo Minato, 2006: shorted coil turns wore a brake away

- **Claim:** Part of the coil shorted. The weaker magnet left the brake half on for many trips. The lining wore until the plunger met its stop, and then the brake could no longer close. One person died.
- **Values:** coil resistance about half of rated. 35 faults in 38 months on two lifts, not counting outside causes. The panel says existing evidence cannot tie those faults to the accident.
- **Source:** same ministry, 2009 summary, slides 1 to 4: [summary](https://www.mlit.go.jp/common/000048893.pdf).
- **Evidence:** official investigation. **Confidence:** high.
- **For us:** half the resistance at a fixed voltage means twice the current: 1.68 A, above our 1.45 A alarm. A short of fewer than about 42% of the turns would stay below it (1 − 0.84 / 1.45), if all turns count equally. That is our hand sum.
- **Lesson:** new lifts in Japan must now have a doubled brake and a protection against moving with open doors.
- **Affects:** STOPBOARD.md limit `brake_hot`.

### F4. Sendai, 2024: two switches in line are not two protections if one is never checked

- **Claim:** The brake circuit had one contactor for daily use and a second as backup. The control checked the first and not the second. Both welded, the brake stayed open and the lift rose freely. Two people were badly hurt.
- **Values:** the backup had not been replaced in about 24 years, against a 5-year guide. Free acceleration measured at 0.81 m/s². The maker had called the circuit fail-safe, and the panel ruled that it was not.
- **Source:** same ministry, March 2025, sections 2.5 to 4 (printed pages 5 to 14): [report](https://www.mlit.go.jp/report/press/content/001872919.pdf).
- **Evidence:** maker's examination of the contacts, plus the panel's estimate of the sequence. **Confidence:** high.
- **For us:** this **supports** two brake switches tested one at a time ([STOPBOARD](../../topics/STOPBOARD.md) line 254). Its weak point is time. The minus switch Q6 is found stuck only at the next start. It also warns about the "plain relay" idea in [VIRTUALJOINT](../../topics/VIRTUALJOINT.md): a single relay with nobody checking its contact is the Sendai fault.
- **Affects:** STOPBOARD.md, VIRTUALJOINT.md.

### F5. Theatre seats, 2011: the brake went with the motor

- **Claim:** Six workers replaced a motor. They turned a 12-seat section upright, set the motor's brake and took the motor off. The brake was attached to it, so the seats swung down and struck three workers. One died.
- **Source:** WorkSafeBC, notice of incident 2011147280232: [summary](https://www.worksafebc.com/resources/health-safety/incident-investigation-report-summaries/worker-suffered-fatal-injuries-after-being-struck-by-theatre-seating?lang=en).
- **Evidence:** official investigation. It is not a robot, but the machine is the same: motor, brake, gravity load. **Confidence:** high.
- **The same hazard is official for robots.** A manual made for Japan's labour ministry lists "robot motor exchange: the brake is released, the arm falls under its own weight". Its answer is a device that fixes the arm ([manual, 2017](https://www.mhlw.go.jp/file/06-Seisakujouhou-11200000-Roudoukijunkyoku/0000152446.pdf), PDF pages 60, 61 and 65). It is an example risk list, not an accident record.
- **A related claim in court:** a technician says an arm "suddenly released" while a FANUC robot's base motor was being removed in 2023 ([Assembly](https://www.assemblymag.com/articles/99567-tesla-factory-technician-sues-for-51m-after-injury-incurred-during-robot-disassembly)). This is an allegation. We found no ruling.
- **Affects:** COMMISSIONING.md, FIRSTJOINT.md, and any service instructions.

### F6. Universal Robots CB3, 2020: a sensor fault could drop the arm

- **Claim:** An encoder fault together with a software error could make the arm drop or move unexpectedly. The maker calls it unlikely. New software stops the robot instead.
- **Values:** all UR3, UR5 and UR10 of generation 3 before software 3.12.1. No injury count is given.
- **Source:** [notice](https://www.universal-robots.com/articles/ur/safety/product-alert-safety-notice-for-all-ur3-ur5-ur10-cb3-generation-3-robots/) and [questions page](https://www.universal-robots.com/articles/ur/safety/faq-for-product-alert-safety-notice-for-all-ur3-ur5-ur10-cb3-generation-3-robots/), 7 February 2020.
- **Evidence:** maker's safety notice. **Confidence:** high that the fault existed; the mechanism is not described.
- **For us:** this is the encoder fault that [PROTECTION](../../PROTECTION.md) simulates. It supports a second sensor and a stop outside the drive. It also shows that a certified, mature robot had this bug, so buying mature firmware lowers the risk without ending it.
- **Affects:** PROTECTION.md, FAULTTREE.md.

### F7. Universal Robots, 2025: the arm stopped, but its power was not fully off

- **Claim:** After an emergency stop, some software versions could leave drive power on. The robot stood still. Its safety system would cut the power if it moved.
- **Values:** software 5.22 to 5.23 and PolyScope X 10.9 to 10.10. Found in the maker's own tests, with no field report.
- **Source:** [notice](https://www.universal-robots.com/articles/ur/safety/product-notice-software-error-interferes-with-emergency-stops-removal-of-power/), 16 October 2025.
- **Evidence:** maker's notice. **Confidence:** high.
- **For us:** "it stopped" and "it cannot push" are different facts. Our start test should prove the second, and it does: it checks that the reset lead silences each drive.
- **Affects:** STOPBOARD.md start test (keep it).

### F8. Deaths by unexpected start: distance matters more than electronics

- **Count:** 41 robot-related deaths in the United States from 1992 to 2017. Robots fixed in place made up 83%. In 78% the robot touched the person while moving under its own power. Maintenance was mentioned in 24 of the 41 (59%), and 12 of those were clearing a jam, cleaning a sensor or finding a fault (Layne, 2023, printed page 458: [record](https://stacks.cdc.gov/view/cdc/230667)).
- **Count of severe injuries:** 77 robot accidents from 2015 to 2022, 54 with fixed robots (Sanders and others, 2024: [abstract](https://eprints.whiterose.ac.uk/id/eprint/217393/)).
- **Case:** at Ajin in Alabama, 2016, a machine operator and three co-workers entered a cell to clear a sensor fault. The robot restarted abruptly and struck her. She was crushed and died ([OSHA release, 8 March 2023](https://www.osha.gov/news/newsreleases/osha-national-news-release/20230308)).
- **Evidence:** official statistics and a federal case. **Confidence:** high on the count. It says how people died, not which part of a robot failed.
- **For us:** [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) needs both a button press and a request from the computer. That blocks a restart by a cleared fault or a loose wire. It does not tell the person at the button that somebody is inside. The start button should stand where the whole robot can be seen.
- **Affects:** RECOMMENDATION.md line 7, which is **supported**.

### F9. Surgical robots: a brake can be built wrong

- **2012, the closest match we found:** the holding brake of da Vinci S and Si robots may let an arm move under gravity in some power-off conditions. The recall covered 1,966 systems and names the design as the cause. It does not say which conditions ([Z-1202-2012](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-1202-2012%22)).
- **2017:** ten da Vinci Xi carts shipped with possibly under-tightened brake screws in the arms ([Z-2630-2017](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-2630-2017%22)).
- **2026:** a retainer pin may stop an emergency brake of the da Vinci SP from engaging. 454 parts, with the manufacturing process named as the cause ([Z-2521-2026](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-2521-2026%22)).
- **One event, October 2025:** a da Vinci Xi arm moved by itself during surgery. After a later start it dropped as if its brake were released. The maker names two brakes as the probable cause in one passage and as a possible cause in another. The patient was not hurt ([report 2955842-2025-44696](https://api.fda.gov/device/event.json?search=report_number:%222955842-2025-44696%22)).
- **How often robots move by themselves:** in 10,624 US reports from 2000 to 2013, 1,078 (10.1%) concerned unintended instrument movement, with 52 injuries and 2 deaths. Reports are not rates: many events go unreported and nobody proved each cause (Alemzadeh and others, 2016, Table 4: [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4838256/)).
- **Evidence:** the US regulator's recall and event records, plus a peer-reviewed study. The regulator calls its records unvalidated. **Confidence:** high that the recalls exist, medium on the causes.
- **For us:** test the brake after every reassembly, not only at a normal start. German insurers ask for the same after a repair (F11). Test it with the power really off too, because the 2012 fault showed itself only then.
- **Affects:** STOPBOARD.md start test.

### F10. A brake before a broken shaft holds nothing

- **Claim:** A 2026 US recall of a ceiling patient lift says the motor shaft may break. With a weakened backup, the strap can then come down too fast. The cause given is the manufacturing process.
- **Source:** US regulator, recall Z-0151-2027, started 14 September 2026: [record](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0151-2027%22).
- **Evidence:** recall record. It warns of a possible fall and names no victim. **Confidence:** high that the recall exists, medium for our gear.
- **For us:** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) line 96 already says that a slipping gear or broken coupling drops the arm. This is real support for that line, and for a second brake or a stand on the arm's side.
- **Affects:** VIRTUALJOINT.md, HOLDARM.md.

### F11. German insurers do not trust one untested motor brake

- **Claim:** Wear or oil can weaken a motor brake until an axis sinks or falls. Jointed-arm robots are named. Where people often stay under an axis, two independent means of holding are proposed. Elsewhere, a regular automatic test of a single brake can be very effective.
- **Values:** test at 1.3 times the load torque, at the latest every 8 hours or one shift, and again after any brake repair. Design the parts for twice the load.
- **A limit of every such test:** a passed standing test does not prove that the brake still *stops* a moving load as quickly.
- **Source:** DGUV FBHM-005, 17 August 2021, sections 1 to 4 and Table 2, points 1.1 and 2.2 to 2.5: [English text](https://publikationen.dguv.de/widgets/pdf/download/article/4334).
- **Evidence:** insurers' guidance. It mentions an accident history and gives no numbers. **Confidence:** high on what is asked.
- **Affects:** STOPBOARD.md line 255. The 24 to 32 ms stop in our joint model is a moving stop, so our start test does not check it.

### F12. What other makers do when a brake is bad

- **Universal Robots UR20:** the robot names the joint and refuses to open brakes until it has been inspected. The manual warns that the arm may fall when power goes off ([service manual](https://www.universal-robots.com/manuals/EN/HTML/SW5_25_1/Content/prod-serv-man/UR20/serv-man-find-joint.htm)).
- **ABB CRB 15000:** the manual has a chapter on arms that collapse at power-off. It names two causes: a bad brake or a bad brake supply ([page 727](https://www.manualslib.com/manual/2610804/Abb-Crb-15000.html?page=727)).
- **Evidence:** makers' manuals. **Confidence:** high.
- **For us:** it supports rule 3 in STOPBOARD: if the brake slips, the drive keeps holding and a person is called. That rule is not built yet.

### F13. Walking machines: power loss is planned as a slow collapse or a locked knee

- **Claim:** The ReWalk exoskeleton sinks slowly when power fails. Indego and Ekso lock the knees and free the hips. In one trial of an early Ekso, faulty software and an accidental power cut caused several falls, caught by a tether.
- **Source:** a 2017 review of risks of leg exoskeletons, Tables 1 and 4: [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5431736/).
- **Evidence:** review of trials and US incident reports. **Confidence:** medium; we read part of the text.
- **For us:** closing every brake is one choice among several. This agrees with [ROBOTSTOP](../../topics/ROBOTSTOP.md), where braking everything while stepping felled 45 of 76 simulated robots. It also supports a tether for every early walking test.

### F14. Two deaths where the robot stopped but did not let go

- **1984:** a hydraulic robot pinned a die-cast operator against a steel safety pole. The robot stalled and kept pressing. Several tries with the hand control failed, and he was freed after about 30 minutes.
- **1986:** a robot arm pressed an operator down onto a conveyor. A co-worker had to raise the arm with the hand control. The same robot had struck this worker's head before.
- **Source:** Etherton and Collins, *Professional Safety*, March 1990, printed pages 15 and 16: [US government copy](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf). A 1984 government alert covers the first death: [publication 85-103](https://stacks.cdc.gov/view/cdc/148644/cdc_148644_DS1.pdf).
- **The opposite danger is official too.** The US inspectors' robot directive warns that cutting all power can make an arm drop: [STD 01-12-002](https://www.osha.gov/enforcement/directives/std-01-12-002).
- **Evidence:** accident investigations. **Confidence:** high on the events. Medium for us: these were large industrial robots.
- **For us:** neither "close the brake" nor "open the brake" is safe for a trapped person. Each joint needs a planned way to be lifted or moved back.
- **Affects:** STOPBOARD.md, ROBOTSTOP.md, FAULTTREE.md.

### F15. A good brake can lose its connection to the shaft

- **2010:** on 5,700 brake hubs of Philips scanner tables, the key between hub and motor shaft could work loose. The set screws had no thread locker, which is glue that stops a screw from turning ([Z-1669-2011](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-1669-2011%22)).
- **2014:** wrong assembly of the motor and brake could move a scanner table up or down without a command, 500 units ([Z-0979-2015](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0979-2015%22)).
- **2012:** after a motor was replaced, a gear fitted wrongly could keep a Siemens scanner's brake from engaging, 9 units ([Z-1686-2012](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-1686-2012%22)).
- **2015:** too large a brake gap let the arm of a Philips X-ray machine keep moving when it stopped out of balance, 15 units ([Z-0764-2016](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0764-2016%22)).
- **Evidence:** the US regulator's recall records. **Confidence:** high that the recalls exist. They count units at risk, not accidents.
- **For us:** our brake's rotor disk is screwed to the motor shaft, and the maker leaves the screws to the user (mayr B.8981.EN, PDF page 24). A word search of our saved text found nothing about thread locker. Ask the maker before choosing one.
- **Affects:** FIRSTJOINT.md, COMMISSIONING.md.

### F16. The dangerous moment can be the restart after a stop

- **Claim:** A robot arm that positions patients could jump a short way when motion was allowed again after an interruption. The cause was software. The temporary answer was to send a stop command straight after re-enabling, before any other motion.
- **Values:** 4 units, October 2023.
- **Source:** US regulator, [Z-0398-2024](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0398-2024%22) and its twin Z-0399-2024.
- **Evidence:** recall record. **Confidence:** high that the fault existed.
- **For us:** our own simulated arm did the same. It reached 2.85 m/s because the plan resumed behind the moving arm ([CAPSTONE](../../topics/CAPSTONE.md) line 111). The start button does not prevent this.
- **Affects:** CAPSTONE.md, STOPBOARD.md "Power-up and restart".

## Evidence against our current advice

- **"Start with the watcher board."** The brake accidents we read needed no clever watcher. They needed a healthy brake supply, two checked switches and a brake test. A simple relay circuit with those checks may be the better first build.
- **"A brake on every loaded joint" is not enough.** In all five lift and stage accidents (F1 to F5) a brake was fitted and did not hold. A brake needs a test, a supply check and a service rule.
- **"Brake first" can trap a person.** In F14 the harm went on after the robot had stopped. Our pages treat the closed brake as the end of the event.
- **Reset speed.** No case we read turned on milliseconds. This may only mean that reports seldom record them. It does not show that a slow stop is safe.
- **For our advice:** F6 and F7 are software errors in mature commercial robots. They support a stop that does not depend on the drive.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| topics/STOPBOARD.md:131 | A brake has two faults: "does not grip" and "does not open" | A third exists, dragging. It turned into "does not grip" within one service life (F1 to F3) |
| topics/STOPBOARD.md:286 | The table lists only the upper limit, 1.45 A. The program also has a lower one, 0.4 A (`studies/stopspec/walk.py:108`, `studies/boardfirmware/fw/stopboard.c:206`) | At Kobe 80% of the holding voltage was already too **weak** (F1). That is about 0.67 A here. The lower limit is also missing from the table |
| topics/STOPBOARD.md:255 | Test with "at least the largest load", 17.3 N·m | 1.3 times the load, 22.5 N·m here, at least every 8 hours or shift (F11) |
| topics/STOPBOARD.md:155 | The list of untested parts names timers, plugs and others | Slow sag of the averaged 8 V is missing too |
| topics/FAULTTREE.md:140 | Brake failures are assumed independent | A shared weak 24 V rail could make all brakes on a board drag at once. This is our reasoning, not a reported case |
| topics/VIRTUALJOINT.md:12 | A plain relay did nearly as well as both boards | We saw no relay with an unnoticed welded contact among the faults tried (F4). The relay also remembers no stop, so returning pulses reopen the brake ([relay review](../stopboards/against.md), point 5). That is the pattern of an unexpected start (F8) |

## What remains unknown

- **At what voltage our mayr size 80 brake starts to drag.** The maker's manual gives 8 V to hold and ±10% on the supply (B.8981.EN pages 15 and 20). It warns that above 120 °C the brake may not release properly (page 19). We found no drop-out voltage.
- **Reports of a legged or humanoid robot hurting someone.** We found viral videos and news guesses, but no official report. Searches: "humanoid robot lost control incident", "exoskeleton adverse events". Our search allowance ran out before we could look further.
- **An investigated case of a person hurt because a robot arm's brake failed.** We searched in English, German, French and Japanese. The nearest are the 2012 recall and the 2025 event in F9, with nobody hurt. So F1 to F5 come from lifts and stage machinery.
- **Whether any small open drive has hurt someone.** Not searched.
- **Other robot deaths** (Michigan 2015, Nebraska 1999). The official pages did not answer, or the text we found gave no cause. We do not use them.
- **How to free a joint of ours by hand.** We did not check whether our brake can be ordered with a hand release.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**E1. When does our brake begin to drag?**
- *Why:* it sets the missing lower limit.
- *Method:* one brake on a bench, no load and no arm. Open it at 24 V, hold at 8 V, lower the voltage slowly and note when the plate falls. Repeat warm.
- *Expected by hand:* the plate falls well below 7.2 V (8 V less 10%).
- *Would change our minds:* it falls above 7.2 V, or a warm brake does so near 8 V. Then raise the holding voltage.
- *Load:* hardware. *Priority:* high, once a brake exists.

**E2. Can the drive feel a dragging brake at start?**
- *Why:* it would find F1, F2 and F3 without a new sensor.
- *Method:* add drag of 0 to 1 N·m at the motor to the virtual joint. Turn slowly both ways and compare the current, over the spread of gear friction and load.
- *Expected by hand:* 0.4 N·m of drag looks like 6 N·m at the joint and stands out.
- *Would change our minds:* normal friction varies by more than about 3 N·m between cold and warm.
- *Load:* light. *Priority:* high.

**E3. A sagging brake supply in the break list**
- *Why:* STOPBOARD broke 128 parts and never tried this.
- *Method:* let the 8 V average fall to 6.4 V (80%, as at Kobe), on one joint and then on the whole 24 V rail. See which pin notices.
- *Expected by hand:* current falls from 0.84 to 0.67 A. The 0.4 A rule does not react. The 24 V rail is watched for "too high" while running, not for "too low".
- *Would change our minds:* an existing check catches it.
- *Load:* light. *Priority:* high.

**E4. Relay with a welded contact against our boards**
- *Why:* the relay may replace the first board.
- *Method:* run the virtual joint's fault list again with the relay stuck, with and without a contact check at start.
- *Expected by hand:* unchecked, every frozen drive drops its load. Checked at start, only faults later that day do.
- *Would change our minds:* the checked relay does as well as the boards. Then build the relay first.
- *Load:* heavy. *Priority:* medium.

**E5. Does a standing test predict a moving stop?**
- *Why:* F11 says it does not, and our stop distance depends on it.
- *Method:* a flywheel on a guarded bench. Compare holding torque with stopping time while the brake wears.
- *Expected by hand:* stopping gets slower before holding fails.
- *Would change our minds:* the two stay in step. Then the start test is enough.
- *Load:* hardware. *Priority:* medium.

**E6. Restart from a wrong starting point**
- *Why:* F16 and our own CAPSTONE run show a jump at restart.
- *Method:* on the simulated arm, stop, let the arm sag, then restart. Compare a plan that resumes with one that starts from the measured angles. Vary the sag from 0 to 270 mm.
- *Expected by hand:* the resumed plan jumps more as the sag grows. The fresh plan stays within its normal speed.
- *Would change our minds:* the fresh plan also jumps. Then the drive needs its own speed limit after a start.
- *Load:* light. *Priority:* medium.

## Sources

**Opened and read**

- Japan's infrastructure ministry: [Kobe report](https://www.mlit.go.jp/report/press/content/001479933.pdf) (main text, sections 1 to 6), [Harumi summary](https://www.mlit.go.jp/report/press/content/001578084.pdf) (all slides), [Sendai report](https://www.mlit.go.jp/report/press/content/001872919.pdf) (sections 1 to 6), [Minato summary](https://www.mlit.go.jp/common/000048893.pdf) (slides 1 to 5). Our translation from Japanese.
- [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), English edition: sections 1 to 7, Table 2.
- [Robot safety manual](https://www.mhlw.go.jp/file/06-Seisakujouhou-11200000-Roudoukijunkyoku/0000152446.pdf) for Japan's labour ministry: foreword and the example risk list only.
- mayr B.8981.EN, the project's saved text: pages 15, 19, 20 and 24.
- Layne 2023, full text: the results on printed page 458. Etherton and Collins 1990: the two cases. Publication 85-103.

**Opened through a page reader that returns a summary, not the full page**

- WorkSafeBC summary; the three Universal Robots notices and questions page; UR20 service page; ABB manual page 727; Assembly magazine; Alemzadeh 2016; the 2017 exoskeleton review (first 100,000 characters); the repository record of Sanders 2024; the review commission page on Ajin, which gives no findings; OSHA's Ajin release and its directive STD 01-12-002; the regulator's recall and event records linked in F9, F10, F15 and F16.

**Could not be opened**

- OSHA's accident search, the older accident pages on cdc.gov, the recall pages on accessdata.fda.gov, and justice.gov: errors or empty pages. dol.gov refused access. The labour review commission's decision on Ajin: not found at the listed address. Sanders' full paper: file too large for the reader. Two reports by Japan's safety institute (TN-82-1, RR-86-4): scans without text.
