# Second review 3 of 3, area "open": does each change matter?

**Buy moteus as planned. Of six proposed changes, one stands as written in substance, three stand in a smaller form, and two change nothing.** The distance change needs the most care: read as a replacement, "2.1 m" gives no more room than today's rule.

Desk review of [REPORT](REPORT.md), 2026-12-23. I assumed each finding was true and asked what its change does. I read our own pages, code and saved vendor copies. I opened no web page, ran nothing and measured nothing. I did not read the other second reviews of this area. I did read the counted second looks of [field](../field/SECOND.md), [fall](../fall/SECOND.md) and [orders](../orders/SECOND.md), because they rule on the same firmware, brakes and counters.

**Limp:** no torque. **Pin:** our saved copy of the maker's source, commit `dfd74db`.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| Finding | The change | Verdict | Main reason |
|---|---|---|---|
| Change 1, finding 2 | No timer break as the stop in a moteus fork | **Not upheld** as a change | True, but none of our main pages proposes one. FORK.md already cuts both lines |
| Change 2, finding 3 | Firmware 1.2.1 or newer, record the hash, pin for patched joints | **Uphold** | Three pages still say 1.1. Same rule as the field area: count it once |
| Change 3, finding 5 | Knee and hip-roll brakes first | **Not upheld** | Our own runs also lose the robot with a limp hip pitch or ankle pitch |
| Change 4, finding 6 | Plan 2.1 m, not 1.76 m | **Uphold with correction** | Add it to today's distance. Do not replace today's distance with it |
| Change 5, finding 9 | Archive moteus now | **Uphold with correction** | Most is already saved. Release 1.2.1 is not. Keep the archive private |
| Change 6, finding 10 | Fix the licence records | **Uphold with correction** | NOTICE.md now tells readers how to hand out a file that it should tell them to keep |
| Change 6, finding 11 | Ask SnapEDA before a public fork | **Uphold with correction** | Cheaper: swap four connector drawings for KiCad's own |
| Finding 1 | No open robot holds without a program | Not upheld as a change | Supports the plan. Nothing to build differently |
| Finding 4 | No watchdog, no over-current code in moteus | Not upheld as a change | WATCHDOG.md and CURRENTCHECK.md are built on this |
| Finding 7 | SOLO has a torque-off input | Not upheld as a change | One table cell in MARKET.md. No reason to buy it |
| Finding 8 | Holding a pose loads joints more in a fall | Not upheld as a change | No change is named, and its flange is a bench sensor |
| Finding 12 | Failures are wires, screws, heat, falls | Not upheld as a change | No rates, and no action named |
| Card A | Test clocks over their wrap | **Uphold with correction** | Stop board already tested. Three known spots remain |
| Card B | Make the reset lead fail safe | **Not upheld** | Its reason is out of date: the stop board reads the lead while running |
| Card C | Brakes open or closed in a fall | Not upheld as a priority | A joint without supply cannot keep its brake open |
| Card D | Open each wire on the bench | **Uphold** | Our 128 breaks were on paper only |

## Details

### Change 2: firmware

- The old words are still in `EVIDENCE-DRIVES.md:57`, `ARCHITECTURE.md:212` and `topics/PACKAGE.md:24`.
- A builder who follows them could load 1.1.0 or 1.1.1, which the report says the maker marks erroneous.
- **It does not fix everything.** The field area found that 1.2.1 still has a possible current step near zero, and that only the pin cures it. So 1.2.1 is a floor, not a clean version.
- **Known gap:** the field area found that `topics/FIRSTJOINT.md` runs an n1 without a firmware step. The rule needs a place in that list.

### Change 3: which brakes first

- Our stepping runs, drive limp, rule "undo or finish" (`studies/stepping/results/dropconfirm.json`, our simulation, six robots, both legs added, of 48):

| Limp joint | Still up |
|---|---:|
| Knee | 0 |
| Hip roll | 0 |
| Hip pitch | 4 |
| Ankle pitch | 14 |
| Ankle roll | 45 |
| Hip yaw | 48 |

- On one leg that carries the whole robot, no brake meant 12 of 12 falls at the hip, at the knee **and** at the ankle (`topics/WHOLELEG.md`, first table).
- TOLEBI's robot weighs 100 kg and, says [robots.md](robots.md), its program was trained for such faults. Ours is neither. Our own model should count for more here.
- **New failure if adopted:** a builder may leave the hip pitch or ankle pitch without a brake.
- `RECOMMENDATION.md:71` already says "every loaded joint". Keep it. As an order of *tests*, knee and hip roll first is fine, and the fall area already says so.
- Nothing changes for the first joint, which is not a leg.

### Change 4: distance

- **No project page uses 1.76 m.** My search found it only in this area's own [robots.md](robots.md). The rule in force is "a body height plus an arm's length" (`topics/ROBOTSTOP.md:226`).
- **That rule is already about 2.1 m.** By hand from `openstack/robot/make.py`, legs straight:
  - height: 0.60 m above the trunk's origin + 0.06 + 0.05 + 0.35 + 0.35 + 0.06 m below it = 1.47 m;
  - arm: 0.27 + 0.22 + 0.15 = 0.64 m;
  - sum: 2.11 m.
- **The two distances cover different things.** One is how far a falling robot reaches. The other is how far a person walks before the robot is still: 1.6 m/s × 1.3 s = 2.1 m.
- For a person who walks towards the robot they add up: 2.1 + 2.1 = **4.2 m** from where that person is when the stop begins.
- The 1.3 s belongs to another robot. In our runs the first falls under our rule also came 1.3 s after the stop, but that is not our stopping time. **We have not published how long our robot takes to stand still.** One of its steps lasts 1.87 s (`topics/STEPPING.md`, pace table).
- **Correction:** keep today's rule for people standing still. Add the walking distance for people who may approach. Mark both as estimates, not a safety distance. Then read our own time to stand still from the saved runs, if they hold it.

### Change 5: archive

- **Already saved:** `independent/commercial/vendor/` holds the pin with firmware and board files. `vendor.lock` names the commits. `emulator/dependencies.tsv` lists the build's downloads with hashes, and notes one that was not fetched.
- **Missing:** the copy is one commit without release tags. Release 1.2.1, which change 2 asks for, is not in it. The folder is outside Git, so by default it exists only where somebody ran the script.
- **Smallest useful change:** save the 1.2.1 program and its bootloader with checksums, and copy the vendor folder to a second disk. `topics/PATCHREVIEW.md:111` already asks for both release files, without naming the version. The download needs the owner's yes under the project rules.
- **New problem if done carelessly:** a public mirror of the board folder runs into finding 11. SnapEDA is named in 54 files under `hw/` by my count. Keep the archive private.
- **What it does not fix:** the likelier supply problem is the processor. `topics/SUPPLY.md` reports a 52-week wait. Saved files do not make chips. Spare drives do, and that page already advises them.

### Change 6a: licence records

- I opened the headers. `usbd_core.c` in ODrive names SLA0044. `stm32f4xx_tim.c` in VESC names ST's Liberty V2 licence. `adapters/vesc/build.sh` compiles that file and seven more into `libvesc*.so`.
- **This matters because of one row.** `NOTICE.md` says that anything built with VESC, "including `libvesc*.so`", may be handed out with its source under the GPL. If the finding is right, that row invites a mistake.
- **Smallest fix, three lines in NOTICE.md:** do not hand out `libvesc*.so` for now; ODrive is MIT except nine ST files; add ST's BSD notice to the moteus row.
- **Leave `vendor.lock` alone.** Its column is headed "license (as stated upstream)", and MIT is what ODrive states.
- Git tracks no `.so`, `.elf` or `.bin` file on this branch, so nothing needs to be withdrawn here.
- No effect on what is built or bought. The legal effect is not mine to judge.

### Change 6b: SnapEDA

- On c1, r5 and x1 the links name the same four parts, **all connectors**: JST S3B-PH-SM4-TB, S6B-ZR-SM4A-TF and SM07B-GHS-TB, and the XT30PW-M power plug.
- **KiCad's own library has a footprint for each.** I found all four by name in the installed library (`Connector_JST`, `Connector_AMASS`).
- **Cheaper than asking:** replace the four drawings when a fork starts, then compare pads and pin numbers with the connector data sheets. The question to SnapEDA then falls away for the current board files.
- **A trap the report misses:** a public copy of the *whole* moteus repository carries every board and old revision, not 8 files. For firmware work, publish patches, as we do now, or leave out `hw/`.
- No fork is planned, so this is a note in `topics/FORK.md`, not a task.

### Change 1: timer break

- `topics/FORK.md` cuts both the enable and the all-off line, and explains why one alone is not enough.
- `VETO.md` says a timer stop input is not possible on moteus as built.
- I searched our pages for "break input", "timer break" and "BKIN". Outside this area's folder there was no hit. The idea was born and withdrawn here.
- Useful remainder: one line in FORK.md, "do not use a timer break, it shorts the windings", so that nobody proposes it again.

### Finding 8 and card C: brakes in a fall

- The 100 N·m flange is a force sensor for the bench joint (`joint/outside/PARTS.md`). It is not a robot part. Comparing it with a falling robot says nothing about the robot's gear.
- The brakes close when they lose current. Once a branch is cut, no rule can hold them open or make the drive damp.
- ROBOTSTOP already says not to close all brakes on a stepping robot. The fall area dropped the same finding and kept a card for it. Do not run it twice.

### Card A: counters

- **Stop board: done in emulation.** `topics/BOARDFIRMWARE.md` lists "clock counter goes round", 3,000 steps, no difference. The code subtracts with wrap-around (`fw/stopboard.c:176`).
- **Drive current check:** the patches area found its wrap correct.
- **Known faults that remain:** the order counter in `studies/watchmore/rules.c:25-26`, our sender `studies/image/image.rs:56`, and the self-check's counter, which is in no image we recommend.
- **Correction:** test those three instead of searching everything again. Light, medium.

### Card B: reset lead

- The report says that a broken lead "is silent today". That matches the older `topics/RESETSTOP.md:128`.
- `topics/STOPBOARD.md` replaced it: a good lead sits at 86 to 93% of 3.3 V, a broken one at 0%. Its table says "weaker, at once" for a broken lead.
- The board's program closes the brake on such a reading (`fw/decide.h:82`).
- **New failure if built:** a powered circuit at each drive that resets it when the lead opens. A loose plug would then drop the load for 24 to 32 ms until the brake grips. Today the brake closes while the drive still holds.
- **Cheaper:** correct RESETSTOP.md:128, and pull the lead in card D.

### Finding 7: SOLO

- `MARKET.md:89` should say "maker says hardware; not shown". That is the whole change.
- The PICO costs €89, and the moteus-r5 $89, on the same table. SOLO's inside is not shown, so it would weaken the reason we chose an open drive.

## Text repairs worth making

These change no action: `topics/ROBOTS.md:71` (Reachy 2 cuts motor power), `topics/SUPPLY.md:22` (Tinymovr licence), top `README.md:150` (three GPL headers; I confirmed the notice is there), `OPEN-HARDWARE.md:59`. For `OPEN-HARDWARE.md:109`, keep "hold": ROMOMO's 44 N·m was measured turning, and its files are incomplete.

## What I did not check

- Every outside page: change log, papers, SOLO manuals, SnapEDA's terms. I took the report's reading as true.
- Whether KiCad's four footprints match the maker's pad for pad.
- Whether another branch or machine already holds release 1.2.1.
- The licence text of KiCad's library.
