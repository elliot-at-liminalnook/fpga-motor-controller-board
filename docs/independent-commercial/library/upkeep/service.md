# Service plan for a robot with about 24 joints: brakes every shift, screws and cables early, gear grease probably never

*2026-12-23. Reading and hand arithmetic only. We have built and measured nothing. "Our choice" marks a number that no source gives.*

> **Corrected later. The [report](REPORT.md) counts where this page differs.**
> - The six-monthly check against 21.6 V is withdrawn. That limit is for a brake at its hottest. Record the release current as a trend, with the arm supported.
> - Finding 11: the x1's own plug, XT30PW-M, is given 1,000 uses. The 100 belongs to the cable half and to a sister plug.
> - "The choice of drive may matter less than the wiring" is withdrawn as an argument from ticket titles. Many mean steel tendons.
> - Finding 4: do not rub the lining in before a push test. Test first, and ask mayr.

## Answer

**Plan for loose screws and broken cables first, not for worn motors.** In the best public repair record we found, a 45-joint humanoid got 125 repair tickets in 2024, 60 in 2025 and 51 in 2026 so far (finding 1). Its titles are full of cables, tendons, sensors and loose joints. Gears are rarely named.

1. **Brakes:** push-test every loaded brake at each start, and again within 8 hours. ABB asks for a check every 8 to 48 hours on one arm. The German accident insurers say 8 hours or a shift.
2. **Screws:** mark each one with paint. Look at the marks after the first hours, after every fall, and every three months. Arm makers' plans check screws too, and one maker traced failing elbows partly to skipped yearly checks.
3. **Gears:** plan no grease change for a closed steel planetary gear. Two makers fill theirs for life. **Our kit gear's maker publishes no grease interval and no life**, so measure its play instead.
4. **Plugs and cables:** treat plugs as wearing parts. One maker's sheet gives a similar power plug 100 matings, not the 1,000 that the drive maker states for its type.
5. **Spares:** three spare drives are not enough of a plan. Add cables, angle sensors, one brake, one gear and new screws.

**No maker of a walking robot that we could read publishes a service interval in hours for its joints.** The intervals below come from factory arms, brake makers and gear makers.

## Terms

- **Push test:** the drive pushes against the closed brake with a known torque. The brake must not turn.
- **Release voltage:** the lowest coil voltage that opens a brake. It rises as the lining wears.
- **Threadlocker:** glue that keeps a screw from turning.
- **Paint mark:** a line across screw head and part. If the line breaks, the screw has turned.
- **Mating:** plugging a connector in once and out once.
- **Strain-wave gear:** a gear with a thin flexing steel cup, often called a harmonic drive.
- **Tendon:** a steel cable that pulls a joint.
- **Mean time between failures:** running hours divided by the number of failures.

## A first service plan

This is a **proposal** for the paper design. The basis is in the last column.

| When | What | Act if | Basis |
|---|---|---|---|
| Every start, and within 8 h | Push-test each loaded brake at 1.3 times its load, arm supported | It turns past the set limit | Findings 2, 3 |
| Every start | Reset lead, stop wire and sensor checks | Any fails | [STOPBOARD](../../topics/STOPBOARD.md) |
| Before each use | Look for broken cables and broken paint marks. Listen to the fans | Anything seen | Findings 6, 9 |
| After 1, 10 and 50 h, then every 3 months | All paint marks. Play of each joint by hand | A mark broke, or play grew | Finding 6. The first three times are our choice |
| After every fall or hard hit | The same, plus a push test and zero-angle check | As above | Finding 6 |
| Every 3 months | Moving cables, clamps and plugs | Damage or a loose clamp | Finding 6 |
| Every 6 months | Stronger push, 3.2 N·m at the motor on a cool brake. Release voltage | It turns, or the voltage climbs towards 21.6 V | Finding 4. The interval is our choice |
| Every 12 months | Zero angles of all joints. Screws with a calibrated wrench | Out of limits | Finding 6 |
| After any repair | Push test, sign test, zero angle, new screws or fresh threadlocker | Any fails | Findings 5, 7 |
| At 100 matings | Replace the power plug pair | – | Finding 11 |
| At 20 years or the maker's T10d | Replace the brake | – | Finding 4 |

**What the brake test costs, by hand.** An earlier page puts one test at about 4 s. With 16 loaded joints, one after another, a round takes 64 s. In 500 hours at one round per 8 hours that is 63 rounds, or 67 minutes: 0.2% of the time.

**What the interval buys, by hand.** A fault that starts at a random moment stays hidden for half the interval on average. That is 4 h at 8 h, 24 h at 48 h, and 1,000 h if the check comes once in 2,000 running hours.

## What it would change in our design

| Change | Why | Cost |
|---|---|---|
| Let the robot do the brake round itself, and refuse to work when it is overdue | ABB's arm stops when its check is overdue (finding 2) | Software |
| Make every joint screw visible, or give it a second lock | Loose screws stopped robots in findings 1, 5 and 8 | Access holes or lock parts |
| Put paint marks and threadlocker into the first joint's build steps, above all on the M3 screws of the motor face | The motor drives the joint only through them | About an hour, our guess |
| Keep threadlocker off plastic parts, bearings and brake linings | Excess glue got into a motor with plastic gears (finding 8) | None |
| Swap a whole joint, then repair it on the bench | Factory arms are repaired this way (finding 7) | One spare joint |
| Count hours, starts, falls, brake closings and plug matings per joint | Without counts we cannot turn repairs into rates. Nobody publishes them for us | Software |
| Route no cable that must bend sharply, and protect the neck | One robot's neck broke again and again (finding 1) | Space |

**Spares for the first robot (our choice, from the failure kinds in findings 1, 8 and 9):**

- One full set of moving cables, with plugs crimped and tested.
- Two angle sensor boards with magnets.
- One brake, one gear set, and one motor of the heavy type.
- Three drives of each type, as [SUPPLY](../../topics/SUPPLY.md) already says.
- Two fans, and a bag of new screws of every size.

**Are three drives enough? By hand:** at the 5% a year that [BRUSHED](../../topics/BRUSHED.md) assumes, 24 drives lose 1.2 a year. Three spares then last the year in 97% of cases. At 15% a year they lose 3.6, and three spares last in only 52%. Both rates are guesses.

## Findings

**1. The best public record of a many-jointed robot shows weekly repairs at first, mostly not in the big gears.**
- **Value:** the humanoid ergoCub 1.1, serial 001, has 246 tickets from 7 November 2023 to 23 December 2026. By year: 10, 125, 60 and 51. By hand, 125 a year is 2.4 a week and 51 is about one a week.
- **What broke:** 36 titles name the neck, and many say that its tendon or cable broke. Between January and August 2024 alone there are more than ten such titles. One repair fitted thicker 0.9 mm tendons. Neck tendons still broke in 2025 and 2026. Other titles name wrists, fingers, encoders and boards.
- **Whole tracker, about 11 years and many robots:** 2,359 tickets. Titles with "cable" 239, "tendon" 161, "board" 129, "encoder" 113, "motor" 77, "loose" 50, "connector" 24, "screw" 13. A title may be counted twice.
- **Conditions:** 45 joints, 12 of them in the legs. Running hours are not given. Tickets include software, wishes and repeats, so they are not failures. "Cable" often means a steel tendon.
- **Source:** [robot support tracker](https://github.com/robotology/icub-tech-support/issues?q=is%3Aissue), counts from its search pages on 23 December 2026; tickets [1673](https://github.com/robotology/icub-tech-support/issues/1673) and [1871](https://github.com/robotology/icub-tech-support/issues/1871); [joint count](https://mesh-iit.github.io/ergocub-software/quickstart_guide/).
- **Type:** user reports, counted by us. **Confidence:** high for the counts, low as a rate for our robot. It has tendons and strain-wave gears, and ours does not in the legs.
- **Affects:** [FAULTTREE](../../topics/FAULTTREE.md), [SUPPLY](../../topics/SUPPLY.md), [FINGERS](../../topics/FINGERS.md) (cable fingers).

**2. ABB asks for a brake check every 8 to 48 hours.**
- **Value:** on the CRB 15000 arm, the check routine "shall be run in the application every 8-48 hours". If it cannot run, the brakes count only as PL c, a middling safety level, and a risk assessment must justify that.
- **How it works:** ABB's safety option drives the motors against the closed brakes. If the arm moves, it stops, and a check must pass before work goes on. If the check is overdue, the arm stops. It can be set to warn only.
- **Source:** [CRB 15000 manual](https://www.manualslib.com/manual/2610804/Abb-Crb-15000.html?page=142), page 142, on a third-party site; ABB SafeMove white paper WHP-EPS-SafeMove v0.7, section 5.4.
- **Type:** maker's specification. **Confidence:** high. The manual was read through a page tool.
- **Affects:** STOPBOARD start test. It supports our 8 hours as the careful end, not as a law of nature.

**3. The German accident insurers say 8 hours or a shift.** Test at 1.3 times the load, by itself.
- **Source:** [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 2, item 2.2 (the interval) and item 2.3 (the 1.3). The [brake study](../brakes/REPORT.md) covers it fully.
- **Type:** safety guidance for vertical machine axes. **Confidence:** high. **Affects:** STOPBOARD.

**4. Our brake's maker sets no hours, and other brakes have firm ones.**

| Brake | Interval in its manual | Source |
|---|---|---|
| mayr ROBA-servostop 8981, **ours** | "Mainly maintenance-free". Wear is checked at regular inspections that the machine builder must set. Cyclic brake test, interval also ours to set. End of use at 20 years or T10d | B.8981.EN, 23/11/2023, sections 6.4, 10.4, 11 and 12 |
| mayr ROBA-stop-M | Air gap once a year. Lining, teeth and cleaning twice a year or after 1,000 h. If safety-critical and never brake-tested: new rotor after 6 years at the latest | B.8.1.EN, 2021-11, page 19 |
| Kendrion INTORQ BFK458, holding brake with emergency stops | Every 2 years, or 1 million cycles | BA 14.0168, 06/2021, page 66 |
| The same as a working brake | By life calculation, else every 6 months, at the latest after 4,000 h | Same |

- **Wear sign on ours:** the release voltage may reach at most 90% of the opening voltage on a warm brake. By hand, 0.9 × 24 V = 21.6 V.
- **Wear is not the limit.** The same manual allows 1,000 stops of 200 J each on size 80. Our pages estimate about 8 J for a full stop by the brake alone.
- **A brake that only holds may still weaken.** For the ROBA-stop-M, mayr wants the lining rubbed in regularly by braking from speed. The 8981 manual says that a run-in may be needed, also after long storage. No interval is given for either.
- **T10d** is the time after which one in ten has failed dangerously. The manual gives no value for it, so ask.
- **Type:** maker's specification. **Confidence:** high; our copies in `docs/datasheets/library/` were read.
- **Affects:** STOPBOARD, [HOLDARM](../../topics/HOLDARM.md), [PARTS](../../../../independent/commercial/joint/outside/PARTS.md).

**5. Screws loosen inside robot joints, even on finished arms.**
- **Factory arm:** in 2019 Universal Robots warned that the UR10 (CB3) elbow joint can fail. It named certain programs and missing yearly joint checks as causes. The cure was a kit of plugs and a lock collar. It asks for all joints to be checked every year with a calibrated wrench, without over-tightening.
- **It also warns:** repeated protective stops that are simply reset can hide the fault.
- **Research humanoid, hip:** a hip joint had play. The screws of its strain-wave gear were loose. The team fitted stronger screws, treated the other leg too, and found an ankle motor unscrewing.
- **Research humanoid, elbows:** pivot screws on both arms had loosened under cyclic load. They were tightened and glued with medium threadlocker.
- **Brake screws:** a search summary of a forum thread says that screws fell out of a brake's coil in an arm joint, and the brake stopped working. We could not open the thread.
- **Source:** [safety notice, 24 September 2019](https://universal-robots.com/articles/ur-articles/product-alert-safety-notice-for-cb3-ur10); tickets [2200](https://github.com/robotology/icub-tech-support/issues/2200) and [2324](https://github.com/robotology/icub-tech-support/issues/2324); [forum thread, not opened](https://forum.universal-robots.com/t/loose-screws-in-joints/16234).
- **Type:** maker's notice and user reports. **Confidence:** high that it happens, none on how often. Low for the brake screws.
- **Affects:** [FIRSTJOINT](../../topics/FIRSTJOINT.md), PARTS line 18, [FALSESTOP](../../topics/FALSESTOP.md): a false stop may be a loose screw, so never reset one unseen.

**6. Arm makers look at screws and cables every 3 to 12 months.**

| Item | Hyundai cobot | Rainbow cobot | Universal Robots |
|---|---|---|---|
| Screws | 3 months, by paint mark | Paint marks set at installation. Interval unclear | Yearly, all joints. Also after a hard collision |
| Cables | 3 months | 6 months | On the plan, interval unreadable to us |
| Play | 3 months, felt by hand | – | – |
| Brake | 1 year: release switch, dust, noise | – | Not on the pages we read |
| Zero angle | – | 12 months | – |
| Whole arm | Sooner under heavy use | 6 months, by eye | Service check twice a year. Safety functions monthly |

- **Source:** [Hyundai check sheet](https://hyundai-robotics.gitbook.io/cobot-maintenance/mt-english/4-maintenance/4-1-check-sheet/1-check-sheet); [Rainbow check list](https://rainbowrobotics.github.io/rb_cobot_docs/manual/maintenance/check_list_and_period); [UR inspection plan](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-serv-man/E-series/serv-man-inspection-plan.htm) and [UR article](https://universal-robots.com/articles/ur/robot-care-maintenance/inspection-and-maintenance-plan).
- **Type:** maker's specification. **Confidence:** high for Hyundai, medium for the others, because the page tool lost some table columns.
- **Limit:** these are bolted-down arms. They do not fall or stamp. A walking robot should check sooner.
- **Affects:** no page of ours has such a plan.

**7. Universal Robots wants new glued screws whenever a joint is opened.**
- **Value:** use new pre-coated screws when possible. Otherwise clean the old ones and add Loctite 243. Clear old glue from the threads first, or the torque will be wrong. Joint screws take 0.9 to 4.0 N·m on the e-Series, by size and type.
- **Heat:** our Loctite 243 sheet gives a hot-strength curve up to 150 °C. We could not read its values from the text.
- **Source:** UR e-Series joint manual 738-379-00, sections 7.2 and 7.4 and the torque tables; copy in `docs/datasheets/library/`.
- **Type:** maker's specification. **Confidence:** high. **Affects:** FIRSTJOINT build steps.

**8. Several small open robots broke early, often through a small part. Two bench tests of about 60 hours ended without a failure.**

| Robot | Running | What failed |
|---|---|---|
| OpenRoACH, palm-sized, six legs | 24 h walk on a treadmill | Motor and pulley flange replaced at 11 h 19, 16 h 00 and 22 h 48. The body sat 16 to 27% lower afterwards |
| Open Ant, four legs | Five learning runs | One leg broke, and a screw was missing. Repaired within 10 minutes. Also: glue in a motor, worn plastic gear, a power plug |
| Berkeley Humanoid | 38 falls, hours not given | Two failures, from loose screws and glue |
| ToddlerBot, small humanoid | Up to 7 falls before a part broke | Printed parts. 21 minutes to print and 14 to fit |
| Berkeley Humanoid Lite, one printed actuator | 60 h, 0.5 kg pendulum | None. Play grew slightly |
| Michigan printed actuators, two | 57 h of replayed walking | None. Play grew ([gear study](../gears/play.md)) |

- **Source:** [OpenRoACH](https://arxiv.org/pdf/1903.00131), burn-in section; [Open Ant](https://arxiv.org/pdf/2607.18488), reliability section and figure 6; [Berkeley Humanoid](https://arxiv.org/html/2407.21781), 5.3; [ToddlerBot](https://arxiv.org/html/2502.00893), section 5; [Humanoid Lite](https://arxiv.org/html/2504.17249); [Michigan](https://arxiv.org/pdf/2202.12395), lifecycle section.
- **Type:** measured or reported by the builders. **Confidence:** high for each robot, low for ours: they are lighter and mostly plastic.
- **Affects:** [SCHEDULE](../../topics/SCHEDULE.md): plan repair time from the first day of motion.

**9. Bigger robots: hours to days in the past, better claims now.**
- **Field robots before 2005:** 6 to 20 hours between failures, depending on what counts as one. In one study 94% of failures stopped the job until repaired. Source: [thesis abstract](https://digitalcommons.usf.edu/etd/980).
- **Atlas, 2015 contest:** one team reported a mean time between failures of "hours or, at most, days". Both electric forearms rarely worked at once, so they learned to work around broken parts. Source: "What Happened at the DARPA Robotics Challenge, and Why?", hardware reliability paragraph.
- **Figure 02, car plant:** over 1,250 hours, "minimal" failures, the forearm worst. No count is given. Source: [maker's page](https://figure.ai/news/production-at-bmw).
- **Unitree G1:** its manual page lists checks before each use: remote control, battery and fan noise. That page names no joint, screw or grease check. Source: [manual page 24](https://www.manualslib.com/manual/3693046/Unitree-G1.html?page=24).
- **Type:** published counts, authors' statement, vendor claim, maker's manual. **Confidence:** medium. The first two are old.
- **Affects:** FAULTTREE already uses the first two.

**10. Gear grease: life-long for closed planetary gears, limited for strain-wave gears.**

| Gear | Grease | Source |
|---|---|---|
| Neugart PLE planetary | For life, with a stated service life of 20,000 h | PLE sheet 2026-05, gearbox table |
| Harmonic Drive HPG and HPN planetary | HPN: "lifetime lubricated". For HPG, factory grease with none needed later is unverified: a second reader did not find that section | 1019651, 12/2014, introduction to HPN; section 4.8 not confirmed |
| Harmonic Drive HFUC strain-wave | Take apart, clean and re-grease after about 8.5 × 10⁸ input turns, at 40 °C and rated load | [1019644, 12/2014](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Projektierungsanleitungen/ED_HFUC-2UH_1019644_2014_12.pdf), section 5.5.4, page 45 |
| RoboThespian, stage robot, open motor gears | Look after 6 months. Fine for 12 or more | [maker's wiki](https://wiki.engineeredarts.co.uk/RoboThespian_Maintenance) |
| FANUC CRX arm | "8 years of zero maintenance", grease included. No hours or load given | [maker's page](https://crx.fanucamerica.com/reliability) |
| REV kit gear, **ours** | Not published | [gear kit study](../gears/kit.md) |

- **By hand, if we ever use strain-wave gears:** a 100:1 joint turning at 6 rad/s has an input speed of 6 × 100 ÷ 2π × 60 = 5,730 turns a minute. 8.5 × 10⁸ turns then last 2,470 h. Load counts by its cube: 1.5 times the rated torque divides that by 3.4, to about 730 h. Heat shortens it too.
- **By hand, for scale only:** our 15:1 heavy joint at the same speed turns its input at 860 turns a minute. The same count would last 16,500 h. The rule is not meant for planetary gears.
- **Type:** maker's specification, one vendor claim. **Confidence:** high for the sheets, none for our kit gear.
- **Affects:** [GEARING](../../topics/GEARING.md), [LEGRATIO](../../topics/LEGRATIO.md).

**11. Power plugs wear out by plugging.**
- **Value:** 100 matings for the XT60W-M, in a product sheet dated 2025. An importer's manual also says 100 for the XT30U. moteus says 1,000 for genuine ones.
- **By hand:** opening each plug once a week uses 100 matings in two years. On a bench joint opened five times a day, it takes 20 days.
- **Source:** `docs/datasheets/library/amass-xt60w-m.pdf`, "Plug Life"; moteus `docs/guides/electrical-setup.md` line 54; [wiring wear study](../wiring/wear.md), finding 7.
- **Not found:** any mating count for the small JST GH, PH and ZH plugs. The sheets we hold do not give one.
- **Type:** maker's specification against vendor claim. **Confidence:** medium. The x1 carries an XT30PW-M, whose own sheet we did not read.
- **Affects:** [BENCHDAY](../../topics/BENCHDAY.md), PACKAGE.

**12. A cable-driven shoulder needed new cables every 6 to 18 months.**
- **Conditions:** RoboThespian, depending on use. Its maker also asks for a daily look for wear, loose screws and broken cables, and for finger lubricant every 3 to 6 months.
- **Source:** the maker's wiki, as above. **Type:** maker's specification. **Confidence:** medium; it is an air-driven stage robot.
- **Affects:** FINGERS, [SMOOTHFINGER](../../topics/SMOOTHFINGER.md): a cable finger needs a cable change plan. With finding 1, this is the strongest evidence against cable drives where a motor could sit in the joint.

## Evidence against our current advice

- **The choice of drive may matter less for upkeep than the wiring.** In finding 1, "cable" and "tendon" appear in 400 titles, "motor" and "board" in 206. Money for reliability may do more in wiring and screws than in either kind of drive. This does not favour a custom drive.
- **More safety parts mean more upkeep.** Each stop board adds a brake test, a reset-lead test and more plugs per joint. Nobody has priced that.
- **Many joints multiply small rates.** If each joint needs one repair in 1,000 hours, 24 joints need one every 42 hours.

## Contradictions with our pages

| File and line | It says | What the sources say |
|---|---|---|
| `studies/faulttree/params.py:19` | A connector or moving cable fails in 1% of joints per 500 h, at most likely | Finding 1 has about 10 cable titles outside the neck, in 45 joints over 3.1 years. **If** it ran 500 h a year, that is 10 ÷ 45 ÷ 3.1 = 7% per joint per 500 h, near the top of our range of 0.1 to 10%. The hours are our guess |
| `topics/SUPPLY.md:131` | Hold three extra drives of each type | Right for chip shortages. As a repair stock it leaves out cables, sensors, brakes, gears and screws |
| moteus `electrical-setup.md:54` | 1,000 insertions | Two sheets for sister plugs say 100 (finding 11) |
| `RECOMMENDATION.md:112` | "Repeat the set-up tests from time to time" | True, but it gives no interval. The table above proposes one |
| `topics/STOPBOARD.md:246` and `:355` | Test at every start, at least once a working day | Add "and within 8 hours" for a robot left on. Already noted by the brake study |

The gear pages do not contradict finding 10. They already say that the kit's maker gives no life.

## What remains unknown

- **Hours to first failure for a robot like ours.** We searched for reliability papers on ANYmal, Spot, Digit, Unitree, iCub and contest robots. Nobody publishes failures per joint-hour for bought drives with planetary gears.
- **Service intervals of Spot, ANYmal, Digit and Unitree joints.** Spot's lease terms point to a schedule in papers that we could not reach.
- **Grease type and life of our kit gear,** and whether a brake stop squeezes the grease out.
- **How fast a holding brake loses friction.** No maker gives a rate.
- **How soon M3 screws on our motor face loosen.** We found no test with small screws. By hand, 4 N·m on the 31 mm circle is 4 ÷ 0.0155 = 258 N of sideways force, shared by all screws. A 7 N·m brake makes it 452 N.
- **Whether the tickets in finding 1 fell because the robot improved** or because it was used less.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. Do the motor and gear screws stay tight?**
- *Question:* how much does each screw turn or lose in the first 50 hours?
- *Why:* findings 1, 5 and 8. The motor drives the joint only through M3 screws.
- *Method:* on the guarded first joint, paint-mark all screws. Glue half of them with threadlocker. Look after 1, 10 and 50 h of reversing load, and after ten brake stops. Measure loosening torque at the end, with power off and the arm down.
- *Expected by hand:* 50 h at one move every 2 s is 90,000 moves. If the clamping force holds 452 N sideways, nothing turns.
- *Would change our minds:* any broken mark on a glued screw. Then pins or a keyed joint must carry the torque.
- *Load:* hardware. *Priority:* high, because it adds only paint to a test already planned.

**B. What does a higher cable failure rate do to our comparison?**
- *Question:* do bought drives with a stop board still win if wiring fails seven times as often?
- *Why:* the first contradiction above.
- *Method:* rerun the fault tree with the likely value of `wire` at 0.07 instead of 0.01, and its top at 0.3.
- *Expected by hand:* 24 joints × 0.07 × 0.05 that run away = 0.084 in 500 h, against 0.012 now. A bare bought robot would go from 0.16 to roughly 0.23 runaways. This rough sum ignores checks that catch some of them. All options share the wiring, so their order should hold.
- *Would change our minds:* the order of the options changes.
- *Load:* light. *Priority:* high.

**C. How many matings do our plugs survive?**
- *Question:* when does contact resistance rise on XT30, GH and PH plugs?
- *Why:* finding 11, and no figure for the small plugs.
- *Method:* mate five pairs of each by hand up to 300 times. Measure resistance every 25 with four wires at 1 A. No motor or battery.
- *Expected by hand:* the GH sheet allows 30 mΩ new and 50 mΩ after its tests. Stop at 50.
- *Would change our minds:* no rise after 300. Then drop the 100 limit for our bench.
- *Load:* hardware, small. *Priority:* medium.

**D. Keep a repair log from the first hour**
- *Question:* what fails, and after how many joint-hours?
- *Why:* the number that nobody publishes.
- *Method:* one line per event: date, joint, joint-hours, starts, falls, part, cause, minutes to repair. The robot computer writes the counters.
- *Expected by hand:* at finding 9's 6 to 20 h between failures, 100 h gives 5 to 17 events.
- *Would change our minds:* more than half the events in one part. Redesign that part before adding joints.
- *Load:* light. *Priority:* first, since it costs nothing and cannot be made up later.

## Sources

**Read as text (our copies or saved files):**
- mayr B.8981.EN (23/11/2023): technical data, run-in, brake test, maintenance, wear. mayr B.8.1.EN (2021-11): page 19.
- Kendrion INTORQ BA 14.0168 (06/2021): page 66 and the start of brake testing.
- DGUV FBHM-005, English: the line with the test interval.
- ABB SafeMove white paper v0.7: sections 5.4 and 6.2.
- UR e-Series joint manual 738-379-00: torque tables, sections 7.2 to 7.4.
- Harmonic Drive 1019644: section 5.5.4. The grease curve itself is a picture, so only the 40 °C example was read. Harmonic Drive 1019651: section 4.8, not confirmed by a second reader.
- Neugart PLE 2026-05: gearbox table. Loctite 243 sheet. XT60W-M sheet. moteus electrical guide, line 54.
- Papers: Open Ant, OpenRoACH, Michigan printed actuators, and the 2015 contest paper: the parts on failures.
- Unitree G1 user manual, 74 pages, copy on a reseller's site: searched for maintenance, screws, grease and hours. Nothing on joint service was found.

**Read through a page tool, not word for word:**
- Tracker search pages and tickets 1673, 1721, 1792, 1871, 2200, 2324 and 2365. The ergoCub guide.
- ABB CRB 15000 manual, page 142. Pages 35, 79, 133, 185 and 198 gave no usable intervals.
- Hyundai, Rainbow and UR plans, the UR notice, UR torque page, and the RoboThespian wiki.
- Berkeley Humanoid, ToddlerBot, Humanoid Lite, Figure's page, FANUC's page, the thesis abstract, G1 manual page 24.
- An [explainer on joint life](https://humanoid.guide/humanoid-joint-actuator-lifetime-reliability/). It also says that no humanoid maker publishes a joint life. We did not use its numbers.

**Could not open:**
- UR service manuals as PDF (time-out or too large) and the UR forum thread.
- Franka manuals (missing or too large). So its brake-test rule stays unverified.
- KUKA: only third-party blogs give a 46-hour brake test interval. **Unverified, not used.**
- ABB's community page on choosing the interval, Stäubli's maintenance leaflet, and a Lisbon laboratory's iCub logbook. The logbook is worth another try: it is a dated repair log of one robot.
- A blog that gives 1,500 hours between actuator failures for one humanoid. The search summary says that it cites no data. **Not used.**
