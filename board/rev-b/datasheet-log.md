# Revision B source register

Extension of [the original register](../datasheet-log.md) for the B hardware. The original file is covered by the immutable A baseline. Manufacturer PDFs are cached outside Git in `docs/datasheets`, including the `revb` subdirectory. No third-party datasheets accompany the manufacturing files. Use the document revision and pin reference recorded for each part. A design decision or missing source remains explicitly identified.

## New manufacturer readings, December 13

- [Infineon IPT067N20NM6](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf), revision 2.1. Pin assignment on page 1, characteristics in tables 2–7, outline on page 10. [Ordering record](https://www.infineon.com/part/IPT067N20NM6). Separate source lands and segmented paste are design choices. No separate internal source-sense lead is claimed.
- [Nexperia BAS21H](https://assets.nexperia.com/documents/data-sheet/BAS21H.pdf), pages 1–3, and [BAT54H](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf), pages 1–2. Both use the banded cathode at pad 1. Confirm reel suffix before a quote. These and the Infineon reference were readable online. Direct PDF fetches returned empty or forbidden responses so there is no local PDF hash. The IPB029N15NM6 study remains a different device.
- [Bourns SRP1265A](https://www.bourns.com/docs/product-datasheets/srp1265a.pdf), page 1, lead-frame 330M and mounting pattern. Cached srp1265a.pdf SHA-256 `30b470999b737a6350ce5b09a917a5f12090c2e0895a78ddc15285e3d44ec649`.
- [KEMET C0G range](https://content.kemet.com/datasheets/kem_c1003_c0g_smd.pdf), 1206 voltage code A. The [order-specific check](#passive-selections-for-the-routed-board) now covers the suffix. Capacitance under bias, repetitive current and availability require separate checks. The other candidate passives, Bourns sense lands, TDK polarized capacitors and Sipeed sources cross-reference the original register. Use `connections.csv` for the new net at each physical pin.
- Unsuccessful TI part-name lookups for LMR38030 and TPS7A2033 are excluded as sources. Use LM5013 for the main supply. Poppler warnings in a few cached sheets require visual cross-check for drawings.

- [Microchip 25LC256](https://ww1.microchip.com/downloads/en/DeviceDoc/25AA256-25LC256-256K-SPI-Bus-Serial-EEPROM-20001822J.pdf) pages 1 and 6. SPI storage. SHA-256 `04808db290796c8599a471b7e6ea821de27964359d9678d53b2ba700d1e56e09`.
- [TI DP83825 evaluation board](https://www.ti.com/lit/df/snlr041a/snlr041a.pdf), page 3. SHA-256 `95d86e18f7f72dd3e743af078ac1f25fee5d51d590283df64a09692f47bea422`. [ECS-2520MV](https://ecsxtal.com/store/pdf/ECS-2520MV.pdf), SHA-256 `386c37290564facd47e55d6f86f4824931a61599a4adcb88bcb58f3db4f682e1`, rejected because its 7 ns edge specification exceeds the 5 ns limit in SNLS638C page 9. [SiTime SiT1602B](https://www.sitime.com/datasheet/SiT1602-datasheet.pdf), figure 1, page 2, page 11 and table 13. Check jitter and actual clock loading.
- [Würth 7499010121A](https://www.we-online.com/components/products/datasheet/7499010121A.pdf) revision 003.001 pages 1–2. Pin 8 goes to the internal termination capacitor. LEDs unused. The SiTime and Würth documents were read online. Direct download failed, no cached hash.
- TI AM26LV31E page 3 conflicts with pages 1 and 4 on VCC. This design uses the recommended operating range on page 4, with a 3.3 V supply.
- [Sipeed and Gowin sources](../dual/pinlog/TangPrimer25K_J1_J2.md) and [comparison](../dual/compare_module.py). Read the module pin tables as data only. Module inputs, outputs, secondary uses and bank domains are unchanged. Baseboard assignments, JTAG protection and the command buffer are new. Run the three source comparisons from the repository root. For the exact assignment see `module-pins.csv` and `connections.csv`.

## Primary power feedback

Use the low-input check in [buck.py](buck.py) for both supplies. [TI LM5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) SNVSCB3 pp11–12, 20 and [TI LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf) SNVSAU4D pp10–11, 19 use the 20 mV design target and the 12 mV low-line minimum. The layout follows the current loop discussion on LM5013 pp23–24. LM5164 came from the original cache, SHA-256 `cce03619fbe13951eea47458cd45e140361637d8fef32ae143b82b16d597e32d`.

## Network layout

- [DP83825I](https://www.ti.com/lit/ds/symlink/dp83825i.pdf) SNLS638C pp83–89 covers controlled impedance, trace length, return continuity, shield and termination. The 25 MHz clock is on the board. The device supplies the 50 MHz interface clock. Verify the reset and power sequence on pp85–86 and the actual module interface timing.
- [Steer, Microstrip Transmission Lines §4.4.1](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Electronics/Fundamentals_of_Microwave_and_RF_Design_%28Steer%29/04%3A_Planar_Transmission_Lines/4.04%3A_Microstrip_Transmission_Lines), equation 4, gives impedance from the two capacitances. [TI differential transmission lines](https://www.ti.com/lit/ug/snla187/snla187.pdf#page=39) pp39–40 describes the relationship between the two odd-mode impedances and differential impedance.
- Sipeed 52300 dimension drawing, top view, and baseboard footprint file from the shared cache define the module opening and mounting axes. See [the manufacturer's pin and center comparison](../dual/compare_module.py). The CAD footprint for the Hirose DF40C-60DS-0.4V(51) uses DF40 page 8. Socket tolerances and contact reliability remain open.

## TI downloads

These are reference documents only. The register includes candidates examined and rejected. See the generated connection log for actual usage. Downloads on 2026-12-13 from TI over HTTPS. Hashes identify the local copies. They are not maker signatures.

| Document | SHA-256 |
| --- | --- |
| [am26lv31e](https://www.ti.com/lit/ds/symlink/am26lv31e.pdf) | 67ca71ca9a81798e0e71fa2cb191065e776068a9205de0e3b1dbb5dc7e4e5f79 |
| [am26lv32e](https://www.ti.com/lit/ds/symlink/am26lv32e.pdf) | 2e3c8f022c192972982a712da7b04f96dd181caf854a420ae59aa670b9798618 |
| [amc1306m05](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) | 8516d55d290034b8c2996a9b97b1d9fb1c16647e91b7dddc35dfc87bafd939aa |
| [amc23c12](https://www.ti.com/lit/ds/symlink/amc23c12.pdf) | 466758682f2641b7230843cba1fdd8560298c6df413ff4a91b0b7204442f852e |
| [dp83822i](https://www.ti.com/lit/ds/symlink/dp83822i.pdf) | d73d83c018e6dab3f935ea45ca1771bbc34c030b6b24de45fccd1dfa6998a2d3 |
| [dp83825i](https://www.ti.com/lit/ds/symlink/dp83825i.pdf) | ec16ad2e7f01ede18aea5fbc39349cf4e6bceabc3541e6d3d43fc7bf17e3cb06 |
| [dp83826e](https://www.ti.com/lit/ds/symlink/dp83826e.pdf) | 4e440fb8bd1cd44ee9ab0773944bef4f0605884f25c4ab96ea55d0ed859fd9c3 |
| [iso1042](https://www.ti.com/lit/ds/symlink/iso1042.pdf) | 6b8f06c3db2e7bd8f5febd6b1b60b94614f3bc1571528be9dcc6df7a7fd6623e |
| [lm2901b](https://www.ti.com/lit/ds/symlink/lm2901b.pdf) | 7e3a0db6ff596fd4b4bf93561ca1155578c886ff0c9a7d2f4b319eca38d6583e |
| [lm339b](https://www.ti.com/lit/ds/symlink/lm339b.pdf) | 7e3a0db6ff596fd4b4bf93561ca1155578c886ff0c9a7d2f4b319eca38d6583e |
| [lm4040-n](https://www.ti.com/lit/ds/symlink/lm4040-n.pdf) | c06c6337438bd950ee514ddd863070ab505f5d90e2dabf9ffc4c4a0843058ff6 |
| [lm4050-n](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf) | 950d04912ac6cdab64523f3fb8633382a528afdd18239d864ffeaf556ded5aa1 |
| [lm5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) | 72e5debcca4f84d22a3f3f72446ed0080baee3f8b3603ab5620fb9e2ed720ec1 |
| [lm74700-q1](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf) | e16b3a8c0023201fafa5825436f5f2dd6f885b92b84e65602b3f50d741c58b6f |
| [lmr38020](https://www.ti.com/lit/ds/symlink/lmr38020.pdf) | da2ed000a8525ec9794e943e4cda8e6e3433515b2be24d5ead1d4478916b1585 |
| [ref30](https://www.ti.com/lit/ds/symlink/ref30.pdf) | 71c2732f824439ab82a323975a167d637ff1f03c3eaf0b9b974c0d5829ac4d0a |
| [ref34](https://www.ti.com/lit/ds/symlink/ref34.pdf) | 8dd9d3877f96e4522daf2debbbe55644e3185d33f0d24b0c5cbf40b0ea377df3 |
| [ref35](https://www.ti.com/lit/ds/symlink/ref35.pdf) | a3ba3224bd4fb37a551b3f15aa492713af0734511488d930926c6727a2e31dd4 |
| [sn65hvd75](https://www.ti.com/lit/ds/symlink/sn65hvd75.pdf) | 90426f60b3a025ab48232672c7cdbede5ed118d56061eee13ec777f7af4a25f0 |
| [sn74ahc1g14](https://www.ti.com/lit/ds/symlink/sn74ahc1g14.pdf) | 8b24f30ed10da59d8c6621b619280470fc212670e1799f62f3a2145568d09971 |
| [sn74ahc1g86](https://www.ti.com/lit/ds/symlink/sn74ahc1g86.pdf) | 97511b8917dfc2240e2455a1755f451c2a8863476c92b26dcdcae76de0892bb6 |
| [sn74hcs00](https://www.ti.com/lit/ds/symlink/sn74hcs00.pdf) | 5d3804a3b0d1c009d8994f2374618bebebcfb3724fb29d144a5fafe423170b7c |
| [sn74hcs02](https://www.ti.com/lit/ds/symlink/sn74hcs02.pdf) | e4ac5e76460cea7e421f30bcda9301ed09f1dc6d2ba240243ad4904df1e553d3 |
| [sn74hcs04](https://www.ti.com/lit/ds/symlink/sn74hcs04.pdf) | 1a663b88a75b029063ff586a920e2e1639c7f5dfc16359fd8d3e88da46f27903 |
| [sn74hcs08](https://www.ti.com/lit/ds/symlink/sn74hcs08.pdf) | 355d8db1c46dfc02885409947020e937b1f093f82c2cab24063b5c5be90b4064 |
| [sn74hcs10](https://www.ti.com/lit/ds/symlink/sn74hcs10.pdf) | 9ab247881b8b2518488493b11f743239fe09abaa2dc371fc21d56db7e7f53cb2 |
| [sn74hcs11](https://www.ti.com/lit/ds/symlink/sn74hcs11.pdf) | 9d2bd456aa0714be3975b05d4a12c9f7eec90c3416d7f2182676b4a940ac1268 |
| [sn74hcs14](https://www.ti.com/lit/ds/symlink/sn74hcs14.pdf) | 9bddc357354fb0536078ee180da7fad174237644282626ad817bc49c195f3457 |
| [sn74hcs153](https://www.ti.com/lit/ds/symlink/sn74hcs153.pdf) | e8c4ac6c00fa59dc511a6882282eb078700e41275b252a25b0ab1f1f98ed6aea |
| [sn74hcs157](https://www.ti.com/lit/ds/symlink/sn74hcs157.pdf) | 2163a572761a2f95135fced58ccb2158e26f3dfa900b13d16dca14bca61db42b |
| [sn74hcs165](https://www.ti.com/lit/ds/symlink/sn74hcs165.pdf) | 524c47f4a1b0ddf046149ac6951346f5d45d9775ce2f169fd9f955f2dc8e0eb6 |
| [sn74hcs20](https://www.ti.com/lit/ds/symlink/sn74hcs20.pdf) | bf599281c02857e83707157d01dc5368b727430faab15690df5b3dd14005ad65 |
| [sn74hcs21](https://www.ti.com/lit/ds/symlink/sn74hcs21.pdf) | 74192b7ecb6dcbd673ba77039458582285ea40bf2faf37e46fbb9245d0156e49 |
| [sn74hcs27](https://www.ti.com/lit/ds/symlink/sn74hcs27.pdf) | 28573ab1199d358c88fdaa0e1452e5d623495d77c52eb3269279bfa74b550d46 |
| [sn74hcs30](https://www.ti.com/lit/ds/symlink/sn74hcs30.pdf) | a71982d16149e56781bd555176659dc382766e16677fe387ba1ca36811a41c73 |
| [sn74hcs32](https://www.ti.com/lit/ds/symlink/sn74hcs32.pdf) | 9a29e4ea4ba6c45950a94bec5d37d1bee4084adca1c2774b7107694cacbbcdc2 |
| [sn74hcs74](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf) | eac261a31ca71eed79dd051ed66a03bbd5d837f88087023fd864a3599cfa95fa |
| [sn74hcs86](https://www.ti.com/lit/ds/symlink/sn74hcs86.pdf) | 8f4bb222884bf20c88d3b5acefd59ae5aaef3874013b2f6eaa06f93041459147 |
| [sn74lvc1g08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) | 627e4419b28215e00ddec21405c2cf1b0193d870ccae0f8768475da620bc1cf4 |
| [sn74lvc1g11](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf) | 05464c6cc1df6867150f87b4ce274f41f34e1f7135fc81174f5b9cef70e3d561 |
| [sn74lvc1g125](https://www.ti.com/lit/ds/symlink/sn74lvc1g125.pdf) | 1098d46e4565695e9823a08309bc581e2c9ead26b19e99a43a011a38642b27ca |
| [sn74lvc1g17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) | 008258178704e94bd61b81ca2bf082cc16c0ba765e1afaab6a1019812e1b27b9 |
| [sn74lvc1g32](https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf) | 58f445df950a01435493e62963d07d8d80813180c6da5b8ca5c853df364ebf93 |
| [sn74lvc244a](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf) | 68bbf4a4772b3ee75012d70069a7c8929e8653d05d0225540670bddc2a67c366 |
| [sn74lvc2g17](https://www.ti.com/lit/ds/symlink/sn74lvc2g17.pdf) | 74b10a9dcc8d1e11ff298cca990e80cb82a74eeba86423efeec241ac24f10156 |
| [sn74lvc541a](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf) | 1341bf46dbe37ed3dd3a83767c09a607e760baba6ab541e69708d5c282b08f71 |
| [tlv1704](https://www.ti.com/lit/ds/symlink/tlv1704.pdf) | 182fb45f5b166ce4e32f1b2df7661aa9de4c91ac76958bb4a30016bc23776846 |
| [tlv1805](https://www.ti.com/lit/ds/symlink/tlv1805.pdf) | d401c6da68a1556e880815963e52f17323f3e201d15b40deb1e8272d2fc770cd |
| [tlv1824](https://www.ti.com/lit/ds/symlink/tlv1824.pdf) | fe6a20ce3d711eefc8c800ed94182645f9e07c4ece03c4cb6e3e5ed3ddc49319 |
| [tlv3202](https://www.ti.com/lit/ds/symlink/tlv3202.pdf) | c906e41a02f11b40b9b2f748623dda778bc170d94a3cac9a4d402ee7cb9bfaf2 |
| [tlv760](https://www.ti.com/lit/ds/symlink/tlv760.pdf) | cbc82492fc6f0dcb87f1be90aa1fea13134a65aa283ae048f4b5772d47b2d844 |
| [tlv9004](https://www.ti.com/lit/ds/symlink/tlv9004.pdf) | 75802f2461994638da4f24ab654c40a3de8f1b3709a603bbc58115829f5ee8f9 |
| [tlv9064](https://www.ti.com/lit/ds/symlink/tlv9064.pdf) | 886beb416b9396aeda7b289a677503edd80c3d566795d460e68df46f0251bda7 |
| [tpd4e05u06](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) | 798ab5d3cf58d18abb1de446de304b402e794f10dbdba0d04bc40ea256002df8 |
| [tps3430](https://www.ti.com/lit/ds/symlink/tps3430.pdf) | f9887a28788bac6ae6743e211ae50dddd809e3ff7bf0d6a3447c8d71f62c6b4d |
| [tps3431](https://www.ti.com/lit/ds/symlink/tps3431.pdf) | 99bf5dbfffe06e8f85d9a86cfb777a0151e85b4a103033bc025f4897a0bdc6f3 |
| [tps3808-q1](https://www.ti.com/lit/ds/symlink/tps3808-q1.pdf) | 651d84621721decbc1efb8ae1bc871393749ea14c92e7479a2c9bacf45888a98 |
| [tps3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) | b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83 |
| [ucc14131-q1](https://www.ti.com/lit/ds/symlink/ucc14131-q1.pdf) | 50d7737965d1be6509ff5477fb2d3fe479eb11cad560d352bb55cb9236c89fc5 |
| [ucc14141-q1](https://www.ti.com/lit/ds/symlink/ucc14141-q1.pdf) | b09c65705d5fc3d53eb56fab6bfa9a6c97c5104887874abd87cd9b192582baf7 |
| [ucc21550](https://www.ti.com/lit/ds/symlink/ucc21550.pdf) | 5f80a86ae72418d7d538067f3f0438907b9692b74554a8d7aa6866c2f6ffc7ba |
| [ucc21750](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) | 49ba388d22d0bcf2ebebd400cd81aff8fb3e8cb1582cd59a1832b51041d0f4b2 |

## Contact wiring and mounting tabs

[JST GH drawing](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf), cached `jst_gh.pdf` in the [reference register](../datasheet-log.md). Pages 2 and 3 give the 1.25 mm top-entry row, 0.60 × 1.70 mm contact lands, two 1.00 × 2.80 mm end lands and housing dimensions. The board rotates the mounting view by 180° in the local footprint. Pin 1 sits at lower left. M1 and M2 have separate no-connect declarations. Leaving both end lands electrically floating, their corner radius and the assembly clearance are design choices.

[TPD4E1U06](https://www.ti.com/lit/ds/symlink/tpd4e1u06.pdf), SLVSBQ9E page 3, table 4-1. On each contact protection chip the connector order follows protected pins 1, 3, 6, 4. Pin 2 goes to ground. Pin 5 stays open. Assignment of individual channels is a layout choice. Read the [contact-order tests](tests_circuit.py) before moving these traces.


## Passive selections for the routed board

The [order-specific register](passives.md) covers the Yageo and KEMET parts. The [comparison](passive_check.py) reads the printed values from page 1 of each sheet. It checks 790 positions against 79 separate order codes. Catalog values describe the components at their stated test conditions. Applied voltage, heat and repeated pulses can change the useful limits.

- **Six damping resistors** use [Thin Film Technology WEL](https://www.thin-film.com/wp-content/uploads/2023/04/TFT-DMS-530-1.pdf), pages 2–3 and 6. The 330 mΩ part takes two 1.80 × 1.84 mm lands with a 1.20 mm gap. The optional sense taps in the drawing serve no purpose here. The [distributor entry](https://www.digikey.com/en/products/detail/thin-film-technology-corp/D1WEL1206MR330F-T5/16735290) confirms the D1 prefix on the short-side 1%, 1 W part. Verify pulse life. Retire the old WSLP1206 code. [Vishay page 1](https://www.vishay.com/docs/30122/wslp.pdf) ends the 1% range at 50 mΩ.
- **Fourteen local capacitors** use [CC0805KKX7R8BB225](https://yageogroup.com/download/specsheet/CC0805KKX7R8BB225), page 1. The earlier KR code had no corresponding manufacturer sheet in the lookup. The KK code provides the same nominal 2.2 µF, 25 V and 0805 case. The substitution changes no circuit value.
- **Panasonic ERJ-P08** uses the existing ERJ P/PA/PM sheet, pages 1 and 2. The 5% series includes 2 Ω. The 1% series covers 39 Ω, 120 Ω and 1.21 kΩ. The table gives 0.66 W at 70 °C for the 1206 series. Check pulse energy for each use separately.


## Clock and data traces need different source resistances

The [AMC1306M05](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) table on page 9 lists a typical 30 pF output load. Its switching table on page 12 uses a 15 pF test load for the 3.5 ns hold and 15 ns valid-delay specifications. The 30 pF value is a typical entry. Use separate timing evidence for longer traces. Page 4 sets the clock pin's absolute limits at 0.5 V beyond either supply. [SN74LVC244A](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf) pages 7–8 and Figure 6-1 give the input loading and propagation test. At 3.3 ± 0.3 V the maximum delay is 7.2 ns over −40 to +125 °C, with the specified 50 pF test fixture.

The [TI modulator model](https://www.ti.com/lit/mo/sbam315a/sbam315a.zip) on the [AMC1306M05 page](https://www.ti.com/product/AMC1306M05) includes AMC1306M05DWV. Its filename and simulation basis refer to the M25. Revision 1.1 reuses a related device for package parasitics. [The estimate](driver_data.py) uses only the 3.3 V static pull-up and pull-down data as a check on the range of driver impedances. The unsigned file came from TI over HTTPS on December 13. Its SHA-256 is `46f3541e4ad566a6b1d9fd3008a8090746fa8d3d41188088652edc4837bf79d8`. No model data is redistributed.

I excluded three other files after reading their headers. The clock buffer SCAM008C model includes acceptance conditions. Both gate-driver archives SLUM718 and SLUM736 contain the same UCC21750 file with a confidentiality notice. I removed the temporary copies. No result relies on these files. The switching study needs independent assumptions about the driver.


The [GW5A-25 sheet](../datasheet-log.md) DS1103-1.1.1E, table 3-16, lists a typical 5 pF and maximum 8 pF input capacitance. Table 3-23 gives 0.8 V as the upper low level and 2.0 to 3.45 V for a high level in LVCMOS33. The 12 pF sensitivity case includes an assumed allowance for the connector and module. Use the operating input range as a design screen. It does not set a transient damage threshold.


## Branch zero and phase return measurements

The [ADC input](https://www.ti.com/lit/ds/symlink/ads7038.pdf) for A5 now reads half the supply at the [current amplifier](https://www.ti.com/lit/ds/symlink/ina240.pdf). The TI ADS7038 sheet SBAS979C gives the converter resolution on page 1, the supply reference on page 3, the input loading and acquisition time on pages 5–6 and the illustrative 150 Ω, 12 pF input on page 14. The INA240 sheet SBOS662C shows the gain on page 3 and the split reference in figure 8-6 on page 14. The 300 Ω pair and 47 nF filter are design choices. The [input study](fields/meter_study.py) treats the switch parameters as typical.

[The phase-return model](fields/sense.py) uses the [AMC1306M05](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) SBAS734D pages 8–9 for bias and 5 V supply current. The [AMC23C12](https://www.ti.com/lit/ds/symlink/amc23c12.pdf) SBASAB2B pages 8–9 give reference current, hysteresis and 5 V supply current. The [TLV760](https://www.ti.com/lit/ds/symlink/tlv760.pdf) SNVSAV1A page 5 lists no-load ground current. Using it under load is an assumption.

## Brake startup and rail thresholds

**Both brake drivers now require the higher supply before driving.** The earlier UCC27524DR and LM4040C25QDBZR remain comparison parts in the [startup and threshold tests](fields/guard_screen.py).

- [Infineon 2EDN8534F](https://www.infineon.com/assets/row/public/documents/24/49/infineon-2edn8534f-datasheet-en.pdf), revision 1.0, pages 1 and 5, figure 1 and table 3. Pins 1 to 4 are enable A, input A, ground and input B. Pins 5 to 8 are output B, supply, output A and enable B. Channel A is direct. B stays disabled. Pages 11–12 and 15–16 describe the 8 V lockout, input thresholds and output resistance. Figures 24–25 on pages 28–29 give the 1.27 mm pitch body and land information. The [manufacturer ordering page](https://www.infineon.com/part/2EDN8534F) identifies 2EDN8534FXTMA1 in PG-DSO-8. The layout retains the existing eight-pad footprint. Verify solder fillets and placement with the assembler. The datasheet was readable online. Both direct file requests returned empty responses, so there is no local PDF hash.
- [TI LM4050AEM3-2.5/NOPB](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf), SNOS455H page 3 table 4-1. The cathode uses pin 1, the anode uses pin 2 and pin 3 connects to the anode. The 2.5 V table on page 7 gives ±15 mV across the extended temperature range at 100 µA and up to 1.2 mV change through 1 mA. Pages 14–15 allow a bypass capacitor. Page 25 gives the DBZ order code. The 15 kΩ bias and 1 nF filter are design choices. [The predecessor](https://www.ti.com/lit/ds/symlink/lm4040.pdf) SLOS456Q page 11 allows ±38 mV and 1 mV then 8 mV across the successive current bands.
- [TI UCC27524](https://www.ti.com/lit/ds/symlink/ucc27524.pdf) SLUSFA9 pages 5–7 give the previous operating conditions, lockout thresholds and inputs. [LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf) SNVSAU4D pages 5–6 and 12 give the feedback and startup limits. [LM2903B](https://www.ti.com/lit/ds/symlink/lm2903b.pdf) SLCS005AH page 7 gives the comparator input range, offset, bias and output low voltage. [TLV1704](https://www.ti.com/lit/ds/symlink/tlv1704.pdf) SBOS589D page 7 gives ±5.5 mV maximum offset and 20 nA maximum input bias.
- [TLV62569P](https://www.ti.com/lit/ds/symlink/tlv62569.pdf) SLVSDG1C pages 4 and 9 give the 0.588–0.612 V feedback range and 6.8 pF capacitor recommendation for a 100 kΩ bottom resistor. Table 4 shows the checked capacitor and inductor combinations. [TPS62933](https://www.ti.com/lit/ds/symlink/tps62933.pdf) SLUSEA4D pages 6–7 and 22 give feedback and soft start. [LM5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) SNVSCB3 pages 6–7 give feedback, current limit and soft start. The current limit in the text on pages 13–14 differs from the table. The startup study includes both. [The module references](../dual/pinlog/TangPrimer25K_J1_J2.md) identify the external bank supplies. The archived Gowin DS1103E table 3-6 on PDF page 58 lists 3.465 V maximum recommended bank voltage for GW5A-25. Its absolute ratings table is separate.
- [UCC14141-Q1](https://www.ti.com/lit/ds/symlink/ucc14141-q1.pdf) SLUSF10B pages 6, 9–10, 13, 15, 18 and 30 cover voltage, temperature, enable, load, startup and single-output bias. The efficiency plots on page 15 use a different output voltage. The [power model](fields/rail_budget.py) uses assumed efficiencies. [UCC21750](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) SLUSD78C pages 4 and 7 give input supply limits and quiescent current. The [IPT067N20NM6](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf) revision 2.1 page 4 specifies charge at 10 V. The study uses higher assumed charges at 15 V.

## Absolute branch voltage and current

**Use REF3425IDBVR as a separate measurement standard.** The [TI REF34](https://www.ti.com/lit/ds/symlink/ref34.pdf) sheet SBAS804G page 3 gives the 2.5 V code. Page 4 describes the non-T six-pin version. Page 24 gives the orderable device. The DBV0006A pattern on pages 26–27 uses 1.1 × 0.6 mm lands, 0.95 mm pitch and 2.6 mm row spacing.

- Ground drive and ground sense on pins 1 and 2 meet at the device. Pins 3 and 4 connect enable and input to the logic rail. Pins 5 and 6 connect output sense and output drive at the device. Pages 19–20 describe local sense connections and bypassing. A 1 µF ceramic at each end shares the existing 0603 order code. Check the effective capacitance under bias. The output must stay within the 0.1–10 µF stability interval on page 6.
- Pages 6–7 give the 0.05% initial bound, 6 ppm/°C full-span drift, 15 ppm/V line regulation, 95 µA maximum quiescent current and 2 µA enable leakage at the stated conditions. The 2.5 ms settling entry uses a 10 µF load and is typical. Verify settling before trusting a reading. The [DigiKey listing](https://www.digikey.com/en/products/detail/texas-instruments/REF3425IDBVR/7702383) retrieved in a cached search on December 13 showed $3.29 for one and $2.0387 each at 100. It does not reserve inventory or establish a quote.
- The [INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf) sheet SBOS662C page 5 provides offset, gain, common-mode and supply sensitivity, split-reference ratio and linearity. The [TLV9064](https://www.ti.com/lit/ds/symlink/tlv9064.pdf) sheet SBOS839N page 13 lists input offset at 5 V, supply rejection and common-mode ranges. The [ADS7038](https://www.ti.com/lit/ds/symlink/ads7038.pdf) sheet SBAS979C pages 5–8 lists offset after converter calibration, integral nonlinearity, gain and timing. Section 7 describes the acquisition cycle. The tables use other test voltages. The error study applies assumptions at the actual working point.
- The [Bourns CSS2H-2512R-L500F](https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf) sheet, revision 01/26 page 1, gives 0.50 mΩ, 1% F tolerance and ±100 ppm/°C. The temperature coefficient curve and the terminal-temperature rating are distinct. The [Yageo order sheets](passives.md) on page 1 give ±0.1% and 25 ppm/°C for RT0603BRD07300RL, RT0603BRD071KL and RT0603BRD0710KL.

The [REF30 family](https://www.ti.com/lit/ds/symlink/ref30.pdf) uses a different three-pin pattern. The [REF35](https://www.ti.com/lit/ds/symlink/ref35.pdf) sheet on page 3 assigns pin 5 to noise reduction. Do not substitute it for the REF34 output sense connection.

## A stronger low signal gives the shutdown logic more margin

**Use LM2901BIPWR in the three supply and current monitors and the three temperature monitors.** The [shutdown study](fields/TRIPS.md) explains the controller-level trade.

- [TI LM2901B](https://www.ti.com/lit/ds/symlink/lm2901b.pdf), SLCS006Z page 4 table 5-1, PW. Pins 1 and 2 are the first two outputs. The input pairs on pins 4–5 and 6–7 feed outputs 2 and 1. Each pair of outputs shares a shutdown signal. Pin 3 uses the 12 V protection supply and pin 12 is ground. Pages 28 and 51–53 identify the order code and PW0014A package.
- Pages 5–6 and 8 give the independent 38 V absolute input limit and common input range up to supply minus 2 V. These inputs normally sit below 4 V. Monitors use the 12 V supply. Keep motor permission off during supply failure. The sheet gives ±5.5 mV offset, up to 50 nA input bias across temperature and 550 mV maximum low output at 4 mA or less with −1 V differential under the table conditions. Page 12 gives a typical 1 µs delay at 5 mV overdrive. Check the actual voltage, loading, temperature and delay before release.
- The [earlier TLV1704](https://www.ti.com/lit/ds/symlink/tlv1704.pdf) sheet SBOS589D page 7 lists 900 mV at up to 4 mA, 36 V supply and 100 mV overdrive. The [SN74HCS21](https://www.ti.com/lit/ds/symlink/sn74hcs21.pdf) sheet SCLS793B page 5 gives falling and rising thresholds at 2, 4.5 and 6 V. Page 11 explains the input limits. Neither part supplies a direct full-corner comparison at this board's operating point.
- I also checked [TLV1824](https://www.ti.com/lit/ds/symlink/tlv1824.pdf), SNOSDC8E pages 5–9, 13–15 and 32. It has the same 14-pad order and a 250 mV low limit at 4 mA and 12 V. It can inject current through the positive input clamp if the protection supply collapses first. TI limits that path to 1 mA. The 330 Ω branch filter alone cannot ensure that limit. Its open-drain outputs also float through startup. I excluded it from this assembly.
- The [INA240A1](https://www.ti.com/lit/ds/symlink/ina240.pdf) sheet SBOS662C page 5 lists 9.6 µs typical settling to 0.5% and a 1 nF maximum capacitive load for no sustained oscillation. The [Yageo sheets](passives.md) for RC0603FR-07330RL, RT0603BRD0751K1L, RT0603BRD0710K2L and CC0603JRNPO9BN331 identify the 330 Ω, 51.1 kΩ, 10.2 kΩ and 330 pF parts. The 51.1 kΩ resistor shares the six floating converter feedback assemblies' order code.

## A fault in the monitoring converter could hide overheating

The six board temperature sensors feed the wired shutdown first. The [temperature study](fields/TEMPERATURE.md) tests a software error that turns a converter input into a digital output.

- [TI ADS7038](https://www.ti.com/lit/ds/symlink/ads7038.pdf), SBAS979C pages 3, 14 and 36. Channels 0 to 7 start as analog inputs. Software can enable digital outputs. Page 4 gives ±10 mA absolute maximum per nonsupply pin. Pages 5–6 specify output levels at 2 mA and digital input leakage. Page 14 models the analog sampling switch as 150 Ω in series with 12 pF, both typical. The digital leakage limit does not bound analog input current.
- [TDK B57330V2103F260](../datasheet-log.md) in the cached 0603 standard series sheet, PDF pages 2–4 and 6. A negative temperature coefficient means its resistance drops as it heats. Curve 8509 gives 10 kΩ at 25 °C and 757.95 Ω at 110 °C. The nominal tolerance is ±1% at 25 °C. The 25–100 °C beta value is 3455 K ±1%. TDK gives approximately 3 mW/K dissipation and 4 s cooling time on its board. The first page withdrawal lists two other codes.
- [Yageo order sheets](passives.md) for RT0603BRD073K32L and RT0603BRD07590KL identify 3.32 kΩ and 590 kΩ, 0.1%, 25 parts per million per °C. RC0402FR-07470RL gives 470 Ω, 1%, 100 parts per million per °C, 63 mW at 70 °C and 50 V. The [parts check](passive_check.py) also covers the six 100 nF capacitors. Confirm actual capacitance, temperature derating and assembly leakage.

## Switching on the routed board

The [link capacitor calculation](fields/link_caps.py) reads the simulated curves on page 2 of three [verified order sheets](passives.md). It tracks the effect of steady voltage on capacitance and estimates series resistance near 10 MHz. The [1.5 µF](https://yageogroup.com/download/specsheet/C1210J155K1RACAUTO) part sits beside each motor switch pair. The [2.2 µF](https://yageogroup.com/download/specsheet/CC1210KKX7R0BB225) part sits by each brake pair. The [100 nF](https://yageogroup.com/download/specsheet/C0805J104K1RACAUTO) part appears at both. [TDK B40910](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf) page 9 gives the 100 µF part's 22 mΩ maximum at 100 kHz and 20 °C. Using that number at other frequencies or temperatures is a design assumption. The graph readings do not guarantee a minimum assembled capacitance.

The switching paths follow [TI UCC21750](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) SLUSD78C, page 3 pins 3–8, pages 7–9, 24–30 and 38. In the model the positive output draws from the 100 nF capacitor or the larger adjacent capacitor. The negative output and clamp return through pin 8. On [2EDN8534F](https://www.infineon.com/assets/row/public/documents/24/49/infineon-2edn8534f-datasheet-en.pdf) pages 5 and 16, pins 6, 7 and 3 form the two paths. The component heights and internal current paths in [the loop model](fields/loop_basis.py) are provisional. The land pattern cannot establish them.

### A data sheet constrains the transistor model

I checked Infineon’s [IPT067N20NM6](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf) tables against [the manufacturer’s Chinese edition](https://www.infineon.cn/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-cn.pdf), both revision 2.1 dated 2023-10-10. The local copy at `docs/datasheets/revb/IPT067N20NM6-cn.pdf` has SHA-256 `fb019380fe572d78fba2638180e4484419ab31b6e0ee300da66f136fb4597560`.

Tables 2–7 and diagrams 5, 7, 9–12 constrain current, resistance, threshold, capacitance and diode recovery in the [switching calculation](fields/device.py). The fitted channel curves and two recovery shapes are design estimates. The data sheet gives test conditions for charge and recovery time but does not bound the recovery waveform in our circuit. The model uses no Infineon netlist.

### Slower turn-on and a local gate capacitor

Each [phase driver](bridge.py) uses the [51 Ω turn-on](https://yageogroup.com/download/specsheet/RC0805FR-0751RL) and [3.3 Ω turn-off](https://yageogroup.com/download/specsheet/RC0805FR-073R3L) parts. Their Yageo sheets, page 1, give 1% and 0.125 W at 70 °C. The [3.3 nF part](https://yageogroup.com/download/specsheet/CC0603JRNPO9BN332) uses C0G dielectric, 5% tolerance and a 50 V DC rating. See [order-code hashes](passives.md) and the [switching study](fields/SWITCH-TRIAL.md). Pulse qualification, temperature and stock remain open.

For fault timing I used TI [UCC21750](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) SLUSD78C pages 4, 7–9, 21 figure 7-10 and 28, 38. The drain diode is [BAS21H](https://assets.nexperia.com/documents/data-sheet/BAS21H.pdf) page 4. Its capacitance and recovery time include test conditions. The [BAT54H](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf) negative clamp has forward voltage and capacitance limits on page 3. The [onsemi BZX84C12LT1G](https://www.onsemi.com/pdf/datasheet/bzx84c2v4lt1-d.pdf) positive clamp appears in BZX84C2V4LT1/D revision 24, pages 3 and 6. The original local copy is `docs/datasheets/onsemi_bzx84c.pdf`. The reference temperature and bias vary between these specifications.

## Drawing checks after routing · December 13

Use [the independent register](independent/ORIENTATION.md) for exact PDF page numbers and [the comparison](independent/drawings.py) for transcribed dimensions. The verification JSON records hashes of every local drawing used. The added files are reference data in `docs/datasheets/revb`. No manufacturer documents are distributed.

- Infineon [PG-HSOF-8-1 footprint](https://www.infineon.com/assets/row/public/packages/202/footprint_download/infineon-pg-hsof-8-1-fpd-pdf-footprint-en.pdf), page 1. The [manufacturer's second domain](https://www.infineon.cn/assets/row/public/packages/202/footprint_download/infineon-pg-hsof-8-1-fpd-pdf-footprint-en.pdf) supplied `HSOF8-1.pdf`, SHA-256 `4d94749eaaa3b263ffbae79122f1057694255b9e3ac77ba7acd9571384f3e74e`. The [orderable device](https://www.infineon.com/part/IPT067N20NM6) uses the PG-HSOF-8 family. Check package suffix before release. The drawing shows separate gate, combined source, a tab with notches and 42 round tab stencil openings. The [direct PDF check](qualification/TOLL.md) verifies the combined source opening, tab outline and all 50 paste apertures per switch. Numbered pads retain a shared copper return.
- [SiTime SiT1602B](https://www.sitime.com/datasheet/SiT1602), revision 1.08 pages 2 and 11, now cached as `sit1602B.pdf`, SHA-256 `09e5fc53343f180726cd24e8451479fa3ef84ed9696effbed80f1d36be595d61`. View from above for pad order. The underside picture reverses the order.
- Würth Elektronik [7499010121A](https://www.we-online.com/components/products/datasheet/7499010121A.pdf), drawing 003.001 dated 2024-07-26 page 1. Checked the dimensions against the maker's online document and inspected the manufacturer's same-revision [drawing mirrored by SnapEDA](https://s3.amazonaws.com/snapeda/datasheet/7499010121A_Wurth_Electronics.pdf). File `W7499010121A-drawing.pdf`, SHA-256 `c3d3cf5970ebc9220be9a747e9ed9080dce678e53b7c8692cb7fec1129503224`. See [PCN UtRJ45LAN 20240726](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6161/PCN_UtRJ45LAN_20240726.pdf) page 1, a documentation correction, SHA-256 `40bf4cf59c3f7311c8c977052f1caf0ab057cef229c6d98e6398a0b58d638578`. The [2023 notice](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/4886/PCN_UtRJ45LAN_20230711.pdf) includes a different part on page 44. Do not use it for this footprint. Its SHA-256 is `642c0331c0bbd64d718fa3b6c5009173212eadd13888b4b7b86ee381419d733a`.
- TI [LM5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) pp36–37 and [LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf) pp29–30, DDA0008B, for the mask-defined center pad on both regulators. [DP83825I](https://www.ti.com/lit/ds/symlink/dp83825i.pdf) pp97–98, RMQ0024A, for the four corner contacts, 20 lead lands and center pad. Use [ADS7038](https://www.ti.com/lit/ds/symlink/ads7038.pdf) pp84–85 for the RTE0016C exposed pad. TDK [B40910](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf) pp5 and 9 requires special attention to the vibration-resistant version's paste thickness recommendation.

## Changing all twelve phase fault circuits · December 13

- TI [SLUAAY2](https://www.ti.com/lit/an/sluaay2/sluaay2.pdf), December 2024, pp10–11 and 17–19. Figure 7-5 places the additional path from OUTH between the series resistor and drain diode. SHA-256 `98f784d98b9220f4205433d05162acc7d681c75d59323adc8e6bac4a39152306`. Compare with the [TI support checklist](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/UCC21750_5F00_Schematic_5F00_Layout-Recommendation.pdf) p2, `76f79259791007c5e578f6b1f99a4bfce0fb1bfd2a3087574b761998f1930ccf`. That check uses 1 kΩ and 220 pF with local clamps. Our anode clamps and 330 pF require separate review. The [UCC21750 data](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) on active pull-down do not establish the impedance or injected current allowance of the unpowered detector input.
- Vishay [BAV21WS](https://www.vishay.com/docs/86453/bav19ws_bav20ws_bav21ws.pdf), document 86453 revision 1.1, May 12 2025, pp1–2 and 4. File `bav21ws-auto.pdf` SHA-256 `a5e0bece2af91df8c156035fb4c7e80c873633839b6f36a2d5d2961f407a1350`. The SOD-323 code 7A bar marks pin 1, cathode at the drain. Use 0.8 × 0.6 mm lands, 1.6 mm inner gap. Limits include 200 V DC, 250 V repetitive, 1.5 pF at 1 MHz and 0 V and 15 µA at 200 V and 100 °C. The 625 mA rating requires the sheet's waveform and heat sinking. Recovery at the specified current is a separate test. These data do not bound all hot switching conditions. The previous [BAS21H](https://assets.nexperia.com/documents/data-sheet/BAS21H.pdf) has different 5 pF and 100 µA at 150 °C test limits. The [BAT54H](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf) p2 pulse rating of 300 mA has its own duration and duty requirements.
- [Yageo RC0805FR-073K9L](https://yageogroup.com/download/specsheet/RC0805FR-073K9L) and CC0603JRNPO9BN331 are tracked by [the orderable passive comparison](passives.md). Check local temperature and duty against the 125 mW at 70 °C rating and derating curve before accepting the 0805 resistor.
- Screened other TI clamp candidates [TSD12](https://www.ti.com/lit/ds/symlink/tsd12.pdf), [TPD1E10B09](https://www.ti.com/lit/ds/symlink/tpd1e10b09.pdf), [automotive version](https://www.ti.com/lit/ds/symlink/tpd1e10b09-q1.pdf) and [ESD501-Q1](https://www.ti.com/lit/ds/symlink/esd501-q1.pdf). The available data do not establish both polarities at the required input limits and operating voltages. None is fitted or credited.

## 3.3 V regulator replacement study, December 14

Choose the slow-start regulator with a separate 5 V detector. The [comparison](qualification/LOGIC.md) uses the original PDFs in `docs/datasheets/revb`. The [part-specific references](passives.md) include the additional 130 pF timer and 55.6 kΩ divider resistor.

| Source and revision | Decision evidence | SHA-256 |
|---|---|---|
| [TI TPS628303](https://www.ti.com/lit/ds/symlink/tps628302.pdf), SLVSG98B, March 2024 | KRZER vs BDRLR pp3–7, 9–13, 16–18, ordering pp30–32, RZE0008A pp38–40. Use the K startup range. Check the actual load response. | `733977a5b89523edf436f093bac8a47737543c9c760bc764ce977ec887290696` |
| [TI TPS62A02](https://www.ti.com/lit/ds/symlink/tps62a02.pdf), SLUSEG9E, June 2024 | DDC option p1. Same 47 µF issue pp12–13. | `cad0b23ab86368916991fc9bb2840df5f9b8013320eb8b62b28ae517e53f6518` |
| [TI TPS62826](https://www.ti.com/lit/ds/symlink/tps62826.pdf), SLVSEF9I, March 2024 | Another option for 100 µF, pp3, 13–14. Different six-terminal package and control network. | `8a309f2a40486a380242d3f178eb4bda3ef4dca3deca647fa82f763d14866f63` |
| [TI TPS62140A](https://www.ti.com/lit/ds/symlink/tps62140a.pdf), SLVSAJ0F, October 2021 | Table p13 permits more capacitance with 2.2 µH. Requires a larger package and different controls. | `7151fc4cb879c36ef3f639cd805d771ef9790b2f708d43abfd0b5cd849c48616` |
| [TI SLYT469](https://www.ti.com/lit/an/slyt469/slyt469.pdf), D. Fernandez, 2012 | pp1–2. Divider efficiency and feedback leakage. This is a design analysis. Use the regulator sheet for limits. | `4a04312f24c42f1c07a2962758216e515f25ae2197321fc3f53dbaf26664f840` |

Use [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) SBVS050N pp3–7 for the additional G33, powered by 5 V. The 130 pF row specifies 0.75–1.75 ms with its stated conditions. A rising input moves the trigger with hysteresis. [Gowin DS1103-1.1.1E](https://cdn.gowinsemi.com.cn/DS1103E.pdf) table 3-7 specifies the I/O supply ramp. [Bourns SRP4020TA](https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf) p1 gives the R47M row, replacing 2R2M. Confirm inductance under switching current and temperature.

### Fixed resistors at elevated temperature, December 14

The manufacturer lists full power through 70 °C. At higher ambient temperature apply the descending line for the selected part size. See the order-specific references in [passives](passives.md) as well.

| Source and revision | Evidence | SHA-256 of original PDF |
|---|---|---|
| [Yageo RT series](https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L), V17, February 12 2026 | RT0603 dimensions p4 table 1, electrical ratings and on-request values p5 table 2, temperature p6 figure 6 | `00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1` |
| [Yageo RC series](https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L), V14, November 14 2025 | RC0402, RC0603 and RC0805 dimensions and limits pp5–6, temperature p7 figure 10-1 | `7b6f0ae72708ca4b38126f84b5407a3e970a94cb60bc1a0afdaeb25a23d839bb` |
| [Gowin DS1103-1.1.1E](https://cdn.gowinsemi.com.cn/DS1103E.pdf) | FPGA bank voltage ramp in table 3-7 for the 3.3 V comparison above | `109265254224924a2a5d662933fbcfbb95f8248535af8f0e64c863c1a48d78f0` |

### Yageo ordering and body cross-check, December 14

The full codes match their individual [specification sheets](passives.md). The family tables also distinguish reel type, body thickness and availability of nonstandard values. These are independent checks against a second manufacturer document.

| Source | Evidence | SHA-256 of original PDF |
|---|---|---|
| [Yageo general-purpose and high-capacitance X7R](https://yageogroup.com/content/datasheet/asset/file/UPY-GPHC_X7R_6_3V-TO-250V), V.29, November 6 2026 | Ordering p2, body classes pp5, 6 and 8 tables 3, 4 and 6, reflow recommendation p15 table 13. Use DA, EB, G3 or GC according to the row. | `c0cecd6c43bc22efe714f99be02b8ffcf5613a8b21ebc74cb1063509d7833cb0` |
| [Yageo general-purpose NP0](https://yageogroup.com/content/datasheet/asset/file/UPY-GP_NP0_16V-TO-250V), V.22, November 25 2025 | Ordering p2, outline p3, 0603 thickness pp5 and 7 tables 3 and 5. The 130 pF timer value is outside E12. The manufacturer accepts requests. [A distributor lists the exact code](https://www.digikey.com/en/products/detail/yageo/CC0603JRNPO9BN131/5883605). Confirm availability before release. | `fab457c0c995f44e07c258ed96f7fef55aff3112de8edf3905d2e2a8abbb63c8` |

The RC and RT family references above supply packing and tolerance codes on p2 and dimensions on p4. Check control of termination width and stencil release separately. No specific Yageo capacitor pad pattern follows from the body drawing alone.

## Logic supply disconnect study

No extra switch is fitted. [The U902 fault study](qualification/CUTOFF.md) compares the following adjustable overvoltage detector limits and typical responses only. TI PDF copies in the local `out/sheets` cache are reference material. Do not redistribute them.

| Source | PDF pages | SHA-256 of the comparison document |
|---|---|---|
| [Texas Instruments TPS25981 SLVSGG6D](https://www.ti.com/lit/ds/symlink/tps25981.pdf) | 8–9 | `8609249da4eb65da1d5398a4cbd5bc3ace4ca1f1f0205e41fbf3873d8e3f8e91` |
| [Texas Instruments TPS25947 SLVSFC9C](https://www.ti.com/lit/ds/symlink/tps25947.pdf) | 9 and 11 | `8f96de389903091650d4f462dcfad3210071c3ae7093623a7978f34baf8a65b4` |
| [Texas Instruments TPS2596 SLVSET8A](https://www.ti.com/lit/ds/symlink/tps2596.pdf) | 7–8 | `66f6bae4494f7bfe7dfdc314e508f0291d9ca1e87265cca9b6fdfeaa5cb19fe9` |
