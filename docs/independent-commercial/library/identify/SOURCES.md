# Sources for the pages on keeping the simulation true

All read on 2026-12-23. **Opened by:** R = a researcher, V = the reviewer, P = the writer of the report, who checked again. R and V are taken from their own notes. "Tool" means that a page tool read and summarised the page, so details carry a little more risk. "Text" means the paper's own text.

No datasheet was saved for these pages.

## Papers and pages behind the report

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [arXiv 2509.06342](https://arxiv.org/html/2509.06342v1), PACE | Eq. 1 and 7, Tables 5 and 6 | Delay sits on the order; 7.5 ms on two robots, 0.0 ms on the third; rotor values for like hips; gains and inertia scale together | R, V, P (tool) | Fit to measurements |
| [arXiv 2612.10060](https://arxiv.org/pdf/2612.10060), ActuatorTwin | Section III-B; Tables I, II | Delay is coupled with rotor inertia, so it is measured first | R, V (text); P the III-B passage | Measured |
| [arXiv 1802.06246](https://arxiv.org/pdf/1802.06246) | Sections 4.2, 4.4, 4.5, Table 2 | Play from the motor side: 19.3, 23.6, 31.0, 42.6 against 19.05 mrad | R, V, P (text) | Measured |
| [arXiv 2505.14266](https://arxiv.org/html/2505.14266) | Appendix A.5, Table 9 | 4.7 kg load, fitted mass +2.44 kg | R, V (tool) | Measured, fitted |
| [maxon, catalogue lines](https://support.maxongroup.com/hc/de/article_attachments/360009568900) | Lines 2 and 3 | ±10% no-load speed, ±50% no-load current | R, V (text) | Maker's specification |
| [maxon, standard specification](https://support.maxongroup.com/hc/de/article_attachments/360009580979) | Section 2.1 | ±10% speed; current only against a maximum | R, V (text) | Maker's specification |
| [Robotics 2021, 10, 49](https://www.mdpi.com/2218-6581/10/1/49/html) | Sections 2.4, 3 | Friction up to about 70% higher cold | R, V (tool) | Measured |
| [humanoid-sim, pull request 151](https://github.com/ETHRoboticsClub/humanoid-sim/pull/151) and [guide](https://raw.githubusercontent.com/ETHRoboticsClub/humanoid-sim/master/docs/replay-and-sysid.md) | Guide: regression section; both: standing cases | Provisional limits (guide only); three cases not scored | R, V (tool) | User report |

## Project files behind the report

| File | Part | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| `independent/commercial/studies/benchday/kit.py` | Line 11, `save`, `gate` | 16 columns, no orders | R, V, P | Code reading |
| `studies/benchday/hardware.py` | `play` | Start time not kept | R, V, P | Code reading |
| `studies/benchday/steps.py` | `slow`, `fast` | Fixed stroke lists, speeds, lift | R, V, P | Code reading |
| `studies/benchday/fits.py` | Line 17, `mechanics` | Fits measured current, not orders | R, V, P | Code reading |
| `studies/benchday/marks.json`, `judge.py` | `kt`, `before_lifting`; lines 124, 158 | Kt gate; arm stays down without a pass | V, P | Code reading |
| `studies/reality/frozen/own-*.json` | `law`, entries 3 and 4 | Friction per leg. P recomputed the 20 knee fits | R, V, P | Our simulation fitted to published measurements |
| `studies/reality/model.py`, `report.txt` | `forward`; lines 23 to 25 | Replay needs current and angle; RMS 2.4 to 4.1 N·m | V, P | Our simulation |
| `studies/firstjoint/predict.py` | Line 17 | The 1.5 times misreading | R, P | Code reading |
| `joint/outside/data.py` | `hot`, `heavy` | Kt follows temperature only; friction range | R, V, P | Our estimates |
| `openstack/interface/live.py` | `Recorder` | Orders written without their own time | R, P | Code reading |
| `openstack/path/compare.py`, `openstack/SPEC.md` | `predict`; lines 340, 354, 360 | Scenario script, not recorded orders | R, V, P | Code reading |
| `vendor/bam/bam/mangdang/README.md` | Lines 3 to 8 | Three outputs of one module | R, V, P | Maker's documentation |
| `vendor/moteus/lib/python/moteus/moteus_tool.py` | `calibrate_kv_rating` | The maker's tool can measure speed per volt | V, P | Code reading |
| Pages: BENCHDAY, FIRSTJOINT, CALIBRATION, REALITY, `library/reality/SECOND.md`, `library/reality/robots.md`, EVIDENCE-MECHANICS, GUARD | Lines named in the report | Contradictions checked again today | R, V, P (P: the named parts) | Project pages |

Paths in this table start at `independent/commercial/` unless they name a page.

## Used only in the detailed files

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [arXiv 2610.10905](https://arxiv.org/pdf/2610.10905) | IV-A, V, Tables I, IV | Motions that separate numbers; small gain on hardware | R, V (text) | Simulation, one real robot |
| [arXiv 2610.02728](https://arxiv.org/abs/2610.02728) | Appendix A | Stiffness and inertia mix | R (one extract) | Report from practice |
| [CDC 2011, paper 0663](https://skoge.folk.ntnu.no/prost/proceedings/cdc-ecc-2011/data/papers/0663.pdf) | Section IV, Tables 3 to 5 | Whole drive gains need a known weight | R, V (text) | Measured |
| [Panda supplement](https://panda-safe-hrc.readthedocs.io/en/latest/_downloads/af8082ee8504cc070ab037e7f5ef0641/PandaDynamicIdentification_SupplementaryMaterial.pdf) | Tables I to IV | Two methods 30% apart | R, V (text) | Measured |
| [arXiv 2410.08650](https://arxiv.org/html/2410.08650v4), BAM | III to VI, Table I | Friction models, held-out logs | R, V (tool) | Measured |
| [MABEL](https://grizzle.robotics.umich.edu/files/SysIDMABEL_TRO_2010.pdf) | Section IV, Tables III, IV | Rotors at 0.74 to 0.93 of the sheet | R, V (text) | Measured |
| [arXiv 2611.24142](https://arxiv.org/pdf/2611.24142) | Backlash and stiffness | Clamped-output test | R, V (text) | Measured |
| [arXiv 2510.07197](https://arxiv.org/abs/2510.07197) | Backlash test | Play with both encoders | R (text) | Measured |
| [DLR preprint](https://elib.dlr.de/91416/1/MSSP_FRF_Estimate.pdf) | Sections 5 to 8 | Friction spoils small sweeps | R, V (text) | Measured |
| [arXiv 1701.04395](https://arxiv.org/pdf/1701.04395) | Section VI | Leg fitted from 10 s | R, V (text) | Measured |
| [arXiv 2409.09850](https://arxiv.org/abs/2409.09850) | Section V, Table II | Spot joint errors | R (text); V overall errors only | Measured |
| arXiv [2502.11940](https://arxiv.org/abs/2502.11940), [2602.16358](https://arxiv.org/abs/2602.16358), [2605.15949](https://arxiv.org/abs/2605.15949), [2401.16566](https://arxiv.org/abs/2401.16566) | Named in excite.md | Payload step, linkage, travel caps | R (tool) | Measured |
| [MuJoCo fitting tools](https://github.com/google-deepmind/mujoco/blob/main/python/mujoco/sysid/README.md), [Isaac Sim guide](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/robot_setup/ext_isaacsim_robot_setup_sysid.html) | Whole page | Tools exist | R (tool) | Makers' documentation |
| [arXiv 2612.03747](https://arxiv.org/html/2612.03747v1) | Lag results | Median lag 14.3 ms | R, V (tool) | Measured |
| [Dorobantu 2013](https://dept.aem.umn.edu/~SeilerControl/Papers/2013/DorobantuEtAl_13AFM_ValidatingUncertainAircraftSimulationModels.pdf) | Eq. 1, II-B, III | Theil limit 0.25; model states its own spread | R, V (text) | Published guideline |
| [Nadell 2022](https://www.sjsu.edu/researchfoundation/docs/VFS_2022_Nadell.PDF) | p. 10 | Theil limit 0.3 | R, V (text) | Published guideline |
| [14 CFR Part 60, Appendix A](https://www.law.cornell.edu/cfr/text/14/appendix-A_to_part_60) | Attachment 2, paragraph 16.b | No tolerance for repeat tests | R, V (tool) | Regulation |
| [arXiv 2604.11090](https://arxiv.org/pdf/2604.11090) | Abstract, IV | Long walking runs drift apart | R (text) | Measured, simulated |
| ArduPilot, openpilot, PX4, MCAP, SAGE and policydiff pages, linked in replay.md | Named there | Log replay in software | R (tool) | Code reading, documentation |
| [Taran 2019](https://sparklab.engr.uky.edu/sites/spark/files/2019%20IEEE%20TransOnIAS%20UKSpark%20Manufacturing%20Tolerances.pdf) | Table III | Worst-limit motors 13 to 20% off | R, V (text) | Computer model |
| [arXiv 2504.17249](https://arxiv.org/html/2504.17249v1) | IV-E | Play of printed gearboxes; meaning of the deviation unclear | R, V (tool) | Measured |
| [Robotics 2021, 10, 83](https://www.mdpi.com/2218-6581/10/3/83) | Table 4 | Warm-up of UR arms | R, V (tool) | Measured |
| [arXiv 2407.21781](https://arxiv.org/html/2407.21781) | Table 6 | ±10% friction after own tests | R, V (tool) | Design choice |
| [arXiv 2507.10105](https://arxiv.org/html/2507.10105v1) | IV-C3 | One balancing method on two robots, one more worn, without retuning. Whose data trained its friction model is not stated | R (tool) | Measured, in words |

## Not opened, so nothing rests on them

- Swevers 1997, Gaz 2019 (main paper), and Briot and Gautier on parallel robots: empty, timed out or refused.
- Ayusawa 2014 and Hamon 2010: abstracts only.
- ISO 18571, full text: behind a paywall. Tischler and Remple's book: only cited by others.
- Sheffield thesis 35563 (too large), two Munich theses and DTIC AD1102551 (refused).
