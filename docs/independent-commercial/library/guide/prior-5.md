# Prior art for experiment 5: how much current do the n1 and c1 really hold?

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Answer: partly known, and known well enough to decide. Shrink the experiment.** The maker has measured these boards and published the heat tables. With our 20 A setting, a 5 V fan and 40 °C air, an n1 holding still gives about 8.4 A at an unlucky motor angle and up to about 10.7 A at a lucky one. **Much of that ceiling is our own setting, not the board.** With the shorter taper already proposed in [SECOND-1](../heat/SECOND-1.md), the same board gives about 13 A held still, by hand. Then the elbow's motor becomes the limit, not the drive.

*2026-12-23, challenged and corrected the same day. Reading and hand sums only. Nothing was run or measured by us. Loads are our estimates for an example robot.*

## The question, copied from the [queue](../QUEUE.md)

> **5. How much current do the n1 and c1 really hold?**
> - **Decides:** which joints need an x1.
> - **Method:** heat study with our limits of 60, 20 and 5 A, turning and held still.
> - **By hand:** n1 9.6 A turning and about 8 A at an unlucky angle, not 13.8. The elbow needs 9.1 to 9.9 A with 1 kg. Shoulder roll with the arm out sideways needs 18 A.
> - **Changes our mind:** the n1 holds over 12 A.
> - **Load:** light. **Repair first:** `studies/package/heat.py:18` uses the maker's 100 A limit.

## Words

- **Taper:** the temperature range where the drive lowers its own current. On the n1 and c1 it runs from 50 to 75 °C.
- **Shorter taper:** the same end point, but starting at 66.7 °C on the n1. Below 20 A it follows the maker's own line exactly.
- **Board sensor:** the one temperature sensor on the board. It sits beside switches 0 and 1 on the n1, and beside switch 0 on the c1.
- **Junction:** the hot spot inside a power switch. The firmware estimates it.
- **K/W:** degrees of warming per watt of heat.
- **Locked:** the motor holds still, so one phase can carry the peak current for ever.

## What is already known

| Part of the question | Known? | Answer | Where from |
|---|---|---|---|
| Endless current on a bench, 24 V | **Known** | n1: 9 A bare, 26 A with the strongest cooling. c1: 5 A and 14 to 15 A | Maker |
| Heat and cooling at our voltage and air | **Known, one source** | Tables of heat against voltage, switching rate and current | Maker's measurements |
| Turning, our settings, 40 °C air | **Known by sum** | n1 9.6 A, c1 5 A with a fan; 1.7 and 2.5 A bare | Maker's tables plus our arithmetic |
| Does the junction limit first when locked? | **Answered by hand: no** | About 80 °C (n1) and 69 °C (c1), against a cut that starts at 140 °C | Maker's network, our sum below |
| Locked, sensor beside or far from the hot phase | **Partly** | n1 about 8.4 to 10.7 A, by angle | Our sum below |
| n1 with the shorter taper | **By hand only** | 15.2 A turning, about 13 A locked, board near 68 °C | Our sum below |
| An independent measurement of either board | **Not found** | Nobody seems to have published one | Search described below |

### Finding 1. The maker's published ratings and its heat tables agree
- **Claim:** the tables reproduce all four published ratings at 24 V, with 25 °C air and the board at 60 °C.
- **Value:**

| | Heat allowed | Current by hand | Maker's rating |
|---|---:|---:|---:|
| n1 bare | 35 K / 11.7 K/W = 2.99 W | 9.4 A | 9 A |
| n1, strongest cooling | 35 / 3.0 = 11.7 W | 26.7 A | 26 A |
| c1 bare | 35 / 11.3 = 3.10 W | 5.5 A | 5 A |
| c1, fan | 35 / 2.55 = 13.7 W | 14.8 A | 14 A (README), 15 A (post) |

- **Heat used, in W:** n1 at 20 kHz, 1.049 + 0.103·I + 0.011·I². c1 at 30 kHz, 0.986 + 0.107·I + 0.051·I².
- **Source:** `vendor/moteus/docs/mpat.html`, classes `MoteusN1` and `MoteusC1`; `README.md`, Specifications; [ratings post](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/), which gives 24 V and the normal switching rate.
- **The 25 °C** is the calculator's default air temperature (`mpat.html:611-615`). The post itself states none.
- **Type:** maker's measurement, then our estimate.
- **Confidence:** high that they agree. This is not independent proof, since both come from one maker.
- **Affects:** `topics/PACKAGE.md`.

### Finding 2. Where the published 26 A goes
- **Claim:** about four fifths of the drop (26 to 11.6 A) comes from physical conditions. The last steps are our setting and the motor angle.

| Step, n1 at 20 kHz | Endless current |
|---|---:|
| Maker's page: 24 V, 25 °C air, strongest cooling, board at 60 °C | 26 A |
| At 37.8 V | 22.4 A |
| With the 5 V fan (4.1 K/W) | 18.1 A |
| In 40 °C air | 11.6 A |
| With our 20 A limit and the wide taper, turning | 9.6 A |
| The same, locked at an unlucky angle | about 8.4 A |
| **Instead, with the shorter taper: board at about 68 °C**, turning / locked | **15.2 / about 13 A** |

- **Source:** the same tables, 15% of the way from the 36 V to the 48 V column. The 9.6 and 15.2 A also appear in [drive heat](../followup/drive-heat-again.md), checked by its [review](../followup/drive-heat-again-REVIEW.md).
- **The fan is not tiny.** The maker's test fans were 40×20 mm units ([tool post](https://blog-575.pages.dev/2025/07/03/moteus-performance-analysis-tool)). Each n1 joint needs room and airflow for one.
- **Type:** estimate. **Confidence:** medium. The maker's table scatters: one of its terms jumps between 0.011 and 0.018.
- **Affects:** `topics/PACKAGE.md:23`, `topics/ROBOTPACK.md:181`.

### Finding 3. Holding still hurts the switches much more than the board
- **Claim:** locked, the total heat barely changes, but it gathers in one phase. By hand at 9.6 A the six switches make 3.1 W turning and 3.2 W locked.
- **Why, resistance heat:** the squares of the three currents always add to 1.5·I², turning or locked. At the peak angle one phase makes 2/3 of that heat, not 1/3. That is twice its share.
- **Why, switching heat:** one switch does all the hard switching at the full current, instead of sharing it with its partner over a turn. That is up to π = 3.1 times its share.
- **Together, on the n1:** the hottest switch makes 1.34 W locked against 0.57 W turning, so 2.4 times.
- **Consequence:** if resistance heat dominated and the hot phase shared nothing, the safe current would fall to 1/√2, or 71%. This is a guide for junction-limited drives. The n1 is limited by its board sensor, so it loses less: about 12%.
- **Outside evidence:**
  - An academic simulation of one inverter leg at 200 A, on a 50 °C heatsink, passed 150 °C at 1 Hz and stayed under 100 °C at 100 Hz. The warming at least doubled. [Stella and others, 2023](https://iris.polito.it/retrieve/handle/11583/2986103/697816), Section III, Figs. 6 and 7.
  - The same paper's hardware run at 220 A and 2 Hz also approached 150 °C (Section V, Fig. 9). Those temperatures are estimated, not sensed.
  - SEW-Eurodrive tells users of its inverters to allow for this, above all below 3 Hz. [SEW page](https://download.sew-eurodrive.com/download/html/33348626/en-EN/55360635147.html). Its curve is a picture, so we have no number from it.
  - Lenze reduces current on some servo inverters below 5 Hz, and advises sizing hoists on the current available at 0 Hz. [Lenze note](https://www.lenze.com/en-de/go/akb/200509405/1).
- **Type:** textbook arithmetic, published simulation and estimate from hardware, makers' guidance.
- **Confidence:** high on the direction. Those inverters are far larger than ours, so do not copy their numbers.
- **Affects:** `topics/THERMAL.md`.

### Finding 4. The maker has already measured and modelled the locked case
- **Claim:** the locked case is not a gap in the maker's work.
- **Value:** the losses were fitted with locked-motor pulses up to 57 A on the n1 and 20 A on the c1, at 36 V. Other voltages and rates were held back as a check.
- **The calculator has a mode for our question.** Its `max_current` analysis finds the endless phase current, "locked rotor by default". It tries 36 motor angles and then refines the worst one.
- **What it leaves out:**
  - It takes the board temperature from the *turning* heat table and one cooling figure, so it has no sensor position.
  - It stops at a chosen board temperature, 60 °C by default. It does not follow our taper.
- **Slow turning counts as locked for the junction.** The firmware averages only above 50 Hz electrical. With the be8108's 21 pole pairs and a 14:1 gear, that is 50 / 21 / 14 × 360 = 61 degrees per second at the joint.
- **Source:** `vendor/moteus/fw/moteus_hw.cc:432-535`; `fw/fet_thermal_model.h:434-441`; `docs/mpat.html:687, 1510-1535, 2848-2861, 3284-3400`, at commit `dfd74db`. Public copy: [mjbots/moteus](https://github.com/mjbots/moteus).
- **Type:** code reading of a maker's measurement. **Confidence:** high.
- **Affects:** `studies/package/heat.py`, which rebuilds part of this.

### Finding 5. One doubt about the heat table, and a check that eases it
- **Doubt:** until firmware 1.1.2 (August 2026) the n1 switched its transistors faster than intended. The maker then slowed them (`CHANGELOG.md`, 1.1.2). Slower switching makes more heat. The maker's posts about measuring these losses date from mid 2025. We could not date this n1 table, because our source copy has no history. It may describe the older, cooler behaviour.
- **Check:** the firmware's own loss model was fitted in October 2026 and uses the slower setting. The part of the heat that grows with current, at 37.8 V and 20 kHz:

| Current | Heat table | Firmware model |
|---:|---:|---:|
| 9.6 A | 2.4 W | 2.3 W |
| 15 A | 5.0 W | 4.2 W |

- **Reading:** the table is not lower than the newer model, so there is no sign that it flatters the n1.
- **Type:** code reading and our estimate. **Confidence:** medium. Both come from one maker.
- **Affects:** every n1 current in the package.

## Best hand sum for our sizes

### n1 at 9.6 A, locked: is the junction safe?

*37.8 V, 20 kHz, 40 °C air, sensor at 56.5 °C, peak in the phase farthest from the sensor.*

1. **Hottest switch (number 5):** 0.22 W resistance + 0.14 W fixed switching + 0.98 W current-related switching = **1.34 W**. The other five make 0.38, 0.53, 0.22, 0.53 and 0.22 W.
2. **Pads:** I solved the firmware's bare-board network by hand. Its copper pad rises 52.1 °C above the air and the sensor 44.1 °C. So the pad is **8 °C** above the sensor. The heat balance closes: 3.22 W in, 3.22 W out.
3. **The second network,** with a heat spreader, gives a smaller gap of 4 °C. The firmware uses the hotter one.
4. **Junction above pad:** 11.4 K/W × 1.34 W = 15 °C.
5. **Junction:** 56.5 + 8 + 15 = **about 80 °C**. The cut starts at 140 °C.

- **The first version said 26 °C for step 2 and 98 °C in all.** That could not be repeated.
- **So the board sensor limits the n1, with a wide margin.**
- **At 20 A** with a 50 °C board, the hottest switch makes about 3.4 W. The junction is then about 50 + 20 + 39 = 109 °C, still below the cut.
- **Limit of this sum:** one motor angle. The worst angle can lie between the six peaks, so allow a few degrees more.

### n1, locked: what does the sensor position cost?

I repeated this with the fan's cooling spread evenly over the six pads. That spread is a guess.

| Peak current in | Sensor against turning | Drive then holds |
|---|---:|---:|
| Phase beside the sensor | 2.6 to 2.9 °C hotter | **about 8.4 A** |
| Middle phase, one direction tried | 0.9 °C hotter | about 9.2 A |
| Phase farthest away | 1.0 to 2.3 °C cooler | about 10.1 to 10.7 A |

- In still air the first row grows to about 5 °C.
- **An idea, not tested:** one electrical turn is only 360 / 21 / 14 = 1.2 degrees at the joint. Holding a fraction of a degree to one side, or creeping slowly over 1.2 degrees, would avoid the unlucky angle.

### What would it take to reach 12 A?

- **With our wide taper,** 12 A needs a board at 55 °C or less. The board makes 1.60 + 1.28 + 2.20 = 5.08 W, so in 40 °C air it needs 15 / 5.08 = 2.95 K/W. The 5 V fan gives 4.1. It would need air at 34 °C or cooler.
- **With the shorter taper, 12 A is reached in 40 °C air.** It is a settings change.
  - Turning: 15.2 A, board at 67.7 °C.
  - Locked beside the sensor: at 13.4 A the board makes 5.8 W and averages 63.6 °C. The sensor reads about 4.4 °C more, so 68 °C. The maker's line allows 100 − 4.8 × 18 = 13.6 A there.
  - Its junction is near 105 °C, so the cut at 140 °C still does not act.
- **The price:** the board lives near 68 °C, above the 60 °C the maker's calculator plans for. Kept to a 60 °C reading, the n1 holds about 9.9 A at the unlucky angle and 11.6 A turning.
- **So the "changes our mind" result can appear in a rerun, and would mean only that the taper changed.** Our stored 13.8 A is that same maker's line, with the 100 A limit.

### c1 at 5 A, locked

*24 V, 30 kHz, 5 V fan, 40 °C air, sensor at 47.1 °C, peak in the phase farthest from the sensor.*

- **Hottest switch:** 0.68 W. The bare network puts its pad 7 °C above the sensor (41.0 against 34.1 °C above the air). Its junction is 15 °C above that, so **about 69 °C**. The first version said 84 °C.
- **Sensor margin:** the taper starts at 50 °C, only 2.9 °C away. An unlucky angle may use that up and cost a few tenths of an ampere. This was not solved.
- **Bare:** 2.5 A turning in 40 °C air. Expect somewhat less when locked beside the sensor.

## What it means for each joint

*n1, 40 °C air, 5 V fan. Loads from [drive heat](../followup/drive-heat-again.md).*

| Joint | Needs | n1 locked, our taper | n1 locked, shorter taper | Result |
|---|---:|---:|---:|---|
| Wrists, 1 kg | 1.5 to 3 A | 8.4 A or more | about 13 A or more | n1 is fine |
| Elbow, 1 kg in front, held still | 9.1 to 9.9 A | 8.4 to 10.7 A | about 13 A or more | Depends on the angle now. The shorter taper fixes the drive |
| Elbow, bad day | 12.5 to 13.4 A | 8.4 to 10.7 A | about 13 A or more | No margin even then, and the motor fails |
| Shoulder roll, arm sideways, empty | 18 A | 8.4 to 10.7 A | about 13 A, 15.2 at best | Needs an x1 |

- **The motor then decides the elbow.** Our estimate for the be8108 is 8.4 to 11.9 A for ever. The range is there because we do not know how well the windings share heat. An x1 at the elbow would not cure that.
- **Cooler air also helps.** Air at the board of about 36 °C or less covers 9.9 A at the unlucky angle, without changing the taper.

## What an experiment would still add

- **A rerun of our study:** a check of the arithmetic, both tapers side by side, and the double burst from a warm hold. It adds no evidence about real boards.
- **A bench test:** the only thing that adds real evidence. It would show board-to-board spread, the sensor's true position effect, and cooling inside a joint.

## Recommendation: **shrink**

1. **Drop the full table of voltages, coolings and bursts** for this decision.
2. **Choose the taper first.** It moves the n1 by about 5 A. That is more than anything else left in the study.
3. **Enter four cases in the maker's calculator:** n1 and c1, each with fan and bare, using `max_current`, 40 °C air and endless time.
4. **In `heat.py`, run both tapers and label them.** The stored 13.8 A is not wrong. It belongs to the maker's line.
5. **Test the elbow motor's heat before buying an x1 for the elbow.**
6. **Keep the clamped bench test** for when boards are bought.

### Card A: the maker's calculator
- **Question:** do our hand sums match the maker's own tool?
- **Why it matters:** it is the cheapest check of every drive current in the package.
- **Method:** open `docs/mpat.html` and enter the four cases. Use 37.8 V and 20 kHz for the n1, 24 V and 30 kHz for the c1. Set the air to 40 °C, because the default is 25. Leave the board limit at 60 °C. Note the junction estimate too.
- **Expected by hand:** n1 with fan 11.6 A, bare about 0.9 A. c1 bare about 3.0 A. Board temperature should be the limit in all three. The c1 with a fan reaches 10.6 A on board temperature. Its junction is then about 145 °C against a limit of 150, too close to call by hand.
- **Would change our minds:** more than 10% away in the first three, or the junction named as the limit for the n1.
- **Load:** light, a few minutes. **Priority:** high.
- **Note:** these are the maker's 60 °C figures. They are not what our tapers allow.

### Card B: one n1, clamped
- **Question:** is 4.1 K/W right in our mounting, and how much does the motor angle matter?
- **Why it matters:** every figure here rests on one maker's tables.
- **Method:** locked motor with no load that can fall, and nobody within reach. Hold 9 A for 10 minutes at three angles 120 electrical degrees apart. Log the board temperature, the junction estimate and the allowed current. Record the firmware version.
- **Expected by hand:** 37.8 V, 20 °C air, fan: 3.8 W, so near 36 °C on average, with about 3 to 5 °C between the hottest and coolest angle.
- **Would change our minds:** warming more than 20% off, or a spread over 8 °C.
- **Load:** hardware. **Priority:** high once a board is bought.

## The decision it can change

- **Not** whether shoulder roll or the wrists use an n1. Those are settled by a wide margin.
- **Only the elbow is close.** The first choice is the shorter taper, which costs nothing but board temperature. Then come cooler air, a better motor, or a rule against holding 1 kg still for long. An x1 alone leaves the motor limit in place.

## A rule for the guide

**Size a drive for a joint that holds still, in the air inside the joint, and with your own current settings, not from its headline current.**
- **Number:** the n1's 26 A becomes about 13 A at 37.8 V in 40 °C air with a 40 mm fan. With our 20 A limit and an unchanged taper width it becomes about 8.4 A.
- **Why it works:** the warming room shrinks, the voltage adds switching heat, and one phase takes the peak.
- **Second half:** on a moteus, lowering `servo.max_current_A` alone also lowers the current allowed inside the taper. Shorten `servo.temperature_margin` with it.
- **When it fails:** short moves. For the board, also a joint that keeps turning. The junction needs more than about 60 degrees per second at a 14:1 joint before turning helps it fully.
- **Strength:** strong on the direction (maker's tables, a paper and two inverter makers agree). Medium on the numbers.
- **Check in under an hour:** Card A.

## How we searched, and what is not covered

- **Searches:** eight web searches first, then four more in the challenge. They covered n1 or c1 holding current, user reports of overheating, and inverters at standstill. They found maker's pages, and no independent test of an n1 or c1 held for minutes. That is not proof that none exists.
- **No percentage found.** We looked for an inverter maker's printed derating figure at 0 Hz. SEW and Lenze give it as a curve or in words.
- **One lead checked and dropped:** a [spider-robot log](https://hackaday.io/project/202366-the-unnamed-spider-bot/log/239789-steadywin-gim6010-8-stock-controller-vs-odrive-vs-tinymovr) compares other drives at stall. It gives force, not temperature or time.
- **How the maker measured cooling:** it switched the bridge with no motor power, waited for steady heat, and divided warming by input power ([method post](https://blog-575.pages.dev/2025/06/26/measuring-thermal-parameters-empirically)). The post gives no air temperature or sample count.
- **Posts and the SEW and Lenze pages were read through a tool that summarises pages.** The paper and the source code were read directly.
- **The firmware network is made pessimistic on purpose**, by 10% or more. Our junction figures should lean high.
- **Not covered:** closed housings, board-to-board spread, bursts from a warm hold, and the gate driver chip's own temperature.

## Changed after challenge

1. **The headline was too gloomy.** It said no honest rerun could pass 12 A. With the shorter taper the n1 gives about 13 A locked and 15.2 A turning in the same air.
2. **The junction sums were wrong.** The n1's hottest pad is 8 °C above the sensor, not 26, and its junction about 80 °C, not 98. The c1's is about 69 °C, not 84.
3. **Removed the warning about holds near 17 A or more.** It rested on the wrong pad figure. At 20 A the junction is about 109 °C.
4. **Filled in the lucky angles:** up to about 10.7 A. The unlucky one is now 8.4 A. The first version gave 8.2 to 8.6 A, so that part held.
5. **The elbow's advice changed.** Fix the taper, then look at the motor. An x1 does not remove the motor's limit.
6. **Added:** the step-by-step fall from 26 A, the gate-drive doubt, the 61 degrees per second threshold, and Lenze as a second inverter maker.
7. **The 25 °C air is now sourced** to the calculator's default.
8. **Card A:** the c1 with a fan is too close to call, not junction-limited near 8 A.
9. **Upheld after redoing the sums:** all four published ratings, 9.6 A turning, 5.08 W at 12 A, 11.6 A at 60 °C, and the recommendation to shrink.
