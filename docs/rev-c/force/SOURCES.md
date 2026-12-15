# Evidence for force control

**Keep measured results separate from model inputs.** Consult the linked sections for methods, coverage and alternative interpretations. File hashes identify the copies inspected. They do not certify manufacturer claims. Research copies stay in the ignored `docs/datasheets/revc/force/` directory. Measurements in these references belong to the named groups.

## Force measurement and error

Reviewed December 15, 2026. [Metrology results](METROLOGY.md) and [clamped joint](CLAMP.md).

| Origin | Edition or location | Use and limit | Local name and SHA-256 |
|---|---|---|---|
| NIST [Guide to the SI, SP 811 Appendix B.9](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9) | Force conversion table, kilogram-force | Divide 9.80665 N by 1,000. A gf expresses force independent of local gravity. | Web table |
| [J. Falco, K. Van Wyk and E. Messina, NIST SP 1227 draft](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1227-draft.pdf) | October 2018, §10, Figs. 28–30 and Table 5 | Reference stand, test protocol and original errors. Draft method. | nist1227.pdf `22c727eb23adaa01a9c887370c918a09fd47e65a48d8c02df2ae8caad1e5d710` |
| [NIST finger force archive](https://www.nist.gov/system/files/documents/el/isd/Finger-Force-Tracking.zip) | Public ZIP named in §10.2.6. Hand 1, 40 files in 20 pairs. | New statistics from measured records. Timing offsets unknown. No original files bundled. | nistforce.zip `4477ee4fc5977cc9aae8ec430a87e915e4048ed9a4e04dac985f24a0037e5950` |
| [J. Kim et al., High-Speed, Scalable Sensor Readout for Dexterous Robotic Hands via Shift-Register Multiplexing](https://arxiv.org/pdf/2605.01434v2) | v2, Oct 25, 2026. §III B, Fig. 6 and p. 8 tactile pinching | External reference for indentation and onboard estimate during grasp. | eth-sipo.pdf `17a50613cc82f4465713955807ac47d191b7f3ecf14a8eded9aad195a0ae64da` |

## Low losses and a second force path

Reviewed December 15. These prototypes justify tests of competing mechanisms. Their results are apparatus specific.

| Origin | Test and limitation | File and SHA-256 |
|---|---|---|
| [Q. Zhang, X. Zhang and J. Ichnowski, PropHand](https://prophand.github.io/static/PropHand.pdf) | 2026 paper, Figs. 3–4, Algorithm 1, Table IV and Fig. 7. Force at convergence, 6:1 planetary and tendon. [Project repository](https://github.com/CMUxilinzhang/prophand) describes placeholder links for hardware and software. Treat the paper as a benchmark. | prophand.pdf `71c3d1d622e7da59c2cc643ea156a3458348193ba5953e2a6720e5631db0039e` |
| [A. Bhatia, A. M. Johnson and M. T. Mason, Direct Drive Hands](https://publications.ri.cmu.edu/storage/publications/2019/06/0166_FI.pdf) | 2019, Table I and Fig. 7. Mass, fingertip force and behavior on contact. Mechanical speed is not a force tracking test. | ddhand.pdf `d06a69c6a282bb60f96faa3bbaf8e2d148eaf5e3f79e9122ac6d1a000dfec524` |
| [J. Lee, A. Choi and S. Jeong, Ultra-Low-Impedance Robotic Gripper](https://arxiv.org/abs/2608.09198) | 2026 preprint, p. 2 and Fig. 3. Reported mass, forces and joint position bandwidth. | uli.pdf `b37ee7e270740b8f47d29faa4575984e705d22af46efce74d14ecb488fc28425` |
| [M. Zinn et al., A New Actuation Concept for Human-Friendly Robot Design](https://ai.stanford.edu/manips/publications/pdfs/Zinn_2004_RA.pdf) | 2004, Figs. 12–13. Parallel paths for fast and sustained torque in a robot arm. | zinn.pdf `59ccaca5a6d69e82a1cb59a94431fa7d41ba84dd04b0b4fea4755ea418c674eb` |
| [D. Leonardis et al., Meccanica 57](https://link.springer.com/article/10.1007/s11012-022-01478-9) | 2022, §4.2 and Figs. 7–8. Two actuators in a fingertip haptic device. Contact stiffness, sweep peaks, no gripper accuracy claim. | pea.pdf `e6d1fc2bf3b59ae5e2f1ed2e2fb338f99bfdeac78ff6d6791b18bcb7c09498d3` |

## How gently people hold and release

| Origin | Task or observation | File and SHA-256 |
|---|---|---|
| [Y. Hiramatsu et al., PLOS ONE 10](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0138506) | 2015. Grip and slip force in Figs. 3–4. Fig. 6 gives fingertip area and deformation. Text on p. 12 gives coefficients. Interpret indentation in mm as in Fig. 6, despite the inconsistent printed coefficient unit. | humanlight.pdf `e81bd9e18f6563c961d676e49de77719885e875597c7963530040b4a042629b6` |
| [Control of fingertip forces pressing on surfaces, PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0048193) | 2012. Methods and Fig. 3. Normal force measured at 1 kHz. Four-second coefficient of variation after removing the linear trend. | humanpress.pdf `00cfa864378df8290111bf060cd9beafb84020cccc5e354354645c0e28b6cb79` |
| [R. S. Johansson and G. Westling, Experimental Brain Research](https://pubmed.ncbi.nlm.nih.gov/3582528/) | 1987, abstract. Delay from slip onset to change in grip-to-load ratio. | PubMed record |
| [High-resolution imaging of skin deformation](https://pubmed.ncbi.nlm.nih.gov/33884951/) | 2021, abstract. Local compression rate during slip as a candidate signal. | PubMed record |

## Short-stroke actuator options

Manufacturer parameters at 25 °C where stated. Prices are single-piece US list or offer prices observed December 15, 2026. They exclude tax, shipping, sensing, linkage, amplifier and qualification. A part listing does not establish continuous use in a hand.

| Part | Primary data and pricing | File and SHA-256 |
|---|---|---|
| [Moticont LVCM-013-013-03M](https://www.moticont.com/pdf/lvcm-013-013-03M.pdf) | Rev 1, sheet 1, table and force vs stroke graph. 1.14 N/A, 1.9 Ω, 0.13 mH, moving coil 5.4 g, body 7.6 g. Stroke 3.2 mm. [Store](https://www.pwr-con.com/ecommerce/products/LVCM-013-013-03M.asp) $291.33, $223.37 at 10–24. | lvcm013.pdf `5b830fbb14db734964842279eac3c663dc53bdc979e37f20788f5681120d552e` |
| [Moticont LVCM-013-025-03M](https://www.moticont.com/pdf/lvcm-013-025-03M.pdf) | Rev 1, sheet 1. 2.22 N/A, 4.6 Ω, 0.50 mH, coil 9 g, body 13.8 g. Stroke 9.5 mm. [Store](https://www.pwr-con.com/ecommerce/products/LVCM-013-025-03M.asp) $413.99, $317.40 at 10–24. | lvcm025.pdf `a7552c5f351e4f3b23ff6ebe2221c0e5bfe71e5b6c1f75a68dbbcb1e3a8f1182` |
| [Dayton Audio DMA45-4](https://www.daytonaudio.com/images/resources/295-580--dayton-audio-dma45-4-specification-sheet.pdf) | 2018 PDF, p. 1 parameters, [distributor copy](https://www.parts-express.com/pedocs/specs/295-580--dayton-audio-dma45-4-specification-sheet.pdf). 2.2 T·m, 3.7 Ω, 0.3 mH, 1.3 g moving mass, 0.83 mm/N, 2 mm excursion. [Parts Express 295-580](https://www.parts-express.com/Dayton-Audio-DMA45-4-1-1-2-Dual-Magnet-Aluminum-Cone-Full-Range-Driver-4-Ohm-295-580) showed $8.98, back-ordered with Jan 15, 2027 estimated. Its 10 W audio rating supplies no DC rating. | dma45.pdf `88bcfac1857cb42675ec17d37cc1d39407b93b2914975410e154cff31ccd42c9` |
