# The parallel study used three additional datasheets

These historical entries from commit `0033701` belong to the affordable finger investigation. Moving them here preserves the original held board log.

## 2026-12-16 · Affordable finger study, round two (simulation only)

Logged by the integrator from the investigators' own reports. ATTACK2 and TIER100 downloaded
these PDFs; the files are in `docs/datasheets/`, out of git. None is used by a schematic. Each feeds
a simulation parameter or a price row in `revc/force/affordable/team/`.

| Tag | Part | Document and source | Local file | SHA-256 (first 16) | What was read, by whom |
|---|---|---|---|---|---|
| MT6701 | MagnTek MT6701 magnetic angle encoder | Maker's datasheet Rev 1.9 (2024.05, Chinese), via LCSC product C2856764 | `docs/datasheets/mt6701/MT6701-lcsc-C2856764.pdf` | 2e22f871b5963864 | Transient noise 0.01° rms typ (section 5, p. 7); 14-bit core (p. 1). ATTACK2.md, encoder attack |
| TAL220F | HTC-Sensor TAL220F bar load cell | HTC-Sensor sheet, cdn.shopify.com/s/files/1/0761/6561/1847/files/TAL220F.pdf | `docs/datasheets/tal220/TAL220F.pdf` | 74955d97408bc220 | "Hysteresis ± 0.05%FS" (p. 1). TIER100.md read it as a half-width; ROUND2-REVIEW.md finding X1 re-read it and notes the convention is not stated |
| ADA4540 | Adafruit 4540 1 kg bar cell | Adafruit's linked "datasheet", adafruit.com/product/4540 | `docs/datasheets/adafruit4540/adafruit-4540-datasheet.pdf` | 7e71d5c33c4ac282 | Dimension drawing only; no electrical or accuracy ratings. TIER100.md price row |

The Phidgets 3132 figures (hysteresis 390 mg, used by the frozen `CELL`) come from the maker's web
page; no PDF was found. Whether 390 mg is a total width or a half-width is **unverified** (ROUND2-REVIEW.md X1).
