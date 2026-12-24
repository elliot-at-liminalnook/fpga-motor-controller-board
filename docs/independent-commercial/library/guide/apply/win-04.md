# Win 04: draw a main fuse first after the battery

**Status: ready after a named decision.** The owner must say yes to section 5. The old texts matched the files on 2026-12-23, and by reading, no existing test breaks. The new test was not run.

**Add one main fuse to the stop board drawing, right at the battery's plus terminal and ahead of the contactor, and leave its size blank.** Today a short in the contactor or its cable has no fuse in front of it. That can start a fire.

*PROPOSAL, 2026-12-23. No existing file was changed and no test was run. Nothing is built or measured. Item 4 of [EASY-WINS](../EASY-WINS.md), rule 53 of the [FIELD-GUIDE](../FIELD-GUIDE.md).*

**Words.** *Contactor*: a large relay that switches the whole battery. *Branch fuse*: the fuse of one supply cable that feeds a few drives. *Breaking rating*: the largest current a fuse is tested to stop. *Clamp*: a switch and resistor that burn returned braking energy.

## 1. Why

| Finding | Value | Source | Evidence and confidence |
|---|---|---|---|
| A battery circuit is protected at its source, with a DC-rated fuse | "Circuits shall be protected at the source" | Mersen, Application Guide for Energy Storage, PDF p. 13 (`docs/datasheets/library/mersen_bess_guide.pdf`) | Maker's summary of American code for large stores. High for the principle; the code itself may not cover a robot |
| The fuse belongs ahead of the contactor | It covers faults too large for the contactor to break | Same guide, PDF p. 12 | Maker's guidance. High |
| Its voltage rating must cover the highest voltage of the circuit | Ours: 37.8 V, a full battery | Same guide, PDF p. 6. Ours: `topics/STOPBOARD.md`, limits table | Maker's guidance; our cell choice. High |
| One bolt-down car-type fuse is too weak in voltage | 32 V DC, breaks 1,000 A | Littelfuse MIDI 498 sheet (`docs/datasheets/littelfuse_midi_498.pdf`) | Maker's specification. High |
| The short could be large | 37.8 V ÷ 0.045 Ω = 840 A | `topics/SHORT.md:109` | Estimate; the 45 mΩ is a guess. Low |

**Why the text below asks for 42.3 V, not 37.8 V.** Our own fuse check already does: `suits()` in `independent/commercial/studies/short/branch.py:41` uses 37.8 + 4.5 = 42.3 V.

- That figure is the peak on a branch in our simulation when the battery **drops out** while the joints brake hard and the clamps work (`studies/package/supply.json`, nine cells).
- It is a cautious floor, not a need we have shown. With the battery connected, the fuse has to stop about 37.8 V.
- With a dead clamp the branch reaches 52.9 V. By hand, an opened main fuse then has only 52.9 − 37.8 = 15 V across it, because the battery holds its other side.
- The floor costs us nothing: the Eaton JJN family we chose for the branches is rated 160 V.

## 2. Every edit

Paths starting with `topics/` or `library/`, and `RECOMMENDATION.md`, are under `docs/independent-commercial/`. Line numbers are from 2026-12-23, before any edit. Work from the bottom of each file upwards, or search for the old text.

### `topics/STOPBOARD.md`: five edits

**A. Lines 34 to 37, the drawing.** Find `battery - contactor - fuse -+-`. Replace all four lines with:

```text
battery - main fuse - contactor - branch fuse -+- branch switch Q7 --+-- drives
                                               |                     +-- clamp Q8 + 1 ohm
                                               +- 24 V  - brake coils, two switches each
                                               +- 12 V  - 5 V - 3.3 V - processor, timer chips
```

Lines 35 to 37 only move 19 spaces to the right.

**B. After line 42,** the end of the drawing. New paragraph, with a blank line on each side:

```text
**The main fuse sits at the battery's plus terminal, and one serves the whole robot.** It covers a short in the contactor or the main cable, which no branch fuse can stop. Its direct-current rating must be at least 42.3 V. A full battery gives 37.8 V, and 42.3 V is the floor our fuse check already uses. The Littelfuse MIDI 498 is rated only 32 V. The fuse must also be able to break the pack's full short-circuit current. **Its size is open, so do not order one yet.** If it opens, every joint loses the battery, and a loaded one falls until its brake grips. We have not simulated how long that takes. This fuse is not among the 128 breaks above.
```

**C. Line 58, the block table.** Insert this row above the one that starts `| Contactor loop | Drops the whole battery`:

```text
| Main fuse, at the battery | Opens on a short ahead of the branch fuses. Size open | Short in the contactor or the main cable |
```

**D. Line 234.** With two fuses, "the fuse" is unclear. The same sentence also hides a known fault, so say it here.
- Old: `Feed the board's own power after the fuse and before Q7.`
- New: `Feed the board's own power after the branch fuse and before Q7. **Open fault:** that point is behind the contactor, which the board itself must close. As drawn, the board cannot start. The cure is not decided yet.`

**E. Line 331.**
- Old: `Fuse, contactor, sense resistor and output diode: see [SHORT](SHORT.md).`
- New: `Branch fuse, contactor, sense resistor and output diode: see [SHORT](SHORT.md). Main fuse: not chosen.`

### `topics/SHORT.md`: one edit

**F. Line 151.**
- Old: `5. Choose a main fuse for the pack. We sized only the branches.`
- New: `5. Choose the size of the main fuse once the pack and its cable are known. Its place is fixed: first after the battery, ahead of the contactor ([stop board](STOPBOARD.md#the-two-boards)). It needs a direct-current rating of at least 42.3 V. We sized only the branches.`

### `RECOMMENDATION.md`: one edit

**G. After line 73,** which starts `- **Every branch:** a fuse, backup diodes and a clamp.` This is the buying advice, and it names no main fuse. New line:

`- **At the battery:** one main fuse at the plus terminal, ahead of the main contactor. Its size is open, so do not order one yet ([stop board](topics/STOPBOARD.md#the-two-boards)).`

### Library pages that would become out of date: three edits

**H. `library/guide/FIELD-GUIDE.md:243`.**
- Old: `The board drawing has none, and no size is supported yet.`
- New: `The board drawing now shows one. No size is supported yet.`

Rule 53 itself says "above the full pack voltage". That stays true.

**I. `library/guide/EASY-WINS.md:71`.**
- Old: `"DC rating above 37.8 V"`
- New: `"DC rating at least 42.3 V"`

**J. `library/course/lesson-09.md:20`.** Replace the first two sentences and keep the third.
- Old, first: `The planned order is battery, contactor, fuse, branch switch, drives ([STOPBOARD](../../topics/STOPBOARD.md)).`
- Old, second: `Our [fuse study](../battery/fuses.md) asks for a main fuse at the battery's plus terminal too.`
- New: `The planned order is battery, main fuse, contactor, branch fuse, branch switch, drives ([STOPBOARD](../../topics/STOPBOARD.md)). The main fuse was added after our [fuse study](../battery/fuses.md); its size is still open.`

### Searched, and left alone

I searched for "fuse", "contactor" and the old order in Markdown, Python and data files, outside vendor and build folders.

- **The old drawing** exists only at `topics/STOPBOARD.md:34`.
- **Dated study records describe the old state.** Leave them as history: `library/battery/` (`fuses.md`, `REPORT.md`, `REVIEW.md`, `SECOND.md` and `SECOND-1.md` to `SECOND-3.md`), `library/pages/SHORT.md:83`, `library/failures/part-10.md:36` and its review, `library/guide/CHECK-USE.md:155`, `library/guide/robot-toddlerbot.md:141`.
- **`library/pages/STOPBOARD.md:89, 90` and `library/CONFLICTS.md:206` propose other text for lines 34 and 234.** They add the fuse and the cure for the start-up fault together. Apply those **or** edits A and D, not both.
- **`library/specs/leg-power.md:11,20` agrees.** It also puts a hand disconnect after the main fuse. That is a separate proposal.
- **Wins 2 and 14 edit other lines of `topics/STOPBOARD.md`** (from 239 on). No text overlaps, but line numbers move.
- **Price:** `independent/commercial/architecture/prices.csv:36` already has a line for "Main contactor, fuse, precharge".
- **`independent/commercial/studies/stopspec/walk.py`** knows only the branch fuse. Edit B says so, and the 128 stays true.

### A fault this change does not repair

**As drawn, the logic that must close the contactor gets its power from behind the contactor.** So it could never start. The old drawing has the same fault.

- The cure, backed three to none in `library/stopboards/SECOND.md` row 7: feed only the logic and the contactor coil ahead of the contactor, through a small fuse of their own.
- **The brake supply must stay behind the contactor.** Otherwise a dropped contactor no longer closes the brakes.
- It changes the break tables, so it needs its own change. If it is accepted first, use its text for line 234 and skip edit D.
- A first joint on a bench supply can give the contactor its own 24 V supply.

## 3. The test to write first

No program changes, but a small test keeps the order from being lost.

**In words:** read the drawing line in `topics/STOPBOARD.md` and require the order battery, main fuse, contactor, branch fuse, branch switch. Then plant the old line and require the check to reject it. `in_order` goes at the top level of `independent/commercial/tests/test_stopspec.py`, the test in its class `Page`.

```python
# SKETCH, NOT RUN
ORDER = ('battery', 'main fuse', 'contactor', 'branch fuse', 'branch switch')

def in_order(line):
    at = [line.find(x) for x in ORDER]
    return -1 not in at and at == sorted(at)

def test_main_fuse_comes_first(self):
    line = next(x for x in PAGE.read_text().splitlines() if x.startswith('battery - '))
    self.assertTrue(in_order(line), line)
    self.assertFalse(in_order('battery - contactor - fuse -+- branch switch Q7 --+-- drives'))  # planted: the old drawing
```

| When | Positions by hand, counted from 0 | Expected |
|---|---|---|
| Before the edit | battery 0, main fuse missing (−1) | **Fails** |
| After the edit | 0, 10, 22, 34, 50 | Passes |

**The voltage is already guarded.** `test_short.py:81` requires that MIDI 498 is refused: 32 V is below 42.3 V. It requires that Eaton JJN passes: 160 V and 20,000 A, against 37.8 ÷ 0.005 = 7,560 A for a stiff pack. This covers those two parts, not a main fuse size.

**Existing tests, by reading only.**
- `test_stopspec.py` compares the generated tables and the counts at the top of the page. No edit touches those, and the block table is not generated.
- `test_short.py` looks for numbers that edit F leaves alone.
- `test_documents.py` checks local links. Edits F and G link to `#the-two-boards`, which exists.
- I found no locked prediction that covers these lines.

**What the test does not cover:** whether a real fuse opens in time, or whether a builder follows the drawing.

## 4. What could go wrong, and how to undo it

| Risk | Answer |
|---|---|
| Somebody orders a fuse from the drawing | The new text says the size is open |
| Too large a fuse behind a small pack gives false comfort. By our reading of the maker's curve, a JJN-200 may need minutes at 263 A, one string of cells | Choose pack, cable and fuse together. `library/battery/fuses.md`, finding 6 |
| Too small a fuse opens during normal work, and the whole robot loses its supply. **This is the new way to drop a load** | Log the real battery current first. The guide asks for at least 1.25 times the heating (RMS) current, PDF p. 6 |
| The main fuse opens while joints brake, and the energy has nowhere to go | The clamps must work without the battery. In our simulation they then hold 42.3 V |
| The main fuse opens before a branch fuse | Compare both makers' curves when the size is chosen |
| A short behind the main fuse is also fed by the drives' capacitors, which this fuse does not see | Known, not solved: `library/followup/contactor-choice.md`, open questions |
| Readers think fire is now solved | It is not. A fuse does not stop a short inside a cell, or an arc that draws less than normal current |
| Another proposal edits the same page | Search for the old text, not the line number |

**To undo:** put the old texts back and remove the test. Copy the files first: on 2026-12-23 these folders were not yet in Git, so Git cannot restore them. No program, stored result or part order depends on this change.

## 5. The owner's decision

**May we add the main fuse to the drawing now, with its size left blank and nothing ordered? Yes or no.**

I advise yes. The library's second review of the battery work backed the same order, three votes to none (`library/battery/SECOND.md`, row 2).

## 6. What stays unproven until hardware

- **The size.** It needs a chosen pack, its measured resistance, the main cable and a logged battery current.
- **The clearing time,** arc included, and whether the fuse protects the contactor. The Eaton sheet we hold prints average *melting* time only.
- **The real short-circuit current.** 840 A rests on a guessed 45 mΩ. For eight strings of cells the library estimates about 2,850 A (`library/followup/contactor-choice.md`).
- **What the robot does when the fuse opens.** By hand, brakes start to close when the boards lose power. Charge left in the drives' capacitors may delay that.
- **The length of unfused cable.** Keep it as short as possible. The 100 mm in `library/specs/leg-power.md` is our choice, not a measured limit.

The first bench steps use a current-limited supply. Nothing there waits for this fuse.

## Changed after attack

- **42.3 V was explained wrongly.** The page said braking reaches it. The stored run is for a battery that drops out during braking. The number stays as a cautious floor, now labelled so, in section 1 and edit B.
- **One place was missed.** `RECOMMENDATION.md:73`, the buying advice, names no main fuse. New edit G; the later edits moved one letter.
- **Edit D repeated a known fault without saying so.** The new line now says that the board cannot start as drawn.
- **A safety limit was missing from the cure:** keep the brake supply behind the contactor.
- **Edit B said every joint falls.** Only a loaded joint does, and the time is not simulated.
- **Rival texts are now named** for lines 34 and 234, with "one or the other". Two more history records are listed.
- **Two risks were added:** braking after the fuse opens, and current from the drives' capacitors.
- **Undo was too easy on paper.** Git does not hold these files yet, so copy them first.
- **Checked and unchanged:** all old texts, the drawing's alignment, the test positions, the Mersen and Littelfuse pages, 840 A, 7,560 A and the 128 breaks.
