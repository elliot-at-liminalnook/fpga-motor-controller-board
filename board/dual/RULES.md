# KiCad checks outside the standard profile

**Review hold.** The revision R board passes the project PCB profile
with no unconnected items or schematic differences. The schematic has
the six [pin warnings](CAM.md#electrical-warnings-carried-from-q).
Checking all of KiCad's remaining rules on December 12 adds the following
warnings. Neither profile reported errors.

Run `python3 board/dual/rule_audit.py NEW_DIRECTORY` to check an isolated
copy without changing design files. It promotes seven normally ignored
PCB checks and four schematic checks to warnings. It exits nonzero with
these findings. Use `python3 board/dual/rule_review.py NEW_DIRECTORY
board/dual/out/bom.csv` to match the warnings to the routed board
and current parts list. This reconciliation does not waive the warnings.

## Copper contacts

All 37 track ends flagged by KiCad fall within the nominal outer radius
of the corresponding via. All have matching nets. The smallest distance
from an endpoint to the outside of the via land is 0.017 mm. The smallest
overlap of the two undrilled circles along their line of centers is
0.092 mm, on M1_TRIP_C at via (94.25, 97.25) mm. Inspect that trip path
and M2_GH_A at (194.50, 34.75) mm first. See endpoints.csv for the full
set with KiCad IDs, dimensions and positions in mm, Y increasing downward.

These are plan-view dimensions. They cannot establish remaining copper
after drilling and etching, registration, current capacity or yield.
Review the artwork and process tolerances before release. If recentering
moves any conductor, refill the board and repeat extraction and checks.

## Footprint filters

The other 47 added findings concern 35 physical parts. KiCad compares
names against symbol search filters. The assigned names agree with the
BOM on all 47 reports. Keep the following design-specific checks in
addition to review of the drawings, pin numbers and orientation.

| Warnings | Physical parts | Pattern and review reference |
|---:|---|---|
| 24 | 12 SN74LVC1G66DBVR, each reported twice | TI DBV0005A, SCES323R pp. 34–36 in [footprint generator](../channel/footprints.py) |
| 14 | C7–12, C14, C66–71, C73 | TDK B40910 vibration lands, dimensions and polarity in [board checks](check.py) |
| 6 | J15–J20 | Würth 74650195 THR, see [assembly process](MANUFACTURING.md) and drill/paste review |
| 2 | J12 and J13 | DF40C-60DS, [custom land pattern](footprints.py) and [module comparison](compare_module.py) |
| 1 | U45 ISO7763DWR | TI DW0016B, SLLSER1H pp. 46–48 in [footprint generator](../channel/footprints.py) |

See filters.csv for the individual references. These warnings are distinct
from the shared serial outputs and unused protection pins. Those six
electrical warnings remain visible with either profile.

## Planted clearance control on R

The added VBUS segment near X=160 also violates clearance to M2_+5V_ENC.
Counting every violation near that position attributed this extra hit to
the wide control. Request all track errors and match the two planted
track UUIDs in either order. Swap locations and repeat. Both runs on R
report the 0.4 mm pair once and the 0.7 mm pair zero times. The separate
encoder violation on the modified copy is logged in both runs.
