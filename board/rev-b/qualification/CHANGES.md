# Confirm the regulator underside and encoder behavior before release

**Keep the assembly and encoder holds.** TI ties the LM5164 underside to the assembly site. It also narrowed what the AM26LV32E receiver guarantees after a wire fault. Both details matter even with the exact order code on the board.

The [complete register](changes.json) identifies each technical notice, publication date, manufacturer, source URL, local file hash, change page, ordering row and consequence. These are dated manufacturer statements. Distributor copies provide provenance and repeatability at the recorded hashes. They cannot establish the actual lots or rule out later notices.

## Which findings affect this board

| Item | What changed | Decision for PCB `e6318867` |
|---|---|---|
| U801 [TI 20240409000.1 pp1–2](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6153/PCN20240409000.1.pdf) | ASH and MEX use different center metal | [Match the lot to the thermal pad](DDA.md). The current aperture gives 23.8% excess paste volume relative to the ASH example at 127 µm. Confirm U701 separately. |
| U1909 and U2009 [TI 20210112002 p1](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5341/PCNPCN20210112002.pdf) | The receiver guarantees a defined state on open inputs. The guarantee no longer covers terminated or shorted pairs. | [Check both encoder interfaces independently](ENCODERS.md). Each of the eight pairs retains a 120 Ω load after cable removal. |
| Seven [Bourns current shunts](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/329/N1732_Rev.pdf) | N1732 pp1–2 allows one or two trimming cuts | Verify both [thermal and current pickup](SHUNTS.md) against the actual shape. |
| Six [TI AMC23C12](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/1160/PCN20250203002.0.pdf#page=2) comparators | Page 2 corrects the headline tolerance to ±1% and revises delay plots. The commercial ordering row is on p4. | Keep 99–101 µA in the trip model. Resolve the maximum delay during small or short overdrives. |
| [Ethernet startup](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6631/PCN20250225005.0.pdf) | TI revised supply order, oscillator and reset timing. Two notices refer to the same change from A to B. | Use [SNLS638C pp8–12](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=8) for power-up and reset. |
| [Pin 1 marks](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5858/PCN_20240203000.0.pdf) | TI allows a dot or stripe on nine order codes. [The isolated driver](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5352/PCN20230518001.0.pdf) also changed to a dot. | Support both appearances in the inspection program. Verify the actual pin numbers in top view. |
| UCC21750DWR and AM26LV32EIPWR | [TI 20240301002.3A p3](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6065/PDN20240301002.3A.pdf#page=3) and [TI 20230517004.3 p1](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5377/PCN20230517004.3.pdf) place these codes in the replacement column | Keep the exact reel codes. Tests fail if the discontinued order swaps places with the proposed replacement. |

## Coverage of 145 order codes

**The 49 notices apply to 46 orders and 184 component positions.** This includes 47 newly indexed notices with 74 document and order pairs, plus [the jack correction](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6161/PCN_UtRJ45LAN_20240726.pdf) and [the diode grade change](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5646/CN-202308011F.PDF). The separate TDK capacitor revision check brings the partial count to 47 orders. The other 98 remain unverified for change history. No order has complete errata or lot clearance.

The checker scans 249 document references across all codes. Each relates to an actual code and can point to a book used by several parts. Four errata keyword hits lead to supplier support notices and contact information. Six documents mention discontinued options. The exact six TI orders used here each have an active production row. A text search can miss a drawing, scanned page or separate errata bulletin. For release, obtain current manufacturer histories, supplier and lot information, resolve any differences and rerun affected checks. Do this first for protection, power and the high-count passive families.

## Repeat the audit locally

Run from `board/rev-b` after the part, thermal pad and packing checks. Use the local manufacturer cache. Document paths and SHA-256 hashes appear in the [notice register](changes.json), [manufacturer register](maker-sources.json) and [packing register](packing-sources.json). No macros run. A mismatch stops the check. For 20240610001.1 use the identifier printed in the notice. DigiKey's file name ends in 000.1.

```sh
python3 -B qualification/notices.py
python3 -B qualification/tests_notices.py -v
```

Search `out/qualification/live/notice-review.csv` by order code. Read `manufacturer-changes.csv` for the individual notices, `regulator-sites.csv` for the construction comparison, and `revision-scan.csv` for search results by PDF page. Blank results indicate no matching text in those bytes. Each order has a separate inspection hold where fitted.
