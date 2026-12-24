# Sources for battery, braking energy and fire

All dates are 2026-12-23. **Opened by:** R = the researcher of that page, V = the reviewer, F = this final pass. "Summary" means a web tool summarised the page, so wording was not checked line by line. R and V entries rest on their own statements unless F is listed.
Local folders: `lib/` is `docs/datasheets/library/`, `raw/` is `independent/commercial/data/raw/short/`, `vendor/` is `independent/commercial/vendor/`.

## Used in the report

| Source | Page or section | Supports | Really opened | Evidence type |
|---|---|---|---|---|
| Molicel INR-21700-P42A sheet, `lib/molicel_inr21700-p42a.pdf` | p. 1 | 10 mΩ AC, 16 mΩ DC, charge at 0 to 45 °C, 70 g | R, V, F | Maker's specification |
| [Molicel P45B public sheet, version 1.2](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.2_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf), `lib/cells_molicel_p45b.pdf` | p. 1 | 7 mΩ AC typical, 15 mΩ DC, 13.5 A charge | R, V, F | Maker's specification |
| Eaton Technical Data 1025, December 2016, `raw/jjn16.pdf` | p. 1 ratings, p. 3 melting curve | DC ratings, none listed for 1 to 10 A. Melting times | R, V, F (curve by eye) | Maker's specification |
| Sensata GV24 sheet, 2022, `raw/gvrs.pdf` | ratings and notes | 3,000 A break, 4,000 A for 20 ms, 12 ms release, direction, 27 µH | R, V, F | Maker's specification |
| [Mersen energy storage guide](https://mersen.com/sites/default/files/medias/PIM/files/BR-Guide-EES-Mersen-EN.pdf), `lib/mersen_bess_guide.pdf` | pp. 11 to 13 | Fuse at the source, contactor coordination, gBat class | R, V, F (pp. 12, 13) | Maker's guidance |
| [Vishay RHA 30406](https://www.vishay.com/docs/30406/rha.pdf), `lib/vishay_rha.pdf` | p. 4 | 17.4 J at 1 Ω, RHA050 | R, V | Maker's specification |
| [Vishay pulse guide VMN-PL0396](https://www.vishay.com/docs/49076/_wirewound_resistors_pulse_handling_capabilities_vmn_pl0396_1604.pdf) | pp. 2, 5, 6 | Cross-over time, repeat rule | R, V | Maker's guidance |
| TE 1773035, 10/2011, `lib/te_hs_1773035_2011.pdf`, and the current [Rev F2, 09/26](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Data+Sheet%7F1773035%7FF%7Fpdf%7FEnglish%7FENG_DS_1773035_F.pdf) | pp. 2, 3 | HSA50 and HSC100 joules, overload curve. Rev F2 p. 3 gives a 200 ms pulse length. No start temperature or pulse count beside the pulse graphs | 2011 issue: R, V, F (by eye). Rev F2: the source checker and the citation audit. Refused to the final corrector | Maker's specification |
| [TI BQ76952, SLUSE13B](https://www.ti.com/lit/ds/symlink/bq76952.pdf), `lib/bq76952.pdf` | p. 68, Table 16-1 | 4.30 V, 500 ms, 8 A, 160 ms, 0 and 45 °C | R, V, F | Maker's example design |
| moteus electrical guide, `vendor/moteus/docs/guides/electrical-setup.md` | lines 104 to 110 | 75 to 80% charge, eight-cell advice | R, V, F | Maker's guidance |
| moteus firmware, `vendor/moteus/fw/` | `bldc_servo_structs.h:663-669`, `bldc_servo_control.h:1434-1494` | The regeneration limit adds heating current | R, V, F | Code reading |
| [KEB resistor manual](https://www.kebamerica.com/wp-content/uploads/2020/07/ma_dr_braking-resistors-20116737_en.pdf), `lib/keb_braking_resistors.pdf` | pp. 20 to 22 | Temperature sensing helps with a shorted transistor only if the supply is cut | R, V, F | Maker's guidance |
| [KEB article](https://www.kebamerica.com/blog/3-ways-to-protect-a-vfd-braking-resistor-from-short-circuit-failure/) | whole page | Resistors built to open on overload exist. No ratings given | R, V, F (summary) | Vendor claim |
| [AAIB, G-CICF](https://assets.publishing.service.gov.uk/media/65d614c5188d77001103883a/Ikarus-C42-FB80-Bravo_G-CICF_04-24.pdf) | pp. 1 to 11 | Fire in a 60.7 Wh lithium battery that had replaced a sealed lead-acid one. Cause not found | R, V | Official investigation |
| [FSRI scooter tests](https://fsri.org/research-update/journal-article-quantifies-fire-hazards-lithium-ion-battery-fires-caused-thermal), [Firehouse](https://www.firehouse.com/home/article/53063930/at-the-core-what-firefighters-should-know-about-e-scooter-battery-fires) | whole pages, one set of tests | FSRI: 13 s from first visible smoke to ignition in the open, and within 10 s of sustained gas in a room. Firehouse gives 13 s for a different interval, first flame to peak heat. Only Firehouse gives 1.2 kWh and the bypassed BMS | R, V (summary) | Measured, second-hand |
| [NIOSH suppression tests](https://stacks.cdc.gov/view/cdc/215648/cdc_215648_DS1.pdf) | pp. 385 to 392 | Over 5 minutes of smoke. Return of fire after powder | R, V | Measured |
| [MIT battery guidance](https://ehs.mit.edu/wp-content/uploads/2019/09/Lithium_Battery_Safety_Guidance.pdf) | section 7.5 | Powder, CO2 and foam, then water for cooling | R, V, F | University guidance |
| [VESC thread 3519](https://forum.vesc-project.com/node/3519) | whole thread | Nobody reports a BMS trip. One 45.5 V reading | R, V, F (summary) | User report |

## Project results used (simulation or estimate)

| File | Supports | Opened by |
|---|---|---|
| `independent/commercial/studies/latest/near.json`, `near.py` | 26.1 V at rest, 41.1 A a joint, 35 and 8.7 mΩ, worked out at 14:1 with less gear friction | F |
| `independent/commercial/studies/legratio/points.csv:875` | 1.0% margin at 15:1, two-stage gear, bad day | F |
| `independent/commercial/studies/package/supply.json` | 1,351.6 W, 647 W, 26.8 J, 52.93 V | R, V, F |
| `independent/commercial/studies/robotpack/results/` | Battery current: at most 41.6 A drawn, 8.5 A returned | Second reviewers, and the final corrector |
| `topics/PACKAGE.md`, `LATEST.md`, `REGEN.md`, `SHORT.md`, `STOPBOARD.md`, `ARCHITECTURE.md` | Lines quoted under Contradictions | F, today |

## Used only in the detailed pages

F did not reopen these.

| Source | Supports | Opened by | Evidence type |
|---|---|---|---|
| [TI SLUAAN9](https://www.ti.com/lit/an/sluaan9/sluaan9.pdf), section 3.2 | Braking can damage a BMS chip above 85 V | R, V | Maker's note |
| [TI SLUAB39](https://www.ti.com/lit/pdf/sluab39), p. 1 | BMS switches often fail in short tests | R, V, F (p. 1) | Maker's note |
| Molicel P42B sheet, `lib/molicel_inr21700-p42b.pdf` | 12.6 A charge limit | R, V | Maker's specification |
| ODrive [S1](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html) and [Regen Clamp](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html) | 50.5 V limit. Clamp thresholds and sizing | R, V (summary) | Maker's specification |
| VESC firmware, `vendor/bldc/` | Voltage fade is off as shipped | R, V | Code reading |
| [VESC thread 803](https://forum.vesc-project.com/node/803), [ODrive forum 10348](https://discourse.odriverobotics.com/t/brake-resistor-overheated-with-battery/10348) | One user's view of dead drives. A resistor that exploded | R, V (summary) | User report |
| [Technical Safety BC report](https://assets.contentstack.io/v3/assets/bltdec2ded849740f4d/blt4854c9ff25dcabff/646e95f15d71fc0afc3cd33a/II-1447197-2022-(30043).pdf) | Elevator resistor fire after a shorted transistor | R, V | Official investigation |
| [Novanta sizing paper](https://novanta.com/robotics-automation/?p=4129) | Sizing for full braking power | R (summary), V in part | Maker's guidance |
| [RealMan manual](https://develop.realman-robotics.com/en/joints/usermanualforpowerdischargemodule/) | A robot maker's clamp, 5 Ω | R, V (summary) | Vendor claim |
| Amass XT90PW-M, `docs/datasheets/amass_xt90pw-m.pdf` p. 1 | 45 A, never unplug under power | R, V | Maker's specification |
| [Arcol HSF](https://www.farnell.com/datasheets/2832093.pdf), `lib/arcol_hsf.pdf`, p. 1 | HS100F weighs 115 g, used for the 7 s case time | R, and the final corrector | Maker's specification |
| Bel 0ACH and Littelfuse MIDI 498, `docs/datasheets/` | MIDI 498: 32 V DC, too low for 37.8 V. Bel 0ACH: 1,000 A, enough for 840 A but not for a 20 mΩ pack's 1,890 A | R. V reports on Bel only | Maker's specification |
| [Juarez-Robles 2021](https://iopscience.iop.org/article/10.1149/1945-7111/ac001f/pdf) | Short-circuit peaks of 61 to 70 A a cell, into a 50 mΩ load | R, V | Measured |
| TU Dortmund 2018, [paper 1](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2018/2018_ESARS_State_Transition_Based.pdf), [paper 2](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2018/2018_ESARS_Model-based_analysis.pdf) | 48 V arcs, and capacitors that end them | R, V | Measured |
| [NASA 20250003153](https://ntrs.nasa.gov/api/citations/20250003153/downloads/Malone_Ppr_SAFDI_ITECEATS2025_20250003153.pdf) | Arcs hard to sustain at 28 V, with 1,300 µF at the load | R, V | Measured |
| NREL slides [44617](https://docs.nlr.gov/docs/fy09osti/44617.pdf), [49864](https://docs.nlr.gov/docs/fy11osti/49864.pdf) | 16-cell short. Weak shorts inside a pack | R, V | Measured, and their simulation |
| [NASA 2018 slides](https://ntrs.nasa.gov/citations/20180004170) | Keeping one cell's fire to one cell | R, V | Measured |
| [OPSS research summary](https://www.gov.uk/government/publications/personal-light-electric-vehicle-plev-battery-safety-research/plev-battery-safety-research-executive-summary-and-conclusions), [e-bike guidelines](https://www.gov.uk/guidance/statutory-guidelines-on-lithium-ion-battery-safety-for-e-bikes) | Weak BMS found in tests. Requirements for makers, importers and distributors. We borrow them as questions to ask a seller | R, V (summary) | Measured, and official requirement |
| [FAA bag tests](https://rosap.ntl.bts.gov/view/dot/79580/dot_79580_DS1.pdf) | Some fire bags fail near 100 Wh | R, V | Measured |

## Excluded or not opened

- **Excluded:** documents marked confidential. No figure on any page of this folder comes from one. P45B values come from the public sheet, version 1.2.
- **Abstract only:** Larsson 2014, Kriston 2017.
- **Not opened by anyone here:** the full WMG report, the full NIST and FSRI papers, the Enatel short-circuit tests.
- **Search:** the shared web search limit had run out for V and F. No fresh hunt for contrary papers, or for data on resistors that open on overload, was possible.
