# C2412 needs a cleaning process and a defined shield connection

**Keep the solder mask in place on PCB `e6318867`.** Shield copper fills the proposed cleaning area on both faces. Removing the mask here would expose copper next to the ground pad. Cutting a slot would cut copper. Specify how the Ethernet cable shield connects to the robot frame, then review cleaning and coating with the assembly process.

## The pad gap hides a much smaller spacing

C2412 is KEMET C1206C102KGRACTU. It connects the jack's metal shield to board ground through a 1 nF capacitor. The pads measure 1.15 × 1.80 mm with 1.85 mm between them. The shield copper extends past one pad and comes within **0.4205 mm** of the other. The shape reaches under the component. These numbers describe metal on one layer. They give no rating for insulation or surge protection.

[KEMET C1010, March 3 2026](https://yageogroup.com/content/datasheet/asset/file/KEM_C1010_X7R_HV_SMD#page=23) recommends a 1 mm cleaning slit for a component of this size. The guide also discusses a recess and leaving mask off under the part to give more clearance for cleaning. At the fitted 2 kV rating it recommends compatible conformal coating. Residue and loose solder can reduce the useful surface distance. The [assembly notes](../manufacturing/BUILD-NOTES.md) require review of that process. No change to the stencil or laminate is assumed.

| Check | Current layout | Geometric alternative |
|---|---:|---:|
| Front shield to ground | 0.4205 mm | 0.6750 mm |
| Rear shield to ground | 1.1749 mm | 1.1749 mm |
| Nearest other net on any one layer | Ground, 0.4205 mm | Ethernet receive line, 0.6100 mm |
| Front and rear shield metal inside a 1 × 1.8 mm opening | 1.8 mm² each | 0 mm² |
| Nominal edge of the opening to nearest shield copper | 0 mm | 0.20 mm |

The alternative removes 4.40 mm² on the front and 5.74 mm² on the rear. The virtual cutback runs from (282.30, 130.80) to (284.20, 134.20) mm. Both shield regions remain connected. The center opening spans the maximum body width. There is no inner copper or drill under it. The study clips existing polygons. It does not reroute the board, add a milling operation or establish production tolerances. Prefer a demonstrated cleaning and coating process if this avoids changing the board. If that fails, test the local relief with the actual board profile, copper refill, process margins and assembly loads.

## A voltage class cannot predict the current entering ground

[Würth drawing 003.001, page 2](https://www.we-online.com/components/products/datasheet/7499010121A.pdf#page=2) shows a separate, internal 1 nF termination capacitor returning to pin 8. This board joins pin 8 and both metal tabs to CHASSIS. C2412 is the only fitted path from that node to logic ground. The [individual order sheet](https://yageogroup.com/download/specsheet/C1206C102KGRACTU) gives 1 nF ±10% at 1 kHz and 1 V. Its 2,000 V direct-current rating and 2,400 V component test concern the capacitor.

For a **prescribed** 60.3 V ramp across C2412, the maximum initial-tolerance trial of 1.1 nF moves 66.33 nC. Over 1 µs this requires 66.33 mA. Over 10 ns the ideal current becomes 6.633 A. Those are calculation inputs for judging which installation details matter. The robot's shield voltage and available surge current are unknown. With two nominal capacitors in series and a floating midpoint, an imposed change at the inner plate instead divides equally. Shield bonding changes this result. Real source impedance, jack resistors, bias dependence, wiring inductance, external paths and insulation behavior remain unmodeled.

## Repeat the copper and assembly review

Run these commands from `board/rev-b` after building the board inventory and filled copper cache. The final command reads the actual Gerbers and matches both outer layers to the saved copper shapes within 10 µm. This allows 5 µm board curve approximation on each side. It also rejects any mask opening in the proposed cleaning area.

~~~sh
source geometry_env.sh
python3 -B qualification/tests_shield_contact.py
python3 -B qualification/shield_contact.py
python3 -B qualification/plotted.py --archive "$ZIP"
~~~

The per-part report retains `shield.json`, `shield-layers.csv`, `shield-near.csv` and `shield-steps.csv`. A report against an archive also includes `plotted-shield.csv`. Tests deliberately move the shield contacts, cut the copper, add a mask opening and short the two nets.
