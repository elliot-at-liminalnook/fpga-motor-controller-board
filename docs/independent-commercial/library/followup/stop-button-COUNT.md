# Two-step stop button: count of three votes

*2026-12-23. Reading and hand sums only. Fall counts are our simulation.*

**The two-step button stands as a design to test, not as proven. Card A (healthy stepping robots) comes before any wiring.**

Votes run 1 / 2 / 3: Y yes, N no, ? undecided, – not voted. Vote 3 was written before reading the others; \* marks a vote added afterwards. Vote 1 judged an earlier [page](stop-button.md) and proposed some of these changes.

## Stands

| Final wording | Votes | Evidence | Affects |
|---|---|---|---|
| On a stepping robot the button asks for "foot down, stand", then locks. No program can delay the lock | Y/Y/Y | Braking at once felled 45 of 76, foot down 2 of 76, with one bad joint | STOPBOARD; ROBOTSTOP rule 6 |
| One central timer, 3.2 s (2.9 to 3.5), easy to change | Y/Y/Y | 2.79 s to settle, two terms guessed; card B | STOPBOARD |
| Counter chip, 1% capacitor, latch in front | Y/Y/Y | onsemi MC14541B p. 1; TI SCHS085E p. 5 | STOPBOARD |
| The balance cycle itself answers the changing question | Y/Y/Y | Spot E-Stop page | BOARDFIRMWARE |
| No sign of life for 50 ms: lock. First value | Y/Y/? | Lean grows 1.15 times; card C | STOPBOARD `host_quiet` |
| Button stays in, self-monitoring contact blocks | Y/Y/Y | EU 2023/1230, 1.2.4.3; Rockwell 800E | STOPBOARD |
| Release box: support the load, one brake at a time, 24 V for **200 ms**, then 8 V | Y/Y/Y (200 ms: –/Y/Y\*) | mayr B.8981.EN p. 18 allows 140 to 210 ms | PACKAGE; STOPBOARD `brake_open` |
| Robot presses its own button at low battery, first value 27.0 V | –/Y/Y | Vote 2, sum E: too low for one string after idling | PACKAGE |
| Floor and sole at least 20 kN/m per corner, better 30 | Y/Y/– | 23 of 24 finished at 20, 16 at 14 (STEPPING) | ROBOTSTOP |
| *If* boards get backstops: each reports the request it sees; the computer can set the latch | Y/Y/N | 3.6 s ends before 3.8 s | STOPBOARD |

## Fell

- **Lock after 125 ms without confirmation (–/N/N).** Confirmation may take 100 ms and the lock may come at 100 ms: no gap. Keep the check. Vote 2 proposes 200 ms, never under 150.
- **140 ms brake push (–/N/N\*).** It is the maker's lower limit. A timer 5% short breaks it.

## Undecided

| Question | Votes | Settled by |
|---|---|---|
| Backstop on every board, pulling a shared LOCK wire | Y/?/N | Card G; paper comparison with the cheaper version below |
| Stand key with a stored mode | –/Y/N | Paper comparison with a stand button wired into LOCK (no mode) |
| Early brake check while standing | Y/–/? | Card H |
| Pilz relay beyond lamp tests | ?/N/– | Card F. No shortest time after a fault (p. 25), no sign-of-life input |

**Cheaper backstop (vote 3 only).** One second central timer, fed by the second button contact, pulls LOCK, then drops the contactor. No request wires to the boards, no 0.8 s spread. Weakness: with LOCK stuck high, a loaded joint falls until its brake grips.

**Possible new fault in the release box (vote 3 only).** Plugged across the brake wires, the box may feed the dead board backwards through switch Q5. TI limits this body-diode current to 2 A for under 60 s (TPS1H200A-Q1, 6.3.6.5, p. 19, and I_R(1)). The box can supply 2.5 A. *Proposal:* its plug first disconnects the coil from the board. Medium confidence; a circuit check settles it.

## Next

1. Cards A and B together, plus "finish the step".
2. Shorten the plan's last weight shift (1.2 s). It pushes the sum from 2.4 to 2.79 s.
