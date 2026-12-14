# Moving 19 vias keeps molten solder away from holes

**All 19 holes now clear the 0.150 mm design minimum.** The largest risk was C1913, where an open via could have drained solder from the capacitor on the temperature input. KiCad's board check alone does not catch a hole too close to a pad on the same electrical connection.

The comparison uses the original top mask clearance of 0.025 mm. All dimensions are nominal. A negative gap means the hole intrudes into the intended opening. The numbers apply to the edge of the drill, not the copper ring around it.

| Opening | Repetitions | Original gap, mm | Revised gap, mm | What moved |
|---|---:|---:|---:|---|
| C1913 pin 2 | 1 | −0.020 | 0.195 | Ground return above the nearby temperature line |
| C104 pin 2 and its five copies | 6 | 0.025 | 0.185 | Damping capacitor return on each switching leg |
| C115 and C119 pin 2 and their copies | 12 | 0.074 | 0.215 | Driver return on each side of each leg |

Input SHA-256 `2b3b2ac82c0eac128a84165e3b2f706b2111746111d6acc449b69e7609072247` at `dde19b0`. Revised SHA-256 `29385186edb350cdf55e63c864b81406855794e8162752e7295a3af53d3fc0a4`. The filled layout reports zero rule violations, open connections and differences from the schematic.

## The old check overstated the gap by the corner radius

The previous distance call in KiCad 10 returned 0.450 mm at C104, measured from the hole center to an inset line. The pad extends 0.250 mm past that line. At the original location the correct gap was 0.200 mm minus the drill radius of 0.150 mm and the opening expansion of 0.025 mm.

The [checker](../solder.py) now converts each top surface mount opening to an exterior polygon with a 0.0001 mm approximation tolerance, including pads with a separate mask shape. It checks even electrically identical pads and vias. The router also excludes mask-only pads. No bottom surface mount parts are in this assembly.

1. From `board/rev-b`, run `python3 -B tests_pcb.py Placement.test_roundrect_via_gap Placement.test_corner_via_gap Placement.test_mask_only_opening`. The first two cases failed with the old check.
2. Run `python3 -B solder.py physical` after saving the filled PCB.
3. Use `python3 -B solder.py physical --threshold .300` to list close neighbors. This diagnostic deliberately returns a nonzero exit status. Use the default 0.150 mm limit for acceptance.

**Verify fabrication allowances separately.** U108 pin 6 and the matching positions on the other legs meet the nominal minimum exactly. Compare the exported mask with the drill file. The drawing cannot establish hole registration, finished mask alignment, tent coverage or solder transfer at assembly.
