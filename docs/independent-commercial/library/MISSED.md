# What the library missed

**The advice holds, but it still rests on hand sums that share a few guessed inputs. Five of the six missing subjects now have pages. What stays open is mostly what reading cannot give: a run, or a measurement.**

*2026-12-23, by the critic, second edition, updated by the editor. Reading and text search only. "Not found" means that a search for the words listed found no page. It does not prove that nobody mentioned the subject in other words.*

## Missing subjects: what happened to them

| Gap in the first edition | Now | Still open |
|---|---|---|
| **Limb strength and bending** | **Covered by hand sum.** A plain 40 × 2 mm arm tube survives a 165 N·m stop 3.2 times over ([limbs](wave3/limbs/SECOND.md)) | The clamps at its ends, dents, leg tubes, and any fall |
| **How the robot knows its own tilt** | **Covered.** An alarm rule for a frozen sensor stands ([tilt](wave3/tilt/SECOND.md)) | What to do in mid step when tilt is lost. How long it may freeze |
| **Radio noise sent out, static shocks** | **Covered from published tests** ([emissions](wave3/emissions/SECOND.md)) | No moteus has published emissions or shock results that we found. Motor winding-to-body capacitance is unmeasured |
| **Water, dust and sweat** | **Covered.** The rule is "indoors, dry, clean" (same page) | How much torque a damp or oily brake loses |
| **Who may send orders** | **Covered.** Six design changes stand ([orders](wave3/orders3/SECOND.md)) | None is written in code. "No motion orders from the network" fell, 1 vote of 3 |
| **Shipping and storing the battery** | **Not covered.** "UN 38.3" and "UN 3480" are still found only on this page | Ask the pack seller before choosing a pack |

## Thin spots: what happened to them

1. **Every distance uses one method. Open.** The 125, 148 and 210 mm figures come from one kind of hand sum. [Queue](QUEUE.md) job 1 is the first check of it.
2. **Gear stiffness and play. Open.** The stiffness was calculated for another machine. The play is one forum post. Only job 12, on the bench, can replace them.
3. **Motor cooling. Said, not solved.** The brief now gives both effects. Similar motors disagree by 2.5 times.
4. **The small guard. Attacked again, and it lost its place.** Version 5 is ready for a logic check only. Nobody has reviewed its last repairs. **The combined board now has a [page](specs/combined-board.md):** 33 parts for one joint, reviewed once, never simulated. It leads only narrowly, about 6 in 10.
5. **Knee and hip roll. Open.** A hot 4 N·m brake holds 42 N·m at the knee, which needs 40 to 43. The 5.5 N·m type holds 58, by hand. The votes on hip roll split.
6. **Two joints at once. Covered by hand sum** ([two joints](wave3/twojoints/SECOND.md)). The bent arm is one reviewer's sum, and our whole-robot simulation cannot show a robot hitting itself. Job 10 is the first run.
7. **Citations in the later areas. Covered.** The [audits](audit/) of the nine later areas and the five new ones checked 999: 889 right, 89 wrong or incomplete, 21 not opened or not confirmed. That is about one in eleven. The first 20 areas had 171 of 1,365, about one in eight.
8. **The course. Open.** Its 16 lessons still have no review page. Treat them as drafts.
9. **The replacement texts in [pages/](pages/). Covered.** All 17 files were reviewed and rewritten, and six drafts that would have brought a settled mistake back are gone. The [index](pages/README.md) settles their clashes. No edit has been applied or tested.
10. **The index of edit cards. Covered.** [It](guide/apply/README.md) now lists all 20.

## New gaps, found in this check

| Gap | Why it matters | Smallest next step |
|---|---|---|
| **The combined board: count done, choice open** | It needs 33 parts for one joint, not the guessed 20 to 24. No rule yet tells when a reset has failed | Its logic check, Card 1, for both boards with a program |
| **Two sets of rules decide the same contest** | [Job 3](QUEUE.md) now has a full table. [Repair 4](repairs/04-relay-help.md) still says "14 better than the relay". They could disagree | Choose one before the run |
| **A late vote used a superseded number** | The 24 kΩ timer was checked against 0.103 ms, not 0.206. It could still stop a healthy drive | Settled in [conflict 2](CONFLICTS.md). The [emissions](wave3/emissions/SECOND.md) page still says 24 kΩ |
| **The bench program never asks our drive for permission** | With our setting on, the drive should refuse every order. [Repair 17](repairs/17-permission.md) is now written | Repair the robot program's sender too: same gap, nothing written |
| **A quiet drive that ignores its stop wire is never reset** | [Repair 18](repairs/18-quiet-and-ignoring.md) covers up to seven of ten stored rows. With a silent robot computer nobody asks the drive | A board that asks the drive itself. No page yet |
| **The 18 repairs have never been compiled** | They change shared lines, and one turns an existing test red | The order in the [repair plan](repairs/README.md) |

## Why agreement here is weaker than it looks

- **Three votes are not three measurements.** The reviewers read the same pages, the same code and mostly the same sources.
- **The blind repeats are better evidence,** because their authors worked without our answer. They could still open the same public sources, so they are not fully separate.
- **The library is too big to check.** It has more than 870 files, written in about four hours. I did not read most of them.
- **Corrections do not always travel.** The timer vote above is the newest example.

## Errors reported earlier

The four errors that the first edition listed in PARAMETERS and CONFLICTS are corrected there.

## Which agents broke a rule, and does it matter

| Slip | Where it is recorded | Does it matter? |
|---|---|---|
| Used a data sheet marked confidential (angle chip MA600A) in three areas | [angle](audit/angle.md), [stop boards](audit/stopboards.md), [guesses](audit/guesses.md) | **It did.** The figures were removed and the finding fell. The [publication check](PUBLICATION.md) found none left |
| Used a battery specification marked confidential | [guesses](guesses/REPORT.md), [publication check](PUBLICATION.md) | **It did.** One figure and two test conditions were removed. The public sheet is used now |
| Used another confidential maker's sheet | [switch](switch/REPORT.md) | No. Removed, and nothing depended on it |
| Typed `python3 --version` | [ride-through](followup/ride-through.md), [joint tests](tests/virtualjoint.md) | No. No script ran |
| Used `awk`, `sort` and similar tools, and wrote one scratch file outside the repository | [scoring review](code-joint/scoring-REVIEW.md) | No. It only viewed stored rows. This check also used `awk`, to shorten file lists |
| Used `curl` on a maker's home page | [open mechanics, review 2](openmech/SECOND-2.md) | No. Nothing was saved |
| Saved PDFs that are not makers' data sheets: a patent, NASA papers, insurers' guides | The local data sheet folder, outside Git | Little. They are public and not republished. I cannot tell which agent saved them |

**These are the slips that agents reported or that a text search can show.** I could not see their commands, so there may be others.

**Barred sheets are still on the disk.** At least two lie in the local data sheet folder. Git ignores it, so they will not be published, but a later agent could open them. The owner may want to move them away.

## What I checked, and what I did not

- **Checked:** the numbers in the brief against the pages it links and the newest vote or repair behind them. The jobs in the queue against their sources. The sum of the 14 audits.
- **Opened in the project's code:** the fault planted with no value, the score that accepts "brake closed", the lock that looks at two flags only, the planned stop that reports no slow-down, and the bench program's order of brake and stop. All five read as the repairs say.
- **Not checked:** the outside papers and data sheets, and the stored simulation rows. For those I rely on the audits and reviews.
- **This is not a safety assessment.** A corrected brief does not make any joint safe to stand near.
