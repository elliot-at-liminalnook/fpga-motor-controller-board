# Second look 1 of 3: do the sources say what the report says?

Written 2026-12-23. Lens: **source**. I opened the cited code lines, pages and tables behind each finding that changes what we build, program or test. Nothing was run or measured. Joint numbers are our simulation or estimates. Code paths are under `independent/commercial/`. I did not read the other second looks.

## Verdict

**The direction holds. Every proposed change survives, but four need a correction before anybody builds them.**

1. **The drive rule needs a way to start again.** As written in the report, a drive would refuse every order after a restart or a long stop.
2. **The range table uses too strong a brake.** The maker's page allows 42 N·m when hot, not 54. The shortfall grows from 67 to 98 mm.
3. **The board cannot read the order number today.** Its program skips that register. This is new code, not only a comparison.
4. **A missing "largest torque" becomes 100 N·m in the code, not "not a number".** Harmless on this joint, but the reason given is wrong.

## Table

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Drive renews the permission only for a number 1 to N ahead | **Uphold with correction** | `Arm` in patch 0102 sets the time whether or not the number is new. The start-again rule is missing, see A |
| 2 | Drop the whole old message with the maker's own discard | **Uphold** | `moteus_controller.cc:617-635`, `micro_server.cc:241-247`, and the path between them. See B |
| 3 | Board: wrap-safe count, +2 / −1, stop at 4 | **Uphold with correction** | `rules.c:25-26` does fail at the wrap. The board program does not decode register 0x180, see C |
| 4 | Board allows only a fixed list of fields | **Uphold** | `stopboard.c:83, 85, 116, 127`: an order without an angle is skipped but counts as "computer alive". See D |
| 5 | Drop both gain scales and largest torque from the order | **Uphold with correction** | Byte count right. The default for largest torque is not what the report says, see E |
| 6 | Range limit: choose the reaction first, then the distance | **Uphold with correction** | Sums right for 54 N·m. The datasheet's weakest value is 42 N·m, see F |
| 7 | Lateness: warn only | **Uphold** | OPC table 2, read again: delay is covered by the time limit only. 20 − 2 = 18 ms and 45 mm are right |
| 8 | Do not count on a drift detector | **Uphold with correction** | Tables II and III agree. The figures are a laboratory score, not a usable alarm, see G |
| 9 | Keep room to stop, as industry does | **Uphold** | UR table: SF15 and SF16. Franka page: 10 rad/s² on all seven joints. Ours: 5.77 / 0.3² = 64 rad/s² |
| 10 | A 500 Hz smoother between a walking program and the bus | **Uphold** | `deploy_real.py`: speed 0, then `sleep(control_dt)` after the calculation. `g1.yaml`: 0.02 s. So gaps exceed 20 ms |
| Card 1 | First stop both simulator doors counting by themselves | **Uphold** | `joint/image/chip.py:76` and `joint/image/build.py:65` both add one for every order |

## Details

### A. The drive rule locks itself out

- The report's rule is `(new − last) mod 65536` from 1 to N. It gives no exception except "stop messages carry no number and always pass".
- **After a restart** the drive's stored number is 0 (`ext_reflex.h`, `token_ = 0`). The computer's count may stand anywhere. Every order is then "not 1 to 10 ahead", and is dropped.
- **After a stop** the same happens. Our sender counts on during stop messages (`chip.py:76`), but a stop message carries no number (`chip.py:77`). Eleven stops, 22 ms, are enough.
- The stored number never moves when orders are dropped, so waiting does not help.
- [ours.md](ours.md) has the missing sentence: after a stop, the first accepted order sets the counter anew. [protocols.md](protocols.md) says something similar. The report lost it.
- **Correction:** put that rule into change 1, and say that old messages must be flushed first. Card 1 or 2 must include a restart and a long stop.
- Type: code reading. Confidence: high.

### B. The discard does what the report says

- `Write` returns "discard the rest" once the flag is set. The message handler then leaves the message, `CompleteFrame` returns "discard", and the answer is only sent for "accept".
- The permission stands first in our message (`chip.py:27`), so nothing after it is used.
- The maker's time limit is not renewed either, because the order is never handed over.
- The maker's current main branch has the same code. I read that through a page converter.
- **Five missing answers, 10 ms:** `stopboard.c:117, 124, 129` needs `miss` of 5 in a step with an order. 5 × 2 ms = 10 ms. Right.
- Today only the serial-number check sets this flag. Using it for an old number is a new use of an existing path.

### C. The board needs a reader first

- `regs()` skips every register from 48 up, except the step count 0x1e0 (`stopboard.c:61-62`). The number travels in 0x180 as a 32 bit value.
- So the board needs new decoding, a stored number, a count, and the start-again rule of A.
- The +2/−1 sum is right. Old and new in turn give 2, 1, 3, 2, 4: stop at the third old one.
- The car guard really uses +1/−1, a limit of 5, and wants exactly the next number (`safety.h`, converter). It supports the idea, not our values.

### D. The order without an angle

- Line 83 marks the computer as alive before the order is checked. Line 85 then ignores an order whose angle is not a finite number.
- After 20 ms the "off its path" rule sleeps (line 116). After 100 ms the speed rule compares with zero, so up to 1.5 rad/s passes. 1.5 × 0.4 = 0.6 m/s.
- The maker's guide confirms that "not a number" as angle means speed control.
- It still takes a fault in our own sender, because the order must also carry a permission.

### E. Bytes right, default wrong

- 7 + 3 + 27 + 6 + 9 = 52. Without three numbers of 4 bytes: 40. With echo 7, question 3, checksum 5: 55. All right.
- The report says missing fields default to the values we send, and cites `registers.md`. That page says "not a number" for 0x025.
- **The code says otherwise.** Each mode write clears the order (`moteus_controller.cc:645`), and the cleared order has `max_torque_Nm = 100.0f` (`bldc_servo_structs.h:363`). The maker's page and code disagree.
- **Effect here: none.** Our motor gives about 60 A × 0.083 N·m/A = 5 N·m. A limit of 100 N·m is never reached.
- It would matter for a motor that can pass 100 N·m on its own shaft.
- Both gain scales do default to 1.0 (lines 371 and 372).
- **Correction:** cite the code, and write "100 N·m, far above this motor" instead of "the values we send".

### F. The brake can be weaker than the table assumes

- The report calls 54 N·m the "weakest hot brake": 4 × 0.9 × 15.
- The mayr datasheet B.8981.EN, page 15, note 2, takes off 10 % above 60 °C, 20 % above 80 °C and **30 % above 100 °C**.
- 4 × 0.7 × 15 = **42 N·m**. Our own `joint/outside/PARTS.md` says this too. Only the machine model stops at 10 % (`data.py:40`).
- The model lets the winding reach 110 °C. How warm the brake gets beside it is unknown, so 42 is the honest lower end, not a forecast.

Same sum with 42 N·m: braking is (42 − 17.3) / 0.308 = 80 rad/s².

| Reaction | Room needed | Room left | Short by | Report said |
|---|---:|---:|---:|---:|
| Drive off, brake | 0.169 + 6.20² / 160 = 0.41 rad | 0.16 rad | 0.25 rad, **98 mm** | 67 mm |
| Drive follows until the grip | 0.141 + 4.41² / 160 = 0.26 rad | 0.16 rad | 0.10 rad, **40 mm** | 24 mm |

- The order of the two reactions stays the same, so the design advice stands.
- The maker's page gives 4 N·m as very likely, not guaranteed. 42 is therefore not a hard floor either.
- Card 3's expected quiet points move from 0.17 and 0.06 rad to about 0.25 and 0.10 rad for this brake.
- Everything else in the table I recomputed and found right: speed 4.41 rad/s and 0.163 rad left at 0.7 of the move, and 81 to 114 mm in VIRTUALJOINT line 273.

### G. What 0.29 mm means

- The [paper](https://arxiv.org/pdf/2609.33951) defines its smallest size by a ranking score (AUC of at least 0.9). That measures how well good and bad windows can be sorted, without choosing an alarm limit.
- The authors warn that this is not a figure for use. The caption of table III says that none of the three patterns works under an alarm budget their data can test.
- So "smallest step found 0.29 mm" must not be read as "an alarm would catch 0.29 mm". This makes the report's advice stronger.
- The orders came from an operator's hand. The report says so.

## Contradictions table in the report

I opened all six lines. WATCHMORE 29, 125 and 217, VIRTUALJOINT 22 and 117, and PACKAGE 140 say what the report says. WATCHMORE 73 does give 3 → 16. The permission is 20 ms (`joint/image/settings.py:9`), and the maker's limit is 50 ms (`data.py:33`).

## Not checked

- Nothing was run. A, B and C are code reading.
- The OPC, UR, Franka, Unitree, opendbc and current moteus pages came through a page converter. The paper and the mayr datasheet I read as PDF text.
- UR's 50 ms and 40 mm are listed as tolerances. I did not look for the limits themselves.
- Sources that only support background pages: PROFIsafe, AUTOSAR, Rufino, PID-Piper, the 737 rule.
