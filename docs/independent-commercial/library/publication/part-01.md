# Publication check, part 1: angle, battery, bench

**No figure from a confidential document was found in these three folders. Small fixes were made to 18 files.** Checked 2026-12-23 by reading and text search only.

## What was changed

| Files | Kind of change |
|---|---|
| angle: practice, procedure, REPORT, sensors. battery: cells, clamp, fire, fuses, REPORT. bench: methods, REPORT, safety | One line added above the experiment cards: hardware cards are proposals, not approved procedures |
| bench: REPORT, REVIEW, SECOND, SECOND-1, SECOND-2, SECOND-3 | One line added above the list of steps or verdicts: test steps and limits are proposals, not approved procedures |
| bench: unknowns | It already said that no card is approved. A link to the procedure status was added |
| angle: procedure | Two links to vendored source files became plain relative paths. Those files are ignored by Git, so the links would break when published |

**Nothing was removed.** The other files needed no change: angle REVIEW, SOURCES and four SECOND files; battery REVIEW, SOURCES and four SECOND files; bench SOURCES.

## What was checked

- **Confidential sheets.** The MA600A and the marked Molicel specification are only named or described as unused. The P45B figures match Molicel's public one-page sheet, version 1.2. The Sensata STPS500 is not mentioned.
- **Stored copies of cited data sheets.** Their text was searched for "confidential", "preliminary" and "not for distribution". The only confidentiality marks were in the two sheets already excluded. The AS5047P and AS5600 sheets carry the word "preliminary" in general text, but no confidentiality mark. The Mersen guide uses "confidential" only for a testing service.
- **Private details.** No home paths, user names, emails, tokens, signed links or scratch paths were found. Names are those of authors, companies or public offices.
- **Quotes.** No quote of 15 words or more was found.
- **Relative links.** Every target exists on this computer.

## Not checked, or for the coordinator

- **MA600 Rev. 1.0.** The cited link is a distributor's copy with a "proprietary" footer that also prohibits duplication. It has no confidentiality mark. It was kept. The maker lists the MA600 on its [own site](https://www.monolithicpower.com/en/products/ma600.html), but we did not confirm that it posts this revision there.
- **Copied passages.** The pages were not compared line by line with their sources.
- **Stored files with no readable text:** one TE EV200 sheet and one patent. The pages take no figure from that EV200 sheet.
- **Web-only sources** were not reopened to look for marks.
- **Links to project pages** work only if those pages are published too.

## Files not read in full

None. All 31 files were read, some in several parts.
