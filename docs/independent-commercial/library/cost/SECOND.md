# Count: the cost report

**Seven changes stand. Three matter most: stronger arm brakes, heavy parts at both lifting joints of each shoulder, and no long level hold of 1 kg on the light elbow.** Still buy moteus drives.

2026-12-23. Votes [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md) on [REPORT](REPORT.md). Loads and currents are hand estimates or our simulation; nothing was built. "Opened": read for this count.

## Stands

| Final wording | Votes | Evidence | File |
|---|---|---|---|
| **1. Replace the 14 N·m shoulder and 7 N·m elbow brakes.** Shoulder: mayr size 80. Elbow: size 60 | 3 | Straight arm, 1 kg: 20 to 23 N·m at the shoulder, 8 to 9 at the elbow. The weaker size 80 gives 4 × 15 = 60 N·m, 42 above 100 °C | `topics/PACKAGE.md` 28, `topics/ROBOTPACK.md` 139 |
| **2. Fit x1 and M8325s at shoulder pitch and roll, four joints in all.** Recheck fuse and clamp | 3; recheck 2 (1, 3) | The empty arm held sideways needs 18 A; the n1 holds 8 to 9.6 A in 40 °C air ([drive heat](../followup/drive-heat-again.md)) | PACKAGE 23, ROBOTPACK 181, `RECOMMENDATION.md` 69 |
| **3. Plan no long level hold of 1 kg on the light elbow** | 2 (1, 2) | Needs 10.7 A; the n1 holds 8 still, 9.6 turning. Short lifts are fine | PACKAGE 24 |
| **4. Ask mayr for prices of sizes 40 to 90, both types,** one piece and a robot set | 3; both types 2 (1, 3) | Opened, p. 15 of each sheet: size 80 is 4 N·m in type 8981, 5.5 in 8982 | `joint/outside/PARTS.md` |
| **5. Do not fit the cheap brakes yet** | 3 | ATO 3 N·m, opened: 2,000 rpm limit, closing printed as "60 m/s". A heavy joint's motor reaches 1,719 rpm, 2,578 at 1.5 times job speed | PARTS.md |
| **6. Log the hours of the first joint** | 3 | Our files say 26 minutes and 7 hours | `topics/BENCHDAY.md`, `topics/SCHEDULE.md` |
| **7. Mark three order risks:** 5:1 gear stage (try Europe), be8108 motor (no source found), GV241CAB contactor (ask Sensata) | 3 | Shop pages opened by vote 1 | PACKAGE, `topics/SHORT.md` |

**The total, $17,200 to $21,300, stands as a sum (3 votes).** Its brake line is a placeholder, so neither end is a limit.

**No bare c1 at 9:1 (votes 1, 2)** is right but changes nothing: the plan already puts an n1 at the wrist.

## Fell

- **The list of 8 size 80, 4 size 70, 12 size 60.** No vote upheld it. Size 60 is needlessly heavy at the wrists. Type 8981 size 70 stops a moving arm in 44 to 67°, size 80 in 27 to 42° (votes 2, 3).
- **"Or forbid lifting 1 kg sideways."** Votes 1 and 2 let it pass. Vote 3 refuted it, and the heat page agrees: the empty arm is already too much.
- **A bare c1 near 25:1.** Only vote 2, using 3.4 A from the factory limit. With our 5 A limit it holds 2.5 A in 40 °C air and needs at least 2.8.
- **Drive chips, frame allowance, loose wires (findings 7 to 9).** One uphold each at most.

## Undecided

| Question | Votes | Settled by |
|---|---|---|
| Size 80 or 90 at hip roll? | 2: 80 on all legs. 3: 8981 size 80 is too weak | Hip load with real part masses |
| Do real masses overload the knees? | 2 only: about 42 N·m | Crouch run with 2.02 and 1.12 kg units (heavy) |
| M8325s at the elbow? | 2 only. 8.8 A exceeds the n1's 8 A still limit | Heat sum with an x1; weight and space |
| mj5208 at the wrists? | 3 only: 5.0 A | One package check (light) |

## Do first

Owner: send the mayr question. Then run the straight-arm brake case, sizes 70 and 80, warm (light). A 14 N·m brake that holds would overturn change 1.

**Checked by no vote:** the $38.91 brake price, live mjbots stock, space for the second heavy shoulder unit.
