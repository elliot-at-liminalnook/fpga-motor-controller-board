# Printed dimensions come from two published experiments

**Use these records as examples of error patterns.** A printed-hole diameter does not measure the position of its center. An external length error does not measure bearing runout. Neither experiment sampled kitchen-table builders.

## Hole measurements

[Diana Popescu, 3D-printed holes accuracy, Mendeley Data V2, 2022](https://doi.org/10.17632/4h6ttzh9bf.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [paper by Popescu, Amza, Marinescu, Iacob and Căruțașu](https://www.mdpi.com/2076-3417/13/1/41), section 2.1, explains the specimen, print settings and measurements. Used the V2 workbook `supplementary_material-veVtYF.xlsx`, Mendeley file `a173433a-9aae-4a7c-a69c-67ec9e478673`. [The extractor](../holes.py) checks size and the repository's SHA-256 hash before reading bounded XML members. No workbook code runs.

- `bores.csv` contains paired X/Y inside dimensions from sheets Piesa 1–12, B5:E19. We reshaped two ends of each of 15 counterbores into 30 sections in order, assigned nominal sizes 6, 8 and 10 mm and checked all 72 cached size/axis means. Three decimals in millimeters.
- `sites.csv` contains four-decimal section averages from Manufacturing sites E7:I36. Site 1 duplicates Piesa 1. Sites 2–4 show different PLA production setups. Site 5 also changes material to ABS. A mean cannot show whether a hole is round. The sterilization experiment is excluded.

## Outside dimensions

[Sherri L. Messimer, Tais Rocha Pereira, Albert E. Patterson, Maliha Lubna and Fabiano O. Drozda, 2019, JMMP 3(1), 6](https://doi.org/10.3390/jmmp3010006), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `dimensions.csv` extracts means and standard errors for PLA and PETG from tables 3 and 7, ten specimens per cell. We retained orientation and raster angle and named the dimensions in millimeters. [The extractor](../dimensions.py) pins the [publisher XML](https://mdpi-res.com/d_attachment/jmmp/jmmp-03-00006/article_deploy/jmmp-03-00006.xml) by local SHA-256 and converts standard errors to within-setting standard deviations using equation 2. This is a transcription of published statistics, without access to the underlying individual samples.

## Rebuild

The checked-in extracts are sufficient offline. Optional source replay uses the project's existing Requests package over HTTPS. Run `python3 -Bm revd.holes --fetch` and `python3 -Bm revd.dimensions --fetch` at the project root. These verify the CSV contents without modifying them. Cached originals stay outside Git under `revd/out`. Source changes or unrecognized file hosts should be investigated before accepting new hashes. Only the extracted data here use the above licenses.

## Silicone samples

Ellen Roels, Aleix Costa Cornellà and Joost Brancart, [A standardized elastomer characterization framework for soft robotics, accompanying dataset](https://doi.org/10.5281/zenodo.14983287), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [accompanying article](https://doi.org/10.1002/aisy.202500699). `rubber.json` is a modified extract. We selected five silicone types, interpolated the 22 compression files at eight strain levels, converted MPa to Pa and sampled five separate relaxation histories at 18 specified times in seconds. Included force in N and observed peak strain and timing. No changes to the original research are implied.

Use `python3 -Bm revd.rubber` offline. To regenerate the calculations from cached CSV archives use `--source`. To fetch missing archives from the [publisher record](https://zenodo.org/records/14983287) use `--fetch`. [Source code](../rubber.py) checks each bounded HTTPS range, original byte count and deposited MD5 as well as a local SHA-256 before parsing only the indicated numerical data. No spreadsheet macros or executable code. The 80 MB original stays local under `revd/out`.
