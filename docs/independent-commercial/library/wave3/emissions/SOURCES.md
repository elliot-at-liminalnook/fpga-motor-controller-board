# Sources for noise sent out, static, dust and moisture

**Most sources were really opened. The weakest were seen only through a page reader, which returns a summary, or as search extracts. Do not quote numbers from those without opening them again.**

*All read on 2026-12-23. Paths are under `docs/datasheets/`, which is not in Git. Report: [REPORT](REPORT.md).*

**Who opened it.** **A**: the researcher. **B**: the reviewer. **C**: the first repair, which reopened only the part named. **D**: the repair after the citation audit, same rule. "Reader" means through a page reader.

**Type.** M: measured. S: maker's specification or advice. V: vendor claim. U: user report. Sim: simulated by others. Code: code reading. Reg: regulation.

## Noise

| Source | Part used | Supports | Opened | Type |
|---|---|---|---|---|
| [TI SLVA714D](https://www.ti.com/lit/pdf/slva714), `library/emis_ti_slva714.pdf` | p. 12, table 2-2 | Gate current against radiated peaks | A, B, C | M |
| [TI SLYP697](https://www.ti.com/lit/pdf/slyp697), `library/emis_ti_slyp697.pdf` | Slides 10, 11, 25, by eye | Edge speed; twisting | A, B | M |
| [TI SSZT988](https://www.ti.com/lit/pdf/sszt988), `library/emis_ti_sszt988.pdf` | Figures 2, 3, by eye | Slower edges | A, B | M |
| [Ljubljana, ERK 2023](https://erk.fe.uni-lj.si/2023/papers/zan(razvoj_pogona).pdf), `library/emis_uni_lj.pdf` | pp. 21–22, Slovenian | Short wires, capacitors, snubbers | A, B; C, figures only | M |
| [NASA injection tests](https://ntrs.nasa.gov/api/citations/20090030527/downloads/20090030527.pdf), `library/emis_nasa_20090030527.pdf` | Tables I, II, III, V | Return wires (I), cable shields (II), circuit ground at one end or both (III), bleed resistors (V) | A (I, II), B, C | M |
| [NASA test cell, part 1](https://ntrs.nasa.gov/api/citations/20080021261/downloads/20080021261.pdf), `library/emis_nasa_20080021261.pdf` | Opening section | Lower pickup also means lower emission | A | M |
| [Motor cable grounding, APEC 2023](https://par.nsf.gov/servlets/purl/10565299), `library/emis_nsf_10565299.pdf` | Grounding section, conclusion | A shield grounded at both ends can add a peak | B, C | M |
| [Allegro AN296410](https://www.allegromicro.com/-/media/files/application-notes/an296410-techniques-to-reduce-emi.pdf?sc_lang=en), `library/emis_allegro_an296410.pdf` | Figures 7 to 21 | Capacitors must be close | A, B | M |
| [ST AN6017](https://www.st.com/resource/en/application_note/an6017-vnhd7008ay-and-vnhd7012ay-minimizing-electromagnetic-emissions-in--practical-circuit-designs-stmicroelectronics.pdf), `library/emis_st_an6017.pdf` | Section 4.1, table 2 | Grounding a steering column: 2 dB | A, B; C, search hits | M |
| ST AN4694, `library/emis_st_an4694.pdf` | Sections 4.4.2, 4.4.6 | Ground layer advice | A | S |
| [Politecnico di Torino](https://iris.polito.it/retrieve/handle/11583/2834872/392580), `library/emis_polito_perotti.pdf` | Figures 11, 12 | Body bond can add low-frequency noise | A, B | Sim |
| [KEMET ESD-R](https://www.farnell.com/datasheets/1760506.pdf) | pp. 1, 3, 6, by eye | Ferrite ring impedance | A, B | S |
| [TI SLLA271](https://www.ti.com/lit/pdf/slla271), `library/emis_ti_slla271.pdf` | Tables 1, 2 | CAN choke spikes | A, B | M |
| [Vertiq noise tutorial](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html) | Whole page | Motor body bond; fuse; ground loops | A, B, C, reader | M |
| ODrive forum [5041](https://discourse.odriverobotics.com/t/odrive-causes-huge-electromagnetic-interference/5041) | Thread | Bond to drive minus advised, no result given | A, B, C, reader | U |
| ODrive forum [8809](https://discourse.odriverobotics.com/t/shaft-voltage-breaking-the-usb-connection/8809) | Thread | The user earthed the chassis | A, B, C, reader | U |
| ODrive forum [6785](https://discourse.odriverobotics.com/t/axis-error-over-temp/6785) | Thread | Ferrite turns helped, did not cure | A, reader | U |
| [In Compliance, shields](https://digital.incompliancemag.com/?p=33847) | Page | Loss from pigtails, second-hand | A, reader | V |
| [Southwire cable test](https://www.csemag.com/articles/testing-shows-drive-to-motor-cables-significantly-influence-system-performance/) | Page | Unjoined shield no better than plain wire | A, reader | V |
| [47 CFR 15.23](https://www.law.cornell.edu/cfr/text/47/15.23) | Section | US home-built rule | A, B, reader | Reg |

## Static

| Source | Part used | Supports | Opened | Type |
|---|---|---|---|---|
| [Chin 2018, student robots](https://ftc-docs.firstinspires.org/en/latest/_downloads/64f2b78ce9343bbd8b61e6e7710b70c9/analysis-esd-mitigation-echin.pdf) | Tests 12–21; pp. 23–26 | Bleed resistor, ferrites, self-charging | A, B, C, D | M |
| ST DS12288 Rev 6, `revc/stm32g474re.pdf` | pp. 125, 126, 133 | Reset pin; shock ratings; reset restores | A, B, C | S |
| [ST AN1709](https://www.st.com/resource/en/application_note/an1709-emc-design-guide-for-stm8-stm32-and-legacy-mcus-stmicroelectronics.pdf) | pp. 6, 7 | Meaning of class 3B | A | S |
| [ST AN5612](https://www.st.com/resource/en/application_note/an5612-esd-protection-of-stm32-mcus-and-mpus-stmicroelectronics.pdf) | pp. 2–26 | Protect entry points; diodes fail short | A | S |
| [ST forum 131404](https://community.st.com/stm32-mcus-products-25/esd-and-mcu-freezing-131404) | Thread | An STM32F407 that ignored reset; fixes reached 7 kV | A, B, C, reader | U |
| [ST forum 18023](https://community.st.com/stm32-mcus-products-25/stm32l5-lockup-pulling-nrst-to-gnd-does-not-reset-18023) | Thread | Same symptom, cause unproven | A, reader | U |
| [TI ESD2CAN24-Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf), `esd2can24-q1.pdf` | p. 6 | Conducts from 25.5 to 35.5 V | A, B, C | S |
| [TI ESD2CAN36-Q1](https://www.ti.com/lit/ds/symlink/esd2can36-q1.pdf), SLVSH16B, `library/esd2can36-q1.pdf` | p. 5 | Working limit ±36 V, below our 37.8 V. Conducts from 37.8 to 44.2 V at 10 mA | D | S |
| [TI TPD4E1U06](https://www.ti.com/lit/ds/symlink/tpd4e1u06.pdf) | pp. 1, 4, 5 | Example protection diode | A, B | S |
| TI TCAN1057A-Q1, `library/tcan1057a-q1.pdf` | Sections 5.1, 5.3 | Bus rating ±58 V (5.1); shock tests to ISO 10605 (5.3) | A, B, C | S |
| TI TCAN1042HGV-Q1 and SN65HVD35 | Rating tables; TCAN1042HGV-Q1 section 7.1 | Bus ratings; ±70 V for "H" versions only | A, B | S |
| TI BQ76952, MPS MA600 Rev 1.0, ams AS5047P | ESD rows | Handling ratings only | A | S |
| [TI SLAA932](https://ti.com/lit/pdf/slaa932) | pp. 9–13 | Moving a board 20 mm cured resets | A, B | M |
| [TI SLVA680](https://ti.com/lit/pdf/slva680) | pp. 1–5, search extracts | Shock current and layout | A, **extracts only** | S |
| [EAO series 84](https://media.distrelec.com/Web/Downloads/_t/ds/84_Series_eng_tds.pdf) | p. 4 | Plastic against aluminium button | A | S |
| ESD Association [part 1](https://www.esda.org/esd-overview/esd-fundamentals/part-1-an-introduction-to-esd/), [part 3](https://www.esda.org/esd-overview/esd-fundamentals/part-3-basic-esd-control-procedures-and-materials/) | Pages | Walking voltages; handling rules | A, reader | S |
| [REV Robotics](https://docs.revrobotics.com/duo-control/troubleshooting-the-control-system/troubleshooting-the-control-system#esd-mitigation-techniques) | Page | Uses a 470 Ω strap | A, reader | S |
| [Prusa forum](https://community.prusa3d.com/forum/assembly-and-troubleshooting/static-electricity-causes-printer-reset/) | Thread | Joining panels cured resets | A, reader | U |
| [EP 1637050](https://data.epo.org/publication-server/rest/v1.2/patents/EP1637050NWA1/document.html), [US 12,263,900](https://patents.google.com/patent/US12263900) | Named paragraphs | Discharge through robot feet | A, reader | V |

## Dust, moisture and heat

| Source | Part used | Supports | Opened | Type |
|---|---|---|---|---|
| [mayr B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), `library/mayr-b.8981.en_23-11-2023.pdf` | pp. 13, 15, 22, 26; A also 19 | Brake limits, storage humidity (22), dust, heat | A, B, C; D, pp. 13, 22 | S |
| Kendrion INTORQ BFK458, `library/intorq_bfk458_ba.pdf` | Sections 3.5, 7.1 | Damp standstill: harder to break free | A, B, C | S |
| Kendrion Servo Slim, `library/kendrion_servo_slim_BA_2023.pdf` | pp. 10, 33, 43 | Ice on the friction disc (10); cleaning (33); 30–80 % humidity (43) | A, B | S |
| mayr B.8.1 and KEB COMBISTOP 38, in `library/` | Named pages | Other brakes; oily linings | A | S |
| moteus [`mechanical-setup.md`](https://mjbots.github.io/moteus/guides/mechanical-setup/) | Lines 22–32 | Dirt warning; n1 and sunlight | B, C | S |
| [Franka R02210](https://franka.de/hubfs/Hardware%20Manual%20Franka%20Research%203_Arm%20v2.1_R02210_1.3_EN.pdf), `library/env_franka_fr3_arm_v2.1_1.3.pdf` | pp. 18, 53–54, 78 | Grease and oil leaks (18); humidity limits (53); cold devices (78) | A, B; C, p. 78 | S |
| UR joint manual, `library/ur_eseries_joint_manual_738-379-00.pdf` | p. 9 | Joint grease leaks | A, B | S |
| [UR5e data sheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur5e/) | Specification table | Up to 90 % without condensation; IP54 | A, layout partly lost; D | S |
| RLS AksIM-2 issue 10, `library/angle_aksim2.pdf` | Humidity rows | 70 %; higher with coating, ask the maker | A, B (issue 15), C | S |
| TI SN74LVC1G123, `library/sn74lvc1g123.pdf` | Section 5.3; figure 5-6, by eye | Timer resistor from 1 kΩ at 3 V; pulse factor | A, B, C | S |
| [Piotrowska and Ambat 2020](https://backend.orbit.dtu.dk/ws/files/254203002/piotrowska2020.pdf) | Results named in the page | Flux residue makes boards wet early; added on purpose | A, B | M |
| [Joshy 2019](https://backend.orbit.dtu.dk/ws/files/200989954/postprint.pdf) | Section 4 | Amplifier error in damp air | A | M and Sim |
| [NPL webinar 2018](https://www.npl.co.uk/getmedia/bc9d22e1-468b-47cd-9985-b2b85ba825f8/20181120-condensation-webinar.pdf) | Slides 4, 28, 36, 37, text | Coating coverage matters | A, B | M |
| [AMP, Tin Commandments](https://www.mikrocontroller.net/attachment/388232/Amp_-_Zinnkontakte_sncomrep.pdf) | pp. 2–7 | Tin contacts and movement | A, B | M |
| JST PH, ZH, GH; Amass XT30U, XT60W-M | Ratings, materials | Plug limits | A | S |
| Molicel P42A and **public** P45B 1.2 sheets | p. 1 | Charging temperatures | A, B | S |
| Unitree [G1](https://www.manualslib.com/manual/3693046/Unitree-G1.html?page=9), [Go1](https://www.manualslib.com/manual/2596669/Unitree-Go-I.html?page=37); [Beckhoff AX8000](https://infosys.beckhoff.com/content/1033/ax8000_ba/7918316683.html) | Named pages | Limits of products on sale | A, reader | S |
| [e-magnets UK](https://e-magnetsuk.com/?p=16129), [Materials 17, 5927](https://www.mdpi.com/1996-1944/17/23/5927) | Pages | Magnet corrosion | A, reader | V, M |
| [US 4,023,655](https://patents.google.com/patent/US4023655A/en), [Materials 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9961943/) | Pages | Damp linings can grip more or less | B | V, M |
| [FANUC US9021873B2](https://patents.google.com/patent/US9021873B2/en) | Page | Grease can lower brake torque | A, reader | V |

## Project files read

| File | Part | Supports | Opened | Type |
|---|---|---|---|---|
| `vendor/moteus/hw/x1/moteus_x1.kicad_pcb` | R8, SWD1, C11 | Empty body-to-ground place; reset wiring | A, B; C, partly | Code |
| `vendor/moteus/fw/drv8323.*` | Gate settings | Loss estimate | A | Code |
| `independent/commercial/studies/stopspec/signals.csv` | Line 6 | Brake switched at 200 Hz | C | Code |
| STOPBOARD, PACKAGE, `grounds.md`, `torque.md`, wiring and evboard SECOND | Named lines | Contradictions | A, B, C | Project page |

## Not opened

- Clemson report CVEL-12-036 on motor drive capacitors: certificate error for two agents. **Best next read for finding 9.**
- IEC 61000-4-2 and ISO 13482 full texts: not free.
- Confidential Molicel sheets were not used. Neither was the preliminary MA600A sheet.
- Other refusals are listed at the end of each detailed page.
