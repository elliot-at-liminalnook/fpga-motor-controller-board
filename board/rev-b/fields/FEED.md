# The extra positive feed saves about 1 W in the 60 A snapshot

## Both current solvers confirm the saving on the retained board

**On PCB `bffa57f7f86e10740a33228b5a2e2b6531dd28a28ba09faefbe9628e4e7d7adf`, the extra feed still saves 1.02 W.** At 30 A each to A-W and B-U, the primary calculation gives 5.7518 W and 95.864 mV. [KiPI](../independent/case_feed.py) gives 5.7746 W and 96.244 mV. The peak current through a plated interlayer hole was 3.837 and 3.783 A. We matched 611 holes, with a largest individual difference of 0.0533 A. The return adds 2.3333 W in the primary calculation. These are instantaneous electrical losses at an assumed uniform 100 °C. Rotor position and motor duty change the heating.

The direct comparison repeats the two historical boards below and the current board separately with `independent/run.sh feed`. It also checks an analytical strip and two holes and rejects a cut trace. The current primary study predicts 11.483 W for 60 A to A-W alone, 17.044 W for 120 A returning to the two brakes and 15.600 W for 60 A returning to the second brake across the board. Use the [full bank study](../qualification/README.md) for a braking waveform.

**Keep the parallel copper, the extra plated holes and the wider clearance around the screws.** The updated path lowers modeled loss by 15% between the battery current sensor and the far pair of motor switches. It needs no new copper layer, connector or assembly step.

The design adds 106 plated holes and about 7.5 g of copper per board. The actual drilling price and finished mass need confirmation. Keep the metal cooling surface electrically insulated. The back of this board carries battery voltage.

## Current takes several paths through the six layers

The reference is Git revision `e9a2514`, PCB hash `a226ccad1ae0c361fdc0289e1aace5de5d41a6620c7ce8a4f3ce96b56903e42e`. The revised PCB hash is `e60d0e810d6416693efe94fe9124a05b5d40a773cf978615d6ca998ee90ccbf6`. The scratch and retained layouts have identical bytes. The estimates use a uniform copper temperature of 100 °C, a 35 µm foil and 25 µm hole walls. These are study values.

| Positive feed only | Earlier loss | Revised loss | Earlier peak via | Revised peak via |
|---|---:|---:|---:|---:|
| 30 A each to A-W and B-U | 6.769 W | 5.746 W | 4.96 A | 3.84 A |
| 60 A to A-W alone | 13.505 W | 11.469 W | 5.16 A | 4.04 A |
| A-W and B-U each returning 60 A to the brakes | 21.635 W | 17.023 W | 3.00 A | 3.06 A |
| A-W returning 60 A to the second brake alone | 17.799 W | 15.587 W | 3.33 A | 3.06 A |

Each row represents a separate instant. A-W means phase W of motor A. A via is a plated hole that connects copper layers. The table excludes the large wire holes from the peak via column. The 120 A internal return tests the path to the brakes with no flow to the battery. It represents a stress case. The figures exclude ground, switches, wires, brake resistors and the sensor resistor.

The worst loss reduction in the two 60 A drive rows changed from 15.12% to 15.07% when the contact spacing in the calculation halved from 0.14 to 0.07 mm. In the first row the revised mean drop is 95.77 mV. Multiplying by 60 A gives 5.746 W. The hottest 1 mm square on the front positive feed fell from 39.06 to 37.08 mW. That small change matters because total loss alone can hide local heating.

## The first two alternatives left a narrow or overloaded path

1. An uninterrupted outline over the rear of both switch rows ran close to the second brake switch. KiCad found a 0.127 mm connection below the 0.150 mm minimum. The [three-zone reproduction](../tests_bay.py) tests both the failure and a shorter pour.
2. Trimming the outline fixed that violation. In the 0.14 mm calculation the 60 A drive loss still fell from 6.70 to 6.25 W. But the 120 A braking case put 6.44 A into one small hole at (56.75, 204.50) mm.
3. [Grouped connections](../link_paths.py) transfer current on both sides of the long signal paths that cut the rear copper. Eighty-two extra holes reduced the braking peak to 3.45 A. Extending the link around the second brake lead and adding five holes lowered it to 3.14 A. A final twelve holes at the three pairs of motor bays shared the current at the other end.
4. The [local trial](branch_trial.py) compared eight patterns beside the battery shunt. Two staggered rows of 0.30 mm holes reduced the peak current there and kept the existing drill size. A tighter pattern saved almost no additional power and used two more holes.

The final board has 4,253 plated holes. The [mass calculation](transfer_check.py) sums all foil areas and the nominal cylindrical hole walls. At an assumed 8.96 g/cm³ a 10 × 10 mm square of 35 µm copper weighs 31.36 mg. The script checks that conversion and compares both meshes. The modeled copper total rose from 84.30 to 91.78 g.

## Keep the screw contact within 6 mm diameter

**Use 16 M3 chassis locations.** A screw head or standoff could previously press on traces at H19 on both faces and H20 on the front. The closest trace edge was 1.87 mm from the hole center. The two locations moved to (82, 110.5) and (207.5, 153) mm. Dimensions here use the top-left corner as zero and increase down the board.

- The [layout rule](../layout.py) keeps tracks, vias and copper pours out of a 48-sided aperture of 3.65 mm radius on each outer layer. The [negative test](../tests_pcb.py) places two crossing traces and a via under a screw. KiCad must report three prohibited items.
- An [independent check](fasteners.py) measures every filled surface including lands. The smallest free radii were 3.841 mm on the front and 3.642 mm on the back. Limit the combined radial uncertainty of the attachment and board to less than 0.60 mm with a 6 mm contact. Confirm tolerances, mounting pressure, insulation and tool clearance with the actual hardware.
- The four 1.7 mm holes H1–H4 register the module. Leave them clear for nonconductive alignment only. Their surrounding traces preclude a screw head or washer. The other two non-plated holes locate the network jack.

## Reproduce the comparison and maps

Use [the geometry environment](README.md#how-to-rebuild-and-check-the-field-calculation) in `board/rev-b`. Run the reference extraction once. Keep a separate copy of the starting PCB. The comparison reads both board hashes and requires the same stack. The relative tests cover this specific comparison.

~~~sh
(
  set -e
  source geometry_env.sh
  mkdir -p out/reference-link
  git show e9a2514:board/rev-b/kicad/RevB-H.kicad_pcb > out/reference-link/RevB-H.kicad_pcb
  python3 -B fields/metal.py --board out/reference-link/RevB-H.kicad_pcb --out out/reference-link
  python3 -B fields/metal.py
  python3 -B fields/fasteners.py
  python3 -B fields/tests_mapping.py -v
  python3 -B fields/transfer_check.py --original out/reference-link --original-board out/reference-link/RevB-H.kicad_pcb
  python3 -B fields/dc_maps.py --h .07
)
~~~

The [copper trial](spread_trial.py) options trim, share and wrap compare the intermediate shapes against the retained board. A new run uses the current mounting holes and shunt pattern. The rejected wide option intentionally stops on a design rule violation. The comparison table above uses complete earlier and later boards.

The [maps](dc_maps.py) show drop relative to each corresponding terminal and heating near the shunts. [Area integration](mapping.py) splits each triangle at the image cell boundaries. A 2 mm right triangle covers one whole 1 mm square, two half squares and zero of the fourth. The [test](tests_mapping.py) checks those areas within 10⁻¹² mm². It checks 8,000 oblique triangles against a separate geometry engine. The full-board maps must recover the electrical input power within 0.00002% or 1 nW absolute. Image resolution and solver spacing are separate. Do not infer the temperature or a current rating from a color.
