# Second opinion 1 (source check): true angle at start

*2026-12-23. I opened every source cited in [REPORT](REPORT.md) that could change what we build. Web pages came through a text extractor. Reading and hand sums only; nothing was run or measured. I did not read the other second opinions.*

## Verdict

**The main change stands: compare twice while the brake is closed.** The code, both robot and machine-tool manuals, and the sums support it.

**One finding must be withdrawn as written.** Finding 9 takes its MA600A figures from a sheet marked confidential on its pages. Our rules forbid using it.

**Four corrections matter before anybody builds:**

1. The silent small slip grows to about 122 mrad (49 mm at the hand) if the fit check is changed as finding 4 proposes. The report still says 107.
2. The brake's own play is missing from the memory sum.
3. The "fits one way only" magnet mount has no source. It is our design decision.
4. Siemens does publish a default window: 0.01. The report says none was found.

## Table

| Finding | Change to our design | Verdict | My evidence |
|---|---|---|---|
| 1 | Do not accept the nearest motor turn without a check | **Uphold** | `boards.py:112`, `host.py:38` and moteus `motor_position.h:1501-1583` all round, with no limit. The maker's current main branch does the same |
| 2 | Compare with a stored angle at power-on | **Uphold with correction** | Yaskawa p. 70 and Siemens p. 91 say so. Siemens p. 366 lists default 0.01 |
| 3 | Memory check, refuse above 100 mrad | **Uphold with correction** | Inputs are in `PARTS.md:26`. mayr's sheet also names brake play, which the sum omits. The limit is an estimate |
| 4 | Fit check at 65 mrad after subtracting expected twist | **Uphold with correction** | Sums are right. The larger blind zone is not stated |
| 5 | Memory may only refuse. Restart needs a mark or a stop | **Uphold** | Logic only. No source needed, none claimed |
| 6 | A key press is not enough to confirm | **Uphold** as a caution | Thread 18694 says what the report says. One user, no maker's answer |
| 7 | Stop touch only as fallback; watch the change in torque | **Uphold with correction** | Spot's file has the shifted-end-stop error. The torque-change rule has no source and no number |
| 8a | Fix the magnet with pin, flat or screws | **Uphold with correction** | RAIK060 p. 9 shows screws only, and recommends threadlocker as well |
| 8b | Consider an ADMT4000 turn counter | **Uphold with correction** | Real part, right range. Its magnet and reset conditions are missing |
| 9 | Name the output chip exactly | **Not upheld as written** | The MA600A source is marked confidential. No public one found |
| Procedure 4 | First order is "stay here" | **Uphold** | `bldc_servo_control.h:337-343` and `registers.md`, register 0x020 |

## Details

### Finding 1: the turn is guessed

- moteus picks the closer of two candidates. It stores no remainder and raises no fault.
- That code runs only when a second sensor is set as reference. In our design the robot computer does the rounding, in the same way.
- "16 of 16" is in `level1-confirmation.md`, in the "missed" column. Those slips were **one** motor turn, give or take 50 mrad (`faults.py:94`).
- "Any whole number of turns" is therefore code reading, not simulation. It is still right.
- Confidence: high.

### Finding 2: two makers store and compare

- **Yaskawa MH24, p. 70:** a mismatch with the value saved at power-off raises alarm 4107. Playback stays blocked until the position is checked. No tolerance is given there.
- **Siemens 840D sl, p. 91:** the saved stop position must match inside a window. Otherwise a person must acknowledge the position.
- **Correction:** [p. 366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366) covers machine data 36944, the tolerance for this comparison. It shows a default of 0.01. The unit line reads mm, inches or degrees.
- Confidence in the default: medium. The page layout was scrambled, and a separate search extract gave the same number.
- 0.01 suits a machine tool. It does not support our 100 mrad (5.7°), which is about 570 times wider if read in degrees. Our limit rests on our own play estimate alone.

### Finding 3: the memory limit

- Play of 2 to 30 mrad is marked as an estimate in `PARTS.md:26` and `data.py:14`. The gear maker publishes none.
- The mayr sheet gives 5° of rotor turn. It is an allowance for a **brake test under test torque**, for rotation brakes in general. It is not a parked-brake figure for size 80.
- The same table adds "backlash" of the gearing **and the brake**. The report counts the gear only.
- I searched four mayr documents in our library for the rotor's play and found no figure for this brake.
- Effect: each 1° of brake play adds 17.5 / 15 = 1.2 mrad at the joint. The 100 mrad limit has room, so the change survives.
- Confidence: medium for the method, low for the exact limit until card C is done.

### Finding 4: the fit limit

- Twist: 17.28 / (0.5 × 1,614) = 21.4 mrad. Nominal: 10.7 mrad. Both match the report.
- Healthy worst case after subtraction: 21.4 + 30 + 5.5 = 57 mrad. It fits under 65.
- **Missing consequence:** a healthy offset of 57 mrad the other way can hide a slip of 65 + 57 = **122 mrad**. At 0.4 m that is 49 mm.
- The report's 107 mrad uses the older healthy sum of 42 mrad. Both numbers cannot hold for the same joint.
- The memory check does not close this gap. It allows 100 mrad by itself.
- Measuring each joint's play and stiffness shrinks it. That should be part of set-up.

### Finding 6: the forum case

- The robot reported movement. The user compared the model with the arm and accepted.
- Axis 3 was then 360° out, and the saved file held −1 turn.
- Nobody from the maker explained the cause. Use it as a warning, not as proof.

### Finding 7: the stop touch

- Spot's `ERROR_ENCODER_SHIFTED` is described as measured end stops shifted from calibration. The file also has a current and an old offset. This supports checking against stops.
- 17.28 × (cos 36° − cos 60°) = 5.3 N·m and 17.28 × (cos 60° − cos 84°) = 6.8 N·m. Both match.
- "Watch the change in torque" is a sensible idea without a source, threshold or test. Do not program it as settled. It needs its own card.

### Finding 8: mount and turn counter

- **AS5047P:** ±1.2° is right. It applies with the magnet 0.5 mm off centre, from −40 to 150 °C.
- **RAIK060, p. 9:** M2.5 or M1.6 screws hold the rotor. Nothing there makes it fit one way only. A pin or flat is our own choice, and should be logged as "no reference, design decision".
- **ADMT4000, p. 3 and 4:** 0 to 46 turns, and it counts at 0 V supply. With 15:1 that is 46 / 15 = 3.1 joint turns.
- **Conditions to add:** the magnet must give 16 to 31 mT at 25 °C (p. 3). The counter must be reset after assembly, and again after any field above its maximum (p. 18). Stray field counts towards that limit (p. 38).
- A brake magnet and a motor sit close by. So it is a part to study, not to buy first.

### Finding 9: the chip name

- The MA600A sheet in our library carries a confidential, no-distribution notice. A reseller hosting it changes nothing.
- I found no public MA600A sheet. The maker's product pages did not load for me. The moteus source names only the MA600.
- **Action:** remove the MA600A values from REPORT, sensors, REVIEW and SOURCES. Delete the file from the library folder. Mark the MA600A as unverified.
- **What can stay:** write the full part number, and measure the pulse rate at set-up before trusting the angle. That is good practice without any datasheet.
- **For the coordinator:** the MA600 Rev. 1.0 sheet has a milder footer, "MPS Proprietary Information". It reads like a standard copyright line on a released sheet. Read strictly, our rule covers it too, and STOPBOARD lines 71 and 328 rest on it. Somebody should settle this once.

### The table of contradictions

- STOPBOARD 241, COMMISSIONING 106 and WATCHMORE 161 say what the report claims.
- VIRTUALJOINT 118 is quoted too strongly. It lists a stop, a mark or a stored angle as ideas "not tried". It is a gap to fill, not an error.

## What I could not check

- The tolerance Yaskawa uses.
- The play between mayr's size 80 rotor and its hub.
- Whether a public MA600A sheet exists.
- How often magnets slip. I did not search again.
