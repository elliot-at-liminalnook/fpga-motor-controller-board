# Our MIT project may build on moteus, but not on ODrive or VESC firmware as if their labels covered every file

> Corrected 2026-12-23 after the [review](REVIEW.md), the [second review](SECOND.md) and the [citation audit](../audit/open.md). Where a page differs from [REPORT.md](REPORT.md), use the report.

**moteus is the cleanest base we have.** Its code and mjlib are Apache-2.0, a permissive licence with a patent grant. We may change it, sell it and publish our patches if we keep the notices and mark changed files.

**Two labels in our records are too simple.** ODrive 0.5.6 is called MIT and VESC firmware is called GPL. Both trees also hold files from the chip maker ST. ST's terms for those files forbid placing them under MIT, Apache, BSD or GPL terms, and forbid running them on anything but ST processors.

**We found nothing in our branches that this blocks.** By file name, the main study branch and the site branch hold no compiled program, and the vendor trees are downloaded and not stored. The problem starts when somebody hands out a compiled ODrive or VESC library.

**Our notice page is good, but our records need seven small changes.** They are listed [below](#what-to-change).

This is a reading of licence texts on 2026-12-23. It is **not legal advice**, and nobody with legal training has checked it.

## Four terms

- **Permissive licence:** you may do almost anything if you keep the notices. MIT, BSD and Apache-2.0 are of this kind.
- **Copyleft:** if you hand out a changed version, you must offer its source under the same licence. GPL-3.0, CC BY-SA and CERN-OHL-S are of this kind.
- **Notice:** the copyright line and licence text that must travel with a copy.
- **Convey or distribute:** give a copy to somebody else. Most duties below start only then.

## What a public MIT repository may include

| Material | May it be in our repository? | What must go with it |
|---|---|---|
| Our own code and text | Yes, as MIT | Our MIT text |
| Patches to moteus or mjlib | Yes, as Apache-2.0, not MIT | Apache text, kept notices, a "changed by" line in each changed file (section 4(a) to (c)) |
| A compiled moteus image | Yes | The Apache text **and** ST's BSD-3-Clause notice (finding 2) |
| Code written for the VESC firmware | Yes, in its own folder as GPL-3.0-or-later | GPL text, and the complete source with any program (sections 4 to 6) |
| A compiled VESC program | **Do not hand out until finding 4 is settled** | – |
| ODrive's own files | Yes, as MIT | Its MIT text and copyright line |
| ODrive's ST USB files, or an ODrive image as "MIT" | **No** (finding 3) | – |
| ODrive's `dfuse` tool | **No.** Its own note says its licence is unclear (finding 5) | – |
| SimpleFOC | Yes, as MIT | Its MIT text and copyright line |
| BAM friction models | Yes, as Apache-2.0 | Same as moteus |
| CC BY 4.0 data | Yes, under CC BY and not MIT | Author, licence link, source link, whether changed (section 3(a)(1)) |
| CC BY-SA data or drawings | Yes, kept separate | The same. A changed version stays CC BY-SA (section 3(b)) |
| CC BY-NC-SA pictures from the mjbots blog | Leave them out | Section 4(c) bars mainly commercial use, which MIT would allow |
| Data with no stated licence | **No copy.** Link to it, and publish our own results | – |
| Boards that use KiCad's own part library | Yes, under any licence | Nothing for the board. A copied library stays CC BY-SA 4.0 |
| Boards that use SnapEDA parts | Yes, with a limit of 10 part files (finding 8) | Nothing for the board. Section 5.1(a) bars uploading part files to another website |

"Yes" means that the licence text allows it. It does not mean that no patent or trademark stands in the way.

## What this would change in our design

1. **Keep moteus as the base.** The licence check supports the current advice.
2. **Never move VESC code into the moteus patches.** Apache code may go into a GPLv3 program. The reverse is not allowed ([Apache Foundation](https://www.apache.org/licenses/GPL-compatibility.html)).
3. **Keep ST's USB library out of the stop boards and Revision E.** With an ST processor, ST's driver layer (HAL) is BSD-3-Clause and is fine. Its USB library is not. Use a separate USB chip or a USB library with a permissive licence.
4. **Pick the hardware licence before the first board file is published.** We suggest **CERN-OHL-P-2.0** for the stop boards, so that anyone can build the safety part. Choose CERN-OHL-S-2.0 if improvements must come back. The owner decides this.
5. **Give our boards and programs our own names.** Say "for use with moteus" only as a true description.

## What to change

These files belong to other sessions. This page changes none of them.

| # | File | Suggested change |
|---|---|---|
| 1 | `independent/commercial/NOTICE.md:13` | Add: a moteus image also needs the BSD-3-Clause notice of STMicroelectronics |
| 2 | `independent/commercial/NOTICE.md:14,26` | Add: 20 ST driver files under ST Liberty V2 are inside. Do not hand out `libvesc*.so` until this is settled |
| 3 | `independent/commercial/NOTICE.md:28` | Replace "MIT" by "MIT, except ST's USB library (SLA0044), other ST and Arm files, FreeRTOS and `dfuse`" |
| 4 | `independent/commercial/NOTICE.md`, first table | Add a row: a compiled ODrive or SimpleFOC library needs their MIT notices, which are in none of our notice files |
| 5 | `independent/commercial/vendor.lock` | Add a column "also contains". Record mbed-os 5.13.4 and the mjlib commit that the firmware really uses (finding 6) |
| 6 | Our moteus patches | Each patch should add one line to every maker's file it changes: "Changed by an independent study, 2026" |
| 7 | `README.md:150`, `docs/reference/README.md:9` | Say that the firmware files in the community VESC folder are GPL (finding 7) |

## Findings

### 1. moteus and mjlib allow our whole plan

- **Claim:** we may change, publish and sell work based on moteus, and keep changes private if we wish.
- **Value:** four duties when we pass it on. Give the licence (4(a)), mark changed files (4(b)), keep notices (4(c)), pass on a NOTICE file if there is one (4(d)). We found no NOTICE file in either tree. Section 3 grants patent rights from contributors, and ends them for anyone who sues over the work. Section 6 grants no right to the names.
- **Source:** `vendor/moteus/LICENSE` and `vendor/mjlib/LICENSE`, sections 3 to 6. `vendor/moteus/README.md`, "License" and "Trademark". Also [the licence online](https://www.apache.org/licenses/LICENSE-2.0.html).
- **Type:** code reading. **Confidence:** high, because the full text is in the tree at the locked commit.
- **Affects:** `RECOMMENDATION.md`, `FIRMWARE.md:136-137`, `NOTICE.md`.

**Gap in our patches.** None of our patches that change the maker's files adds a "changed" line inside those files. The newer ones say so in the patch heading. A patch shows its own changes, so the published patches are probably fine. A full source tree made by applying one would not meet 4(b).

### 2. A compiled moteus image needs a second notice

- **Claim:** the Apache text alone is not enough for a compiled image.
- **Value:** all 181 files that we counted in the STM32G4 driver folder carry ST's BSD-3-Clause terms. So does `fw/stm32g4xx_fdcan_typedefs.h` in moteus itself. BSD clause 2 asks for the notice in the documents that go with a binary. We found no SLA0044 text in the mbed folders we counted.
- **Source:** mbed-os 5.13.4 with the maker's `stm32g4.patch`, as fetched by the maker's build ([rule file](https://raw.githubusercontent.com/mjbots/rules_mbed/1f8d9d36a60c302b8b3aab146118163bc638742d/tools/workspace/mbed/repository.bzl)). [mbed-os licence list](https://raw.githubusercontent.com/ARMmbed/mbed-os/mbed-os-5.13.4/LICENSE.md). [BSD-3-Clause](https://raw.githubusercontent.com/spdx/license-list-data/main/text/BSD-3-Clause.txt).
- **Type:** code reading. **Confidence:** high that such files are offered to the build. Medium on which of them end up in the final image, because we did not read a link map.
- **Affects:** `NOTICE.md:13`, `topics/IMAGE.md`.

The compiler's own run-time parts were not checked.

### 3. ODrive 0.5.6 is not wholly MIT

- **Claim:** ODrive's own code is MIT, but its firmware build includes ST's USB library under a licence that is not open source.
- **Value:** nine files name ST's licence SLA0044. The build file lists four of its source files. Clause 4 says that the software must run "solely and exclusively" on processors made by or for ST. Clause 5 bans any use that would put it under open-source terms, and names GPL, Apache, BSD and MIT.
- **Source:** `vendor/ODrive/Firmware/ThirdParty/STM32_USB_Device_Library/` (file headers); `vendor/ODrive/Firmware/Tupfile.lua:207-217`; [SLA0044 revision 7, February 2026](https://www.st.com/resource/en/license/SLA0044_SE-MW.pdf), clauses 1 to 5. ST's own [licence table for this chip family](https://raw.githubusercontent.com/STMicroelectronics/STM32CubeF4/master/LICENSE.md) lists the driver layer as BSD-3-Clause and the USB library as SLA0044.
- **Type:** code reading. **Confidence:** high on the files and on today's clauses. Medium on what applied when ODrive copied them: the headers point to a web address, and we read only revisions 6 and 7.
- **Affects:** `OPEN-PATH.md:87`, `CONTROLLERS.md:281`, `NOTICE.md:28`, `vendor.lock`.

**Our own use is smaller.** The build script of our ODrive adapter puts the USB header folders on its search path. It compiles none of the USB source files. So the adapter is not shown to break clause 4, but its library should not be called pure MIT.

### 4. VESC firmware mixes GPL code with ST files that forbid the GPL

- **Claim:** the VESC tree has a licence conflict that we cannot cure, only avoid.
- **Value:** 20 driver files name "MCD-ST Liberty SW License Agreement V2". They are stored twice, so a search shows 40. Clause 4 limits them to ST processors. Clause 5 bans open-source terms and names the GPL. GPL section 10 bans "further restrictions", and section 12 says that whoever cannot meet both sets of terms may not convey the program at all.
- **Our exposure:** `adapters/vesc/build.sh:41` compiles eight of these files (`tim`, `adc`, `dma`, `rcc`, `iwdg`, `exti`, `syscfg`, `flash`) into `libvesc.so`, which runs on a PC and not on an ST processor.
- **Source:** `vendor/bldc/ChibiOS_3.0.5/ext/stdperiph_stm32f4/`; [Liberty V2 text](https://scancode-licensedb.aboutcode.org/st-mcd-2.0.html), clauses 1 to 5; GPL-3.0 sections 5, 6, 7, 10 and 12, from the copy in `studies/fresh/licences/`.
- **Type:** code reading. **Confidence:** high on the file headers and clauses. Low on the legal effect: ST may have changed its terms for these files, and its [current terms page](https://www.st.com/resource/en/additional_license_terms/additional_license_terms_stm32f4_spl.html) did not load in two tries.
- **Affects:** `NOTICE.md:14,26`, `topics/SECONDDRIVE.md:142`, `OPEN-HARDWARE.md:55`.

VESC has been published this way for years. We searched its issue list for "license liberty" and found nothing. That shows no complaint there, not permission.

### 5. ODrive's `dfuse` tool has no clear licence

- **Claim:** do not copy this folder.
- **Value:** its `COPYING` file says "The license for this module is unclear."
- **Source:** `vendor/ODrive/tools/odrive/dfuse/COPYING`. **Type:** code reading. **Confidence:** high.
- **Affects:** `NOTICE.md:28`. We found no use of it in our adapter's build script.

### 6. `vendor.lock` is right as far as it goes, but it is not a list of what we build

- **Claim:** all six locked commits match the downloaded copies. The list leaves out code that ends up in the firmware.
- **Value:** the lock names mjlib `b6f70e6`. The moteus firmware build fetches mjlib `9c3837b` instead. mbed-os 5.13.4 and `rules_mbed` are not in the lock.
- **Source:** `independent/commercial/vendor.lock`; `vendor/moteus/tools/workspace/mjlib/repository.bzl:22-23`; `emulator/dependencies.tsv`.
- **Type:** code reading. **Confidence:** high.
- **Affects:** `vendor.lock`, `NOTICE.md:20-29`. `emulator/dependencies.tsv` does list the downloads, but without licences.

### 7. Part of the community VESC 6 folder is GPL, not MIT

- **Claim:** our README calls the whole folder MIT. Three firmware files in it say otherwise.
- **Value:** `hw_V6OHW.h`, `hw_V6OHW_core.h` and `hw_V6OHW_no_limits.h` carry VESC's GPL notice. `hw_V6OHW_core.c` has no licence line, and is written against VESC's own headers.
- **Source:** `docs/reference/vesc6_open_hardware/Software/hwconf/`. **Type:** code reading. **Confidence:** high for the three headers, medium for the fourth file.
- **Affects:** `README.md:150`, `docs/reference/README.md:9`, `SOURCE.md:12`.

The MIT label can still hold for the board drawings. We did not compare them with VESC's CC BY-SA schematics to see whether anything was copied.

### 8. moteus board files may be forked, within a small limit

- **Claim:** a public fork of the c1, r5 or x1 is allowed. The n1 and r4 need redrawn parts first.
- **Value:** SnapEDA's exception (section 4.2) lets a board that contains its parts carry any terms, without credit. Public files that contain the parts still fall under section 5.1(g): no more than **10 design files** to one location without permission. We count **4 different SnapEDA parts** on each of c1, r5 and x1. With a symbol and a footprint each, that is 4 x 2 = 8 files. With 3D models it would be 4 x 3 = 12, over the limit. Section 5.1(a) separately bars uploading part files to another website, unless the agreement allows it elsewhere. Old board versions in the same folder add files, so publish one version only.
- **Other marks:** 15 files under `hw/n1` and 8 under `hw/controller` say "All rights reserved". None do in c1, r5 or x1.
- **Source:** part links in `vendor/moteus/hw/`; [SnapEDA terms](https://www.snapeda.com/about/terms), sections 4.1, 4.2, 5.1(a) and 5.1(g).
- **Type:** code reading. **Confidence:** medium. How SnapEDA counts a "design file" is our guess.
- **Affects:** `OPEN-HARDWARE.md:52,59`, `topics/MINCUSTOM.md:122`, `topics/FORK.md:207`.

**Nobody has published Ultra Librarian's terms where we could find them.** Three searches returned only other companies. Treat its parts as closed.

### 9. The names need more care than the code

- **moteus and mjbots:** written permission is needed to sell hardware under either name, even an unchanged copy. The same holds for passing on changed firmware under the name. A true "compatible with moteus" is allowed ([policy](https://mjbots.com/trademark-policy)).
- **VESC:** a search summary of the owner's policy says that the name should not go on boards or software without written permission. The page itself returned "not found" to us, so treat this as **unverified**.
- **Type:** maker's policy. **Confidence:** high for moteus, low for VESC.
- **Affects:** `OPEN-HARDWARE.md:54`, `topics/BUILDOPEN.md:96`, and the names of our patches and boards.

### 10. CERN's licences fit our boards better than MIT

- **Claim:** MIT was written for software. CERN's open hardware licences say what happens when somebody makes and sells the board.

| Question | CERN-OHL-P-2.0 | CERN-OHL-W-2.0 | CERN-OHL-S-2.0 |
|---|---|---|---|
| Must a changed design stay open? | No (3.4) | Yes, for the covered design (3.3) | Yes, as a whole (3.3(d)) |
| What must a seller of boards give? | Access to the notices (4) | The complete source or where to find it (4.1) | The same (4) |
| May it connect to closed parts? | Yes | Yes, through a documented interface (1.8, 4.2) | Bought parts keep their own licence (1.7) |
| Patent rights from the designer | Yes (6.1) | Not read | Yes (7.1) |

- **Source:** texts of [P](https://raw.githubusercontent.com/spdx/license-list-data/main/text/CERN-OHL-P-2.0.txt), [W](https://raw.githubusercontent.com/spdx/license-list-data/main/text/CERN-OHL-W-2.0.txt) and [S](https://raw.githubusercontent.com/spdx/license-list-data/main/text/CERN-OHL-S-2.0.txt), read through a page reader that summarises.
- **Type:** reading of the licence. **Confidence:** medium. Read the clauses in full before choosing.
- **Affects:** `OPEN-HARDWARE.md:68`. That page offers S or P. It does not mention W, which suits a stop board that plugs into closed drives.

CC BY-SA is weaker for boards: section 2(b)(2) grants no patent rights.

### 11. Data and models: three entries need correcting

| Source | What our files say | What the source page says |
|---|---|---|
| Low-cost servo set ([23872294](https://zenodo.org/records/23872294)) | `external/mechanics/library.json:108`: data CC BY 4.0, code MIT | CC BY 4.0 for the record. The page shows no separate code licence. A file inside the archive may say more |
| Paderborn motor temperatures | `NOTICE.md:72`: "Terms are on each page". `external/motors/library.json:111`: CC BY-SA 4.0 | The Kaggle page did not show us a licence. Name CC BY-SA in the notice, because a changed copy of the data must keep it |
| ergoCub recordings ([page](https://huggingface.co/datasets/ami-iit/sensorless-torque-control)) | "BSD" | The label "bsd", with no version, no text and an empty README. `actuator_net` does say BSD-3-Clause |

- **Checked and right:** [dxl-bench](https://zenodo.org/records/25367741) and [hd-ripple](https://zenodo.org/records/23874408) are CC BY 4.0. [GrandTour](https://huggingface.co/datasets/leggedrobotics/grand_tour_dataset) is labelled MIT, without the text. The [U8 motor set](https://raw.githubusercontent.com/thhsieh/U8-Kv100-Dyno-Data/main/README.md) states no licence, as our notice says.
- **Robot models:** the [MuJoCo Menagerie](https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/main/LICENSE) sets a licence **per robot folder**. We read about a fifth of that file: MIT, BSD-3-Clause and Apache-2.0. Check the folder, not the collection. [Berkeley Humanoid Lite](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite/main/README.md) is MIT for code and CC BY-SA 4.0 for other assets.
- **Type:** the hosts' licence fields. **Confidence:** high for the Zenodo pages, medium for bare labels.
- **Affects:** `NOTICE.md:69-72` and the two `library.json` files.

Publishing our own fitted numbers with credit is the careful route we already follow. Whether a fit counts as a changed copy of the data is a legal question that we cannot answer.

### 12. The website's typeface has its own licence

- **Claim:** the site serves Open Sans files beside a link to our MIT licence.
- **Value:** condition 2 of the Open Font License asks that each copy carry the copyright notice and licence. Condition 5 keeps the font under that licence. A search of the site folder found no such text.
- **Source:** `site/tools/build.py:38`, `site/public/type/`; [OFL text for Open Sans](https://raw.githubusercontent.com/googlefonts/opensans/main/OFL.txt).
- **Type:** code reading. **Confidence:** medium. We did not open the font files, which may carry the notice inside.
- **Affects:** `site/public/type/`. One text file beside the fonts would settle it.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| `OPEN-PATH.md:87`, `CONTROLLERS.md:281`, `NOTICE.md:28`, `vendor.lock` | ODrive 0.5.6 is MIT | MIT for its own files. ST's USB library is SLA0044 |
| `NOTICE.md:14` | Offer the whole source of a VESC build under the GPL | Eight of its files forbid GPL terms |
| `NOTICE.md:13` | Include the Apache text with a moteus program | BSD-3-Clause notice needed as well |
| `OPEN-HARDWARE.md:52`, `topics/FORK.md:207` | Credit SnapEDA | Section 4.2 asks for no credit for a board. Credit applies to part files shared on their own. Giving it does no harm |
| `OPEN-HARDWARE.md:59` | SnapEDA parts do not stop a fork; the 10-file limit is for sharing part files | The limit also covers public design files that contain the parts |
| `README.md:150` | The community VESC folder is MIT | Three firmware files in it are GPL |
| `external/mechanics/library.json:108` | Code is MIT | The record page states only CC BY 4.0 |

`FIRMWARE.md:138`, "No VESC code is used, so the GPL does not apply", fits what we read for that firmware folder.

## Evidence against our current advice

- **Open code is not an open name.** A robot kit with our changed moteus firmware may not be sold as "moteus" without permission.
- **The second source is weaker than it looks.** VESC is our fallback drive, and its licence conflict makes a compiled copy awkward to pass on. Buying a finished VESC board avoids that for a user.
- **A custom drive would not escape this.** Any design on an ST processor meets the same ST terms. It can choose the BSD parts and avoid the others.
- **We found nothing that makes moteus unusable.**

## What remains unknown

- Which ST terms applied on the day ODrive and VESC copied the files.
- Whether ST has since moved the old driver library to BSD terms.
- Ultra Librarian's terms, and VESC's trademark policy in its own words.
- The licences of the many Rust packages in the emulator build, and of the compiler's run-time parts. `NOTICE.md` already says the first.
- Whether the mjbots plots may be used as data under CC BY-NC-SA 1.0. We keep points read off a plot, not the picture.
- Whether any of our files contains copied text without a licence line. No check here can show that.
- Patents. No patent search was made.

The shared web search limit ran out near the end, so the VESC name and ST history were not searched further.

## Experiment cards

### Card 1: which files are really in a moteus image?

- **Question:** which third-party files end up in the image that we would hand out?
- **Why it matters:** it decides the notice text.
- **Method:** build once with a link map, list the source files, read each licence header.
- **Expected by hand:** Apache-2.0 for moteus, mjlib and Arm files; BSD-3-Clause for ST files; one or two compiler run-time licences.
- **Would change our minds:** any SLA0044 file, or a file with no licence.
- **Load:** heavy, because it needs a full build. **Priority:** high before any image is published.

### Card 2: extend the licence check to the downloaded trees

- **Question:** can a script catch a wrong label like "ODrive: MIT"?
- **Why it matters:** `studies/fresh2/licences.py` skips the vendor folder and matches only Apache, GPL and MIT lines.
- **Method:** add patterns for SLA0044, "MCD-ST Liberty", "All rights reserved" and "unclear". Compare the result with the new column in `vendor.lock`. Plant one bad file to prove that the check fails.
- **Expected by hand:** ODrive 9 files with SLA0044; bldc 40 files with Liberty V2; moteus 23 board files with "All rights reserved" (15 + 8).
- **Would change our minds:** hits in moteus `fw/` or mjlib beyond ST's one BSD header.
- **Load:** light. **Priority:** high.

### Card 3: can the VESC adapter run without ST's eight files?

- **Question:** can our own small register model replace them?
- **Why it matters:** it would remove the conflict from anything we compile for a PC.
- **Method:** write stand-ins for the functions that the eight files provide, then repeat the stored VESC tests.
- **Expected by hand:** identical results, because these files only write registers that our adapter already imitates.
- **Would change our minds:** any changed current or timing result.
- **Load:** light to heavy. **Priority:** low until somebody wants to publish the library.

## Sources opened

**In our repository:** `LICENSE`; `README.md:138-155`; `independent/commercial/NOTICE.md` and `vendor.lock` (all); `studies/fresh2/licences.py` (all); headings of the moteus patches; `adapters/odrive/build.sh`; `adapters/vesc/build.sh` (part); `external/*/library.json` (licence lines); `docs/reference/README.md`, `SOURCE.md`. The four starting pages were searched for licence lines, not read in full.

**Downloaded vendor trees:** licence files and file headers of moteus, mjlib, ODrive, bldc, Arduino-FOC and BAM, and of mbed-os 5.13.4 in the build folder.

**Licence texts read in full or by clause:** Apache-2.0 sections 3 to 6; GPL-3.0 sections 5, 7, 10 and 12; CC BY-SA 4.0 sections 2 to 4; CC BY-NC-SA 1.0 section 4; SLA0044 revision 7 (all).

**Web pages read through a summarising reader:** the links in the findings above, plus the [KiCad library licence](https://www.kicad.org/libraries/license/), the [SnapEDA exception](https://scancode-licensedb.aboutcode.org/snapeda-design-exception-1.0.html), the [open hardware definition](https://www.oshwa.org/definition/), [ODrive's board repository](https://github.com/odriverobotics/ODriveHardware) (MIT) and [VESC's old board repository](https://github.com/vedderb/bldc-hardware) (CC BY-SA 4.0).

**Could not open:** ST's terms page for the old driver library (no answer); VESC's trademark page (not found); the VESC schematic page (not found); the CERN texts on ohwr.org (empty, so the SPDX copies were used); the maker's `stm32g4.patch` online (too large, so the patched files were read instead); Ultra Librarian's terms (not found).
