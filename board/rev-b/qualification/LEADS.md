# Keep the signal lands and verify placement before assembly

**Keep the Ethernet assembly hold on PCB `e6318867`.** In the 50 µm placement trial, a narrow lead at U2401 pin 5 can miss the printed paste by 17.25 µm. Pin 5 resets the network interface. A bad joint here can keep the robot from communicating. Wider lands reduce the gap to the supply terminal next door. Retain the manufacturer pattern until the supplier and assembler establish actual limits.

## The lead width changes the position test

**The extended comparison covers 1,681 contacts on 140 components and 37 TI order codes.** For 1,668 contacts, the [drawing reader](lead_position.py) uses the position callout next to the terminal width. A circled M marks maximum material, the widest acceptable lead in this case. As a lead narrows, its center can move farther while its outer edge stays inside the same boundary. See [the explanation of maximum material](https://www.gdandtbasics.com/maximum-material-condition/) and the exact drawing references in `lead-frames.csv`.

For a planar sensitivity test, use half the primary position zone plus half the difference between maximum width and actual width. For the ordinary contacts on [U2401, drawing 4221088/B, p. 96](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=96), the 0.10 mm zone gives 50 µm shift at 0.25 mm width. At 0.15 mm width the trial allows 100 µm. The wide contacts, recessed corners and five exposed centers lack the same direct callout. Keep the earlier 50 µm assumption on these 13 contacts.

Use the widest lead when testing intrusion on another pad. Use the narrowest lead and larger shift when checking for a missed joint. For the two limits, [the rectangular bounds](ALIGNMENT.md) enclose the largest shape or select an interior strip. In the 50 µm placement case those bounds leave 56 narrow leads and four [corners](NEIGHBORS.md) inconclusive. The corners retain a separate analysis.

A drawing can also constrain how a row of contacts moves together. The [specific poses](lead_pose.py) test the primary position zone and a second case that subtracts 25 µm from the displacement. This second trial applies the smaller 0.05 mm grouping zone as if registered to the body. Neither trial establishes which extremes can occur simultaneously on a real package.

## A concrete position misses the reset terminal

**All 16 ordinary narrow leads on U2401 can miss the print in separate poses.** For pin 5, take the 3.10 mm body, 0.15 mm lead width, 0.15 mm depth and a 100 µm lead offset. Move the body another 50 µm along the row and turn it by 0.5°. Shift the mask 40 µm and the stencil 30 µm in the opposite direction. Remove 20 µm from each edge of the pad. The modeled lead clears the mask opening by 2.25 µm, the exposed pad by 7.25 µm and the print by 17.25 µm. The mask result is smaller than the 6 µm source-to-plot contour allowance. Recheck it on the exported polygon.

| Narrow lead group | Contacts | Contacts that can miss print in the 50 µm case | Least common area with tighter lead grouping | Least common area with tighter process |
|---|---:|---:|---:|---:|
| U2401 Ethernet transceiver | 16 | 16 | 0.00106 mm² | 0.00503 mm² |
| U2402 protection, first underside | 8 | 8 | 0.00420 mm² | 0.01038 mm² |
| U2402 alternate underside, same positions | 8 | 8 | 0.00359 mm² | 0.00902 mm² |
| U1910 and U2010 sensor converters | 32 | 0 | 0.00844 mm² | 0.01598 mm² |

Common area means the lead covers both exposed copper and paste. The 24 affected positions exclude double counting the alternate U2402. Its [two underside drawings](ETHERNET.md) require separate confirmation. For the converters, use [TI 4219117/B, p. 83](https://www.ti.com/lit/ds/symlink/ads7038.pdf#page=83). The tighter process assumes 20 µm body displacement, 0.25° rotation, 10 µm copper loss, 25 µm mask shift and 15 µm stencil shift. A separate 30 µm displacement trial retains common area on all 56 leads under the other tight assumptions.

The fixture measures 11,264 poses including both angular signs, two spans and the alternate contacts. Raising the curve resolution from 24 to 80 segments per quadrant changed area by at most 0.00000827 mm² and separation by 0.014 µm. The counts do not establish a defect rate. Fillets, tilt, coplanarity, flux, molten solder movement and the actual distribution of lead positions remain unknown.

## A wider pad trades one problem for another

**A 40 µm increase in U2401 signal width restored sampled contact but lost the lower bound on adjacent clearance.** The [disposable alternatives](lead_options.py) use the existing filled copper, neighboring pads and holes. Each alternative widens all 16 ordinary leads' lands together. It also changes the mask openings and stencil. The reported gaps screen current geometry without refilling it.

| Signal land width | Closest other copper | Mask between openings | Additional paste area | Lower bound to another net at 50 µm placement | Leads with a missed print |
|---|---:|---:|---:|---:|---:|
| 0.200 mm fitted | 0.200 mm | 0.150 mm | 0 | +5.98 µm | 16 |
| 0.225 mm | 0.175 mm | 0.125 mm | 12.81% | −6.52 µm | 16 |
| 0.240 mm | 0.160 mm | 0.110 mm | 20.49% | −14.02 µm | 0 |
| 0.250 mm | 0.150 mm | 0.100 mm | 25.61% | −19.02 µm | 0 |

A negative bound calls for review. It does not establish a short. U2402 has more room. Adding 25 µm to its eight signal lands restored the sampled print overlap in the first construction. The nearest other copper remained 0.1875 mm away. Verify the exact construction and process before changing that layout.

## Reproduce the dimensional checks

After the [source and adjacent-pad checks](README.md), use these commands from `board/rev-b`.

~~~sh
source geometry_env.sh
python3 -B qualification/lead_position.py
python3 -B qualification/lead_pose.py
python3 -B qualification/lead_options.py
python3 -B qualification/tests_lead_position.py -v
python3 -B qualification/plotted.py --archive "$ZIP"
~~~

Inspect `lead-frames.csv` for the 37 manufacturer documents and position zones, `lead-positions.csv` and `lead-sites.csv` for the overall bounds and `lead-worst.csv` for the selected cases. The [export replay](lead_plot.py) transforms the plotted copper and stencil flashes and actual mask openings back into the package frame. It repeats 320 selected placements, retaining any change in overlap classification. Open the component in the owner report and select the pin and trial for the plotted shapes.
