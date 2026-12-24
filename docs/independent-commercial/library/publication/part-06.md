# Publication cleaning, part 06: `followup/`

**Result: nothing we know to be confidential or private is left in this folder.** Nine of the 68 files needed a small change. All 68 were read in full. Some sources could not be checked and are listed below.

2026-12-23. Reading and text edits only. Removed figures are not repeated here.

## What was changed

| File | Kind of change |
|---|---|
| `contactor-choice.md` | Ratings from a pyrotechnic switch sheet marked confidential were removed. The part is still named, and its ratings now say "unverified". The sheet was dropped from two source lists. |
| `contactor-choice-REVIEW.md` | Ratings from the same sheet were removed, with the reason given. |
| `shorted-drive.md` | A test condition for the P45B cell was reworded, because it matched the confidential specification. The source line now names the public product sheet, version 1.2. |
| `shorted-drive-REVIEW.md` | The same rewording. |
| `battery-current.md` | The P45B sheet was dropped from a source line. The page uses no figure from it. |
| `regen-limit.md` | A test card now says it is a proposal and that the clamp procedure is not yet approved. |
| `stop-button.md` | The test section and the "before each session" list now say they are not yet approved. |
| `learned-lessons.md` | A motor heating card now says its procedure is not yet approved. |
| `learned-lessons-REVIEW.md` | The same note on the matching card. |

The other 59 files needed no change.

## What was checked

- **Confidential sources:** the stored datasheets that have a text layer were searched for the word "confidential". The MA600A sheet is named in this folder, but none of its figures are used.
- **Private details:** a search found no home paths, user names, emails, tokens, signed links or scratch paths. The only people named are published authors.
- **Links:** every relative link points to a file that exists. Section anchors were not checked.
- **Quotes:** no quotation of 15 words or more from an outside source was found. The longer quoted lines are our own proposed wording.
- **Procedures:** the experiment cards were read for wording that sounds like permission to test.

## What could not be checked

- **MA600 Rev. 1.0** (`x1-encoder-age*.md`, `regen-limit-VOTE2.md`): its footer says "proprietary", not "confidential". We read a distributor's copy and did not confirm that the maker posts it. Its figures were kept. **This one needs a decision if the rule is "maker's own posting only".**
- **Two scanned sheets**, the Autoliv switch and the Gigavac note AN-003, have no text layer. They could not be searched for a confidentiality mark, and their figures were kept.
- **Sheets read online but not stored here** were not reopened. Examples are Tecnotion, Pilz and MAX17760.
- **Outside links** were not reopened, so a dead link would not have been noticed.
- **Copied passages** were judged by reading. The text was not compared with each source.

## For another part

`battery/fuses.md`, line 47, gives a test frequency for the P45B resistance and credits the public sheet 1.2. The text of that public sheet does not state a frequency. The P42A frequency on the same line is fine. The file is outside this part and was not changed here.

## Files not read in full

None.
