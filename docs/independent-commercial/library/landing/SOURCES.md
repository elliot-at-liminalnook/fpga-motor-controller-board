# Sources for the landing report

**This list says who really opened each source.** R = the researcher who wrote the page. V = the reviewer. F = the author of the final report, who opened it again. "Text reader" means a tool summarised the web page, so we did not see the page itself. "Not opened" sources support nothing here.

All were read on 2026-12-23. Local paths are under `docs/datasheets/library/`, which is outside Git. The evidence behind each number is in [REPORT.md](REPORT.md) or the detailed pages.

## Used in the report

| Source | Page or section | What it supports | Opened by | Evidence type |
|---|---|---|---|---|
| [ACE TUBUS TR sheet, 08.2016](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), local `ace_ft_tr.pdf` | pp. 100-101 | Block: 34.5 and 43 J, 46 mm, size, 25 to 45 % absorbed, preload note | R, V, F (text and size table) | Maker's specification |
| [ACE MC150 to MC600 sheet, 08.2016](https://clcautomation.github.io/documents/pdf/ace/ft_mc150-mc600.pdf), local `ace_ft_mc150-mc600.pdf` | pp. 20-21 | Hydraulic absorber: 136 J, effective weight 9 to 136 kg, return force, side load, 0 to 66 °C | R, V, F (table) | Maker's specification |
| [onsemi UJ3N065025K3S/D rev. 4](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf) | pp. 1-6: table p. 3, figures 2 and 3 p. 4, figures 8 and 12 p. 5 | Transistor: threshold, current when hot, safe operating area | R, V, F (tables and figures viewed) | Maker's specification, curves read by eye |
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s table | Motor constants, 80 A for 3 s. No magnet data | R, V | Maker's specification |
| TI DRV8353 sheet SLVSDY6A, local `docs/datasheets/drv8353.pdf` | Electrical table, section 8.3.6.1 | Gate chip stops at 8.0 to 8.8 V, falling | R, V, F (table) | Maker's specification |
| [Hybrid parallel compliance, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8302765/) | Sections 2.3, 3.2 to 3.4, table 1, figure 9 | In simulation, a knee spring alone catches a 0.6 kg leg, and a passive four-legged robot fails from 1.0 m. Hardware drops included the spring-only knee, with the hip motor powered | R, V | Authors' simulation, with hardware tests |
| [Q8bot, arXiv 2508.01149](https://arxiv.org/pdf/2508.01149) | Table III | A 220 g robot dropped with motor torque off: 75 cm survived, gearboxes failed at 100 cm | Second review and corrector | Measured, pass or fail |
| [Mo and others, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805837/) | Sections 4.1 and 4.4, table 4 | 24 ms build-up of the small damper. 6.3 body weights and "no rebound" at different settings | R, V, F (text reader) | Measured |
| [US 3,939,106](https://patents.google.com/patent/US3939106) | Table 6 | Cold foam blocks hit 1.5 to 1.9 times harder | R, V (text reader) | Measured, by the inventors |
| moteus firmware, local vendor copy dfd74db | `fw/bldc_servo.cc` 1307-1314, 1320, 1327-1332; `fw/bldc_servo_control.h` 1565-1580, 1781-1800, 1830-1833 | Braking ends on any drive fault | R, V, F | Code reading |

## Used only in the detailed pages

| Source | Page or section | What it supports | Opened by | Evidence type |
|---|---|---|---|---|
| [ACE profile damper catalogue, 04.2018](https://cdn.shopify.com/s/files/1/1148/4670/files/ACE_-_Profile_Dampers_-_Catalog.pdf), local `ace_profile_dampers_catalog.pdf` | pp. 112-115 | Family shares of energy absorbed, life claim | R | Maker's specification, vendor claim |
| ACE catalogue, 04.2018, DVC-32 and MA30 to MA900 | pp. 36-37, 194-195 | **Unverified.** No link and no local copy, so its figures could not be checked again | R | Maker's specification |
| BASF Elastollan, local `basf_elastollan_material_properties.pdf` | pp. 7, 9, thermal table | Another plastic in the cold. Specific heat 1.7 to 2.3 J/(g·K) | R, F (thermal table) | Maker's data |
| Hytrel 4069, local `hytrel_4069_celanese.pdf` | p. 2 | Glass transition at -50 °C | R, F | Maker's data |
| [SAE 1999-01-0035](https://saemobilus.sae.org/papers/dynamic-characterization-microcellular-urethane-jounce-bumpers-impact-conditions-1999-01-0035) | Abstract only | Fast squeezing is about twice as stiff | R | Measured |
| [Leblouba and others, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9557911/) | Damping results | Wire-rope damping | R, V | Measured |
| [Enidine](https://rodavigo.net/catalogos/ENIDINE/02%20Aisladores%20de%20vibraciones/02%20Datos%20t%C3%A9cnicos.pdf), [Prost and Abdelnour](https://file.techscience.com/uploads/attached/file/20191108/20191108085102_34268.pdf) | Technical data; p. 7 | Wire-rope damping claims | R | Vendor claim |
| [NASA/JPL isolator study](https://ntrs.nasa.gov/citations/20210008617) | Abstract only | Wire rope changes little in the cold | R | Measured |
| [Christie and others, 2023](https://www.mdpi.com/2075-1702/11/2/236) | Impact results | A damper without current: 241 against 151 N | R, V (text reader) | Measured |
| [BirdBot, 2022](https://doi.org/10.1126/scirobotics.abg4055) | Figure 6E | Clutched spring: 0.31 against 3.7 N·m | R. V and F could not check | Measured and modelled |
| [MIT Cheetah actuator](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) | Equations 12 and 13 | First hit grows with rotor inertia | R, V | Calculation |
| [arXiv 2504.19685](https://arxiv.org/pdf/2504.19685), [arXiv 2409.15791](https://arxiv.org/pdf/2409.15791) | Drop tests | Softer powered legs lower the peak | R | Measured |
| [Olson and others, 2024](https://iris.polito.it/retrieve/handle/11583/2992454/748783) | Section V | Braking curve measured on a car motor | R, V | Measured, part simulated |
| [Chalmers 2016:1](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf) | Tables 3 and 4 | Demagnetising current in a car motor | R, V | Simulation |
| [Torino, ECCE 2023](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf) | Section II-D | Hot rare-earth and cold ferrite magnets are the weak cases | R, V | Simulation |
| [World Electric Vehicle Journal 15(11), 536](https://www.mdpi.com/2032-6653/15/11/536) | Section 3.7 | Short circuits measured on a motor with buried magnets | R, V (text reader) | Measured |
| [US 11,938,628](https://patents.google.com/patent/US11938628B2/en) and [US 12,311,543](https://patents.google.com/patent/US12311543B2) | Descriptions | Shorting without supply. Same simulated 0.168 N·m at 202 rad/s, so counted once | R, V, F (first one, text reader, not to the end) | Vendor claim |
| [US 9,114,536](https://patents.google.com/patent/US9114536B2), [US 12,113,469](https://patents.google.com/patent/US12113469B2/en), [US 10,980,698](https://patents.google.com/patent/US10980698B2/en) | Descriptions | Other winding brakes | R, V (text reader) | Vendor claim |
| [US 9,662,261](https://patents.google.com/patent/US9662261B2/en) | Description | Normally engaged knee brake | R | Vendor claim |
| [US 12,320,400](https://patents.google.com/patent/US12320400B2/en), [US 12,416,334](https://patents.google.com/patent/US12416334B1/en) | Descriptions | Slipping clutches | R, V (text reader) | Vendor claim |
| [FDA K171334](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171334.pdf) | PDF p. 12 | Indego locks the knee without power | R, V | Maker's specification |
| [Vanderbilt orthosis, 2011](https://doi.org/10.1109/ICORR.2011.5975481) | Sections II, IV-C | Normally locked knee brakes | R | Paper description |
| [Spot guide](https://www.generationrobots.com/media/spot-boston-dynamics/spot-user-guide-r2.0-va.pdf), [stop service](https://dev.bostondynamics.com/docs/concepts/estop_service), [interview](https://techcrunch.com/2024/04/28/humanoid-robots-are-learning-to-fall-well/) | PDF p. 17 | Sit first, then switch off | R, V | Maker's specification, vendor claim |
| [Go1 guide](https://westonrobot.github.io/docs-legacy/robot_user_guide/unitree/go1.html) | Stop passage | Robot drops at a stop | R, V | Dealer's description |
| [G1 manual](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf) | PDF p. 14, emergency stop; p. 26, mode table | Damping mode sinks slowly. Zero torque mode has no damping | R, F (extracted text) | Dealer's manual |
| [IMechE](https://www.imeche.org/news/news-article/it-s-a-major-inflection-point-for-humanity-agility-robotics-co-founder-jonathan-hurst), [IEEE Spectrum](https://spectrum.ieee.org/falling-robots) | Fall passages | A false alarm felled Digit | R, V | Vendor statements |
| [heise](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html) | Stop passage | A later Digit keeps power during an emergency stop, so that it can stop without falling | R, V | Vendor statement |
| [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857) | Figures 2 and 5 | Padding. Falls are not counted by type | R, V | Measured, preprint |
| [arXiv 2511.18509](https://arxiv.org/html/2511.18509v1), [arXiv 2511.07407](https://arxiv.org/pdf/2511.07407) | Table IV; figures 4 and 7 | Guided falls are softer. Torque lost for 0.5 s | R, V | Mostly simulation |
| [arXiv 2303.05486](https://arxiv.org/html/2303.05486v1) | Sections II-A, III-A | Training with motors briefly off | R | Simulation |
| [Panasonic A6B](https://manualslib.com/manual/2019181/Panasonic-Minas-A6b-Series.html?page=76), [Mitsubishi MR-J4](https://homeappliance.manualsonline.com/manuals/mfg/mitsubishi/mrj4brj.html?p=473) | Section 8-4; section 15.4.3 | Winding brakes are for emergencies | R, on mirror sites | Maker's specification |

## Project files

| File | What it supports | Opened by |
|---|---|---|
| `independent/commercial/studies/landcatch/`: `sim.c`, `study.py`, `rough.py`, `fail.py`, `model.py`, `results/built.json`, `rough.json`, `bounce.json`, `gait.json` | Findings 1 and 2, all block sums | R, V, F. Stored results only, nothing was run |
| `independent/commercial/joint/outside/PARTS.md`, lines 11 to 20 | Brake, gear and force sensor limits | R, V, F |
| `topics/LANDCATCH.md`, `topics/ROBOTSTOP.md`, `topics/FAULTWIRE.md`, `RECOMMENDATION.md` | Contradictions, checked again at about 17:00 | F |
| `docs/rev-e/RACK-STOP.md`, `docs/rev-e/HOLD.md` | Contradictions | R, F (passages on springs, dampers and brakes) |

## Not opened, so not used

- FDA review of ReWalk, C-Leg manuals, the Indego filing K152416 and the Delft review of locking devices.
- Kollmorgen's dynamic braking note. The 2003 short-circuit paper was seen only as an abstract in search results.
- Egorov's 2015 thesis and a Sheffield paper on motors with surface magnets. **These are the best next reading** on magnet damage.
- Two papers on dry-friction isolators and polyurethane heating, a thesis on wire-rope isolators, and a 2004 paper on co-polyesters.

**Search limits.** The shared web search allowance had run out when the final report was written. Two more searches, on measured landings with tied windings and on BirdBot, were refused.
