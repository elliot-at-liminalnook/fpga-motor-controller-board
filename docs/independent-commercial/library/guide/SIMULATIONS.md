# Which of our simulations did we need?

**Of 116 separate results, 54 were already known, 61 were worth checking on our design, and 1 looks new.** Before any new run, answer [three questions](#the-gate-three-questions-before-any-run).

2026-12-23. This page merges four audits and their challenges: [drives](audit-drives.md) ([challenge](audit-drives-CHALLENGE.md)), [stops](audit-stops.md) ([challenge](audit-stops-CHALLENGE.md)), [robots](audit-robots.md) ([challenge](audit-robots-CHALLENGE.md)), [precision](audit-precision.md) ([challenge](audit-precision-CHALLENGE.md)). They hold the outside sources, which I did not reopen. Project results are simulation or estimates.

## Counts

- **Known:** a source or a short sum gives the main result.
- **Worth checking:** the principle is known, but our number was not.
- **New:** no published answer found in a short search.

| | Known | Worth checking | New | Total |
|---|---:|---:|---:|---:|
| First audits | 48 | 40 | 8 | 96 |
| After the challenges | 45 | 55 | 2 | 102 |
| Same, repeats between audits removed | 41 | 47 | 1 | 89 |
| Added: studies the audits missed | 13 | 14 | 0 | 27 |
| **Final** | **54** | **61** | **1** | **116** |

The 116 come from 92 pages: 58 topic pages, 3 main pages and 31 Revision E pages. The 27 added labels are provisional: they rest mostly on page openings.

**Where the audits disagreed, I decided:**

- ROBOTSTOP's "cut one joint, not a leg" is worth checking, not new. Cutting only the faulty circuit is standard in power distribution.
- FALSESTOP counts twice: failure known by hand, new limit worth checking.

**Skipped:**

- 138 of 169 Revision E pages, not counting 160 test pages. **So these counts do not describe Revision E as a whole.**
- NEEDS, ENGINE's supply test, and tool, survey and planning pages.

## The main studies that changed a decision

K = known, C = worth checking, N = new. The audits list the rest.

| Study | Class | Source or hand sum | Decision changed |
|---|---|---|---|
| [GEARING](../../topics/GEARING.md), [PACKAGE](../../topics/PACKAGE.md), [LEGRATIO](../../topics/LEGRATIO.md) ratio | K | Bad day: 303 A ÷ 21.0 A = 14.4:1. Voltage and drive power set the other limits | 15:1, 9 cells |
| LEGRATIO landing | C | Force² = a + b × ratio²; two runs fix a and b | Kept 12:1 open |
| [RIPPLE](../../topics/RIPPLE.md), [FASTLOOP](../../topics/FASTLOOP.md) | K | Published 10–50 kHz optimum; (24 ÷ 417)² = 0.33% | Speed is no reason for a custom drive |
| [REGEN](../../topics/REGEN.md) voltage rise | K | C(V₂² − V₁²) ÷ 2P = 1.4 ms | Clamp and diodes |
| REGEN after a fault | **N** | Reading the maker's code | `servo.cooldown_cycles` = 64 |
| [SHORT](../../topics/SHORT.md) | K, C | 1 V ÷ 20 mΩ = 50 A; the motor pin needed a model | No bare resistor swap |
| [CURRENTCHECK](../../topics/CURRENTCHECK.md) | K, C | Other open drives have the check; the factor 2 came from runs | Limit at 2 times |
| [WEAKOUT](../../topics/WEAKOUT.md) | C | Standard method, untested near standstill | Voltage rule in moteus |
| [REVEINJOINT](../../topics/REVEINJOINT.md) | K, C | Limit is 4 times the noise: about 3 false alarms a second | No case for building Revision E |
| [HOLDARM](../../topics/HOLDARM.md) | K | Servo-drive and robot makers' manuals | Hold until the brake grips |
| [WATCHER](../../topics/WATCHER.md) | K | A safety-drive manual delays this check | Calmer rule |
| [FALSESTOP](../../topics/FALSESTOP.md) | K, C | Resistance error 0.33 V against a 0.29 V limit | 1.5 V plus a tenth of the speed |
| [ROBOTPACK](../../topics/ROBOTPACK.md) twist | K | 35 ÷ 1,614 = 0.022 rad, limit 0.020 | Subtract gear twist |
| [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) | C | None ranks the layers | Boards on hold: a relay did nearly as well, but misses wrong orders |
| [WATCHDOG](../../topics/WATCHDOG.md), [FAULTWIRE](../../topics/FAULTWIRE.md) | C | Known methods in other open software; the timings are ours | 30 ms limit; a bought drive can signal the brakes |
| [PATCHREVIEW](../../topics/PATCHREVIEW.md) | C | None for our own faults | Unsafe patches withdrawn |
| [ROBOTSTOP](../../topics/ROBOTSTOP.md) wiring | C | Principle known. Falls: 2 of 76 (one joint) against 23 of 76 (whole leg, corrected by code review) | Cut one joint |
| [WHOLELEG](../../topics/WHOLELEG.md) | C | "Stop first, then remove power" is standard; one second is ours | Wait proposed; its heat needs new sums |
| [LANDCATCH](../../topics/LANDCATCH.md) | K, C | At 1.8 m/s: 87 mm needed, 65 mm there | Rubber block catches, brake holds |
| [STEPPING](../../topics/STEPPING.md) | K, C | Limp knee: 0% in a published test. The sensor limits needed runs | Stiff sole, levelled body sensor |
| [TORQUECELL](../../topics/TORQUECELL.md) | K | Published test: 5.2 times less error | Load cell on geared joints |
| [FINGERS](../../topics/FINGERS.md), [SHOWDOWN](../../topics/SHOWDOWN.md) | C | Real c1 noise unknown | Finger drive left open |
| [OUTPUTLOOP](../../topics/OUTPUTLOOP.md) | K | A 2015 hardware paper | Damping stays in the drive |

## The most wasteful repeats

No run times were logged, so I rank by how often one answer came back.

1. **Checks that alarm in healthy work.** WATCHER, FALSESTOP, ROBOTPACK, WHOLELEG and REVEINJOINT each found one. *Compare each limit with healthy readings and noise first.*
2. **"The electronics do not decide it."** FASTLOOP, RIPPLE, DISTURBANCE, OUTPUTLOOP and SMOOTHFINGER all ended there.
3. **"The brake sets the drop."** PROTECTION, GUARD, GUARDPACK, FAULTWIRE and REVENEW. One formula covers it: a late brake costs hand speed × delay × B ÷ (B − L), with B the brake torque and L the load torque.
4. **One gear ratio, sized five times.** It moved from 8:1 to 8.5, 12, 14 and 15:1.
5. **Finger studies around one unmeasured number.** SHOWDOWN, FINGERS, QUIETFW and QUIETHW all depend on the current noise of a real moteus c1.
6. **Many draws from guesses.** SHAKE's 100,000 draws gave precise shares of guessed inputs.

## What is worth protecting

**The one new result:** after its own over-voltage fault, a moteus does not switch off at once. For 192 control periods it asks for zero current but keeps wiping the part of its loop that would achieve it. A spinning motor can therefore keep braking hard. The code reading is firm; the size of the effect is simulation only. "New" rests on one web search and the maker's documents.

**Not new ideas, but no book has our answer.** Keep these runs repeatable:

- The maker's real program under faults: WATCHDOG, FAULTWIRE, PATCHREVIEW, IMAGE.
- Removing one protective layer at a time: VIRTUALJOINT.
- Falls against supply wiring: ROBOTSTOP.
- Studies using other people's measurements: REALITY, [MAGNETICS](../../../rev-e/MAGNETICS.md), [SURFACE](../../../rev-e/SURFACE.md).
- Useful failures: [LOADED-SCALE](../../../rev-e/LOADED-SCALE.md), where a perfect calibration barely helped.

## The gate: three questions before any run

Write the answers at the top of the study page **before** running.

1. **What is already known?** Name one maker's manual, one paper and one other open drive or robot that you checked.
2. **What does a hand sum say?** Give the expected number and the unmeasured input that moves it most.
3. **What decision could change?** Name the result that would change it.

**Then choose:**

- The sum clears the limit by 3 times either way: do not run. *(The 3 is our judgement.)*
- One unmeasured input decides it: measure that first.
- No result would change a decision: do not run.
- Close to a limit, several effects at once, or real vendor code: run the smallest case that can decide.

### Worked example: "Simulate a 24 ms brake against a 32 ms brake"

**1. Known?** Yes. The brake maker prints 20 ms, typical, for direct-current switching.

**2. Hand sum.** Load 17.3 N·m, brake 60 N·m at the joint, inertia 0.308 kg·m², hand 0.4 m out. Assume the hand is already falling at 1 m/s, or 2.5 rad/s.

- Falling: 17.3 ÷ 0.308 = 56 rad/s². Braking: 42.7 ÷ 0.308 = 139 rad/s².

| Grip after | Speed at grip | Fall before grip | Fall while braking | Hand drop |
|---:|---:|---:|---:|---:|
| 24 ms | 3.85 rad/s | 0.076 rad | 0.053 rad | **52 mm** |
| 32 ms | 4.30 rad/s | 0.109 rad | 0.067 rad | **70 mm** |

**3. Decision?** Both miss a 50 mm limit, so the run rescues neither. The real choices are a lower speed, a faster brake switch or a brake after the gears. The real grip time matters most.

**Verdict: do not simulate. Time the brake alone on a bench, with no arm attached, once that procedure is approved.**

**A run that passes:** does a plain relay match our two boards when the *orders* are wrong? The audits name no source, and no sum ranks them. The answer decides 610 to 750 hours of board work. Run it.

## Limits of this page

- Most sums were done with the answer already known, which makes agreement easier.
- "Known" does not mean proven for our robot.
- Some sums reuse a study's own inputs, which may be wrong.
