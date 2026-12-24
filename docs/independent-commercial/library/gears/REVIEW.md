# Review of the gears files: the shaft and stage-order findings hold, the friction warning is too strong

Written 2026-12-23 by a reader who did not write the four files. Reading and hand arithmetic only. Nothing was measured.

## Verdict

1. **Act on the kit's output shaft first.** It is aluminium, not steel. Our joint model has it wrong. Two makers' pages and the shaft's mass agree.
2. **`friction.md` overstates its main warning.** It says our friction is probably too low at light load. That rests on one gear size. The next size down, in the same document, agrees with our law.
3. **Its "2.4 N·m fixed" should not be used.** The same document lists 1.65 N·m for that gear at the same speed with no load.
4. **`failure.md` and `kit.md` disagree about what breaks first.** `kit.md` has the better case: the shaft, not the 250 N·m socket.
5. **The 2° and 15° play figures are quoted fairly, but they are thin.** Both come from one person. The title of `play.md` states them too firmly.
6. **All four files missed a part of the same kit.** REV sells a brake cartridge with a published *working* torque of 16.95 N·m. Its still-load figure is 1,200 N·m. That is the best evidence we have that a REV still-load figure is not a working rating.
7. **All four missed that our own bench limits would reject the reported gear.** Play passes up to 32 mrad. The reported new gear has 35.

No finding here changes the choice of moteus drives or stop boards.

## Objections that change what is built

### 1. The brake cartridge nobody mentioned

- **What it is:** REV-21-2131, $100, 154 g. It is a clutch that locks the output whenever the input stands still, in both directions, without power.
- **Maker's figures:** 16.95 N·m working torque and 1,200 N·m still load, both at the output, both "no failure" ([product page](https://www.revrobotics.com/rev-21-2131/)). The [load ratings page](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) repeats the 1,200.
- **By hand:** 1,200 ÷ 16.95 = 71. For this part, the still-load figure is 71 times the working one. It is a clutch, so the ratio does not carry over to gears.
- **It does not solve our holding problem.** Our load of 17.28 N·m is just above its working torque if it sits at the output. The maker also advises against long lever arms.
- **At the motor it would carry only** 17.28 ÷ 15 = 1.15 N·m. But there it holds nothing if a gear breaks, like our present brake.
- **What to correct:** `kit.md` says the maker publishes no running torque. That is true for the gear cartridges and the socket. It is not true for the whole system.

### 2. The shaft is the weak part, and the margin may be nothing

- The [shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts) says aluminium 7075 and lists REV-21-2813. The [kit page](https://www.revrobotics.com/rev-25-2109/) lists that shaft, 3.0 in long and 27 g.
- **A second check by mass.** The stock drawing REV-21-1135-DR shows a 4.0 mm hole right through, which the files did not mention. Area is about 140 − 12.6 = 127 mm². Times 76.2 mm is 9.7 cm³. At 2.81 g/cm³ that is 27 g, the maker's figure. In steel it would be 76 g.
- **Strength.** `kit.md` first started permanent twist at 277 to 290 MPa, from strengths seen in search extracts (since corrected). An [encyclopedia page citing ASM](https://en.wikipedia.org/wiki/7075_aluminium_alloy) gives 430 to 480 MPa as the minimum for T6. The low end gives 0.577 × 430 = 248 MPa.
- By hand, 248 MPa × 402 mm³ = 100 N·m. **So our 105 N·m stop may already twist the shaft for good.** `kit.md` calls it "about the edge".
- The temper is still not stated by the maker. The round-bar formula is an approximation for a hexagon. We could not open a source for the exact one.

### 3. A soft shaft and more play together can trip our own rule

`play.md` works out when the rule "motor and joint angle disagree" trips. It uses the old stiffness. `kit.md` gives the new one. Nobody put them together. The board's limit is 0.065 rad (`joint/outside/boards.py`, line 26).

| Load | Twist at 640 to 760 N·m/rad | With half of 35 mrad play | With all of it |
|---|---:|---:|---:|
| 17.28 N·m, holding | 23 to 27 mrad | 40 to 45 | 58 to 62 |
| 34.56 N·m, peak | 45 to 54 mrad | **63 to 72** | **80 to 89** |

- **So a healthy kit joint could stop itself at normal peak load.** The code compares the two angles directly and does not subtract twist (`studies/watcher/watcher.c`, line 47). It stops after two bad comparisons in a row.
- It also assumes 65 mm of free shaft and a gear of 1,614 N·m/rad, which is itself borrowed.
- A short steel shaft removes most of the twist. Do that before widening the limit.

### 4. Our bench day would reject the gear on arrival

`topics/BENCHDAY.md`, pass marks, as read at review time, passes play up to 0.032 rad, fixed friction from 0.2 to 1 N·m, and stiffness from 700 to 2,700 N·m/rad.

- The reported play of 35 mrad fails.
- A gear with the maker's 1.1 or 1.8 N·m of fixed friction would also fail.
- The kit shaft at full length gives about 640 to 760 in series, so stiffness may fail too.
- `kit.md` names the stiffness limit. No file names the other two. Decide beforehand whether "fail" means a bad gear or a wrong prediction.

### 5. The stage-order rule has an exception

- Two files say the maker wants the highest reduction nearest the motor. **Upheld** for 3:1 with 5:1 ([assembly guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors)).
- The [2:1 cartridge page](https://www.revrobotics.com/rev-21-2140/) says the opposite for that stage. It goes nearest the motor because it is the weakest.
- This matters for the 8:1 and 10:1 options in `topics/LEGRATIO.md`. There the 4:1 or 5:1 stage does sit at the output. So the 240 N·m for 10:1 in `studies/legratio/parts.py` is right, and only the 15:1 row needs changing.

## Claims checked

"Finding" is the number in that file.

| File | Finding | Claim | Verdict | Our evidence |
|---|---|---|---|---|
| friction | 1 | AK80-9: 0.37 N·m plus 8.8%, 95% of errors under 0.39 N·m | **Upheld** | [2110.01562](https://arxiv.org/abs/2110.01562), equation 3 and the text after it. Note that the error band is as large as the fixed term |
| friction | 2 | The paper gives less friction when lowering: 1.74 against 2.07 N·m | **Upheld** | Equation 3 ties gear friction to motor current. (0.37 + 1.52) ÷ 1.088 = 1.74. `motor.rs` uses the gear's torque both ways |
| friction | 3 | Maker's back-driving torque 1.1 and 1.8 N·m at 15:1 | **Upheld** | HPGP document 1019652, tables 22.1 and 22.2, page 22 |
| friction | 4 | Size 20: about 78, 85 and 94% at 10, 17 and 100 N·m | **Upheld**, by eye | Same, illustration 21.3, page 21 |
| friction | answer 1, 2 | Our law is probably too low at light load | **Corrected** to "inside the spread" | Size 14 in the same document agrees with our law. See below |
| friction | answer 3 | The loss looks like 2.4 N·m plus 4% | **Refuted as a law near zero load** | Table 23.1, page 23: 11 N·cm × 15 = 1.65 N·m at 3,000 rpm with no load |
| friction | 5 | Cold factors 0.92 at half load and 0.5 at a tenth, at 0 °C | **Upheld** | Illustration 20.2, page 20 |
| friction | design advice | Twice the friction covers the cold | **Corrected**: only near full load | At 3.2 N·m its own finding 5 gives 8.4 N·m. Twice our law gives 2 × (0.61 + 0.38) = 2.0 |
| friction | 6 | Equation 5 of the Actuators paper has a wrong slope | **Upheld** | The paper prints 0.14ω. Its own table gives 4 N·m at 330 deg/s |
| friction | 7 | One-stage actuators run from 0.2 to 2 N·m | **Upheld** | CubeMars pages: 0.2 and 0.51. AK10-9 sheet: 0.8. [Zhu](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670722): 1 to 2 |
| friction | 8 | Efficiency there uses commanded torque | **Upheld** | [2611.24142](https://arxiv.org/abs/2611.24142), section VI-A; [2510.07197](https://arxiv.org/html/2510.07197v2) |
| friction | 9 | Gap of up to 17%, worse when the large gear drives | **Upheld**, abstract only | [MIT thesis record](https://dspace.mit.edu/handle/1721.1/78190) |
| friction | 11 | A rough gear in the cold can pass the brake test | **Corrected**: possible, but the numbers are weak | Uses the refuted 2.4 N·m, and 1.5 times cold friction where finding 5 says about 3 at light load. The two errors pull opposite ways |
| friction | 12 | Greased spur mesh 99.2 to 99.8% | Partly checked | The text shows values in that range. Conditions were not matched row by row |
| play | 1 | About 2.0° new, half in the hexagon | **Upheld as a quote.** Low confidence | [Post 154](https://www.chiefdelphi.com/raw/505971/154): "a couple" of units, no method, two 5:1 stages |
| play | 2 | About 15° after about an hour near 75 N·m | **Upheld as a quote.** Low confidence | [Post 151](https://www.chiefdelphi.com/raw/505971/151). He says it fits most teams' experience with arms. In post 154 he suspects another cause. `play.md` gives only the second remark |
| play | 3 | 15 to 20° at 125:1 after overload | **Upheld** | [Thread 496363](https://www.chiefdelphi.com/t/excessive-backlash-maxplanetary-intermittent/496363), posts 1 to 3. No resolution |
| play | 5 | AK80-9 measured at 0.15° | **Upheld** | [2404.05039](https://arxiv.org/html/2404.05039), section II-D |
| play | 6 | From 5 to 50 arcmin in service | **Corrected**: not a clean before and after | [2604.21541](https://arxiv.org/html/2604.21541): 5 is an average for the gearbox. 50 is for the roll joint, which also takes locking knocks |
| play | 7 | 250 ± 30 µrad an hour, 57 hours | **Upheld** | [2202.12395](https://arxiv.org/abs/2202.12395), lifecycle section |
| play | 8 | 14:1 printed gears: 2.6° and 0.311°, 202 N·m/rad | **Upheld** for the rows we opened | 2510.07197 and 2611.24142. The three 30:1 rows were not opened |
| play | 9 | Neugart play and stiffness | **Upheld** | PLE catalogue, characteristics table |
| play | 10 | Shaft is aluminium | **Upheld and strengthened** | Objection 2 |
| play | 11 | Running-in raises play, lowers friction | **Upheld** for direction | [2611.04334](https://arxiv.org/abs/2611.04334), Fig. 5. The 0.4 to 1.6 arcmin is an axis range, not a start and end |
| play | 14 | 3 arcmin may grow to 10 to 15 | **Upheld as a claim** | The article gives it as an example, without a test |
| failure | 1, 2 | Impacts broke knee gears; hips loosened or sensors drifted | **Upheld** | [2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653) |
| failure | 3 | Set screw backed out at about 1 N·m on 4 mm | **Upheld** | [Builder's log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue). It was a spur gear on the shaft |
| failure | 4 | A patent describes a slip clutch in a robot joint | **Upheld** | [CN109591045A](https://patents.google.com/patent/CN109591045A/en). No torque figure |
| failure | 5 | A planet axle slid out | **Upheld**, printed PETG gear | [Builder's log](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023) |
| failure | 6 | REV and WCP still-load figures | **Upheld** | Both makers' pages |
| failure | "Our numbers" | Weakest part is the 250 N·m socket; Card 1 expects a break there | **Refuted for the kit as sold** | The shaft yields near 100 to 111 N·m by hand, and breaks below 250 by `kit.md`'s sums |
| failure | "Evidence for it" | Still-load strength is 14 times the holding load | **Corrected**: about 6 times, to first permanent twist | 100 ÷ 17.3 = 5.8 |
| failure | 7 | PLE figures at 15:1 | **Upheld** | Catalogue rows: 35, 44, 70, 88 and 93, 110, 176, 220 N·m |
| failure | 9 | A broken tooth can jam a planetary gear | **Upheld** as a patent's claim | [US10969001B2](https://patents.google.com/patent/US10969001B2/en) |
| failure | 11 | Field robots failed every 6 to 20 hours | **Upheld**, abstract only | [Thesis record](https://digitalcommons.usf.edu/etd/980) |
| failure | 12 | Insurers ask for twice the load, so 34.6 N·m | **Corrected**: the text also covers moving loads | DGUV FBHM-005, Table 2 item 1.1: static *and dynamic* stress at double weight load. A brake stop with twice the load belongs in that sum. We have no figure for it |
| kit | 1, 2, 3 | Still-load figures, stage order, green chart | First two **upheld**, with the 2:1 exception. Chart not checked | Objection 5 |
| kit | 4 | A NEO at 144:1 reaches 216 N·m | **Upheld** as arithmetic | [REV comparison](https://docs.revrobotics.com/brushless/neo/compare): 3 N·m and 160 A |
| kit | 5 | Key shear of 88 MPa at 7 N·m | **Corrected**: shear is not the worst stress | A 2 mm key bears on about half its height. 1,750 N ÷ (1 mm × 10 mm) = 175 MPa of side pressure. The 10 mm length is assumed |
| kit | 6 | Cartridges ran to about 30,000 rpm | **Upheld** as a vendor claim | [Post 265](https://www.chiefdelphi.com/t/rev-robotics-2023-24-product-releases-updates/442216?page=13) |
| kit | 7 | REV's representative called the shaft the limit | **Upheld**, less specific than it sounds | [Post 47](https://www.chiefdelphi.com/t/look-new-rev-product-max-planetary-gearbox/397835?page=3) does not name the kit shaft's material |
| kit | 8 | Shaft alone 902 to 1,239 N·m/rad; 640 to 760 with the gear | **Upheld** as arithmetic | Recalculated |
| kit | 10 | Breakages cluster at the output | **Upheld**, few cases | [Durability thread](https://www.chiefdelphi.com/t/maxplanetary-durability/522225): one mount, one socket, one loose shaft screw |
| kit | 11 | If rated like a PLE060, only the stop and landing fail | **Corrected** | The drive limit of 75 N·m also exceeds the PLE060's 70 N·m maximum |
| kit | 12 | 3:1 and 5:1 out of stock | **Upheld** for the 5:1. The 3:1 page is unclear | The 3:1 page's data says out of stock, but it shows an order button |

## Why the friction warning is too strong

`friction.md` compares our 15:1 gear with the maker's size 20. Size 14 is as fair a match.

| | HPGP size 14 | REV kit | HPGP size 20 |
|---|---:|---:|---:|
| Mass | 0.51 kg | 0.58 kg | 1.5 kg |
| Rated torque at 15:1 | 12 N·m | none published | 32 N·m |
| Average torque at 15:1 | 20 N·m | none published | 70 N·m |

Loss read by eye from illustration 21.2, about ±2 points of efficiency:

| Output torque | Size 14 | Our law | Size 20 |
|---:|---:|---:|---:|
| 10 N·m | 85%, so 1.8 N·m | 1.8 N·m | 2.8 N·m |
| 17.3 N·m | 88%, so 2.4 N·m | 2.7 N·m | 3.1 N·m |

- **Our law lies between the two sizes, or on the smaller one.** The file's table shows only the larger.
- Breakaway friction is still higher than ours in both sizes: 1.1 and 1.8 against 0.69 N·m. So a wider random range is fair. "Probably too low" is not shown.
- The maker adds a warning that the file left out: do not count this friction as margin for holding a load (page 22).
- For Card D, use 1.1 and 1.8 N·m fixed, both published, instead of 2.4.

## Contrary evidence the files missed

- **The brake cartridge** (objection 1).
- **For the kit:** in a [comparison thread](https://www.chiefdelphi.com/t/maxplanatary-vs-versaplanatary/475673), one user says overload usually damages the shaft, not the gearbox. That supports changing the shaft and keeping the gear.
- **Against the kit:** one user reports a bearing failure in a climber winch after little use ([thread 417117](https://www.chiefdelphi.com/t/planetary-gearboxes-for-falcon-500s/417117), post 16). `play.md` cites that thread but not this post.
- **`failure.md` could not open the forum.** `kit.md` did. So `failure.md`'s "forum evidence unknown" is out of date.
- **The steel error has spread.** `library/guesses/mechanics.md` line 188 and `library/guesses/rank.md` line 116 still use 3,100 N·m/rad. `library/guesses/REPORT.md` already has aluminium.

## Are the claimed contradictions with our pages real?

- **Real:** the steel shaft in `joint/outside/data.py`; the 240 N·m limit for 15:1; `LEGRATIO.md` judging REV by breaking load and Neugart by permitted load; Berkeley play listed as unknown.
- **Real but small:** 1.24 N·m of friction on the "heavy joint". It is right for the older 9:1 joint. The label is what misleads.
- **Not a contradiction:** play of 2 to 30 mrad against one forum report. It is a good reason to widen the range, not proof that the range is wrong.
- **Overstated:** `HOLDARM.md` on the hanging arm. It rests on finding 11 of `friction.md`.

## What we did not check

- **Web search was used up,** so we could not look for new contrary tests. We only opened known pages.
- Most web pages were read through a tool that returns extracts. Forum videos were not seen.
- REV's compatibility chart is an image. We did not view it.
- Not opened: the three 30:1 gears in `play.md`, the Tokyo durability paper, the Kübler manual, the machine-key article, two of the four patents, and arXiv 2011.02506.
- Neugart input speeds, and the service-life footnote.
- The simulated 84 and 111 N·m were taken as given.
- Nothing here says how the real gear behaves. **The first bench card, play and friction by hand with no motor power, is still the right next step.**
