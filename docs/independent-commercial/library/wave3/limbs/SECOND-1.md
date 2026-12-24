# Limbs: second check 1, sources

**The quoted numbers are nearly all in their sources. Several design steps built on them are not.** The wider arm tube rests on a gear stiffness that the report itself has replaced. The leg tube rests on a hole that the report advises against. One cited paper puts its bending in the joints, not the limbs.

2026-12-23. Reading and hand sums only. Project loads are simulation or estimates; nothing is built or measured. I did not read the other second checks. Checked: [REPORT](REPORT.md).

**Words.** *Yield*: the stress where metal stays bent. *Structure*: hub, clamp and tube, beyond the joint sensor. *Preload*: the pull in a tightened screw. † means read through a page reader or a search extract, not as original text.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Order 6061-T6 with a certificate | **Uphold** | Table 12.1, extruded tube: 6061-T6 yields at 35 ksi (241 MPa) at least, for walls up to 0.249 inch. 6063-T5: 16 ksi (110 MPa) |
| 1 | Arm: 40 × 2 is strong enough | **Uphold with correction** | The sum is right. State the condition: 165 N·m belongs to 4.7 rad/s, the strongest brake and the old gear stiffness |
| 1, 3 | Arm: 60 × 2 if it fits, for stiffness | **Not upheld** | The 16,000 N·m/rad target has no source and uses the old gear value (note A) |
| 7, 1 | Leg: 60 × 3 | **Not upheld as argued** | The fatigue case needs a hole, and the report says clamp without holes (note B) |
| 1, 4 | Clamp holds 210 (arm) and 290 N·m (leg) | **Uphold with correction** | 210 is a sound upper target. 290 rests on a brake torque scaled from another size, so keep it provisional |
| 3 | Test the structure to 118 N·m, not 10 N | **Uphold with correction** | 118 is our own limit ([joint mechanics](../../specs/joint-mechanics.md), row 9). The paper cited for a non-linear spring is about joints (note C) |
| 4 | Pins that hold alone | **Uphold with correction** | The standard supports it, but "friction alone is not enough" is true only at friction 0.10 (note D) |
| 2 | Choose a pad that keeps the tube under 165 N·m | **Uphold with correction** | The 1.2 is in the supplier's formula. The case is a stop at the hub; our bench has it 0.27 m out (note E) |
| 5 | Retune the drive for the real arm | **Uphold with correction** | The rule is in the handbook. Simulate first; do not adopt 145 (note F) |
| 6 | Pad the robot against falls | **Uphold** | Both sources hold. The 290 N·m at mid-tube is not evidence (note G) |
| 9 | Do not choose this carbon tube for stiffness | **Uphold** | †Maker's page: 64 GPa lengthways, fibres at 0 and 90°, not designed for twist. This tube only |
| 10 | Rules must not wait for stillness | **Uphold with correction** | Damping fits an extract; the time should read 2 to 5 s (note H) |
| 8 | Spend design effort on the ends | **Uphold with correction** | Two conditions are missing (note I) |

## Details

**A. The 60 × 2 arm tube uses a number the report has dropped.**
- [bending.md](bending.md) sets 16,000 as "ten times the gear", with a gear of 1,614 N·m/rad. It calls this a design proposal.
- Finding 5 of the report uses the planned gear instead: 640 to 1,170.
- Ten times that is 6,400 to 11,700.
- At 11,700, the ends of a 40 × 2 tube must reach 1 ÷ (1/11,700 − 1/22,300) = 24,600 N·m/rad. At 6,400 they need only 9,000. The report asks 56,600.
- So the report's own reason for the wider tube mostly disappears.
- A fixed limit in millimetres at the hand could still justify it. Nobody has written one.
- The sums themselves are right: I also get 56,600 and about 20,000 for a 16,000 target.

**B. The leg tube.**
- Yahr's Table 1 holds. With the largest average stress it allows 53.37 MPa at 20,000 cycles and 49.50 at 50,000. At 52 MPa I get 27,700, so "about 28,000" is right.
- The cut of 2 on stress or 20 on cycles is in the text. "No crack forecast" is the right wording.
- Without a hole, a 40 × 2 tube sees 16.9 MPa against 21.79 allowed at 10 million cycles. **It passes.**
- At the rough 230 N·m, a 40 × 2 tube still has a factor of 2.3.
- Cost the report leaves out: (1.45 − 0.65) kg/m × 0.35 m = 0.28 kg per limb part, or 1.1 kg for two thighs and two shins.
- The better argument is the rough landing sum in [strength.md](strength.md), about 840 N·m. It has low confidence and is not in the report.
- Keep 60 × 3 as a candidate until leg loads exist.
- The hole formula's paper† does not say whether its stress counts the metal lost to the hole.

**C. Bending sources.**
- TALOS holds: 4,900 ± 200 N·m/rad on the right hip and 2,180 ± 70 on the left (VI-B). Section II-C puts the bend in a narrow link at the hip. The paper gives about 100 kg for robots of this class.
- **Atalante is misapplied.** The quoted words are there, and so is the change with pose. But section II of the same paper says motion capture found the deformation at the joints, not in the structure.
- So it is no evidence that a limb or its clamp bends unevenly. Remove it from finding 3, or say "joints".
- Testing near the real load is still right. A clamp can slip at a load that 10 N never reaches.

**D. The screw ring.**
- NASA-STD-5020B, eq. 5, divides the 35 % scatter by √n. A.10 excludes a twisting load from its simple formula. Both are as reported.
- 138 and 184 N·m are right for friction 0.10.
- Section 4.4.6 also allows 0.20 for bare metal cleaned by a qualified process. The same sums then give 276 and 368 N·m, **above the 206 needed.**
- The stronger reason for a pin is in the same section: strength against breaking must be shown without counting on friction.
- The 12,750 N preload is a rule of thumb, not from the standard.
- This is partly not new. [Creeping clamp](../../followup/creeping-clamp.md) already adds a pin, and [mechanics](../../guide/mechanics.md) already sizes it for the full load. The real change is to make the first page follow the second.

**E. Loads.**
- True arm, finding 7, gives 116, 150 and 165 N·m for weak, middling and strong brakes, all at 4.7 rad/s. Its flange section uses the bench arm and the leg's brake.
- Our bench specification caps orders at 2.0 rad/s and brakes at 2.3, for a peak of 117 N·m. So 165 is not a bench load under today's rules.
- I repeated the method for the shoulder arm (0.976 kg·m²) with the same brake: about 170 N·m. So 165 is a fair size for the robot's arm too.
- With a gear of 1,170 instead of 1,614 the bench figure falls to about 150. **165 is on the high side.**
- End stop: the supplier's formula sheet does show 1.2 × energy for the reactive force. The report's sums follow.
- The "nearly double" for a springy tube is our own idea, without a source.
- The bench specification already names a pad (row 37). Check that pad before choosing another.

**F. Position loop.**
- The handbook limits a simple motor-side loop to one third of the locked frequency, "as a rule of thumb". Our loop is of that kind: `data.py` sets the drive's integral term to zero.
- I get the same 80 to 145 N·m/rad and the same 2.7 and 7.3 mm.
- The rule does not define bandwidth, and the text there leaves out losses. Our gear has 2.7 N·m of friction.
- So 145 is a value to simulate, not a setting. Card C should come before any change to `data.py`.

**G. Falls.**
- arXiv 2601.02857 holds: 42 kg, severe damage after one or two dynamic falls, more than thirty when padded. Its methods section says "within the first three" trials for bare robots.
- †IEEE Spectrum: 82 to 113 g bare, about 60 g with knee and hip pads, 23 g with an airbag. The article does not say where the sensor sat. The survey gives 80 g and 22 g for the same work.
- Putting 113 g on 3 kg of limb assumes that the limb sees the sensor's figure. No source says so. Do not size a tube by the 290 N·m.

**H. Damping.**
- The university server did not answer me twice, so I could not open the paper.
- A search extract† gives stiffness 20,789, 24,307 and 21,243 N·m/rad and damping 15.2, 8.6 and 5.9 N·m·s/rad.
- With the frequencies in bending.md, ratio = damping × π × frequency ÷ stiffness = 3.4, 2.1 and 3.4 %. That agrees with "2 to 3 %".
- The report's 2 to 4 s used the old gear at 46 rad/s. At 4.7 to 6.3 Hz, 3 ÷ (ratio × speed) gives **2.2 to 4.8 s**.

**I. What broke.**
- †PANDORA: the only breakage reported on built parts is the pelvis. It failed with two top screws and a larger shim missing. The report leaves that out.
- †One mjbots post says a leg "snapped off" and names neither the place nor the material. So "no report describes a snapped mid-tube" is true, but one report cannot be placed.

## Contradictions with our pages

- **Upheld:** joint mechanics line 48 (0.157 s is one swing, by its own sum); lines 81 and 166 (no speed defines "standing still"); mechanics (138 against 184).
- **Weak:** precision line 31 already says "40 mm aluminium tube, 2 mm wall". Adding "tube only" is a wording fix.
- **Weak:** OPEN-PATH line 103 waits for a real limb of ours. TALOS supports the concern; Atalante does not.

## Not checked

- The Padua paper itself, the bolted-tube side pressures, the size 90 brake sheet, the ACE pad sheet, and the builder reports behind finding 8 beyond PANDORA and one mjbots post.
- Dents and slip of a clamped thin tube. I did not search for a source.
