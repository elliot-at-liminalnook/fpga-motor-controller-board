# Sources for the gears pages

All read on 2026-12-23. **Opened by:** R = a researcher, V = the reviewer, P = the writer of the report, who checked again, S = a second look, C = the corrector, after the [citation audit](../audit/gears.md). Most web pages were read through a tool that returns extracts, not the whole page. Forum videos were not seen.

"Opened" means that an agent opened the source itself. Sources seen only in search results, or that refused us, are at the end.

## The kit and its makers

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) | Static load table, shock and side-load warnings | Still-load figures; 1,200 N·m for the brake cartridge; test shaft not named | R, V, P | Maker's specification |
| Same page | Two chart images | 15:1 is "green" for REV-type motors | R only, by eye | Maker's specification |
| [REV base kit REV-25-2109](https://www.revrobotics.com/rev-25-2109/) | Contents, masses, stock | Shaft REV-21-2813, 3.0 in, 27 g; 3:1 and 5:1 out of stock | R, V, P | Maker's specification |
| [REV rounded hexagon shafts](https://revrobotics.com/.5in-Rounded-Hex-Shafts) | Specifications | Aluminium 7075; no temper stated | R, V, P | Maker's specification |
| [REV brake cartridge REV-21-2131](https://www.revrobotics.com/rev-21-2131/) | Torque, placement, warnings | 16.95 N·m working, 1,200 still; not for long lever arms | V, P | Maker's specification |
| [REV 2:1 cartridge](https://www.revrobotics.com/rev-21-2140/) | Placement note | 2:1 goes nearest the motor; fails at 185 N·m | V, P | Maker's specification |
| REV [3:1](https://www.revrobotics.com/rev-21-2101/), [5:1](https://www.revrobotics.com/rev-21-2103/), [9:1](https://www.revrobotics.com/rev-21-2129/) | Product pages | Mass, price, material, stock | R; V the first two | Maker's specification |
| [REV assembly guide, NEO and others](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors) | Stage order, step 12 | Highest reduction nearest the motor; screws "snug" | R, V, P | Maker's specification |
| [REV assembly guide, NEO Vortex](https://docs.revrobotics.com/ion-build-system/build-guides/maxplanetary-gearbox-assembly/neo-vortex) | Stage order | Same rule | R | Maker's specification |
| REV [system page](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system), [features](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/system-features), [tips](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/assembly-tips-and-tricks), [UltraPlanetary](https://docs.revrobotics.com/rev-crossover-products/ultraplanetary/up-gearbox) | Whole pages | No play, friction, speed or life figure | R | Maker's pages |
| REV [motor comparison](https://docs.revrobotics.com/brushless/neo/compare), [FAQ](https://docs.revrobotics.com/brushless/faq) | Stall torque, 80 A default | Torque the coupler normally sees | R; V the first | Maker's specification |
| REV drawings 21-1135, 21-2100, 21-2101, 21-2104, 21-2106, 21-2108: `docs/datasheets/library/REV-21-*-DR.pdf` | Text of the drawings | 1135: aluminium 7075, 12.7 and 13.75 mm, 4.0 mm hole | R; V and P 1135 | Maker's drawing |
| [WCP load ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings) | Table, safety-factor note | Rival kit: 320 held, 310 failed | R, V | Maker's specification |
| Neugart PLE catalogue, `docs/datasheets/revc/ple.pdf` | Printed pp. 20–24 | Play, stiffness, torques at 15:1, "permitted 1000 times" | R, V, P | Maker's specification |

## Friction

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| Harmonic Drive HPGP 1019652, `docs/datasheets/library/hd_hpg_2014.pdf`, [link](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Projektierungsanleitungen/ED_HPGP_1019652_2014_12.pdf) | pp. 20–23: illustrations 20.2, 21.2, 21.3; tables 22.1, 22.2, 23.1 | Efficiency, cold factor, breakaway and running torque | R, V, P | Maker's specification; curves by eye |
| Harmonic Drive HPG 1019651, `docs/datasheets/library/hd_hpg_us_catalog.pdf` | Tables 26.1, 26.2, 27.1 | Same friction figures | R | Maker's specification |
| [arXiv 2110.01562](https://arxiv.org/abs/2110.01562) | Equation 3, system identification | 0.37 N·m plus 8.8%, one AK80-9 | R, V | Measured |
| [Actuators 2021, 10, 203](https://par.nsf.gov/servlets/purl/10292972) | 3.2, equation 5, comparison table | Friction against speed; printed slope is wrong | R, V | Measured |
| [Zhu and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670722) | Back-drive test | 1 to 2 N·m at 7:1 | R, V | Measured |
| [Yu and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7971415) | Back-drive test | About 0.4 N·m at 8:1 | R | Measured |
| CubeMars [AK80-9](https://www.cubemars.com/product/ak80-9-v3-0-robotic-actuator.html), [AK60-6](https://www.cubemars.com/goods-1147-AK70-10.html), AK10-9 data sheet (local copy) | Back-drive rows | 0.51, 0.2, 0.8 N·m | R, V | Maker's specification |
| [Wang, MIT 2012](https://dspace.mit.edu/handle/1721.1/78190) | **Abstract only** | Gap of up to 17% by driving direction | R, V | Measured |
| [arXiv 2011.02506](https://arxiv.org/abs/2011.02506) | Equation 15 | Forward and backward efficiency | R | Theory |
| [IPPT Reports 1/2026, chapter 3](https://prace.ippt.gov.pl/IPPT_Reports_1_2026_ch3.pdf) | Table 2 | One greased spur tooth pair loses 0.2 to 0.8% in the teeth, and 0.6 to 3.0% in total, at 1.15 to 5.5 N·m and 50 to 500 rpm | R; V partly; C | Measured |

Opened by R but not used for a number: [arXiv 2410.08650](https://arxiv.org/abs/2410.08650), [high-ratio review](https://cris.vub.be/ws/portalfiles/portal/86918899/On_the_potential_of_high_ratio_planetary_gearboxes_for_next_generation_robots_vSubmitted.pdf), [Stocco 2017](https://people.ece.ubc.ca/~leos/pdf/ref/icg2017.pdf), [Berri and others](https://iris.polito.it/retrieve/handle/11583/2837051/412856), [Actuators 2025, 14, 173](https://www.mdpi.com/2076-0825/14/4/173), [qdd100 torque test](https://blog-575.pages.dev/2020/03/25/ground-truth-torque-testing-for-qdd100), maxon gear pages (`docs/datasheets/library/maxon_gear_technology_2014.pdf`).

## Play, stiffness and wear

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| Forum thread 505971, [post 151](https://www.chiefdelphi.com/raw/505971/151), [post 154](https://www.chiefdelphi.com/raw/505971/154), [page 8](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=8) | Posts 151 to 155 | About 2.0° new on "a couple" of units; 15° after about an hour near 75 N·m | R, V, P; C post 154 | User report, one person |
| Same thread, [page 9](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=9) | Posts 172 to 176 | Rival cycloidal gear: 0.3 to 1.2° | R | Vendor claim, user reports |
| [Forum thread 496363](https://www.chiefdelphi.com/t/excessive-backlash-maxplanetary-intermittent/496363) | Posts 1 to 3 | 15 to 20° at 125:1 after overload | R, V | User report |
| Forum threads [497884](https://www.chiefdelphi.com/t/day-of-comp-please-help/497884), [430022](https://www.chiefdelphi.com/t/reducing-backlash-in-hex-gear-bore/430022) | First pages | Ways to tighten a hexagon fit | R | User reports |
| [arXiv 2604.21541](https://arxiv.org/html/2604.21541) | Supplement 5.4.2 | 5 to 50 arcmin at the ankle roll joint | R, V, P | Authors' report, no method |
| [arXiv 2202.12395](https://arxiv.org/abs/2202.12395) | 3.5, 4.5 | 57 hours, 250 ± 30 µrad an hour, printed gear | R, V | Measured |
| [arXiv 2404.05039](https://arxiv.org/html/2404.05039) | II-D | AK80-9 play of 0.15° | R, V | Measured |
| [arXiv 2510.07197](https://arxiv.org/html/2510.07197v2) | V-B | Printed gears: 0.59 and 2.6°, 243 and 202 N·m/rad | R, V | Measured |
| [arXiv 2611.24142](https://arxiv.org/abs/2611.24142) | VI-A to F, Table II | Printed 14:1: 0.311°, 822 N·m/rad | R, V | Measured |
| [arXiv 2504.17249](https://arxiv.org/html/2504.17249) | IV-B to IV-E | Berkeley gear: 22.9 mrad at most, 319 N·m/rad, 60 h | R | Measured |
| [Mechanical Design, 1.4071656](https://doi.org/10.1115/1.4071656), [open copy](https://www.iris.santannapisa.it/retrieve/c966b2af-40d9-4f00-ae12-674c9b95831b/md-25-1816.pdf) | Tables 3 and 4 | Three printed 30:1 gears: 0.53, 0.114, 0.195° of play; 723, 972, 654 N·m/rad | R, C | Measured |
| [arXiv 2611.04334](https://arxiv.org/abs/2611.04334) | Fig. 5 | Running-in raises play, lowers friction | R, V | Measured |
| [arXiv 2410.16591](https://arxiv.org/abs/2410.16591) | V-B | Steel cycloidal: 7.0 arcmin | R | Measured |
| [Tokyo Institute of Technology paper](https://t2r2.star.titech.ac.jp/rrws/file/CTT100885960/ATD100000413/) | Durability | Printed gears broke after 2 and 46 h | R | Measured |
| [How To Mechatronics](https://howtomechatronics.com/how-it-works/what-is-the-best-3d-printed-drive-for-your-next-robotic-project/) | Whole article | Hobby wear test | R | User report |
| [Machine Design 2001](https://www.machinedesign.com/archive/article/21816599/flexible-gears-minimize-gearhead-backlash-for-life) | Whole article | 3 arcmin may grow to 10 to 15 | R, V, C | Trade article, no test cited |

## Strength and failure

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [Forum thread 397835](https://www.chiefdelphi.com/t/look-new-rev-product-max-planetary-gearbox/397835?page=3) | Page 3, post 47 | The shaft is the main limit | R, V, P | Vendor claim |
| [Encyclopedia on 7075](https://en.wikipedia.org/wiki/7075_aluminium_alloy) | T6 and T651 sections, data box | T6 yield 430 to 480 MPa; T651 500 MPa; 2.81 g/cm³; Young's modulus 71.7 GPa, Poisson's ratio 0.33 | V, P, C | Secondary source |
| [Forum thread 442216](https://www.chiefdelphi.com/t/rev-robotics-2023-24-product-releases-updates/442216?page=13) | Post 265 | Cartridges ran to about 30,000 rpm | R, V | Vendor claim |
| Forum threads [494107](https://www.chiefdelphi.com/t/maxplanetary-hex-output-stage-failure-question/494107), [522225](https://www.chiefdelphi.com/t/maxplanetary-durability/522225), [475673](https://www.chiefdelphi.com/t/maxplanatary-vs-versaplanatary/475673), [417117](https://www.chiefdelphi.com/t/planetary-gearboxes-for-falcon-500s/417117) | Posts named in kit.md and REVIEW.md | Breakages at the output; years without failure | R; V 522225, 475673, 417117 | User reports |
| [Forum thread 518014](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014) | Whole thread | Twisted half-inch hexagon shafts, aluminium and steel, on many gearboxes. One user estimates 175 to 231 ft·lb (237 to 313 N·m) for steel shafts twisted by about 60° | R, C | User reports |
| [AZoM on AISI 1018](https://www.azom.com/article.aspx?ArticleID=9138) | Table for cold-drawn steel | Yield 370 MPa | S, C | Secondary source |
| [Published note, OEIS A241026](https://oeis.org/A241026/a241026.pdf) | p. 6 | Torsion constant of a regular hexagon: about 1.0355 × side⁴ | S, C | Theory |
| [arXiv 2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653) | "Regularization for Safe Behaviors", "Limitations" | Broken knee gears, loose hips | R, V | User report in a paper |
| [Set-screw log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue) | Whole page | Set screw lost near 1 N·m on 4 mm | R, V | User report |
| [Collapsed gearbox log](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023) | Whole page | Planet axle slid out | R, V | User report |
| Patents [CN109591045A](https://patents.google.com/patent/CN109591045A/en), [US10969001B2](https://patents.google.com/patent/US10969001B2/en) | Mechanism; background | Slip clutch in a joint; jam by a broken tooth | R, V | Maker's claim |
| Patents [US12228201B2](https://patents.google.com/patent/US12228201B2/en), [US10337561B2](https://patents.google.com/patent/US10337561B2/en) | Background | Falls damage gears; clutch | R, in part | Maker's claim |
| [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | Table 1 row A3; Table 2 item 1.1 | Item 1.1: parts must withstand static and dynamic stress at double weight load. Row A3: a redundant fall-protection device where people cannot be kept from under the axis | R, V, C; P item 1.1 | Official guidance |
| [Carlson thesis](https://digitalcommons.usf.edu/etd/980) | **Abstract only** | Field robots failed every 6 to 20 h | R, V | Collected field data |
| [Machine Design on keys](https://machinedesign.com/motors-drives/article/21834636/shaft-keys-revisited) | Whole article | Loose keys fail under reversal | R | Expert article |
| [Kübler manual](https://www.manualslib.fr/manual/9212/K%C3%BCbler-Sendix-58-Fs2.html?page=47) | p. 47 | Loose sensor coupling must be considered | R | Maker's reading of a standard |
| [arXiv 2010.09308](https://ar5iv.labs.arxiv.org/html/2010.09308) | Gear passages | No broken gear reported since 2018 | R | User report in a paper |

Opened by R for background: [arXiv 2011.03085](https://arxiv.org/pdf/2011.03085), [arXiv 1905.05626](https://arxiv.org/pdf/1905.05626), [MIT Cheetah actuator paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), [Unitree G1 forum report](https://forum.mybotshop.de/t/unitree-g1-edu-g1s-hardware-malfunctioning-mostly-on-arms/1323).

## Our own files

Read by P on 2026-12-23, about 17:00: `joint/outside/data.py`, `PARTS.md`, `boards.py`; `joint/cases/faults.py`; `joint/image/motor.rs`; `studies/legratio/parts.py`; `studies/watcher/watcher.c`; `studies/holdarm/hold.py`; `bench/joints.json` (all under `independent/commercial/`). Also parts of `topics/LEGRATIO.md`, `GEARING.md`, `HOLDARM.md`, `BENCHDAY.md` and `EVIDENCE-MECHANICS.md`. Type: code reading.

## Not opened, so not evidence

- **Search extracts only:** yield of 503 MPa and shear strength of 331 MPa for 7075-T6; the WCP shop price. The report uses none of them. Its shear modulus, about 27 GPa, is worked out from the encyclopedia's data box.
- **Refused, missing or timed out:** the 2018 MIT actuator thesis; the 2012 MIT thesis text; the 2015 paper on directional efficiency; the Carlson thesis text; a US Navy reliability handbook; the MATEC 2025 humanoid actuator paper; the rival cycloidal's product page; a Polish study of gear start-up friction in the cold; the AK10-9 paper from Darmstadt; the drawing of the kit's own shaft.
- **Misleading local names** in `docs/datasheets/library/`: `REV-21-2813-DR.pdf` is an HTML error page. `hd_hpg_2014.pdf` holds the HPGP document. `hd_hpg_us_catalog.pdf` holds the HPG document from the German site.
