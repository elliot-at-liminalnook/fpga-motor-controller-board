# Publication cleaning, part 3: code-joint, code-studies, tests, failures

**We found no figure from a known confidential sheet, no private detail and no missing link target in these 116 files.** But 61 of them were only searched, not read in full. They are listed below. Seventeen files were changed, all in a small way.

Written 2026-12-23. Reading and text searches only. No figure, table value or link was removed or replaced.

## What was changed

| Files | Kind of change |
|---|---|
| `failures/part-01`, `02`, `03`, `04`, `05`, `09`, `12` | One line added under the title: hardware checks are proposals, none is an approved procedure |
| `failures/NEWFAULTS`, `NEWFAULTS-REVIEW` | The same line, also for start tests |
| `code-joint/boards`, `boards-REVIEW` | The same line |
| `code-studies/FIXLIST`, `legratio`, `legratio-REVIEW` | The same line. In FIXLIST it adds "also after the listed repairs" |
| `code-studies/benchday`, `benchday-REVIEW` | One line added: the bench day is a proposal and not approved, also after the listed repairs |
| `code-joint/scoring-REVIEW` | Mention of a session's scratch folder removed. The statement that a file was written outside the repository stays |

No sentence we read gave permission for a bench test. The lines were added because short hardware cards can be mistaken for ready instructions.

## What was checked in all 116 files

- **Confidential sources, by name.** The battery cell and the pyro fuse on the known list are not mentioned. The MA600A is named once, in `failures/part-05`, only to say that its preliminary sheet is not used.
- **Private details, by pattern.** Home paths, user names, email addresses, tokens, signed links and scratch paths. None is left. This search cannot find a private person's name that we did not know to look for.
- **Relative links.** Every target file exists, checked again after the edits. Links to a heading were compared by eye with the headings.
- **Long quotes, by pattern.** The long ones found are our own proposed wording or our own pages. The search is rough and can miss a copied passage without quote marks.

## Datasheets behind the figures

- **MA600 angle sensor:** the main figures were compared with the stored Rev. 1.0 sheet and match it. That sheet carries a "proprietary" footer and no confidential mark.
- **No confidential mark found by text search** in the stored sheets for the mayr brake, the PLE gears, TPS4811-Q1, INA240, BQ76952, FDMT80080DC and the SMCJ diodes.

## What could not be checked

- **Whether the MA600 maker itself posts Rev. 1.0.** `code-joint/sensors` links a distributor's copy. We did not look online. If the maker's own page has it, that link is better.
- **Outside web pages.** None was opened, so we did not compare our text with them for copied passages.
- **Marks that are pictures.** The search reads text only. A stamp in an image would be missed.
- **Sheets that are cited but not stored here.** Their status is unknown.
- **Whether the technical statements are right.** That was not the task.

## Not read in full

These were searched by pattern, and the matching lines were read:

- **`code-joint` (20):** `core`, `drives`, `emulator`, `faults`, `level1`, `load`, `play` and `predict`, each with its REVIEW; `scoring`; `FIXLIST-REVIEW`, `parts-REVIEW`, `supply-REVIEW`.
- **`code-studies` (22):** `guardpack`, `holdarm`, `reveinjoint`, `robotstop`, `shake`, `showdown`, `stepping`, `watchmore`, `weakout` and `wholeleg`, each with its REVIEW; `boardfirmware-REVIEW`, `FIXLIST-REVIEW`.
- **`tests` (19):** `guards`, `holdarm`, `landcatch`, `package`, `reveinjoint`, `robotstop`, `showdown`, `virtualjoint` and `weakout`, each with its REVIEW; `watchmore-REVIEW`.

The other 55 files were read in full or nearly so. In `tests/PLAN`, `code-studies/FIXLIST` and `failures/NEWFAULTS-REVIEW` a few lines may have been missed, because they were read in pieces.

**If one more check is possible before publishing:** read the 61 files above for copied passages and for figures without a source. A pattern search is weakest there.
