# Sources: wires, connectors and noise

All read 2026-12-23. "Opened" says who read it and how:

- **R** = the researcher of that page opened the document. **V** = the reviewer opened it again. **P** = the writer of [REPORT](REPORT.md) opened it again.
- **(page tool)** = read through a converter or automatic summary, so details may be lost.

Local paths are under `docs/datasheets/`, which is not in Git.

## Used in the report

| Source | Place | Supports | Opened | Evidence |
|---|---|---|---|---|
| [TI SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), SCES351Y, `sn74lvc1g17.pdf` | Table 5-1 | Trip levels at 3.0 and 4.5 V. 3.3 V values are our interpolation | V, P | Maker's specification |
| [ST STM32G474](https://www.st.com/resource/en/datasheet/stm32g474re.pdf), DS12288 Rev 6, `revc/stm32g474re.pdf` | p. 83; I/O table near p. 128; Table 58, p. 133 | 5 mA injected current, input levels, reset pin | R, V, P | Maker's specification |
| [JST PH sheet](https://cdn.sparkfun.com/assets/0/e/f/7/2/ePH.pdf) (on a parts seller's server), `library/jst_ph.pdf` | p. 1; p. 2, notes 1 and 2 | 2 A, 10 mΩ new; low-force contact and vibration | R, V; P read p. 1 | Maker's specification |
| [TI TCAN1057A-Q1](https://www.ti.com/lit/ds/symlink/tcan1057a-q1.pdf), SLLSFM8C, `library/tcan1057a-q1.pdf` | p. 5, 8, 9 | ±12 V working, ±58 V survival | R, V | Maker's specification |
| [TI TCAN337G](https://www.ti.com/lit/ds/symlink/tcan337g.pdf), SLLSEQ7F, `library/tcan337g.pdf` | p. 5, 8 | r4.11 chip (TCAN337G or TCAN334G, same sheet): ±14 V survival | R, V | Maker's specification |
| [TI SN65HVD35](https://www.ti.com/lit/ds/symlink/sn65hvd35.pdf), SLLS665M, `library/sn65hvd35.pdf` | 7.1; 8.3.4 and Figure 8-2 | Differential pair limits, 140 mV noise limit on a cut pair | R, V, P | Maker's specification |
| [TI SLLA486C](https://www.ti.com/lit/pdf/slla486) | Sections 1 and 7 | When to isolate; ground wire between nodes | R, V, P | Maker's guidance |
| [ODrive CAN guide](https://docs.odriverobotics.com/v/latest/guides/can-guide.html) | Isolation removed; S1 and Micro | Two wires for a Pro with isolation removed; ground joined at the star point for S1 and Micro | R, V, P (page tool) | Maker's guidance |
| [Sevcon Gen4 manual](https://www.manualslib.com/manual/1546040/Sevcon-Gen4.html?page=31) | p. 30, 31, 32 | 300 mm spacing (p. 30); common CAN ground, CAN screen to battery minus (p. 31); power cable screens to chassis (p. 32) | P only (page tool) | Maker's guidance |
| [ODrive thread 10495](https://discourse.odriverobotics.com/t/sensor-noise-issue-with-cots-hoverboard-motor/10495) | First post | Noise on unshielded hall wires beside motor leads; 1 kHz filter helped, not enough | V, P (page tool) | User report |
| [ODrive thread 9043](https://discourse.odriverobotics.com/t/isolated-can-bus-layout-with-6xodrives-and-2xbatteries/9043) | Posts 2 and 4 | Who advised open CAN grounds | R, V, P (page tool) | User report |
| [TI cable crosstalk article](https://e2e.ti.com/blogs_/archives/b/precisionhub/posts/how-to-minimize-crosstalk-in-cable-designs) | Whole | 10 to 50 pF per foot | R, V (page tool) | Vendor claim |
| [US 7,700,872](https://patents.google.com/patent/US7700872B2/en) | Table 1; settings in Table 1.0 | Cycles to failure by alloy, 0.8 mm radius, 0.4 kg pull | R, V, P (page tool) | Measured by the patent's owner |
| [Inventions 11(3) 64](https://www.mdpi.com/2411-5134/11/3/64) | Figure 9, table 4 | Length of contact gaps on a board connector set 1 mm out and shaken | R, V (page tool) | Measured |
| [Vertiq noise tutorial](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html) | Figures 4 to 9 (test); 10 to 15 (fuse, advice only) | Direct bond at each motor body removed the noise | R, V, P (page tool) | Measured by a vendor |
| [Figure report](https://figure.ai/news/production-at-bmw) | Forearm paragraph | Top failure point; does not say cables failed | R, V, P (page tool) | Maker's claim |
| [2026 FRC checklist](https://firstfrc.blob.core.windows.net/frc2026/Manual/2026FRCInspectionChecklist.pdf) | R611 | Frame kept apart from battery | R, V | Competition rule |
| Amass XT60W-M (`library/amass-xt60w-m.pdf`) and XT90PW-M sheets | Contact resistance | 1.2 mΩ in ground shift sum A | R, V | Maker's specification |

## Our own files (code reading or our simulation)

| File, under `independent/commercial/` | Supports | Opened |
|---|---|---|
| `studies/stopspec/circuits.py`, `circuits.json` | Health pulse levels, coupling limit | R, V, P |
| `studies/stopspec/walk.py`, `limits.py`, `limits.json` | What the board does after each fault, reset check | R, V, P |
| `studies/faultwire/patches/0002` and `0003` | Health pulse, stop pin readings | R, P |
| `studies/faultwire/results/nuisance.json` | c1 longest gap in normal running, 0.0587 ms; longest x1 step, 0.103 ms | V, P |
| `vendor/moteus/docs/guides/hall-effects.md` | Maker suggests 1 nF on hall wires | V, P |
| `vendor/moteus/docs/reference/pinouts.md` | CAN contact type | R, V, P |
| `vendor/moteus/hw/` | CAN ground pin, RS-422 chip, plug types | R; V in part |

Project pages read: STOPBOARD in full, FAULTWIRE and RESETSTOP in part, GUARDPACK line 289, [part 10](../failures/part-10.md) test 6. FALSESTOP and WATCHER were only searched for wire, plug and ground terms.

## Used in the detailed pages only

| Source | Supports | Opened | Evidence |
|---|---|---|---|
| IEEE 802.3dg slides: [2022](https://www.ieee802.org/3/dg/public/May_2022/xu_3dg_01_09132022.pdf), [2024 01](https://www.ieee802.org/3/dg/public/May_2024/Brychta_3dg_01_0524.pdf), [2024 02a](https://ieee802.org/3/dg/public/May_2024/Brychta_3dg_02a_0524.pdf) | Noise beside industrial motor cables | R, V | Measured |
| [Choksi and others, 2023](https://par.nsf.gov/servlets/purl/10565299) | Twist and distance | R, V | Measured, partly modelled |
| [TI ISO1211](https://www.ti.com/lit/ds/symlink/iso1211.pdf), `library/iso1211.pdf` | 24 V input for the stop button | R, V | Maker's specification |
| [Microchip burst note](https://onlinedocs.microchip.com/oxy/GUID-52972CAB-8C1D-44E1-99A1-4899C2769960-en-US-2/GUID-263B0011-8BC2-4B8F-97D0-A846EDAD4DAC.html) | Burst test timing | R, V (page tool) | Maker's guidance |
| onsemi FDMT80080DC sheet | Edge time estimate | R, V | Maker's specification |
| ODrive threads 1047, 7747, 11732, 7134, 5606; [Pololu](https://www.pololu.com/docs/0j15/9) | Hall and encoder noise | R (page tool); most not checked again | User reports, vendor claim |
| JST GH (`jst_gh.pdf`) and ZH or ZM sheets | Latch and ratings | R, V | Maker's specification |
| [Park and others, 2006](https://eprints.nmlindia.org/338/1/Effect_of_fretting_amplitude_and_frequency_-_SCT_paper.pdf) | Tin contact wear | R, V | Measured |
| [The Open Ant](https://arxiv.org/pdf/2607.18488), section 10.2 | Power plug behind lost messages | R, V | Measured |
| [XT30U importer's manual](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf), section 1.2 | 100 matings | R, V | Vendor claim |
| [igus CFROBOT9](https://www.igus.com/ContentData/Products/Downloads/2_EU_Data_sheet_chainflex_CFROBOT9.pdf), `library/igus_cfrobot9.pdf` | Robot cable life | R, V | Maker's guarantee |
| [igus test 3698](https://www.igus.ca/contentData/wpck/pdf/global/3698_KVH_Entwicklung_CFROBOT7_LD_10fachTorsion.pdf) | Twist test | R | Maker's test |
| [NASA-STD-8739.4A](https://nepp.nasa.gov/files/27631/nstd87394a.pdf) | Bend radius, crimp strength | R, V | Standard |
| [ABB IRB 6640](https://www.manualslib.com/manual/2072466/Abb-Irb-6640.html?page=122) | Harness hours | R (page tool) | Maker's guidance |
| [Biped note](https://lupusorina.github.io/blog/2024/connectors/), [G1 repair note](https://bootoshi.ai/field-notes/how-i-fixed-my-humanoid-robot), school-robotics guides ([FTC](https://ftc-docs.firstinspires.org/robot_building/wiring_guide/wiring-guide.html), [Game Manual 0](https://gm0-es.readthedocs.io/es/latest/_sources/docs/power-and-electronics/connectors-and-wires.rst.txt)) | Loose plugs, bent cable | R (page tool); V the G1 note | User reports |
| [TI bus failure table](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/908/TCAN10xx-Bus-Failure-Behaviors.pdf) | One CAN wire open | R | Maker's guidance |
| [ST AN6590](https://www.st.com/resource/en/application_note/an6590-48-v-ground-loss-12-v-can-transceiver-protection-stmicroelectronics.pdf) | Lost ground lifts the bus | R, V | Measured by the maker |
| [TI TCAN1042HGV-Q1](https://www.ti.com/lit/ds/symlink/tcan1042hgv-q1.pdf) | Stop board chip limits | R, V | Maker's specification |
| [TI ISO1042](https://www.ti.com/lit/ds/symlink/iso1042.pdf) | Isolator delay | R | Maker's specification |
| [Du and others](https://papers.phmsociety.org/index.php/ijphm/article/download/3128/2066) | Hidden poor ground in cars | R, V | Measured |
| [VESC node 80](https://forum.vesc-project.com/node/80), ODrive threads [7959](https://discourse.odriverobotics.com/t/can-bus-trouble/7959) and [10795](https://discourse.odriverobotics.com/t/usb-connection-issues-usb-fire/10795) | Damage blamed on grounds | R, V (page tool) | User reports |
| [mjcanfd-usb-1x page](https://mjbots.com/products/mjcanfd-usb-1x) | USB adapter not isolated | R (page tool) | Maker's statement |

## Looked for and not used

- **Two Clemson University reports on motor drive noise (CVEL-11-029 and CVEL-12-036):** the page tool could not open them. They are the best lead on joining a frame to battery minus.
- **Paul and McKnight's 1978 crosstalk reports (DTIC):** refused. The best lead on unshielded wires.
- **US Navy connector failure shares:** seen second-hand only, so left out of the report.
- **IEC 61000-4-4, ISO 11898-2, ISO 21780:** not read, only quoted through chip makers.
- An industrial blog on robot grounding turned up in a search. Its voltages contradict each other, so it is not used.
- Other failed attempts are listed at the end of each detailed page.

## Corrected after the citation audit

The [audit](../audit/wiring.md) named four wrong citations. The changes here are the patent table, the Vertiq figures, the Sevcon pages and the shaken connector. Links for the ST and JST sheets and the two school-robotics guides were added. No source in this list carries a confidential mark that we could find; most were checked by text search only.
