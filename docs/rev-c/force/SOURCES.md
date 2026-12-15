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

## Force sensors and conversion

The listed load cell ratings describe weighing or axial loading. Each design still needs an independent calibration at the actual contact angles, temperature, rate and position. Reviewed December 15, 2026. Prices use US dollars at quantity one unless marked. [Scale calculations](SCALES.md) distinguish nominal noise, specified limits and simulation inputs.

| Source | Observation and scope | Edition or local file and SHA-256 |
|---|---|---|
| [HT Sensor TAL221 drawing and table](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf) · [SparkFun 500 g](https://www.sparkfun.com/mini-load-cell-500g-straight-bar-tal221.html) | p. 1, 300/500/750 g column. 47 × 12 × 6 mm. At 500 g, 0.7 ± 0.15 mV/V, 1090 ± 10 Ω input, 150% safe overload. Creep 0.05% of span over 3 min. Table shows compensation beyond operating limits. Use only their intersection −10 to 40 °C. $15.50. | tal221.pdf `bcef16365d00b6c8ec4a100403298e289a5f57dcbb6a661b364463ea8949e377` |
| Phidgets [3132_0](https://www.phidgets.com/?prodid=223) · [mechanical](https://www.phidgets.com/productfiles/3132/3132_0/Documentation/3132_0_Mechanical.pdf) | Specifications table. 780 g, $6. Drawing sheets 1–2 show 45 × 9.25 × 5.95 mm and 210 mm cable versus 200 mm in listing. Confirm lead length and the unusually tight listed ±800 nV/V sensitivity tolerance. | Rev 1, June 10, 2025, d3132.pdf `ac179e32c46a9b3edb1674ae9d0741faa2ab422632a5fce3fc33d073128362bd` |
| Phidgets [3133_0](https://www.phidgets.com/?prodid=224) · [mechanical](https://www.phidgets.com/productfiles/3133/3133_0/Documentation/3133_0_Mechanical.pdf) | Specifications table. 5 kg, $7. Sheets 1–2 show 55 × 12.65 × 12.65 mm and 510 mm cable versus 550 mm in listing. Both Phidgets consumer cells allow a maximum 5 V supply. | Rev 1, June 4, 2025, d3133.pdf `649c736f0835d4041b3ecb847651efc46ff7383c9bbb308e9c66b59eb5bcef62` |
| Phidgets [FRC4125_0](https://www.phidgets.com/?prodid=1324) · [comparison](https://www.phidgets.com/?rel=LoadCell&view=comparetable) | Specifications table, C4, 3 kg, $35. 130 mm length makes this a reference candidate on the bench. No temperature coefficient in the listing. | USD unit offers and specifications. Local HTML hashes for 3132_0 `123ecae9d545c23c0f49965cff3d6ba8c5fdb13184848208b410dc002258bb0a`, 3133_0 `d95adbc8ec0c51ed94b13644bc76fa521a86db64a352583b9c60a161cd2ccf13`, FRC4125_0 `2d3e5f9f06ef3c4909109f71fc47f8c6359086ee782f4398ff1a3b7f3d7d29a9` |
| [FUTEK LSB200](https://media.futek.com/content/futek/files/pdf/productdrawings/tps01035.pdf) | FI1455 pp. 1–2, FSH03874, 5 lb. 19.1 × 17.5 × 6.7 mm, 2 mV/V nominal, 0.005 in deflection and 1,900 Hz nominal natural frequency. Drawing says approximately 9 g. Check exact cable, mass and compression calibration. No verified price. | lsb200.pdf `3e2e62c139352d50ce8577f893c53c0de45ca605afbecfeba69ac103e7eecd79` |
| [Seed Robotics FTS3](https://storage.seedrobotics.com/fts_sensors/FTS3%20Three%20Axis%20Pressure%20Sensor_RevD.pdf) · [ordering](https://www.seedrobotics.com/ordering) | Rev D, Dec 14, 2021 pp. 1–2. 12 mm preferred contact, 50 Hz. 1 mN resolution and 2.5% nonlinearity in 0–10 N range. 10 mN and 5% in 10–30 N. Hysteresis below 2% typical, basis unspecified. Ordering page starts at €1,000 for 3-axis variant. Bundle and current revision need confirmation. | fts3.pdf `fb6dcfd5beaf545bdbdbb4c64148f2c53c5da687ff5274f3c172bed3778e9d05` |
| [Texas Instruments ADS1235](https://www.ti.com/lit/ds/symlink/ads1235.pdf) | SBAS824, Oct 2018. pp. 5–6, 17–18, 24, 27–28, 32–33. Tables 1 and 6, Eq. 3, Fig. 48. ADS1235IRHBT indexed cut-tape prices at [DigiKey US](https://www.digikey.com/en/products/detail/texas-instruments/ADS1235IRHBT/9771997) $15.78, $10.7896 at 100 and [Mouser US](https://www.mouser.com/en/ProductDetail/Texas-Instruments/ADS1235IRHBT?qs=byeeYqUIh0NvMjSq6Rq4sQ%3D%3D) $16.48, $11.14 at 100. These are price anchors from the indexed tables. Live checkout and stock unverified. | ads1235.pdf `3a08cc1248468787ee2ae8215786a5b816ae2aa87cf1dea94d359ab67825cc29` |

## Recorded motion, pressure and slip

**Reproduce the [wrist analysis](WRIST.md) using the original measurements.** Aleksander Skrede (NTNU), 2024, [Accelerometer and Force/Torque Sensor Measurements for Parameter and State Estimation of an Unknown Robot End Effector](https://doi.org/10.5281/zenodo.11075230), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [manifest](../../../revc/force/evidence/wrist_inputs.csv) gives file names, sizes, Zenodo checksums and our SHA-256 pins for all ten CSVs. These results use our own calibration, time alignment, estimation and added test loads. The [original paper](https://ieeexplore.ieee.org/abstract/document/10671273) used a Kalman filter. We make no comparison with its outputs.

Sensor results below come from the authors’ apparatus. All reviewed December 15. A number on the sensing electronics alone says little about the error of a complete moving hand.

| Source | Evidence and limitation | File and SHA-256 |
|---|---|---|
| [L. King, J. Chen and T. M. Huh, PinFT](https://arxiv.org/abs/2607.10000v1) | July 10, 2026, p. 4 Table I and grasp demonstrations. Force errors on test data excluded from calibration. | pinft.pdf `5812c9e9dd73b5f86ecf4aba22fe2bbf056f2f6ec937fe83fc2c00c86e83b9e1` |
| [LuxTac](https://arxiv.org/abs/2611.23575v1) · [project](https://luxtac.github.io/) | Nov 17, 2026. Normal cartridge Table III p. 6. Price and rate pp. 3–4. Shear results use a different cartridge. | luxtac.pdf `130357eb3163d9ccddbff73a50764afb40cf475f4bc830cf626a831ba4de4a78` |
| [A. El-Azizi et al., Compact LED-Based Displacement Sensing](https://arxiv.org/abs/2410.03481v4) | Feb 2, 2026, pp. 5–6, Fig. 8, Table II. Training convention below 0.1 N and held-out errors. | led.pdf `79cb7bde9b7e10f715dff80e5d1ab4d73012c95d015396d6bf292184e28b268c` |
| [Y. Zhao et al., Micromachines 11, 121](https://www.mdpi.com/2072-666X/11/2/121) · [publisher PDF](https://mdpi-res.com/d_attachment/micromachines/micromachines-11-00121/article_deploy/micromachines-11-00121.pdf) | Jan 2020 pp. 6–9, Figs. 7 and 11–12. Distinguish the internal strain signal from a separate force reference. | micropz.pdf `ecf3b9aefdef8d2fd511bafead4d970ae7c6d3879da0d32c60d5f33a0e6fcc99` |
| [C. Wang et al., Force Admittance Control of An Underactuated Gripper](https://rai-inst.com/wp-content/uploads/2025/05/2025__ICRA_Underactuated_Gripper-1.pdf) | ICRA 2025. External pinch-force comparison and error plots, pp. 4–5. | under.pdf `2f14d4c0993c991e9c5912d35c59752fa77de7f32be1b2c05b50d105564daca0` |
| [Per-finger slip control](https://pmc.ncbi.nlm.nih.gov/articles/PMC12926654/) | 2026. Tables of response times during object and lifting speed trials. Increasing speed required a threshold change. | PubMed Central HTML |

## Magnetic detents and angle sensing

| Source | Scope | Local identity |
|---|---|---|
| [CubeMars GL30 KV290](https://www.cubemars.com/product/gl30-kv290-gimbal-motor.html) · [cogging chart](https://www.cubemars.com/images/202611/gl30-kv290-gimbal-motor-cogging-torque-curve-en.png) | Specification table and 840 × 428 RGBA plot. $50.99. Rotor inertia 24.2 g cm². Cogging torque 8.98 mN m without an explicit amplitude convention. No per-unit distribution, load current or installed bearings test. [Reconstruction](DETENT.md). | gl30.html `d9e3f6b1e68464b10a498f31fe0a66cdae4a7602ce26e56d2a40632f7ec05394` · gl30-cog.png `311fb92cd4c22518d4edb86358cc0041341d94db84d095aedb9d2fa612fa8f5d` |
| [AS5048A/B](https://media.digikey.com/pdf/Data%20Sheets/Austriamicrosystems%20PDFs/AS5048A%2CB.pdf) | austriamicrosystems Rev 1.3 p. 8, Table 5 via DigiKey. 14-bit angle, 0.06° root mean square (RMS) maximum sensor output noise. 11.25 kHz and 100 μs delay typical. Nonlinearity and repeatability differ. | as5048.pdf `bdc69b37fcc2e084d000da4545dd725eeda29cbafbfcefb8b3156eb0c1ae7657` |
| [MagnTek MT6835](https://www.magntek.com.cn/upload/pdf/202407/MT6835_Rev.1.3.pdf) | Rev 1.3 p. 6. At 25 °C and bandwidth setting 5 the listed 0.0015° RMS concerns the incremental output edges. Hysteresis, nonlinearity and step response limit the inference for absolute angle. The fine case is an engineering target. | mt6835.pdf `999fc207eefba77ceac1a0c157c08fb8f8893b6a46e44b4d61cbd49ed8fd0193` |
| [M. Piccoli and M. Yim, Anticogging](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf) · [DOI](https://doi.org/10.1177/0278364915599045) | IJRR 35, 2016. Table 1 and pp. 8–10. External torque sensor, filtered test stand resonance. Distinguish peak-to-peak and RMS results. | anticog.pdf `99a8a7c32fc6b40fc6563e1ef6f89e28cf17f86d4a09e78efc93e00bdb448e8c` |
| [ODrive anticogging](https://docs.odriverobotics.com/v/latest/guides/anticogging.html) | Guide 0.6.12. Position reference across reboots and possible reduction of stability margin due to delay and angle estimation. | Web manual, process comparison only |

## Damping and force estimation

| Source | Evidence and boundary | File and SHA-256 |
|---|---|---|
| [J. Mehling, J. Colgate and M. Peshkin](https://peshkin.mech.northwestern.edu/publications/2005_Mehling_HapticDisplayElectricalDamping.pdf) | World Haptics 2005 pp. 3–6, Fig. 5. Adding electrical damping expands the stable range of virtual walls on a physical display. Torque changes too. Their device and commutation differ. | mechanic.pdf `945dd0b67ee0518423c4435891cfe67aff9d2336fc263aba5088eb1946a9bbce` |
| [D. Weir et al., Measuring and Increasing Z-Width](https://peshkin.mech.northwestern.edu/publications/2008_Weir_ActiveDamping.pdf) | 2008, pp. 4–7, Figs. 6–11. Analog subtraction of winding resistance and inductance effects to estimate velocity. Measured increase in renderable virtual stiffness. | weir.pdf `d7102e8b769be5a18ae225719b6e0182dc8e1e9cf2951823e54a697f2e9082e8` |
| [D. Zurlo et al., Collision Detection and Contact Point Estimation](https://www.diag.uniroma1.it/~labrob/pub/papers/ICRA23_Collision_Neura.pdf) | ICRA 2023, pp. 2–6. Energy and momentum tests with threshold bands, real collaborative arm, external validation. Position and motor current leave sensitivity to friction, temperature and drive hysteresis. | neura.pdf `6055b2d32d4cde322b6e48f9a11838fb28ea6c35d3ea74e923084a978b35d19c` |
| [Interaction force control review, IEEJ](https://doi.org/10.1541/ieejjia.20250556) | 2026, public abstract. Comparison of direct sensing, elasticity and low-impedance estimation. Used for context only. | Public HTML abstract |

## Contact depends on time and past loading

| Primary source | Evidence used | File and SHA-256 |
|---|---|---|
| [J. Wu et al., Medical Engineering & Physics 25](https://stacks.cdc.gov/view/cdc/199627/cdc_199627_DS1.pdf) · [DOI](https://doi.org/10.1016/S1350-4533\(03\)00035-3) | 2003, pp. 399–405, equations 4, 6, 8, Fig. 4. Separate tests of 2 mm and 3 mm compression. The authors exclude impact prediction by the tissue model. | howvis.pdf `69467ef14e42e4366f31f10731a5563608d83b5d9c313f513a1dc44bdd1b6885` |
| [D. Pawluk and R. Howe, Dynamic Contact of the Human Fingerpad Against a Flat Surface](https://bpb-us-e1.wpmucdn.com/sites.harvard.edu/dist/1/512/files/2024/05/Dynamic-Contact-of-the-Human-Fingerpad-Against-a-Flat-Surface.pdf) | 1999, Table 1 p. 5, means across five subjects in 0–2 N protocol. Transcribed decay rates in inverse seconds. Rounded weights sum to 0.99. | howflat.pdf `2e273fcdaaf8ae7a0f355542ed0740098b21e60026184f2c576935ef467ca437` |
| [J. Case, E. White and R. Kramer, Soft Material Characterization](https://www.eng.yale.edu/faboratory/publications/journal/2015/Case%20et%20al.%20-%202015%20-%20Soft%20Material%20Characterization%20for%20Robotic%20Applications.pdf) | 2015, Figs. 6–8. Silicone tensile tests show initial softening, history and long-term relaxation. Their tension parameters do not specify compression of an installed pad. | elastomer.pdf `413fc5cf8bc0248c6e91e6e7e878145ae096c39c4b1c24ac90890f7418cf99f7` |

## Tendons, bearings and low-resistance devices

| Primary source | Evidence used | File and SHA-256 |
|---|---|---|
| [3D Systems Phantom device comparison](https://www.3dsystems.com/sites/default/files/2026-01/3d-systems-phantom-haptics-one-4pager-letter-web.pdf) · [Touch X](https://www.3dsystems.com/haptics-devices/touch-x) | 2026, p. 4. Touch X, 35 g apparent mass and about 0.06 N backdrive friction. Nominal 7.9 N maximum, 1.75 N sustained for 24 h at orthogonal arms. The Premium devices list 0.04 and 0.20 N backdrive friction. No tolerance for stationary force control follows. | phantom.pdf `96371d67e71afc96b432bfd96ef943ee5988c0768c705ef92797b0c950987104` |
| [P. Kumar et al., PACT](https://arxiv.org/abs/2611.05302) | 2026 preprint. Tables II–IV and force validation, equations 28–32. Eight modeled postures, one experimental test posture. Effective transmission coefficients reflect several errors. | pact.pdf `d3f416899aa1223b5c903667857eccc299e8406f545856f70ce12daf3da97282` |
| [G. Torres-Charry and J. Gómez-Mendoza](https://www.mdpi.com/2075-4442/10/5/100) | Lubricants 2022, 10, 100. Tables 2 and 6–8, discussion of load, bearing fit and drive friction. Different hardware scale. | cable.pdf `b252aa9d23b1d7c4004d68d3431842cb181a8554a2057b550fa7f7653a0bdc53` |
| [A.-M. Ifrim and I. Oncioiu](https://doi.org/10.3390/app16031220) | Applied Sciences 2026, Tables 1–2 and §4.3. Bench stiffness 18,000–92,000 N/m. The authors limited test excitations. The joint geometry and forces differ from a finger. | cablek.pdf `70a898be5dcfd5e60a0a1e369f818ac8b60b69d7bd6c56406ce040ce5a4fdb87` |
| [A. Nahvi et al., Utah/MIT hand experiment](https://users.cs.utah.edu/~jmh/Papers/Nahvi_IROS94.pdf) | IROS 1994, pp. 203–207, Eqs. 13–14 and Figs. 6–9. 12.4 mm pulleys, tension-dependent resistance, small difference between start and moving friction, substantial routing hysteresis. Tendon stiffness also changes with load and conditioning. | nahvi.pdf `61def02fda8c7d5b72ae224d00b73dcc741d7169277824fb0310699a74a7065d` |
| [B. Hannaford, Raven-II workshop slides](https://smarts.lcsr.jhu.edu/wp-content/uploads/2017/04/Raven-Presentation-IROS.pdf#page=17) | Sept. 24, 2017, pp. 17–20. M. Miyasaka, J. Matheson, A. Lewis and B. Hannaford, IROS 2015. Independent readings of the plots against the pooled cable resistance equation. Browser PDF export from Johns Hopkins. | raven.pdf `5cc243d00aae6fc2bfd61165b0e0af30a6a45ab264412a5c2c0a7d9d22b7f747` |
| [M. Boegli et al., friction state estimation](https://lirias.kuleuven.be/retrieve/98a420e2-e9e8-4168-ab34-163ab0a95850) | American Control Conference 2012, Table I and Fig. 7. Four relative friction contributions and stiffnesses on an industrial positioning table. We use the relative shape in a simpler elastic sliding model. | gms.pdf `bdece7b7dbd2ec792d84e5761d08857937f6d2afe8236eb47ae22460e9df5d24` |
| [H. Endo et al., micro-displacement rolling](https://www.jstage.jst.go.jp/article/jjspe1986/63/9/63_9_1305/_pdf) | Journal of the Japan Society for Precision Engineering 63 (1997), p. 1308, Figs. 7–8. Roller on a rail under 35–137 N. Roughly 30–45 μm transient displacement, 5–20 mN rolling resistance. Visual reading of original plots. | rolling.pdf `e2be43619b98701bbe6fb403fd2413df7d47e8ff2dffd5d0a41ece8dba230265` |

## Switching a small motor

| Primary source | Parameters and boundaries | Local document and SHA-256 |
|---|---|---|
| [Texas Instruments CSD17577Q3A](https://www.ti.com/lit/ds/symlink/csd17577q3a.pdf) | SLPS515A revised Jan 2016, p. 3. Typical 6 nC output charge to 15 V, 208 pF at 15 V. Typical on resistance 5.3 mΩ at 4.5 V, 10 A. Diode voltage 0.8 V typical at 16 A. Values from separate tests. | csd17577q3a.pdf `e8843577698240bf28a940f4ec37c7f73fc72956a4b41376511539f91203b298` |
| [Texas Instruments CSD17308Q3](https://www.ti.com/lit/ds/symlink/csd17308q3.pdf) | SLPS262C revised Dec 2019, p. 3. Typical 7.4 nC output charge to 13 V. 280 pF at 15 V and typical 9.4 mΩ at 4.5 V, 10 A. | csd17308q3.pdf `8be74e36edc0d28d609e68790860d91d8b66eb3f4052763edd2e6efef8dcb10e` |
| [Texas Instruments DRV8316C](https://www.ti.com/lit/ds/symlink/drv8316c.pdf) | SLVSH07, Dec 2022 pp. 12 and 34. At 24 V and 200 V/μs setting, dead time 500 ns typical, 750 ns maximum. Minimum output pulse 600 ns. Driver senses transistor gate state. No timing equivalence to the modeled 41 ns gap. | drv8316c.pdf `fa6fd2e30c7e823544ce6014160c8af53e5808367f56027da2d050ba162a9443` |

## Springs in the force path

| Primary source | Evidence used | File and SHA-256 |
|---|---|---|
| [G. Pratt and M. Williamson, Series Elastic Actuators](https://fab.cba.mit.edu/classes/865.15/people/rebecca.kleinberger/assets/papers/SEA_Pratt.pdf) | IROS 1995, pp. 399–405. Effects of physical elasticity on impacts, force bandwidth with a stationary versus moving load and parallel actuation. | pratt.pdf `a01429bd2fa45bcb8d1d495ac4d39a6da4ee1f9ca9878859c7490d28e1de5e48` |
| [F. Sergi and M. O’Malley, high stiffness rendering](https://mahilab.rice.edu/sites/default/files/publications/Sergi2015%20-%20SEA%20high%20stiffness.pdf) | Rice manuscript, especially §6 pp. 31–32. Stability depends on coupled load inertia. Backlash, velocity limits and delays change that result. Different control law and device. | sergi.pdf `278a69bb6a2366a3cb99abac447340aec12cb0e29a6350e1a5c53525f3bbfa33` |
| [A. Calanca, L. Capisani and P. Fiorini, Robust Force Control of Series Elastic Actuators](https://iris.univr.it/retrieve/e14ff6e3-3a85-0209-e053-6605fe0ad24c/actuators-03-00182.pdf) | Actuators 2014, pp. 191–200. Table 4 and Fig. 14 compare 4 Hz, 0.2 N·m torque tracking and intermittent impacts. Strong tracking alone can conflict with limiting contact force. | searobust.pdf `7e7ac1c73e07d563dc62da272a8b71f838b70ba0e9e3f8e3d981f7f15de20d0a` |

## Grip and slip data

Reviewed December 15, 2026. [New statistics and contradictions](HUMAN.md). All analysis code here is our own. Original publications, data, scripts and images stay outside the repository.

| Origin | Location and scope | Input copy |
|---|---|---|
| M. D. Luciw, E. Jarocka and B. B. Edin, [Scientific Data 1, 140047](https://doi.org/10.1038/sdata.2014.47) | Methods, Table 1, Data records and Fig. 3. [Full text](https://europepmc.org/articles/PMC4365902). | Europe PMC XML `waypaper.xml` SHA-256 `87156c7ff49bfd5f37fcef4aa9c9ef083d1693e5876191ebcd6944cd7fc69c33` |
| Same group, [WAY-EEG-GAL Figshare collection v2](https://doi.org/10.6084/m9.figshare.c.988376.v2), [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | Each public `P.AllLifts` table. Derived summaries, within-hand differences and checks. [Event script](https://github.com/luciw/way-eeg-gal-utilities/blob/c81320ab5da20de83b09ec62167200abdcf8c88c/Utilities/WEEG_FindEvents.m) read for numeric labels only. | [Manifest for 12 members](../../../revc/force/evidence/way_inputs.csv), original member CRC-32, byte ranges, file IDs and local SHA-256. No whole-archive checksum claimed. |
| B. P. Delhaye, E. Jarocka, A. Barrea, J.-L. Thonnard, B. B. Edin and P. Lefèvre, [eLife 10, e64679](https://doi.org/10.7554/eLife.64679) | 2021, Methods and Figs. 1–3. Forward motion, constant normal pressure, partial slip and local deformation. | [Publisher XML](https://github.com/elifesciences/elife-article-xml/blob/master/articles/elife-64679-v2.xml) `afferent.xml` SHA-256 `d132dc35e3b9df9b172e3a811dae49734ccd841eb27e3ec5c1ad2b22775ee823` |
| Same group, [Zenodo 4818439](https://doi.org/10.5281/zenodo.4818439), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Original table `AllUCL` and variable descriptions. Transformed to validity masks, pooled statistics by material, ratios and estimated force per distance. | `data_summary.mat` SHA-256 `cdebecfaf58a92e99907bbb17acbeba07c35c2dd025544e00998d66d837b74b7` |

[F. Schiltz et al., Dryad](https://doi.org/10.5061/dryad.q573n5tjh) describes a grip adaptation test. [Login required](https://blog.datadryad.org/2026/12/11/bots-force-dryad-to-require-log-in-to-download-open-data/) for the 1.71 GB archive. We used the two other public datasets above for quantitative analysis. No account or access token is necessary to replay them.

## Contact shape

- The 13 additional files from [Delhaye et al., Zenodo 4818439](https://doi.org/10.5281/zenodo.4818439) share the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) attribution above. [Sizes, original MD5 and local SHA-256](../../../revc/force/evidence/skin_inputs.csv). Our transformations use mechanical channels only. We align full-slip indices, resample at fixed displacements, normalize, fit response curves and evaluate out-of-group errors. The script downloads original data directly from the publisher on request.
- D. Li, D. Botto, C. Xu and M. Gola, [International Journal of Mechanical Sciences 180, 105671](https://doi.org/10.1016/j.ijmecsci.2020.105671), 2020. [Institutional manuscript](https://iris.polito.it/retrieve/handle/11583/2833352/372496#page=15), §3.1 Eq. 9, monotonic tangential load on elastic spheres. We invert and normalize the equation and implement parallel sliding elements independently. Local `mindlin.pdf` SHA-256 `e95496df7daefaad029e43b10036e82b01389bebf2a21e020ba5d8118a136a75`.

## Slip instruments

Reviewed December 15, 2026. We use published operating details and independent equations. None of the commercial hardware or controller code is part of the implementation.

| Publication or hardware | Evidence and scope | Local name and SHA-256 |
|---|---|---|
| W. Chen et al., [Tactile Sensors for Friction Estimation and Incipient Slip Detection](https://doi.org/10.1109/JSEN.2018.2868340) | 2018 review, Figs. 12–13 and discussion of the bias in global force ratios. [UCD manuscript](https://researchrepository.ucd.ie/server/api/core/bitstreams/4e4feb88-3d53-462c-bf9f-772d47213a8a/content). | `slipreview.pdf` `22b362609c73db2335f44cdc79cd2d941dd01bec06cec95380b547e7afd21ff6` |
| H. Khamis et al., [PapillArray design and prototype validation](https://contactile.com/wp-content/uploads/2022/01/KhamisEtAl2017_PapillArray_ProofOfConcept_preprint.pdf) | Preprint §3.1 and design rationale. Multiple pillars can unload at different times. Our two spring zones use different parameters and control. | `papillary.pdf` `cbe3546a1f497cf185af11b397693a7a667d161cf33b7d70be569d8975a27cad` |
| Contactile, [PapillArray Tactile Sensor v2.0](https://contactile.com/wp-content/uploads/2021/12/PTS_2.0_SPEC_DEC21.pdf) | December 2021, pp. 8–9 Tables 4.1–2, temperature caveat and rate. Check v1 separately. | `contactile.pdf` `b33f0073774ef34ac826355b63589943e13687c7afa23f9c2f2bd4ccd0715e5f` |
| G. A. Waltersson and Y. Karayiannidis, [Perception, Control and Hardware for In-Hand Slip-Aware Object Manipulation](https://arxiv.org/abs/2410.19660) | Fig. 10 and §7.8. Three mouse sensors, resolution, sampling and failure with curvature. The comparison uses a single synthetic reading. | `glide.pdf` `876764304378ba291c2c378ad66d78fb00f5b729d221b2c9bf07ed1de9ff6673` |

## Independent slip recordings

Reviewed December 15, 2026. [Original detector, replay and limits](SLIP.md). The analysis uses two different experiments in one public archive. Derived statistics, event times and decisions change the form and content of the source data. We include the original attribution on these derivatives. We distribute no raw archive, upstream code or trained weights.

- Qiang Wang, [Robust Learning-Based Incipient Slip Detection Using the PapillArray Optical Tactile Sensor for Improved Robotic Gripping](https://doi.org/10.1109/LRA.2023.3347141), published December 26, 2023 per [record 13228084](https://zenodo.org/records/13228084), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Archive `data.zip` 1,522,444,690 bytes. Zenodo MD5 `34e9d2c2d350a4ab657b75b6058f699c`. Independent local SHA-256 `905a2382b9a92758b0533ed4b43622c8ee8d70e8be9cbc7737e3e94072f1137b`. We read numeric arrays for shear, camera labels, time and robot pose. The [per-trial receipt](../../../revc/force/evidence/gripping_data.csv) hashes the decoded gripper records in time, outer shear and pose order, little-endian doubles.
- Q. Wang, P. Martinez Ulloa, R. Burke, D. Cordova Bulens and S. J. Redmond, [author manuscript v1](https://arxiv.org/abs/2307.04011v1), July 8, 2023, §§III–IV, Figs. 2, 4–7 and Table I. Methods, sensor versions, labels and comparison windows. `paptest.pdf` SHA-256 `b5c4c38e50d6d892b1a221cafd1d97e9af6818313050bcbacd1a0e26414ada97`.
- Qiang Wang, [RedmondLabUCD upstream implementation](https://github.com/RedmondLabUCD/Incipient-Slip-Detection-PapillArray/tree/deb8160bec7f6bafbbf2476839e2c74388b4b6bb) at `deb8160bec7f6bafbbf2476839e2c74388b4b6bb`. [MIT © 2023 Qiang Wang](https://github.com/RedmondLabUCD/Incipient-Slip-Detection-PapillArray/blob/deb8160bec7f6bafbbf2476839e2c74388b4b6bb/LICENSE). Read the original field names, ordering and movement definitions. Checked Git blob IDs at the pinned revision. No execution or modification. Use `DATA_pillar_data_generator.py` and `constants.py` for the pillar order. See `NN_gripping_evaluator.py` and `utils.py` for the authors’ gripper analysis. Our independent code changes filtering, angle calculation, timing, rules, cross-validation and scoring.

## Contact and cover mechanics

Reviewed December 15, 2026. We use the following as evidence about material behavior, geometry and measurement limitations. The [first impact model](ENCOUNTER.md) uses its own explicit hypotheses.

- Smooth-On, [Ecoflex Series technical bulletin](https://www.smooth-on.com/tb/files/ECOFLEX_SERIES_TB.pdf), p. 1, 00-30 specific gravity. PDF metadata January 2024. `ecoflex.pdf` SHA-256 `fdca5f175f0cebeb98c80efb2c8e47e3019aa439a1405b2a50e511ce804bb815`.
- S. M. Kargar and G. Berselli, [Soft pads for robotic limbs](https://doi.org/10.1007/s00170-024-14086-6), 2024, §§2.3–2.4 and Fig. 4. Voids and a rigid core permit progressive stiffness in static finite-element calculations. This does not validate a transient. `softpad1.pdf` SHA-256 `8a844787b827256b5cdb47252c085e7f8b87e8642a59d5ce78f36f35d077b0e2`.
- P. E. Lancaster, J. R. Smith and S. S. Srinivasa, [Improved proximity, contact and force sensing](https://sensorfiles.cs.washington.edu/pubs/robotics/lancaster2019pcf.pdf), 2019, Figs. 8–10 and §IV. Optical approach sensing up to 50 mm, force test up to 10 N. Reference force accuracy ±3%. The paper gives no basis for assuming a guaranteed submillimeter gap on unknown reflectors. `pretouch.pdf` SHA-256 `433679ce35a3d5845d41ad351d14fc2edfc637fd61e78c4e7adf0f3b5f313078`.

## Thin layers

Reviewed December 15, 2026 for [coated contact](LAYER.md). The published calculations and tests constrain different parts of the model.

- Fabian Forsbach, [A Simple Semi-Analytical Method for Solving Axisymmetric Contact Problems Involving Bonded and Unbonded Layers of Arbitrary Thickness](https://doi.org/10.3390/machines11040474), Machines 11(4), 474, 2023, Eqs. 27, 29, 31 and accompanying numerical methods. `mach.pdf` SHA-256 `b99834c101245b6e656172a4efaad030e622b07540411211199c324c2523e7be`. Our [ring solver](../../../revc/force/layer.py) independently implements the transformed elastic response.
- Fabian Forsbach, [supplementary calculations](https://mdpi-res.com/d_attachment/machines/machines-11-00474/article_deploy/machines-11-00474-s001.zip), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), SHA-256 `49d830cb191bf2d7082800eb939869bd7535c6930112e03d0abd97b9228f8e04`. We selected nine pairs of `a_h` and `kN_norm` per table from seven MATLAB files, rounded them and added our computed values and differences in [flat_punch.csv](../../../revc/force/evidence/flat_punch.csv). No external program ran.
- Cheng Liu et al., [Static Tactile Sensing for a Robotic Electronic Skin via an Electromechanical Impedance-Based Approach](https://doi.org/10.3390/s20102830), 2020, pp. 7–9, Fig. 9 and Tables 3–4. Their fit to earlier Ecoflex 00-30 compression data gave 61.76–82.27 kPa tangent stiffness. They assumed a sevenfold increase for a megahertz simulation using a different rubber as a guide. This does not measure stiffness at our collision rates. `ecosens.pdf` SHA-256 `3e82d964d6f0b3596bc6295392847d1ea3ac19869fa66ccd993761635529345f`.
- Jennifer C. Case, Edward L. White and Rebecca K. Kramer, [Soft Material Characterization for Robotic Applications](https://doi.org/10.1089/soro.2015.0002), 2015, Figs. 6–8 and relaxation discussion. Repeated tensile tests illustrate hysteresis and the limits of simple relaxation models for Ecoflex 00-30. [Author copy](https://www.eng.yale.edu/faboratory/publications/journal/2015/Case%20et%20al.%20-%202015%20-%20Soft%20Material%20Characterization%20for%20Robotic%20Applications.pdf), `ecoyale.pdf` SHA-256 `413fc5cf8bc0248c6e91e6e7e878145ae096c39c4b1c24ac90890f7418cf99f7`.

## Film suspension

Reviewed December 15, 2026 for [the load split](PLATE.md). None of the following characterizes a finished suspended fingertip.

- BASF, [Elastollan material properties](https://download.basf.com/p1/8a8082587fd4b608017ff4e900830157/en/Elastollan%3Csup%3E%C2%AE%3Csup%3E_%E2%80%93_Material_Properties_Brochure_English.pdf), file dated August 2019. Pages 5–7, Fig. 4 show the temperature sensitivity of the initial tensile slope of 1195 A, roughly 60–70 MPa around 20 °C and about 30 MPa at 80 °C. These are approximate graph readings at low speed. `elastollan.pdf` SHA-256 `85972f1a514da0a720a1d14eece4836f6971cdd7982c21e8fc7e8116911c99e9`.
- BASF, [Elastollan 1195 A 10 FC](https://download.basf.com/p1/8a8081ec96f843480197313c768004bb/en/Elastollan%3Csup%3E%C2%AE%3Csup%3E_E_1195_A_10FC000), printed August 4, 2025, p. 1. A density of 1.15 g/cm³ sets a mass scale. A stress of 6 MPa at 20% elongation gives a 30 MPa secant modulus. Test plaques were 2 or 6 mm thick. A thin film could behave differently. `fca1195.pdf` SHA-256 `aba2b5454dc01f9a96a20c2250439d3b41503e2348f6dd7c6039cc8e93170f78`.
- Kirill Keller, David Grafinger and Francesco Greco, [Printed and Laser-Scribed Stretchable Conductors on Thin Elastomers for Soft and Wearable Electronics](https://doi.org/10.3389/fmats.2021.688133), 2021, pp. 5–6, Fig. 2 and Table 1. Their particular 25 µm thermoplastic polyurethane film measured 3.9 MPa on the first low-strain segment. They observed hysteresis, softening and relaxation. The tested film is a different material from the BASF grades. `films.pdf` SHA-256 `6223db5786224c7a4a0d9032ee1b5c26cf8706cf65fcbd1e525d430057e2f22f`.

## Tasks and human touch

Reviewed December 15, 2026. These studies constrain different aspects of performance. A task requirement, a perception threshold and an impedance each describe different measurements.

- Niels Smaby et al., [Identification of key pinch forces required to complete functional tasks](https://pubmed.ncbi.nlm.nih.gov/15558375/), 2004, pp. 215–224. See [article text](https://www.researchgate.net/publication/8169727_Identification_of_key_pinch_forces_required_to_complete_functional_tasks), Fig. 3 and Table 2. They measured forces on objects with an instrumented robot and inferred lateral pinch force from friction. Estimates under 10.5 N covered nine of twelve tasks. The 31.4 N upper example used friction 0.33. Force alone classified 146 of 180 subject trials correctly. The [Europe PMC bibliographic record](https://europepmc.org/article/MED/15558375) was saved as `smabyep.json`, SHA-256 `978fe86da051dde12b0e197500aa3ad2818300aeda1f27ce97f6091483b19df7`. The original VA server's TLS certificate failed verification. We read the article through a separate publication copy.
- Heather E. Wheat, Lauren M. Salo and Antony W. Goodwin, [Human Ability to Scale and Discriminate Forces Typical of Those Occurring during Grasp and Manipulation](https://www.jneurosci.org/content/jneuro/24/13/3394.full.pdf), 2004, pp. 3394–3401, Table 1. For eight subjects, mean detectable tangential differences were 0.163 N around 1 N and 0.252 N around 1.6 N. Normal loads were 2.5 and 4 N. This perception test does not measure voluntary force accuracy or minimum detectable contact. Read the journal PDF online. Direct file request returned 403.
- Michael Wiertlewski and Vincent Hayward, [Mechanical Behavior of the Fingertip in the Range of Frequencies and Displacements Relevant to Touch](https://cim.mcgill.ca/~haptic/pub/MW-VH-JBM-12.pdf), author manuscript, 2012, pp. 1, 3 and 6. The seven-subject tangential measurements spanned 600–2,000 N/m stiffness, 0.75–2.38 N s/m damping and 110–230 mg effective tissue mass. A light touch excites only part of a finger. These lateral estimates cannot validate normal impact parameters. `shearimp.pdf` SHA-256 `ac95a4e78e9d4b537c4aacb9ded1212852e87c9e81b77639ed07f5d1a444094f`.

## Physical springs and friction during unloading

- A. Schepelmann, K. Geberth and H. Geyer, [Compact Nonlinear Springs with User Defined Torque-Deflection Profiles for Series Elastic Actuators](https://publications.ri.cmu.edu/storage/publications/2017/11/SchepelmannEA14IEEE_ICRA.pdf), ICRA 2014, fifth PDF page, Figs. 9–11. Rubber and a shaped cam approximated a prescribed loading curve. They inferred torque from current and reported 10% relative root mean square error on loading, 61% average relative discrepancy on unloading. Different metrics. Their rubber and profile differ from our finger. The result motivates load-history challenges. `nls.pdf` SHA-256 `db1e925eebb7c490e616094d9f7d87c665ea4e49e80f454d6fbcb384d7523708`.

## Low-cost gripper reference

- X. Kang et al., [Learning Force-Regulated Robotic Manipulation with a Low-Cost Tactile-Force-Controlled Gripper](https://arxiv.org/abs/2602.10013v2), 2026 preprint, [project](https://force-gripper.github.io/). Table I, Fig. 4 and Appendix A, Tables IV and V, PDF pp. 2–3 and 10. The reported $150 parallel gripper spans 0.45–45 N. With a gauge on the fingertip and ten repetitions per setting, loading to 1 N yielded 0.95 ± 0.06 N. After releasing from 10 N with separate calibration, the 1 N point measured 1.07 ± 0.08 N. These are sample means and standard deviations. `forcegrip.pdf` SHA-256 `991c98ab0d69fa10b8c31eb1043825f582f7078efad75f3cd4a99e87de2732c9`.
