# What open humanoids and legged robots really cost: money, hours and breakage

> **Superseded in part.** Read [REPORT.md](REPORT.md) first. Withdrawn here: the Robot of Theseus as "very close to our joint" or "the same drives" (finding 5), and the scaled allowance for frame, battery and computer (finding 6).

**The published price is a parts list for a robot that already works.** It leaves out development, spares, tools and your hours. The one team that published both figures spent up to three times its parts cost to get its first legs. We found no open robot with a full account of money, hours and breakage.

**Three things matter for our plan:**

1. **Our hours per joint may be too low if you build the gearbox yourself.** We allow 7 hours a joint. The maker of moteus, our chosen drive, needed 2 or 3 person-days for each early hand-built actuator. At that rate, 24 joints take about 310 hours more than we planned, or five months at 15 hours a week.
2. **The frame, battery and computer need a number.** Our $31,000 leaves them out. On three open robots they came to $800 to $3,100, or 15 to 31% of the parts bill.
3. **A robot with 12 moteus joints was built for under $4,000 in parts.** It has the same drives and the same 7.5:1 and 15:1 gear ratios that we discuss. Our joints cost at least twice as much each. We should be able to say what the extra money buys.

**What breaks is mostly cables, frames, feet, belts and loose screws.** Printed gears break in some designs and not in others.

Written 2026-12-23, 17:31 to 17:40 Eastern, reading only. Our own figures are **estimates**; nothing of ours was built. Most web pages were read through a summarising tool, so check a quote at the source before reusing it. Neighbouring pages: [robots and their stops](../open/robots.md), [gear play and wear](../gears/play.md), [prices](prices.md), [cheaper choices](cheaper.md).

## Words

- **Parts cost:** what the parts for one finished robot cost. No labour, failed versions or tools.
- **Development cost:** everything spent until the first one worked.
- **Person-day:** one person working one day. We count it as 8 hours; the sources do not say.
- **Actuator:** motor, gear and often the drive, in one unit.
- **Tendon:** a steel cable that pulls a joint. Our plan has none.

## The comparison

"Per motor" is the total divided by the motors, by hand. The robots differ greatly in size and strength, so compare orders of size only.

| Robot | Published parts cost | Motors | Per motor | Build time, as claimed | What broke or was redesigned |
|---|---:|---:|---:|---|---|
| Berkeley Humanoid Lite | $4,312 | 22 | $196 | Parts printed within a week, assembly about 3 days. A novice: about a week | No actuator broken, says the team |
| ToddlerBot | under $6,000 | 30 | under $200 | A student: 3 days with printing. Five outside groups: about a week on average | Up to 7 falls before breaking |
| TOPS, four legs | $3,300 | 12 | $275 | 4 months, one builder, design included | Belts skip, tube screws tore out, feet slipped |
| Robot of Theseus, four legs, **moteus** | under $4,000 | 12 | under $333 | Not given | Not given |
| Stanford Doggo, four legs | under $3,000 | 8 | under $375 | Not given | Only belt tension needed adjusting |
| AGILOped | $6,380 | 10 | $638 | Not given | Not given |
| Stoch 3, four legs | under $8,000 | 12 | under $667 | Not given | Foot wears quickly. Wires can come off, drivers can overheat |
| Asimov 1 kit | $20,000 | 25 | $800 | 20 hours (shop) or 50 to 100 hours (press report) | Knee plate redesigned several times |
| Berkeley Humanoid, no arms | $9,955 | 12 | $830 | Not given | 38 falls, two failures from loose screws and glue |
| **Ours, joint parts only (estimate)** | about $19,000 | 24 | $792 | 378 hours for the last step, from 24 sets of parts to 24 checked joints | Not built |
| **Ours, whole route (estimate)** | about $31,000 | 24 | $1,292 | 2,500 hours, learning and stop boards included | Not built |

**No row includes a joint brake, as far as we found.** Ours includes brakes, a second angle sensor and stop boards.

## What it would change in our design

1. **Decide now: buy finished gearboxes, or time one build first.** Record the hours for the first real joint. If it takes more than 16 hours, our high case, redo the schedule before buying 24 sets.
2. **Insist that every joint comes apart again.** The first mjbots actuator could not be opened after assembly. Its first body was one printed piece that was nearly impossible to change.
3. **Add a line for frame, battery and computer: $3,000 to $8,500 until designed.** The sum is in [finding 6](#6-frame-battery-and-computer-were-15-to-31-of-three-parts-bills).
4. **Add a line for failed versions of the frame, feet and leg parts.** The mjbots lower leg took about six versions. Our repeat allowance is mainly for circuit boards.
5. **Stock cables, connectors, feet and one complete joint, not only drives.** We carry 10% spares, about 2.4 joints' worth of money. That looks fair for a first year, but nobody has published data to test it.
6. **Keep a fault log from the first powered hour.** One iCub laboratory did for nine years. It is the best record we found, yet it has no running hours.

None of this favours a custom drive. No source here blames cost or delay on buying an open drive.

## Findings

### 1. Early hand-built actuators took 2 or 3 person-days each

- **Claim:** the maker of moteus spent far longer on each actuator than we allow, although he had designed it himself.
- **Value:** "2 or 3 man-days" of manufacturing for each first-version actuator, about 16 to 24 hours. This covers making parts as well as assembly. His target for the next version was one to two hours.
- **Ours:** 7 hours a joint (3 to 16) to "fit, wire, calibrate and check" from a bare motor, plus 150 hours for the whole robot, times 1.4 for a beginner. The beginner factor is not applied to the 7 hours.
- **By hand:** ours is 24 × 7 h + 150 h × 1.4 = 168 + 210 = 378 h. At 20 h a joint, 24 × 20 = 480 h instead of 168 h. The difference is 312 h, and 312 / 15 = 21 weeks.
- **Source:** [moteus servo mk2, 2019-11-15](https://blog-575.pages.dev/2019/11/15/moteus-servo-mk2/) (a mirror of the maker's blog; the address we tried on the maker's site did not answer) and [his comment, 2019-11-07](https://hackaday.io/project/167845/discussion-139393). One person, so one source. Ours: `studies/schedule/params.csv` lines 3, 42 and 44, and `model.py` line 187.
- **Evidence type:** builder's own report. Ours is an estimate.
- **Confidence:** high that he said it. Medium that it applies: he machined and printed parts, and we may buy a gear kit.
- **Affects:** [SCHEDULE.md](../../topics/SCHEDULE.md), [RECOMMENDATION.md](../../RECOMMENDATION.md).

### 2. Development cost up to three times the parts

- **Claim:** the Asimov team published both figures for its first pair of legs.
- **Value:** just over $10,000 in parts, of which about $8,500 was actuators and joint parts. Total spending over about 100 days was under $30,000, including a hangar, tools and replacement parts. So the ratio is at most about 3.
- **Source:** [100 days](https://asimov.inc/blog/humanoid-legs-100-days).
- **Evidence type:** vendor claim. The page does not mention wages or hours.
- **Confidence:** medium. One company, one project, rounded figures.
- **Compare:** ours is $31,000 / $19,000 = 1.6. That includes practice, stop boards and some repeats. **Do not multiply our total by three from one example.** It does say that 1.6 is not generous.
- **Affects:** [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), RECOMMENDATION.md.

### 3. Build times shrink on the seller's page

- **Claim:** one robot has several published build times, and people outside the team take longer than its fastest builder.
- **Value:** Asimov's order page says 20 hours. A news report of the company's own estimate says 50 to 100 hours, and only to a safe first power-on, not to walking. It adds that builders underestimate electrical debugging.
- **Value:** ToddlerBot took a student without hardware experience 3 days. Five outside groups averaged about a week, roughly twice as long.
- **Sources:** [order page](https://asimov.inc/order), [news report](https://www.humanoidsdaily.com/news/beyond-the-kit-asimov-details-the-100-hour-path-to-a-walking-humanoid), [ToddlerBot v4, section 5](https://arxiv.org/html/2502.00893v4).
- **Evidence type:** vendor claim, press report, authors' report.
- **Confidence:** high that the figures conflict. Low for any one of them.
- **Evidence against our estimate:** with finished actuators, our model gives 24 × 4 + 210 = 306 h. That is 3 to 15 times Asimov's claims. A documented kit may be much quicker than we assume.
- **Affects:** SCHEDULE.md.

### 4. Whether gears break depends on the design and the load

| Case | Result | Type |
|---|---|---|
| [DogBot](https://hackaday.io/project/26031/log/171708-fusion-360-cad-now-available), printed planet gears, 20 kg robot | They "do break fairly easily". The builder advises machined aluminium. Bearings also loosen | Builder's report |
| [RR1 arm](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023), printed shoulder gearbox | Beyond repair after two days at a fair. A planet gear's axle moved out | Builder's report |
| [Unitree G1](https://forum.mybotshop.de/t/unitree-g1-edu-g1s-hardware-malfunctioning-mostly-on-arms/1323), closed robot | A user suspects a broken wrist gear. Sending it back would miss a deadline weeks away | User report, not confirmed |
| [Berkeley Humanoid Lite](https://engineering.berkeley.edu/news/2025/11/building-bots-on-a-budget/), printed cycloidal gears | No actuator broken on any test robot | Team's claim |
| [Mini Cheetah](https://spectrum.ieee.org/automaton/robotics/robotics-hardware/mit-mini-cheetah-accelerate-research), planetary gears in its motors | No mechanical part changed in 12 months | Laboratory's claim |
| [Berkeley Humanoid](https://arxiv.org/html/2407.21781), planetary | 38 falls in testing. Two failures, from loose screws and glue | Authors' report |

- **Claim:** planetary gears can survive a year in a walking robot. Printed ones near their limit do not.
- **Confidence:** medium. Few cases, and nobody gives torque and hours together.
- **What it means for us:** the evidence does not call for a stock of spare gears. It calls for a load margin and for locking the screws.
- **Affects:** [GEARING.md](../../topics/GEARING.md), [gear play](../gears/play.md).

### 5. A robot very close to our joint exists, for under $333 a joint

- **Claim:** the Robot of Theseus uses 12 moteus r4.5 or r4.8 drives with 7.5:1 or 15:1 planetary gears.
- **Value:** under $4,000 in parts, 10 kg, about 30 V supply. $4,000 / 12 = $333 a joint, frame and computers included. Ours is $792 a joint without them, 2.4 times as much.
- **Source:** [arXiv 2505.12649](https://arxiv.org/html/2505.12649v1), abstract and sections 2 to 2.5.
- **Evidence type:** authors' statement. No parts table in the paper.
- **Confidence:** high for the drives and ratios. Medium for the cost.
- **Limits:** the paper gives no torque rating, build time or failures, and we saw no brakes in it. Our heavy joints must hold 17.3 N·m. So it does not prove our joints are overpriced.
- **Affects:** RECOMMENDATION.md, [ROBOTS.md](../../topics/ROBOTS.md), which cites this robot only for force accuracy.

### 6. Frame, battery and computer were 15 to 31% of three parts bills

Total minus actuators, by hand:

| Robot | Total | Actuators | The rest | Share |
|---|---:|---:|---:|---:|
| AGILOped, [Table II](https://arxiv.org/html/2509.09364v1) | $6,380 | $5,450 | $930 | 15% |
| Berkeley Humanoid Lite, [Table III](https://arxiv.org/html/2504.17249v1) | $4,312 | $3,512 | $800 | 19% |
| Berkeley Humanoid, [Table 3](https://arxiv.org/html/2407.21781) | $9,955 | $6,894 | $3,061 | 31% |

- **For us:** if $19,000 were the joint share, the rest would be 19,000 × 0.146 / 0.854 = $3,200 up to 19,000 × 0.307 / 0.693 = $8,400.
- **Conditions:** US prices. AGILOped leaves out an optional computer of $200 to $2,000. At its China prices Berkeley Humanoid Lite gives $3,236 − $2,693 = $543.
- **Evidence type:** authors' parts tables. The step to our robot is an estimate.
- **Confidence:** high for the tables, low for our robot. Ours is heavier, and its joint cost includes brakes and sensors that theirs lack. In plain dollars, theirs was $800 to $3,061.
- **Stoch 3 does not fit the table.** It gives about $4,500 for motors and $3,500 for electronics and made parts together ([paper](https://arxiv.org/pdf/2503.14255v2), discussion of cost).
- **Affects:** RECOMMENDATION.md line 62, SCHEDULE.md line 29.

### 7. The parts around the joints get rebuilt most

- **mjbots body:** near failing after "only a few hours of walking around", then it cracked through at one corner after a hard landing. [Design, 2019-10-25](https://blog-575.pages.dev/2019/10/25/quad-a0-chassis-v2-design/), [assembly, 2019-11-06](https://blog-575.pages.dev/2019/11/06/quad-a0-chassis-v2-final-assembly/).
- **mjbots lower leg and foot:** about six versions, each of which failed in some way. [Update, 2020-11-09](https://hackaday.io/project/167845/log/185938-november-2020-update).
- **mjbots machined parts:** five housings scrapped while making one lighter actuator. [Gearbox posts, 2020-01-20](https://blog-575.pages.dev/tags/gearbox).
- **TOPS:** screws tore out of carbon tubes, printed feet slipped and knee belts skipped. [Build log](https://hackaday.io/project/192122-tops/log/223929-full-robot-build).
- **Upkie:** bending hip and knee joints and loose leg screws led to a full second version. Printing alone takes 60 hours or more. [Project page](https://hackaday.io/project/185729-upkie-wheeled-biped-robots).
- **Evidence type:** builders' reports. **Confidence:** high that it happened, medium that it is typical.
- **Affects:** SCHEDULE.md, which leaves the frame out.

### 8. Self-made gearboxes can cost months, and some builders gave up

- **One builder** spent about 6 months on planetary and cycloidal gearboxes for a four-legged robot and used none of them. None gave torque, speed and easy back-driving together. He did not call it wasted time. [ZUES](https://hackaday.io/project/181045).
- **A university team** dropped its printed actuators for bought ones because of play and cost. Nine bought motors then stuck at random positions, and it started a warranty claim. [Team page](https://yanglab.bbe.umn.edu/brushless-robot-dog-updates).
- **Evidence type:** builders' reports. **Confidence:** medium.
- **What it means:** buying moves the risk; it does not remove it. Test one bought gear before ordering 24.
- **Affects:** the printed gearbox branch in OPEN-HARDWARE.md (100 hours, 40 to 250). Six months of part-time work could exceed its high end.

### 9. The best breakage record shows about five faults a year

- **Claim:** a laboratory in Lisbon kept a public diary of its iCub, an open humanoid with 53 motors.
- **Value:** we count about 45 separate faults from 2009-09 to 2018-12: 45 / 9.2 years = about 5 a year. By kind: about 9 broken tendons, 9 cable or wire faults and 5 circuit boards. Many entries say only "broken".
- **Downtime:** arms or forearms sent to the maker were away for 3 to 10 weeks. In 2011 one entry noted that a single spare gearbox was left.
- **Source:** [iCub logbook](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook).
- **Evidence type:** user's maintenance log. **Confidence:** medium. We read it twice through the tool. The second pass counted 73 dated entries, because it included repair dates.
- **Limits:** no running hours and no costs. The robot is light and driven partly by tendons, so the tendon count does not carry over. The cable count might.
- **Affects:** the spares list, [robots.md](../open/robots.md).

### 10. An expensive robot can fail far more often

- **Claim:** a team with a professional Atlas robot reported a mean time between failures of "hours or, at most, days".
- **Value:** the team could not repair it, so it often ran with parts not working. Both electric forearms rarely worked at the same time.
- **Source:** [Atkeson and others, 2015](http://chenggang-liu.com/publications/jfr-what.pdf), passage on hardware failure.
- **Evidence type:** authors' report. **Confidence:** high for that robot, low for ours.
- **What it means:** being able to repair it yourself has real value. That supports open parts.
- **Affects:** RECOMMENDATION.md, the case for open hardware.

### 11. Quick repair is possible if you design for it

- **Value:** ToddlerBot's broken part took 21 minutes to print and 14 minutes to fit and recalibrate.
- **Source:** [ToddlerBot v4, section 5](https://arxiv.org/html/2502.00893v4). **Type:** authors' measurement, one repair. **Confidence:** medium.
- **Affects:** our joint design. A useful target: swap one joint in under an hour.

### 12. Published parts counts are rare, and small parts add up

- **Value:** Upkie lists 112 screws, 108 threaded inserts and 35 connectors for 6 motors, bought actuators not opened. By hand, 35 / 6 × 24 = 140 connectors on a 24-joint robot.
- **Value:** different metal frame parts, mirrored ones not counted: 18 on MEVITA, 24 on Duke Humanoid and 10 on MEVIUS.
- **Sources:** [Upkie list](https://upkie.github.io/upkie/bill-of-materials.html), [MEVITA, Table I](https://arxiv.org/html/2508.17684), [MEVIUS, II-B](https://arxiv.org/html/2409.14721).
- **Evidence type:** makers' lists. The step to 24 joints is an estimate. **Confidence:** medium, low for the step.
- **Affects:** wiring hours in SCHEDULE.md.

### 13. A selling price can be far below the building cost

- **Value:** K-Scale sold its K-Bot at $8,999. One article says about 10 prototypes cost over $100,000 each. The company closed in November 2025.
- **Sources:** [price](https://www.humanoidsdaily.com/news/watch-k-scale-labs-ceo-explains-shutdown-i-bet-the-farm-on-the-k-bot-launch), [prototype cost](https://eu.36kr.com/en/p/3558501366315912).
- **Evidence type:** press reports. **Confidence:** low. The article names no source for the prototype figure.
- **Affects:** nothing directly. Do not use $8,999 as a cost.

## Contradictions with our pages

Line numbers were read at 17:37 Eastern. Other sessions are editing some of these files.

| File and line | It says | The source says |
|---|---|---|
| `studies/schedule/params.csv` line 42, used for the 24-joint times in `topics/SCHEDULE.md` | 24 joints at a likely 7 h each | 16 to 24 h for each early mjbots actuator, parts made by hand. Our high case is 16 |
| `studies/schedule/model.py` line 187 | A beginner factor on the shared wiring hours, none on the 24 joints | ToddlerBot's outside groups took about twice as long as its student builder. Either apply the factor or say why not |
| `RECOMMENDATION.md` line 62 | Battery, computer and frame "are extra", with no amount | $800 to $3,061 on three robots, 15 to 31% of parts |
| `library/open/robots.md` line 67 | Berkeley Humanoid's motors "not counted" | The paper's table lists 12, so $830 a motor |
| `library/open/robots.md` lines 43 and 254 | No open robot found that publishes faults with running hours | Still true for hours. But the iCub logbook does publish nine years of faults |
| `library/open/robots.md` line 70 | Our parts cost is close to the Asimov kit | True, but the kit also includes structure, battery and computers. Ours does not |

The task named a page `BUY-OR-BUILD.md`. We did not find it in this folder.

## What remains unknown

- **A full account of any open robot:** money, hours, failed parts and spares together. We ran 24 web searches on this whole topic, using robot names with words such as "spares", "broken gear", "hours" and "total cost".
- **Running hours with a fault count.** We found none for a legged robot or humanoid.
- **What builders spend on spares.** Nobody gave a figure.
- **Labour in any total.** None of the parts totals here says that it includes wages.
- **How long a moteus joint with a bought 15:1 gear, a brake and a second sensor takes.** No published build matches it.
- **Solo12's cost.** A search result showed about €6,300 plus tax, without the motion sensor and tools. The forum did not open, so treat it as unverified.
- **The Katz actuator thesis** refused access, so Mini Cheetah's parts cost is not given here.
- **Bias.** People publish robots that worked. Real costs and breakage are probably higher than this page shows.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. Time the first real joint**
- *Question:* how many hours does one joint take, by step?
- *Why:* 24 joints multiply any error.
- *Method:* log start and stop for making parts, gear, brake, sensors, wiring, calibration and checks. Take the joint apart and rebuild it once.
- *Expected by hand:* 7 h by our estimate, 16 to 24 h by the mjbots report. A rebuild should take under a third of the first build (our guess).
- *Would change our minds:* over 16 h for the second build. Then buy finished gearboxes, or price closed actuators again.
- *Load:* hardware. *Priority:* high. It costs nothing beyond the joint already planned.

**B. Put mechanical repeats and joint hours into the schedule model**
- *Question:* how far do the 43 months and $31,000 move?
- *Why:* the model leaves out the frame, and its repeats are mainly circuit boards.
- *Method:* set joint hours to 7, 12 and 20. Add two to six versions of leg and foot parts, and $3,200 to $8,400 for frame, battery and computer.
- *Expected by hand:* 20 h a joint adds 312 h, or 4.8 months. The money rises to $34,000 to $39,000 before repeats.
- *Would change our minds:* a different order between the bought routes. Both moteus and custom routes use the same joint hours, so their order should not change.
- *Load:* light. *Priority:* high.

**C. Explain the price gap to the Robot of Theseus**
- *Question:* what do our extra dollars per joint buy?
- *Why:* a very similar drive and gear cost under $333 a joint.
- *Method:* read its public parts list. Compare motor, gear, drive, brake, second sensor and wiring line by line.
- *Expected by hand:* a gap of 792 − 333 = $459 or more. We expect stronger motors, brakes and sensors to explain most of it.
- *Would change our minds:* more than $150 a joint that no requirement explains.
- *Load:* light, reading only. *Priority:* medium.

**D. Keep a public fault log**
- *Question:* how many faults per powered hour, and of what kind?
- *Why:* no open robot has published this.
- *Method:* one line a session: hours, falls, fault, part, repair minutes, money.
- *Expected by hand:* at the iCub's 5 faults a year, about one every 10 weeks. Per hour: unknown.
- *Would change our minds:* gears or drives causing more faults than cables and frame. Then change the spares list.
- *Load:* hardware. *Priority:* medium.

## Sources opened

**Read as full text and searched for cost and failure words**

| Source | What we read |
|---|---|
| [Stanford Doggo](https://arxiv.org/pdf/1905.04254) | Cost estimate, reliability passage |
| [Stoch 3](https://arxiv.org/pdf/2503.14255v2) | Cost split, field problems, foot wear |
| [Atkeson and others, 2015](http://chenggang-liu.com/publications/jfr-what.pdf) | Hardware failure passage |
| [igus Humanoid](https://arxiv.org/pdf/1810.00948) | No cost, hours or failures found |

**Read through a summarising tool**

| Source | What we read |
|---|---|
| Berkeley Humanoid Lite: [paper](https://arxiv.org/html/2504.17249v1), [news](https://engineering.berkeley.edu/news/2025/11/building-bots-on-a-budget/), [actuator guide](https://berkeley-humanoid-lite.gitbook.io/docs/getting-started-with-hardware/building-the-actuator) | Cost tables, build time, wear test. The guide gives no times |
| [Berkeley Humanoid](https://arxiv.org/html/2407.21781) | Cost table, falls. We corrected the tool's actuator subtotal by hand |
| [ToddlerBot v4](https://arxiv.org/html/2502.00893v4) and the unnumbered version | Cost, copies built, falls, repair |
| [AGILOped](https://arxiv.org/html/2509.09364v1), [MEVIUS](https://arxiv.org/html/2409.14721), [MEVITA](https://arxiv.org/html/2508.17684), [Robot of Theseus](https://arxiv.org/html/2505.12649v1) | Cost and parts. MEVIUS and MEVITA give no total |
| [LeRobot Humanoid](https://huggingface.co/blog/VirgileBatto/lerobot-humanoid) | About $2,500 in parts. No hours or failures |
| mjbots: [project page](https://hackaday.io/project/167845-mjbots-quad), the comment and posts linked above, [one year in](https://blog-575.pages.dev/2019/09/30/quadruped-robots-one-year-in/) | Labour, body, leg and actuator versions |
| DogBot, TOPS, ZUES, RR1, Upkie, Minnesota team, G1 forum post | Linked in the findings |
| [Performance Quadruped](https://hackaday.io/project/171132-my-journey-of-building-a-performance-quadruped) | Budget under $1,000. No walking brushless robot by the last log we saw |
| [RoboDog leg log](https://hackaday.io/project/204567-robodog/log/245021-leg-day) | Hobby servos; several leg versions. Too small to compare |
| Asimov: [100 days](https://asimov.inc/blog/humanoid-legs-100-days), [order page](https://asimov.inc/order), [manual start page](https://docs.asimov.inc/asimov/1) | Costs and hours. The parts list needs an email address, so we did not open it |
| [Article on 100 hours](https://dev.to/pomeloid/after-100-hours-what-open-source-humanoid-hardware-lets-tinkerers-actually-experiment-with-4ce0) | Not first-hand. Not used |
| [iCub logbook](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook) | All entries, twice |
| [Hackaday on Berkeley Humanoid Lite](https://hackaday.com/2026/08/30/lower-cost-humanoid-robot-leverages-diy-actuators/), [humanoid.guide on joint life](https://humanoid.guide/humanoid-joint-actuator-lifetime-reliability/) | No first-hand breakage data |

The iCub's motor count comes from a search result only.

**Could not open:** the Solo12 cost thread and a second thread on its forum, the Solo12 page on Mintlify, the Katz thesis at MIT, The Robot Report's article on K-Scale, a WPI humanoid report (too large), the FOSDEM talk on Upkie, and four posts on mjbots.com (read on the mirror instead).
