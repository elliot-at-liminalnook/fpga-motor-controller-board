# moteus in the field: what users report, and what the maker admits

**Answer.** Public reports show that moteus boards do die, but they do not show how often. We found three user projects that say they lost a moteus. One blames braking energy sent into a supply that cannot take it, one "most likely" a missing current limit, and one gives no cause. The maker names the same first cause and adds three more: poor solder joints or loose connectors, plugging in live, and (n1 only) sunlight on a chip.

**The most useful source is one robot arm's set-up log.** On six moteus r4.11 joints it records a supply shut down by braking, a magnet that was never glued, a magnet glued in the wrong place, and a loose motor wire. A custom drive would face all four too: they come from assembly, wiring and the supply, helped in the first case by a delivered voltage limit too high for a 24 V supply.

**This does not overturn "buy moteus".** It does say our plan needs a start-up check of magnet and wiring, a braking plan for the bench supply, and an opaque cover over every n1.

Written 2026-12-23. We measured nothing. "User" and "maker" are kept apart below.

**Superseded in part.** [REPORT.md](REPORT.md) is the corrected version.

*Terms.* **Regen** is energy a braking motor sends back to the supply. **Flux braking** is the drive burning that energy as heat in the motor winding. **Over-voltage protection (OVP)** is a power supply switching itself off when its output is pushed too high.

## What it would change in our design

1. **Fix the reason given for `servo.max_regen_power_W` in PACKAGE.** The page says a limit takes braking torque away. The pinned code says it does not (finding 9). Leaving it off may still be right on a battery, but not for that reason.
2. **Plan the bench supply, not only the clamp.** (A clamp is a resistor switched across the supply.) A 24 V supply can shut off near 28 to 32 V, before our clamp acts at 40.8 V (findings 1 and 8).
3. **Put an opaque cover over every moteus n1.** The maker says sunlight makes its regulator fail (finding 7). We found no mention of this in our pages. The x1 is not affected.
4. **Add three checks before a joint first moves:** turn the shaft by hand and compare the angle, compare winding resistance with that motor's own history, and compare the calibration table with a healthy joint's (findings 2 to 4).
5. **Compare every drive's saved settings with a written list at each start.** One user found a different wrong setting on each controller (finding 5).
6. **Give power and motor leads strain relief, and inspect the solder.** The maker blames these for destroyed boards, and its warranty excludes them (findings 11 and 14).

## User reports

These are unconfirmed unless stated. One report shows that something can happen, not how often.

| Project | What was lost or went wrong | Cause given by the user | Confidence |
|---|---|---|---|
| CineWave camera arm, version 1 | One moteus "blew" | Regen into a supply that cannot absorb it | Medium: same owner, but the post-mortem was not found |
| Viator rover | One controller "most likely fried" | No current limit was set | Low: the team is guessing |
| GardenBot steering | The dev-kit moteus was fried "accidentally" | None given | Low on cause |
| Antenna gimbal | Mounts broken, a circuit board torn, "a few passives" smoked | More motor force than expected | Low: it does not say the parts were on the moteus |

### 1. Braking shut down a whole robot's supply

- **Claim:** slowing a bare motor tripped the supply for all six joints.
- **Value:** 24 V bus, MEAN WELL RSP-1500-24 supply, moteus r4.11. As delivered, flux braking starts at 43 V, above the point where the supply trips. The user set `servo.max_voltage` to 30, so flux braking starts at 27 V. The bus then stayed between 24.08 and 24.41 V. Recovery needed mains unplugged for about a minute.
- **Check:** the pinned code agrees: 46 V default minus a 3 V margin is 43 V (`fw/bldc_servo_structs.h:518-526, 656-660`). The supply's data sheet gives its OVP as 27.6 to 32.4 V, with power cycled to recover.
- **Why it hides:** the log says a stiff gearbox masks the problem, which "only appeared once the motor was bare".
- **Source:** [commissioning log](https://raw.githubusercontent.com/rioharper/CineWave/j3-commissioning-and-travel/docs/motor-commissioning.md), section 2, August 2026; [supply data sheet](https://www.meanwell.com/Upload/PDF/RSP-1500/RSP-1500-SPEC.PDF), protection table.
- **Evidence:** user report with measurements. **Confidence:** high that it happened, since code and data sheet fit.
- **Affects:** topics/BENCHDAY.md, MEASURE.md, topics/PACKAGE.md.

The same owner later wrote that version 1 "blew a moteus" this way ([issue 83](https://github.com/rioharper/armature/issues/83), [issue 113](https://github.com/rioharper/armature/issues/113), October 2026). No voltage is given. The part of the log we read reports a supply trip, not a dead board, so these may be two separate events.

### 2. A magnet that was never glued

- **Claim:** a sensor magnet held only by its own pull slipped on the shaft.
- **Value:** a full hand turn registered as 0.18°. Between two calibrations the table moved by 2.1514 rad electrical. By hand: 2.1514 ÷ 7 pole pairs = 0.307 rad = 17.6° of shaft angle. **The true slip is unknown:** any whole step of 51.4° more or less gives the same table.
- **What that does to torque, by hand:** 2.1514 rad is 123°. cos(123°) = −0.55, so the motor pushes backwards at about half strength. The log says the rotor jumped against the command.
- **Missed by:** the drive's own calibration score, which passed.
- **Source:** same log, section 8, joint 1. **Evidence:** user measurement. **Confidence:** medium, one joint.
- **Affects:** topics/RECOVER.md, topics/GUARDPACK.md.

### 3. A magnet glued firmly in the wrong place

- **Claim:** a rigid but badly placed magnet passes both the hand-turn test and a slip test.
- **Value:** about 11.7° of shaft error, against 0.47 to 1.23° on healthy joints. The joint's error was 135 arc-minutes against a 30 budget, and 3.88 after re-gluing.
- **Found by:** comparing the calibration table's ripple with the other joints.
- **Source:** same log, joint 4. **Evidence:** user measurement. **Confidence:** medium, one joint.
- **Affects:** COMMISSIONING.md, library/angle/.

### 4. A loose motor wire looked like an encoder fault

- **Claim:** the error message blamed the encoder, but a motor lead was loose.
- **Value:** winding resistance read 54.3 to 54.7 mΩ against a normal 51.27 ± 0.43 mΩ. By hand: 54.5 ÷ 51.27 = 1.063, **6 to 7% high**.
- **Side effect:** each failed calibration wrote to memory. After three, the pole count was wrong and the angle table was zero.
- **Source:** same log, joint 5. **Evidence:** user measurement. **Confidence:** medium.
- **Affects:** topics/GUARDPACK.md, COMMISSIONING.md. This matters more because the maker says bad phase joints destroy boards (finding 11).

### 5. Wrong or lost settings

- **Claim:** used controllers arrived with settings from other projects, and one joint forgot its set-up at power-off.
- **Value:** a gear ratio of 0.02, a position gain of 15, old travel limits. A ratio of 0.0125 on another joint was correct. Joint 4 went back to a ratio of 1.0 instead of 0.2 because nobody had saved it. A start-up check caught it and refused to move any joint.
- **Second user:** after an update across the June 2022 release, one Upkie robot's drives reported **zero speed**. An old filter setting of 0 was the cause ([answered 2025-08-11](https://github.com/orgs/upkie/discussions/513)).
- **Evidence:** two user reports. **Confidence:** medium to high.
- **Affects:** COMMISSIONING.md, topics/SUPPLY.md (update rule).

### 6. Other encoder and set-up trouble

- **Output sensor drift.** A rover team saw an AS5600 sensor's reading creep while the shaft stood still. Power-cycling the moteus reset it. The issue was closed as "not planned", with no cause visible ([issue 34](https://github.com/TrickfireRobotics/viator/issues/34), 2024). The AS5600 is not the drive's own sensor. Confidence: low on cause.
- **Unexplained resistance rise.** CineWave's joint 6 rose 32% over four calibrations. The user will not accept the joint until this is explained. Confidence: low on cause.
- **Data bus.** The same arm had constant bus errors until the 5 Mbit/s timing was set by hand ([README](https://github.com/rioharper/CineWave)). A wrong interrupt pin made replies take about 94 ms instead of 0.85 ms. Confidence: medium.
- **Could not start.** One builder could not turn a GIM6010-8 motor with a c1, gave up, and blamed thin documentation. The same person ran the maker's kit without trouble ([log](https://hackaday.io/project/202366-the-unnamed-spider-bot/log/239789-steadywin-gim6010-8-stock-controller-vs-odrive-vs-tinymovr)). Confidence: high that it happened, cause unknown.

### Evidence on the other side

- Two printed actuators with moteus r4.5 ran a 57-hour life test without failure ([paper](https://arxiv.org/pdf/2202.12395), lifecycle section). This is already in EVIDENCE-DRIVES. Measured, two units.
- The gimbal builder, five years on, still calls the boards high quality and the maker helpful ([comment](https://hn.algolia.com/api/v1/items/50157318), October 2026).
- An owner of several boards praised them ([comments](https://hackaday.com/2023/03/18/meet-the-new-moteus-bldc-controller-board-the-n1/), 2023).

## Maker statements

These come from the party that sells the board. Statements against its own interest deserve more weight.

### 7. Sunlight makes the n1's regulator fail

- **Claim:** the n1 has a light-sensitive voltage regulator that "will fail when exposed to sunlight". The maker asks for an opaque enclosure, or opaque epoxy over the chip. It says c1, r4, r5 and x1 are not affected.
- **Not stated:** whether the board recovers in shade, how much light it takes, or the part number.
- **Source:** pinned `docs/guides/mechanical-setup.md`, "moteus-n1 light sensitivity". **Evidence:** maker's specification. **Confidence:** high.
- **Affects:** topics/PACKAGE.md:24 (n1 on arm joints).

### 8. Regen can destroy boards, not only trip them

- **Claim:** with nowhere to go, the voltage "can increase without bound". Mild cases kill the data-bus chip on **every** device on the bus. Severe cases explode the power transistors.
- **Advice:** at most 8 cells (33.6 V) for sharp braking without a battery that can always charge. A battery counts only if never charged above 75 to 80%. A cheap lab supply is the most dangerous source.
- **Real case:** in 2019 the maker's own robot, on a nearly full battery, lost all power while jumping. Raising the voltage limit had not helped. The maker's **theory** is that the battery's protection disconnected it while the drives kept pushing energy back. Flux braking was the answer. No voltages were published.
- **Source:** pinned `docs/guides/electrical-setup.md`, "Regenerative braking safety"; [blog, 2019-11-04](https://blog.mjbots.com/2019/11/04/flux-braking-with-the-moteus-controller/).
- **Evidence:** maker's specification plus one incident. **Confidence:** high on the hazard, medium on the 2019 cause.
- **Affects:** topics/ROBOTPACK.md (its runs start on a full 9-cell pack), topics/REGEN.md, topics/RESETSTOP.md.

### 9. The regen limit does not reduce the braking command

- **Claim:** `servo.max_regen_power_W` burns the excess in the winding, and the braking current "is not modified".
- **Source:** comment at `fw/bldc_servo_structs.h:663-669`; code at `fw/bldc_servo_control.h:1431-1461`. The heating current is worked out separately and passed on beside the braking current. **Evidence:** code reading.
- **Indirect losses are possible.** The board's power limit scales both currents together (`ISR_DoCurrent`), and extra heat can lower the current limit later.
- **It cannot replace the clamp.** By hand, for the M8325s at our 60 A limit, taking PARTS.md's 24 mΩ as the phase value: 1.5 × 60² × 0.024 = **130 W**. Our bound for one heavy joint is 647 W. The maker also warns that power beyond the limit still goes to the supply (`docs/reference/configuration.md`, same setting).
- **Confidence:** high on the code, medium on 130 W because the resistance basis is unchecked.
- **Affects:** topics/PACKAGE.md:139.

The maker added this setting because flux braking uses a filtered voltage and can be too slow for a fast rise ([blog, 2026-06-11](https://blog.mjbots.com/2026/06/11/limiting-the-maximum-regen-power-in-moteus/)).

### 10. The n1 gate-drive fault

EVIDENCE-DRIVES already covers this: wrong drive strength, damage mostly at 36 V and up with poor motor-wire solder, fixed in firmware 1.1.2. **New here:** the maker says it emailed n1 buyers of the past year about refunds or replacements for boards with that damage. It gives no count. ([Blog, 2026-08-20](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/).) Evidence: vendor admission. Confidence: high on the fault, none on the rate. Affects: topics/SUPPLY.md, and any used or old-stock n1.

### 11. Loose power and motor connections destroy boards

- **Claim:** a poor joint or loose XT30 power plug arcs, and the voltage spikes destroy parts. One violent event can damage a plug. Off-brand plugs may fail on first use.
- **Long chains:** above three drives, the maker advises T-spliced power, not plug-to-plug chains.
- **Also:** no protection against swapped plus and minus, and never plug in live.
- **Source:** pinned `docs/guides/electrical-setup.md`. **Evidence:** maker's specification. **Confidence:** high as advice; no failure data shown.
- **Affects:** topics/PACKAGE.md, topics/STOPBOARD.md, MEASURE.md (which already covers solder, polarity and live plugging).

### 12. One published failure rate, for one early batch

- **Value:** 20% of the first 40 production boards sparked and smoked at a capacitor on first power-up, some at 24 V, more at 38 V. By hand: 0.20 × 40 = 8 boards. About 100 earlier boards had not shown it.
- **Cause:** most likely ceramic capacitors cracked when the boards were snapped apart. Capacitors near the edge were changed to a flexible-ended type and every board was tested at full voltage.
- **Source:** [blog, 2020-05-15](https://blog.mjbots.com/2020/05/15/more-mlcc-learning/). **Evidence:** maker's measurement. **Confidence:** high for that batch. It says nothing about today's boards.
- **Affects:** WHERE-CUSTOM.md. **Our own stop boards face the same risk** on their first build.

### 13. One fault can drop the whole robot

- **Claim:** in 2019 one overheated servo faulted, the software cut all the others, and a robot of about 10 kg fell and broke a leg.
- **The maker's change:** healthy joints now slow down instead of letting go, and a lost command does the same.
- **Source:** [blog, 2019-10-11](https://blog.mjbots.com/2019/10/11/failing-more-gracefully/). **Evidence:** maker's incident report. **Confidence:** high.
- **Affects:** topics/ROBOTSTOP.md. It supports stopping one joint with a brake rather than cutting everything.

### 14. Repair and warranty

- **Repair:** the maker says most gate-driver faults other than low voltage mean electrical damage. Repair is possible but beyond most users, so it advises replacement (pinned `docs/troubleshooting/gate-driver-faults.md`).
- **Warranty:** one year. Mis-wiring, poor phase or power soldering, and poor strain relief are excluded ([policy](https://mjbots.com/pages/warranty-policy)).
- **What this means:** the commonest causes the maker names are ones the buyer pays for. We found no user account of a repaired moteus.
- **Evidence:** maker's terms. **Confidence:** high. **Affects:** topics/SUPPLY.md (spares).

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| topics/PACKAGE.md:139 | A regen limit "takes braking torque away" | The braking current is not modified (finding 9). MEASURE.md:69 already passes on the maker's advice to set it near 0 on a supply that cannot absorb energy |
| topics/PACKAGE.md:24 | Lists n1 for arm joints with only a firmware condition | The n1 also needs an opaque cover (finding 7) |
| topics/PACKAGE.md:167 | A finger drive on its own 24 V converter needs a 34 V limit | Flux braking would start at 34 − 3 = 31 V. A 24 V supply like CineWave's can shut off from 27.6 V. The chosen converter must be checked |
| topics/BENCHDAY.md:38-39 | A 24 V bench supply with a clamp | If the clamp is the one in PACKAGE.md:26, which turns on at 40.8 V, the supply may trip first. The step mentions no diode between supply and drive, though MEASURE.md:68 does |
| topics/RECOVER.md:409 | Nobody knows how real sensor magnets slip | One real case now exists, but neither its size nor its speed is known |
| topics/GUARDPACK.md:142 | Its new checks lose resistance rises of 2.5 to 4 times | A real loose lead showed only 6 to 7%. A running check will not see that, so test at start-up |
| EVIDENCE-DRIVES.md, "Failures in the field" | Lists ODrive, VESC and Tinymovr cases, none for moteus | At least three user reports exist. A reader could wrongly conclude moteus has none |

**Supported by the field:** MEASURE's diode, solder and live-plug rules; ROBOTPACK's warning about full batteries; RESETSTOP's rule to reset the drive before cutting the supply. In that last case the field evidence is only the 2019 theory.

## What remains unknown

- **Any failure rate** for current r4.11, c1, n1, x1 or r5 boards. Nobody has published one that we could find.
- **How many n1 boards** the gate-drive fault damaged.
- **Any user report on an x1**, the drive our heavy joint uses. We found none, good or bad. It is a newer board, so silence proves little.
- **Field reports in Discord and video.** The maker handles support through Discord, which we did not enter. Our one try at a video page timed out. This is probably the largest gap.
- **CineWave's post-mortem.** It is cited by line number, but we found no public copy in the repository pages we opened.

**How we searched.** About 25 web searches for moteus with burnt, fried, blew, smoke, dead, repair, over-voltage, regen, encoder, magnet, thesis, rover, combat robot, Reddit and forum. Then GitHub issue searches outside the maker's own repository for damaged, fried, burned, blew, smoke, overvoltage, regen, solder, broken encoder, encoder drift, intermittent, overheat and "stopped working". Some long result lists were read only in part. The maker's own issue tracker is covered in [issues.md](issues.md). The shared search budget ran out before we finished.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Does a braking joint trip the bench supply before the clamp acts?**
- Why: it shut down a real arm, and a tripped supply also drops the joint.
- Method: on paper first, list the OVP range of the supply we would buy, the flux-brake start and the clamp start. Then, on the bench, slow a bare guarded motor in growing steps and record bus voltage, with and without the series diode.
- Expected by hand: without a diode, a supply with 27.6 to 32.4 V OVP trips before a clamp that turns on at 40.8 V. With `max_voltage` 30, flux braking starts at 27 V, only 0.6 V under the lowest trip point.
- Would change our minds: no trip with delivered settings.
- Load: light on paper, then hardware. Priority: **high**, before BENCHDAY step 3.

**B. Does the regen limit reduce braking torque in the real firmware?**
- Why: PACKAGE rejects the setting for this reason.
- Method: run the maker's `simulation_regen_test.cc` scenario with M8325s values, limit off and at 10 W, and compare braking current and bus voltage.
- Expected by hand: braking current unchanged until the power or heat limit acts; at most about 130 W extra burned at 60 A.
- Would change our minds: braking current falls by more than 5% below those limits.
- Load: light. Priority: **high**.

**C. Would our start-up check catch the four real set-up faults?**
- Why: these came from a real arm, and two passed the usual tests.
- Method: plant magnet slips of many sizes, 17.6° among them, an 11.7° table error, a 6% resistance rise and an unsaved gear ratio in the virtual joint.
- Expected by hand, for the M8325s with 20 pole pairs: 17.6° × 20 = 352° electrical, almost a whole turn. Torque looks normal (cos 352° = 0.99) while the joint is wrong by 17.6 ÷ 15 = 1.2°. So a torque check should miss it and an output sensor should catch it if it resolves 1.2°.
- Would change our minds: existing checks already catch all four.
- Load: light. Priority: **high**.

**D. What does light do to an n1?**
- Why: the maker gives no level and no word on recovery.
- Method: no motor, current-limited 12 V, lamp at rising brightness, log the logic voltage and resets.
- Expected: no hand figure is possible, because the part and its sensitivity are unpublished.
- Would change our minds: no effect in direct sun. An opaque cover makes the test unnecessary.
- Load: hardware. Priority: low.

## Sources opened

Web pages were read through a tool that summarises them, so check exact wording before quoting. The maker's blog timed out, so its posts were read on a copy at blog-575.pages.dev. We did not verify who runs that copy, though search extracts from the original matched it for the 2020 capacitor and 2026 gate-drive posts. The links above go to the original.

| Source | What we read |
|---|---|
| Pinned moteus source, commit `dfd74db` | Electrical, mechanical, over-voltage and gate-driver guides; `max_regen_power_W` text, code and test |
| CineWave repository | README, thesis (searched for failure words; it covers bus timing but no blown drive), and most of the commissioning log |
| armature issues 83 and 113 | The two mentions of the blown moteus |
| Viator [issue 52](https://github.com/TrickfireRobotics/viator/issues/52) | Suspected fried controller; 10 A limits then set. Also issues 34 and 51 |
| [GardenBot steering page](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller) | One sentence on the fried board, before July 2024 |
| Hacker News comments [29481573](https://hn.algolia.com/api/v1/items/29481573), 50157318 and a search page | Gimbal builder's reports |
| Upkie discussion 513 | Zero speed after an update |
| Hackaday articles of 2022 and 2023, two spider-robot logs, the maker's project pages | Reader comments and set-up trouble |
| Maker's blog copy: 2019-10-11, 2019-11-04, 2020-05-15, 2024-05-23, 2026-06-11, 2026-08-20, 2026-11-09, 2025-11-20 | Incidents, calibration faults, fixes |
| mjbots warranty policy; MEAN WELL RSP-1500 data sheet; arXiv 2202.12395 | Exclusions; OVP; life test |

**Could not open:** the n1 product page (refused, too many requests), a YouTube drive comparison (timed out), actuatorlist.com (timed out), one marine-robot page on testing moteus (not found), the moteus discussions page (not found), and comments on Viator issue 34 (sign-in needed).
