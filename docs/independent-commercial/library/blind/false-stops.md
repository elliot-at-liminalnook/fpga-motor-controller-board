# Blind repeat: false stops and noise edges

Written 2026-12-23 from outside sources and hand arithmetic only. No project page or folder was opened. Nothing here was measured by this project.

## Answer

Nobody appears to have published a count of false safety stops per robot-hour. The values below are estimates built from the nearest published counts.

| Quantity | Best value | Likely range | Confidence |
|---|---|---|---|
| Stops seen, whole mature robot, no real hazard | 3 per 500 h | 1 to 10 per 500 h | Low: borrowed from fault logs, not false-stop logs |
| Stops seen, early prototype | 20 per 500 h | 10 to over 100 per 500 h | Low: one project's run endings and bumper counts |
| Stops accepted, whole robot | 1 per 500 h | 0.02 to 3 per 500 h | Low to medium: no robot standard found that gives a number |
| False edges on a short, unfiltered, unshielded signal wire beside a running drive | 0.1 per second | 0.003 per second to 144,000 per second | Very low: no direct measurement found |

What to take away:

- **An unfiltered stop input is not usable.** At 0.1 false edges per second, an input that latches on any edge would stop the robot about every 10 s.
- **The edge rate is not a constant of nature.** It is near zero while the noise stays below the input threshold. It jumps towards the motor switching rate once the noise crosses it.
- **So design the margin and the filter, then measure.** Do not carry 0.1 per second forward as a property of robot wiring.

Terms:

- A **false stop** is a stop with no real hazard. Process plants call it a spurious trip.
- An **edge** is a change of a logic signal from low to high or high to low.
- **PWM** is the fast on-off switching a drive uses to control motor current.

500 h = 500 x 3,600 s = 1,800,000 s.

## Findings: false stops

### 1. A mature commercial robot logged 61 faults in 1,228 uses

- **Value:** 61 recorded errors in 1,228 surgical robot cases, 2012 to 2015. The text gives 46 recoverable and 15 non-recoverable.
- **By type:** 25 arm power limit, 16 communication, 7 encoder, 4 illuminator, 3 battery, 3 switch, 2 vision, 1 software.
- **Source:** [da Vinci Si error review, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5426941).
- **Type and confidence:** measured from system logs. High for the counts. Low for the conversion below.
- **Limits:** The paper gives no operating hours. Its table total (44 and 17) disagrees with its text (46 and 15). These are logged faults, and many were real.

Hours per case come from two other hospitals' prostate surgery: a [median 149 min at the console](https://pmc.ncbi.nlm.nih.gov/articles/PMC4514485) and a [mean 234 min skin to skin](https://pmc.ncbi.nlm.nih.gov/articles/PMC4001645). The case mix differs, so this is an estimate.

- Hours: 1,228 x 2.48 h = 3,045 h, or 1,228 x 3.90 h = 4,789 h.
- All faults: 61 / 3,045 x 500 = 10.0 per 500 h, or 61 / 4,789 x 500 = 6.4 per 500 h.
- Without arm limits (mostly real collisions), lamp and vision faults: 16 + 7 + 3 + 3 + 1 = 30. That gives 4.9 or 3.1 per 500 h.
- Non-recoverable only: 15 faults, which gives 2.5 or 1.6 per 500 h.

The best value of 3 per 500 h comes mainly from this source.

### 2. An indoor service robot improved from about 18 to 2.3 run endings per 500 h

- **Value, 2014:** 36 continuous runs in 20 d 19 h + 21 d 0 h = 499 + 504 = 1,003 h. That is 17.9 run endings per 500 h.
- **Value, 2015:** 7 runs in 27 d 8 h + 35 d 3 h = 656 + 843 = 1,499 h. That is 2.3 per 500 h.
- **Source:** [STRANDS project paper, Table 1 and section 6](https://arxiv.org/pdf/1604.04384).
- **Type and confidence:** measured counts, our conversion. Medium.
- **Limits:** Runs ended for any cause, mostly software and computer faults. Hours include charging and idle time.

### 3. The same robots hit their bumper cut-off about 108 times per 500 h

- **Value:** 325 "bumper pressed" recoveries in 1,499 h. 325 / 1,499 x 500 = 108. Of these, 177 were counted as successful recoveries, or 59 per 500 h.
- **Source:** same paper, Table 2 and section 7. The bumper is a hardware cut-off.
- **Type and confidence:** measured. High for the count, low as a guide to false stops.
- **Limits:** These were mostly contacts, so they are not false stops. One contact can be counted several times. The figure shows how often people tolerated a safety cut-off when recovery was easy.

### 4. Sensitive collision detectors do far worse than this

- **Value:** in 45 minutes of contact-free motion, six detector variants gave 3 to 796 false detections.
- **Conversion:** the best is 3 / 0.75 h = 4 per hour, or 2,000 per 500 h. The worst is 1,061 per hour.
- **Effect of waiting:** requiring 15 ms of persistence cut one detector from 581 to 32 false detections, a factor of 18.
- **Source:** [MAD-CNN paper, Table 4](https://arxiv.org/html/2310.02573v1).
- **Type and confidence:** measured in a laboratory. Medium. It covers one arm and a short test, so scaling to 500 h is weak.
- **Meaning:** a joint watcher that infers trouble from torque or current needs much more care than a simple limit check.

### 5. One mobile robot trial reports zero false emergency stops in a month

- **Value:** zero, with a stop after 3 missed heartbeats (300 ms). The authors say a limit of 1 missed beat would cause false stops at every radio handover.
- **Source:** [private 5G mobile robot paper, emergency stop section](https://pages.celona.io/hubfs/Asset/Research%20Papers/Evolution_of_Industry_5.0_Using_AI-Based_AMRs_in_Industrial_Private_5G_Network.pdf).
- **Type and confidence:** measured, reported by the authors. Low, because operating hours are not given and the count covers handover events only.
- **What zero proves:** zero events in T hours still allows about 3 / T per hour at 95% confidence. For 720 h of continuous running that is 2.1 per 500 h. For 176 h of day shifts it is 8.5 per 500 h.

### 6. Accepted rates are set by the owner, not by a robot standard

- **Process plant example:** fewer than one nuisance trip in three years, 0.33 per year. 0.33 x 500 / 8,766 = 0.019 per 500 h. Source: [safety system course notes, risk assessment section](https://knowt.com/note/6bc9f77c-3970-497d-b58e-b020c0c1bee4/Safety-Instrumented-Systems---Part-B). This is a teaching example. Confidence low.
- **Vendor troubleshooting guide:** daily or weekly trips are "major". Monthly or quarterly trips are "minor". Source: [guide, section 1](https://www.unitecd.com/en/troubleshooting-nuisance-safety-system-trips-diagnostic-guide-for-industrial-control-systems/). This is one vendor's opinion. Confidence low.
- **Conversion:** at 40 h per week, 500 h is 12.5 weeks. Weekly is 12.5 per 500 h, monthly is 2.9 and quarterly is 1.0.
- **Why it matters:** Universal Robots says nuisance stops can push people to [bypass the safety function](https://universal-robots.com/blog/on-sensitivity-and-safety). It gives no rate.

The suggested target of 1 per 500 h is the quarterly figure. It is a judgement, not a rule from a standard.

Shared equally over 24 joints, 1 per 500 h leaves 1 / 24 = 0.042 per joint per 500 h. Each joint watcher would then have to average 12,000 h between false stops.

## Findings: noise on signal wires

### 7. Measured bit errors on CAN give a useful lower anchor

CAN is a two-wire differential bus, so it resists noise better than a single logic wire.

- **Value:** 3.1 x 10^-9 errors per bit on a factory line, and 2.6 x 10^-7 at 2 m from a high-frequency arc welder. The source prints these as 3.1 x 10^-7 % and 2.6 x 10^-5 %.
- **Source:** [a later paper, LSB-based covert channel section, citing its reference 41](https://arxiv.org/pdf/1912.04735). The original is Ferreira et al., 2004. It was not found online, so this is second-hand.
- **Type and confidence:** measured, reported second-hand. Medium.
- **Conversion at 1 Mbit/s, bus fully loaded:** 0.0031 errors per second on the factory line, or 5,580 per 500 h. Near the welder it is 0.26 per second, or 468,000 per 500 h.
- **Limits:** the bit rate is our choice. A bit error is one wrong sample, not one edge.

### 8. Encoder wires on hobby drives show errors from near zero to total failure

These are user reports from the ODrive forum. SPI is a short-distance clocked data link between chips.

| Reported error rate | Conditions | Source |
|---|---|---|
| Steady at about 10^-5 | Leads "several inches" long, after a ferrite ring was added to the motor cable | [thread 7134, post 3](https://discourse.odriverobotics.com/t/really-weird-problem-spi-error-rate-has-become-self-aware/7134) |
| 0.007 idle, 0.005 with the power stage switching | Unshielded wires of about 300 mm mentioned later | [post 48](https://discourse.odriverobotics.com/t/clarification-on-spi-encoders/6451/48), [post 51](https://discourse.odriverobotics.com/t/clarification-on-spi-encoders/6451/51) |
| Near 1.0 | Two encoders on one bus | [thread 5053, post 17](https://discourse.odriverobotics.com/t/as5048-high-spi-failure-rate/5053) |

- **Conversion:** the control loop runs at 168,000,000 / (2 x 3,500 x 3) = 8,000 Hz, from [main.h](https://raw.githubusercontent.com/odriverobotics/ODrive/master/Firmware/Board/v3/Inc/main.h) and [board.h](https://raw.githubusercontent.com/odriverobotics/ODrive/master/Firmware/Board/v3/Inc/board.h). At one read per loop, 10^-5 is 0.08 bad reads per second and 0.005 is 40 per second.
- **Limits:** the reported number is a [smoothed average](https://raw.githubusercontent.com/odriverobotics/ODrive/master/Firmware/MotorControl/encoder.cpp) with a time constant of about 1 s. One bad read adds 1/8,000 = 1.25 x 10^-4, which then fades. A steady 10^-5 is therefore hard to interpret.
- **Not all noise:** the 0.005 to 0.007 case did not get worse with the motor powered, and its user did not blame the motor. Missed reads also count as errors.
- **Confidence:** low.

The best value of 0.1 edges per second sits between 0.003 (factory CAN), 0.08 (this report) and 0.26 (CAN near a welder). It is a placeholder for planning.

### 9. The upper limit is set by motor switching

- **Value:** a three-phase drive at 24 kHz makes 3 phases x 2 changes x 24,000 = 144,000 switching events per second. Over 500 h that is 2.6 x 10^11 chances to disturb a wire.
- **Type and confidence:** hand calculation. High for the event count. The share that becomes false edges is unknown.
- **Seen in practice:** a user of a 16 kHz drive saw matching [noise on two Hall sensor lines](https://community.st.com/stm32-mcus-motor-control-34/evalstdrive101-hall-signal-noise-issue-causing-commutation-and-speed-loop-instability-153774). An external resistor-capacitor filter reduced it. No voltage or glitch width was given.
- **Also seen:** an encoder counted about 36,192 while the shaft turned [about a quarter turn](https://community.st.com/stm32-mcus-motor-control-34/encoder-counts-varying-when-on-pwm-168379), where about 9,048 was expected. The cause was suspected to be noise but never confirmed.
- **Maker's warning:** Texas Instruments says switching spikes can make a controller [latch wrong Hall states](https://ti.com/lit/pdf/slua182), in the Hall inputs section.

### 10. Small changes in noise margin change the rate enormously

- **Formula:** for random (Gaussian) noise, rate = R0 x exp(-V^2 / (2 s^2)). V is the threshold margin, s is the RMS noise and R0 is the rate at zero margin. Source: [detector noise paper, equation 3.4](https://arxiv.org/pdf/1305.4592).
- **Check:** a [patent on noise thresholds](https://patents.google.com/patent/US5204631) says a ratio V/s of 7.18 gives 1 false count per day at 1 MHz bandwidth. It says 10% less margin gives 107 per day.
- **For one false edge in 500 h with R0 = 10^6 per second:** V^2 / (2 s^2) = ln(1.8 x 10^12) = 28.2, so V/s = 7.5.
- **Example:** with an assumed 1.65 V margin on a 3.3 V input, noise must stay below 1.65 / 7.5 = 0.22 V RMS.
- **Type and confidence:** formula from a paper, our arithmetic. High for the shape. Low for motor noise, which arrives in repeated spikes and is not random.

### 11. Industrial stop inputs ignore pulses shorter than about 1 ms

- **Value:** a Texas Instruments safe-torque-off reference design rejects low pulses under 1 ms, at up to 500 Hz. It treats a low longer than 2 ms as a real stop.
- **Source:** [TIDUDS9, key specification table](https://www.ti.com/lit/pdf/TIDUDS9).
- **Type and confidence:** maker's specification. High for that design.
- **Reference stress:** the fast transient burst test uses [75 pulses of about 50 ns every 300 ms](https://www.ti.com/document-viewer/ja-jp/lit/html/SBAA548A/GUID-8CCB1B20-1020-4300-A1D0-617533B73CAC). That averages 250 pulses per second. It is a test level, not a rate seen in robots.

## What filtering buys

Assume each false edge starts a 1 us glitch, and the input is sampled every 1 ms. The 1 us width is an assumption.

- **Quiet wire, 0.1 glitches per second:** the chance that one sample is wrong is 0.1 x 10^-6 = 10^-7. Two wrong samples in a row have a chance of 10^-14. With 1.8 x 10^9 samples in 500 h, that gives 0.00002 false stops.
- **Wire disturbed at every switching event:** the chance is 144,000 x 10^-6 = 0.144 per sample. Two in a row would give 0.0207 x 1.8 x 10^9 = 37 million false stops. About 12 in a row are needed to get below one.
- **Warning:** the second case assumes independent samples. Noise locked to the switching clock can hit every sample, and then no sample count is enough. An analogue filter ahead of the input is needed too.

Every millisecond of filter also delays a real stop by the same amount.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**Card A: false edges on a real stop wire**

- **Question:** how many edges per second appear on a 0.3 m stop wire beside a running motor cable?
- **Why it matters:** no published measurement was found, and the estimate spans seven powers of ten.
- **Method:** hold the wire at its healthy level. Count edges with a hardware counter and record the glitch width. Test bare, twisted, shielded and filtered wires, with the drive off, idle and loaded. Use a restrained bench motor with no joint attached.
- **Expected by hand:** zero with the drive off. Between 0 and 144,000 per second for the bare wire at 24 kHz. Zero after a 1 ms filter.
- **Would change our minds:** any glitch longer than 0.5 ms, or any count after the filter.
- **Load:** hardware. **Priority:** high.

**Card B: false stops of the complete stop chain**

- **Question:** does the full robot stay below 1 false stop per 500 h?
- **Why it matters:** people bypass safety functions that stop too often.
- **Method:** log every stop with its cause, joint, time and operating hours. Count false and real stops separately.
- **Expected by hand:** zero false stops in 1,500 robot-hours supports the target at 95% confidence, because 3 / 1,500 x 500 = 1.
- **Would change our minds:** 5 or more false stops in the first 500 h. At a true rate of 1, the chance of that is about 0.4%.
- **Load:** hardware. **Priority:** medium.

Both cards probably affect `topics/ROBOTSTOP.md`. That page was not opened, so the link is a guess from its name.

## How the search was done

- About 35 web searches covered false, nuisance and spurious stops, collision detection, mobile, legged and surgical robots, light curtains, encoder noise, CAN bit errors and interrupt pins.
- None returned a false-stop count per robot-hour for a joint, arm, humanoid or mobile robot safety function.
- None returned a controlled measurement of false edges per second on a short robot wire.
- Company fleet data may exist but is not public.

**Opened but not useful for a number:**

- [CoBot long-term paper](https://publications.ri.cmu.edu/storage/publications/pub_files/2013/12/ijrr_longterm_autonomy_cobot.pdf): 182 h of running, no stop count found.
- [Spurious trip rate paper](https://www.icheme.org/media/25680/hazards-30-paper-11-ye.pdf) and [NTNU slides](https://ntnu.edu/documents/624876/1277046207/SIS+book+-+chapter+12+-+Spurious+trip+rate/ad91f310-f8b2-41f5-a923-3e9e22971f75): methods, no accepted value found.
- [German report summary on bypassed guards](https://www.dguv.de/medien/ifa/en/pra/manipulation/report_summary.pdf): no stop rate.
- [Welding equipment thesis](https://publications.lib.chalmers.se/records/fulltext/219121/219121.pdf): apart from faulty solder joints, no errors on its Ethernet or serial links.
- [CoPRE contact detection paper](https://arxiv.org/pdf/2609.27381): reports false alarms as a share of time, not a count.
- [IROS 2025 torque model paper](https://cdn.amazon.science/36/a4/2bce97714e8ea6ccc34eb3e62051/iros25-2932-fi.pdf): halves false positives, no hourly rate found.
- [Momentum observer paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7435754): six hours of observation, no false count.
- [ANYmal outdoor trial page](https://www.anybotics.com/news/long-term-outdoor-anymal-trials-ensures-reliable-autonomous-performance/): no stop count.
- [FDA robotic surgery review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4838256/): incident reports, no operating hours.
- Two more ODrive threads: [4920](https://discourse.odriverobotics.com/t/two-problems-with-as5047p/4920) and [12944](https://discourse.odriverobotics.com/t/as5048a-spi-error/12944).

**Could not be opened:** the 2004 CAN experiment, a 1994 CAN error paper, two PubMed abstracts, an Infineon forum post and a Kollmorgen manual page. No value here rests on them, except the CAN figures quoted second-hand in finding 7.

Most web pages were read through a text extraction tool. The STRANDS, CAN, 5G, detector noise and Texas Instruments PDF passages were read directly from the documents.
