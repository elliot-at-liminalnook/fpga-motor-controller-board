# Publication check, part 10: guide, audit and the top folder

**One figure from a confidential sheet was left in these pages, and it is gone. No private detail, credential or long outside quote was found. Most edits add "not approved for use" where a page could be read as a bench instruction. Most guide pages were searched by pattern only, not read in full.**

2026-12-23. Covers `guide/` with `guide/apply/`, `audit/`, and the seven Markdown pages directly in the library folder. Reading and text search only. Nothing was run.

Kinds: (a) confidential source, (b) private detail, (c) long quote, (d) broken link, (e) reads as permission for an unapproved bench procedure.

## What was changed

| File | Kind | Change |
|---|---|---|
| `audit/switch.md`, repair 9 | a | A figure repeated from the Sensata STPS500 reseller sheet was removed |
| `audit/angle.md`, citation 21 | a | Revision and page numbers of the confidential MA600A sheet removed. No figure stood there |
| `audit/patches.md`, R10 | d | Link to `service.md` now points to the patches folder |
| `guide/motors-A.md`, rule on braking energy | d | Link to a datasheet copy outside Git became plain text |
| `guide/CHECK-USE.md`, line 21 | d | Link to a vendor file outside Git became plain text |
| `guide/FIELD-GUIDE.md`, end of "Words" | e | Says that the first-joint card is a checklist and clears no powered test |
| `guide/calibration.md`, line 26 | e | The winding procedure is named "once it is approved" |
| `guide/robot-ar-arms.md`, experiment card | e | The gear procedure must be approved first |
| `guide/SIMULATIONS.md`, worked example | e | The brake timing waits for an approved procedure |
| `guide/apply/win-06.md`, line 107 | e | "Live procedure" became "current draft, not approved for use" |
| `guide/apply/win-08.md`, line 115 | e | "Still safe" became "still holds by hand", with "not approved" |
| `guide/apply/win-11.md`, `win-15.md`, `win-20.md` | none | Six line numbers moved by two, because of the note below |

**One note was added under the title of 31 guide pages (kind e).** It says that their checks and experiment cards are ideas, and that none with motor power may be done until its procedure is approved. Many of those checks ask for a powered motor. The pages are:

- `audit-precision`, `boards-A`, `boards-CHALLENGE`, `calibration-A`, `calibration-B`, `calibration-CHALLENGE`, `control-B`, `mechanics-B`
- `motors-A`, `motors-B`, `motors-CHALLENGE`, `precision`, `precision-force`, `precision-force-CHALLENGE`, `prior-3`, `prior-5`, `prior-12`
- `quiet-boards`, `quiet-boards-CHALLENGE`, `robot-B`, `robot-cassie-atrias-lessons`, `robot-doggo-pupper`, `robot-mjbots-quad`, `robot-odrive-odri-hands`, `robot-openarm`, `robot-solo-odri`
- `safety-A`, `simulation-A`, `simulation-B`, `testing-A`, `testing-B`

**No change was needed in BRIEF, CONFLICTS, MISSED, NEW-AREAS, PACE, PARAMETERS or QUEUE.**

## What was checked

- **Confidential names.** All owned pages were searched for the three known sheets and for "confidential" and "preliminary". What remains only names a sheet or says that it is not used.
- **Public versions.** The MA600 figures in these pages stand in the public Rev. 1.0 sheet. The Molicel P45B figures stand in the public version 1.2 sheet. Neither text carries a confidential mark.
- **Other stored datasheets.** The first four pages of every PDF in the local library folder were searched for "confidential". Three are marked: the MA600A sheet, the P45B specification 0.2, and a Sensata pyrotechnic switch sheet. The last is not cited in these pages.
- **Private details.** Searches for home and scratch paths, the owner's name, email addresses, tokens and signed links found nothing.
- **Relative links.** File targets were checked in all owned pages. About 50 links in `guide/apply/` look broken, but they are text to paste into other pages, with paths that fit those pages. They were left.

## What could not be checked

- A confidential mark inside a picture, or after page 4 of a stored PDF, would be missed. The exception is the Sensata and Gigavac sheets, which were searched in full.
- Datasheets that were read online and not stored were not reopened.
- Quotes were searched by pattern on single lines. A copied passage without quotation marks would be missed.
- Heading anchors in links were not checked. No web link was opened.
- `guide/prior-13.md` cites an article that carries a notice restricting reuse. The page gives only a few facts from it and asks for a check before publishing. That check is still open.

## Not read in full

- **Read in full or nearly,** some long lines cut: the seven top pages, all audit pages, and these guide pages: ALREADY-KNOWN, CHECK-SOURCES, CHECK-USE, COPY-FROM-OTHERS, EASY-WINS, FIELD-GUIDE, SIMULATIONS, boards, calibration, control, mechanics, motors, precision, precision-position, safety, testing, prior-1, prior-12, prior-13, prior-15, robot-openarm, safety-CHALLENGE, apply/win-06.
- **Read in part:** prior-2, prior-5, prior-14, robot, apply/README, apply/win-18.
- **Searched by pattern only:** every other page in `guide/` and `guide/apply/`.

## For the coordinator

- The three marked PDFs still sit in the local datasheet folder. Git ignores that folder. Keep it out of any published bundle.
- `PACE.md` contains figures about the account's usage allowance. That is outside kinds (a) to (e), so it was left. Decide whether to publish it.
- Many pages name local datasheet copies by path. These are plain text, not links, and an outside reader cannot open them.
- `audit/switch.md` asks for a repair in `mechanical.md`, which another part owns.
