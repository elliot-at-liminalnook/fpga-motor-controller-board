# Is the library fit to publish?

**Yes. We found no figure from a confidential document, no private detail and no broken working link left in this folder.** The check was a search plus reading, not a guarantee; its limits are listed below.

*First check, 2026-12-23, evening; the [second](#second-check) and [third check](#third-check) below cover later changes. It covers every Markdown page under `library/`, including `wave3/`. This page never repeats a removed figure.*

**Confidential** here means that the document itself carries a mark such as "confidential" or "not for distribution".

## What this check changed

| Kind | What was done | Files |
|---|---|---|
| Confidential source | One test condition for the Molicel P45B cell removed. The public sheet 1.2 does not state it | `battery/fuses.md` |
| Confidential source | Revision number of the MA600A sheet removed. No figure stood there | `angle/SECOND-1.md`, `angle/SECOND-3.md`, `audit/stopboards.md`, `audit/guesses.md` |
| Link that would break | Links to a vendor copy that is not in Git now go to the maker's public page | `reality/actuators.md`, `wave3/emissions/REPORT.md`, `wave3/emissions/SOURCES.md` |
| Could read as permission | One line added near the experiment cards: they are proposals, and no hardware step is approved | See the next list |

**Pages that got the "not approved" line:**

- `code-joint/`: boards-REVIEW. `code-studies/`: legratio-REVIEW.
- `debates/`: battery-A, brake-side-A, drive-bought-or-copy-A, drive-bought-or-copy-B.
- `evboard/`: power, SECOND-3. `evlogic/`: evidence, interfaces, monitor.
- `failures/`: part-01 to part-05.
- `fall/`: falling, onejoint, pushes, REPORT.
- `followup/`: battery-current, brake-low-supply-REVIEW, brake-sizes, contactor-choice, creeping-clamp, drive-heat-again and its REVIEW, independent-check, lock-after-reset, motor-choice and its REVIEW, permission-time, quiet-drive-option, regen-limit-REVIEW, ride-through, shorted-drive and its REVIEW, smallest-stop and its REVIEW, start-blind, steel-shaft-or-other-gear and its REVIEW, true-arm and its REVIEW, x1-encoder-age and its REVIEW.
- `guide/`: audit-drives, audit-precision-CHALLENGE, audit-stops, precision-position, prior-15, robot-berkeley-lite.
- `landing/`: absorbers, published, shorting, REPORT, SECOND.
- `pages/`: PACKAGE. `specs/`: small-stop-board-REVIEW.
- `procedures/`: brake-time-REVIEW, motor-heat-REVIEW.
- `reality/`: actuators, faults, robots, REPORT.
- `sensing/`: fingers, noise, tactile, REVIEW.
- `wave3/`: the detailed pages and REPORT of all five topics, except `emissions/emission.md`, which already said it.

Earlier part checks made their own changes. They are listed in [publication/](publication/).

## What was checked

- **Confidential sources.** Every mention of the MA600A, the P45B and the Sensata STPS500 was searched. What remains only names a sheet or says it is not used. P45B figures match the public sheet 1.2.
- **Stored data sheets.** The text of 354 PDFs in the library's own data sheet folder was searched for "confidential", and the first 12 pages of about 1,200 others. No cited sheet carries the mark, apart from the three already excluded and the NAU7802, which one page names only to say it is not used.
- **Private details.** No home path, owner's name, private e-mail, token, signed link or scratch path was found. One address-like string is a public mailing list's name inside a web link.
- **Quotes.** No source quote of 15 words or more was found. Longer quoted text is our own proposed wording or the title of a paper.
- **Relative links.** All were tested. The only missing targets are in `guide/apply/win-*.md`. They sit inside text meant for pasting into other pages, so they do not show as links here.
- **Bench procedures.** All ten carry "Not yet approved for use" at the top. No page was found that gives permission.

## What nobody could check

- **Marks that are pictures.** A text search cannot see them. A few stored PDFs are scans with no text.
- **PDFs not stored here.** Roughly 40 or more cited sheets were not opened again. One very large catalogue (a planetary gear maker's) was skipped. In most sheets the library does not cite, only the first 12 pages were searched.
- **The MA600 sheet, Rev 1.0.** Its footer says "proprietary", not confidential. Our link goes to a distributor's copy. We could not confirm that the maker posts this revision itself.
- **Close paraphrase.** Pages were not compared with their sources side by side. A copied passage without quote marks could have been missed.
- **Web links and heading links.** They were not all opened.
- **Every line.** The main pages were read in full. Many detailed pages were only searched for patterns.

## For the owner to know before publishing

- **Links out of this folder** point to `topics/` and `independent/`. They work only if those folders are published too.
- **`PACE.md`** shows how much of an account's usage limit was spent, hour by hour. It is not a secret, but it is of no use to readers. Consider leaving it out.
- **`guide/prior-13.md`** cites a few facts from a journal article that carries a reuse notice. No passage is copied.
- **The marked PDFs** are still in the data sheet folder, which Git ignores. Never add that folder to a bundle.
- **Later edits are not covered.** A page changed after this check needs a new search.


## Second check

*2026-12-23, 20:28 to 20:31. It covers the 160 other Markdown pages changed after 19:25. Pattern searches over all of them; only a few were read in full.*

- **Confidential sources:** no figure found. Every mention of the known sheets names the public or released version, or says the marked one was not used. The public P45B sheet was opened again: its 15 mΩ and its temperatures match. A word search of the cited PDFs stored under the same file name found no mark.
- **Private details:** no home path, private name, e-mail address, token or signed link found.
- **Quotes:** no source quote of 15 words or more found. The long quoted passages we looked at are our own proposed wording.
- **Links:** 39 lines held a relative link that did not work from its own folder. All sit in wording meant for other pages, so they now show as text to paste. No other dead relative link was found outside `guide/apply/`, whose paste texts were left out of this test. A few links in the review pages open the draft of the same name here, not the main page.
- **Permission:** a "no hardware step is approved" line was added to `pages/README.md`, `CONFLICTS.md` and `specs/small-stop-board-FINAL.md`. In `BRIEF.md`, the first-joint advice now waits for the owner's yes and an approved procedure.
- **`PACE.md`** is still best left out. It is a work log about account usage.
- **Not checked:** web links, heading links, text inside pictures, close paraphrase, and whether the technical claims are right.

READY TO PUBLISH

## Third check

*2026-12-23, 20:51 to 20:54. It covers the ten pages changed after 20:31, without this page and `PACE.md`: `BRIEF`, `QUEUE`, `MISSED`, `pages/README`, `repairs/README`, repairs 17 and 18, `specs/combined-board`, its review, and `followup/elbow-size`. All were searched by pattern and read once, quickly.*

- **Confidential sources:** no figure found. We searched the text of the stored sheets that these pages cite, and found no confidentiality mark. The RobStride specification and the Damiao guide were not stored, so we fetched public copies. RobStride posts its own; the Damiao guide came from a conference site. Neither text carries a mark. Our copies may be other editions than the ones cited.
- **Private details:** no home path, private name, e-mail address or token found.
- **Quotes:** no source quote of 15 words or more. The long quoted passages are our own proposed wording.
- **Links:** every relative link and every heading link on these pages leads to something that exists.
- **Permission:** two lines added. The start sequence in `specs/combined-board.md` and the experiment cards in `followup/elbow-size.md` now say that they are not approved.
- **`PACE.md`** was not checked and is still best left out.
- **Not checked:** the ES1D diode sheet (no stored copy found), web links, marks that are pictures, close paraphrase, and whether the technical claims are right.

READY TO PUBLISH
