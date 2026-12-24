# Sources for the fall and stop report

**How to read "Opened":** *repairer* means the writer of [REPORT](REPORT.md) opened it for this report. *Reviewer* and *researcher* mean what [REVIEW](REVIEW.md) and the three detail files state. "Through a tool" means a page reader gave answers, not the full text. All read 2026-12-23. *Corrector* means the later pass after the [citation audit](../audit/fall.md).

## Used in the report

| Source | Part | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Fail-passive gap, [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809) | VI-B, VII, VIII | 12 of 12 stops, 0.5 to 1.3 s; link loss only; step must be finished | Repairer (text searched), reviewer, researcher | Measured |
| TOLEBI, [arXiv 2602.05596v2](https://arxiv.org/pdf/2602.05596v2) | Table II, IV-B | Locked and limp survival by joint | Repairer (whole table), reviewer, researcher | Others' simulation |
| Safe Stop, [arXiv 2609.02358](https://arxiv.org/pdf/2609.02358) | 5.1 to 5.3 | 96.4%; real falls 3, 1, 1, 15, 28 of 30 | Repairer, reviewer, researcher | Simulation; measured |
| Stephens thesis 2011, [PDF](https://www.cs.cmu.edu/~bstephe1/papers/thesis.pdf) | pp. 157 to 159, Table 8.1 | 74% of the simple sum; the human 0.24 m/s is a model value | Repairer (page images), reviewer, researcher | Measured; model |
| McGreavy and others 2020, [PDF](https://homepages.inf.ed.ac.uk/svijayak/publications/mcgreavy-ICRA2020.pdf) | II-A to II-C, Table II | People: 52 to 77 "ms", 60 pushes, 4 adults | Repairer, reviewer, researcher | Measured; unit inferred by us |
| Kiemel thesis, [PDF](https://repository.tudelft.nl/file/File_9753dd3d-005a-4d24-a04d-f3705fc22324) | Table 10-1, Appendix A | 59% of the simple sum | Reviewer, researcher | Measured; hand sum |
| Walker3, [arXiv 2108.03826](https://arxiv.org/pdf/2108.03826) | Table II | 43 kg robot stood 12 N·s, five times | Reviewer, researcher | Measured |
| Agility, [page](https://agilityrobotics.com/content/built-for-the-real-world) | Safety part | Powered stop tied to lost communication; no show collapse mentioned | Repairer, through a tool; reviewer; researcher | Vendor claim |
| IEEE Spectrum, [falling robots](https://spectrum.ieee.org/falling-robots) | Digit part | Arm encoder fault, arm now freezes | Repairer, through a tool; reviewer; researcher | User report by the maker |
| KEB, [brake article](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/) | Hip module; watts | Says a hip module must fit a brake; no robot, no test | Repairer, through a tool; reviewer; researcher | Vendor claim |
| IEEE Spectrum, [airbags](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls) | Whole article | 82 to 113 g bare, about 60 g pads, 23 g airbag | Reviewer; researcher, through a tool | Measured, reported by a journalist |
| Soft materials, [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857) | Whole-body tests | Over 30 padded falls | Reviewer, researcher | Measured by the developers |
| H1-2 stops, [arXiv 2611.15928](https://arxiv.org/abs/2611.15928) | III | Footsteps can trip an elbow limit | Reviewer, researcher | User report |
| Morisawa and others 2008, [abstract](https://www.jstage.jst.go.jp/article/jrsj1983/26/4/26_4_341/_article/-char/en) | Abstract only | Emergency stop of HRP-2 with both feet down. No failed joint is mentioned | Repairer, through a tool. Paper not read | Measured, no numbers in the abstract |
| FT-WBC, [arXiv 2606.24466v2](https://arxiv.org/abs/2606.24466) | 4.1, Figure 3 | The 0.05 s estimator behind a withdrawn claim. Four-legged robot with an arm | Reviewer, researcher, corrector | Reported by the authors. Section 4.1 does not say whether Figure 3 is simulation or the real robot |

## Our own files

| File | Lines | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [ROBOTSTOP](../../topics/ROBOTSTOP.md) | 7, 11, 32, 47, 49, 130, 180, 199 | Falls by rule, bumps, contradictions | Repairer | Our simulation |
| [STOPBOARD](../../topics/STOPBOARD.md) | 39 to 49, 74, 285 | What the button does today; the 100 ms pause | Repairer; line 285 corrector | Design on paper |
| [STEPPING](../../topics/STEPPING.md) | 220, 280, 285, 296 | Hip-roll torque, time-out modes, 1.87 s a step | Repairer | Our simulation |
| [RECOVER](../../topics/RECOVER.md) | 233 to 252 | Silent bus: slow down, then brake; keeping the last torque, two-foot crouch | Repairer, corrector | Our simulation |
| [ROBOTPACK](../../topics/ROBOTPACK.md) | 42, 105 | Shared brake wire, small pushes | Repairer | Our simulation |
| [BALANCE](../../topics/BALANCE.md) | 3, 5, 45 to 56 | 16 kg robot, standing only | Repairer | Our simulation |
| `independent/commercial/joint/outside/PARTS.md` | 22 | Brake loses 10, 20 or 30% when hot (cites mayr B.8981.EN p. 15) | Repairer. The sheet itself, p. 15: auditor, reviewer, corrector | Maker's specification |
| `independent/commercial/vendor/moteus/fw/bldc_servo_control.h` | 1582 to 1604 | Time-out "hold" passes feed-forward 0 | Repairer | Code reading |
| `independent/commercial/vendor/moteus/fw/bldc_servo_structs.h` | 654 | Stock time-out mode is 12 | Repairer | Code reading |
| `independent/commercial/openstack/twin/joint.hpp` | 79 | Our model also passes 0 | Repairer | Code reading |
| `independent/commercial/studies/robotstop/__init__.py` | 19, 55 | Brake drawn at 1 to 1.75 times the rating | Repairer | Code reading |
| `independent/commercial/studies/robotstop/results/` | Stored rows | 13 of 14, and 5 of 36 for ankle pitch | Reviewer, researcher (counted) | Our simulation |
| `independent/commercial/studies/stepping/results/dropconfirm.json` | `by_joint`, limp and hold | Survival by joint, of 24 per leg role | Second reviewers, corrector | Our simulation |
| [Gear page](../gears/kit.md) | 32, 41 | Socket broke at 250 N·m; warning about shocks | Repairer, in part | Maker's test, second hand |

## Read for the detail files only

The report does not rest on these. Two of them were in its table until the audit: [heise on Digit](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html) (the button keeps actuator power for a controlled stop) and [Humanoids Daily on Figure 03](https://www.humanoidsdaily.com/news/vulcan-figure-unveils-ai-balance-policy-that-prevents-death-from-hardware-failure) (limped with one knee disabled). Both are vendor claims. Their lists, with the parts read, are at the end of [onejoint](onejoint.md#sources-opened), [falling](falling.md#sources) and [pushes](pushes.md#sources). They cover other robots' stop manuals, clutch patents, fall-prediction and trained-fall papers, four-legged fault studies and push studies.

## Not opened

- The 1997 paper behind the human 0.24 m/s (Pai and Patton, Journal of Biomechanics 30). We know it only through the Stephens thesis.
- An older paper on planning HRP-2's emergency stop. The copy we found came back empty.
- The ISO 25785-1 draft, Unitree's own manuals and the 2016 airbag paper.
- Further searches: two were refused because the shared search budget was used up.
