# Smallest stop circuit: count of three reviews

**2026-12-23. Desk review; nothing was run.** Reviewer 3 voted before reading the [review](smallest-stop-REVIEW.md) (vote 1) and [vote 2](smallest-stop-VOTE2.md). * = vote 3 added afterwards.

**Result: keep the idea, do not draw [circuit S](smallest-stop.md).** The later [specification](../specs/small-stop-board.md) already replaces most of it.

**New: a fourth logic hole (vote 3 only).** Letting go of start clears U9. A second press while running makes U10 preset U5. If pulses then stop, U5 has "preset" and "clear" low together, so its output stays high (SN74LVC1G74, table 8-1). The supply stays on while the button is held, and returning pulses reopen the brake. Specification R8 forbids this. Add the case to experiment B.

## Changes that stand

| # | Final wording | Votes 1/2/3 | Evidence | File affected |
|---|---|---|---|---|
| 1 | Reset and supply cut back each other up; neither is sure | part/yes/yes | A broken gate driver may ignore reset; a lowering joint survives the cut | WHERE-CUSTOM, STOPBOARD |
| 2 | "By reasoning, a cut drive still turning only brakes. Not run." | yes/yes/yes | Energy balance. Vote 3: only with one drive behind the switch | FAULTTREE |
| 3 | Without a processor, remember every stop, also a short dip | yes/yes/yes | Returning pulses reopen the brake | Specification R7, R8 (done) |
| 4 | mjpower-ss: drive its switch pins from the high side; 8.7 µA of leakage keeps it on | yes/yes/yes | 1.22 V / 140 kΩ | `switch/REPORT.md`, finding 8 |
| 5 | It opens in **0.3-0.9 ms** by hand, not 0.2-0.5 | no/yes/yes* | Drawing has C1 = 27 nF, missed before. Vote 3 saw the part, not its wires | Same; `smallest-stop.md` |
| 6 | 1.2 mF is our model's value. The x1 drawing has 36 × 4.7 µF = 169 µF. List the added capacitor | –/yes/yes* | `data.py`; `bulk_capacitance.kicad_sch` | `smallest-stop.md`, PARTS |
| 7 | A plain relay is slow against a drive that ignores "off". 107-410 mm is only an example | yes/yes/yes | Release times are another relay's | RECOMMENDATION step 5, VIRTUALJOINT |
| 8 | Define "stuck healthy" as false pulses; a stuck level stops safely | yes/yes/yes | Timer table 7-1 | VIRTUALJOINT, words |
| 9 | One switch per joint: bench joint only | yes/yes/yes | 24 × $84 = $2,016 | ROBOTSTOP |
| 10 | The mayr module must not be the only safety disconnection | yes/yes/yes | B.0181002.EN p. 2 | Specification R3 (done) |
| 11 | 212 h is a floor, not comparable with 607 h | yes/yes/yes* | `hours.csv` | `smallest-stop.md` |

**Already covered:** two separate delays (three yes). STOPBOARD stop rules 1 and 3 have them.

## Changes that fell

- **Draw S now.** None for: repairs and a logic simulation come first.
- **"More than 9 ms of module delay kills the design."** Votes 2 and 3* against: a healthy drive holds on from its capacitor, if change 6 is made.
- **A larger Q5 as an urgent repair.** Half/not urgent/no. A new drawing still follows R3 (4 A).

## Undecided

| Question | Votes | What settles it |
|---|---|---|
| Can the mayr module drive this brake? | Vote 2: yes, at 450 ms, then wait 1.0 s. Vote 3*: not on paper | mayr limits the opening push to 140-210 ms (B.8981.EN p. 18). The module gives 120-180 or 360-540 ms. Ask mayr |
| 100 kΩ to ground against switch leakage | –/yes/yes* | Sum repeats: 5.6 V / 86 kΩ = 65 µA. Experiment E |
| Add a "broken gate driver" fault that reset does not cure | 3 only | `level1.py:37` lets reset cure every deaf stage. Add it, then experiment A |
| Is a board without a processor still simpler? | 3 only | Specification counts 32-36 chips and transistors per joint. Its repaired comparison |
