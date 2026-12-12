# Rev A output guide

**Engineering review only. No fabrication or assembly release.** Read
[the construction requirements](MANUFACTURING.md) before comparing
processes. Several dimensions, the hole treatment and the stencil need
written process confirmation. The parts list includes historical estimates
and unverified stock. Do not purchase from this list.

Run `python3 board/dual/cam.py board/dual/out/review-01` from a cleanly
generated routed design. Use a new destination for each review. The
exporter checks construction, BOM, fixture, layout, schematic parity,
DRC and ERC. It records the hashes of the four design files and three library files in
`audit.json` and aborts if they change during export. Run
`sha256sum -c SHA256SUMS` from the resulting directory to check the files.
These checks are a subset of the full engineering and release checks.

## Manufacturing data

- The nine Gerber X2 plots include all four copper layers, both masks,
  top legend, top paste and the external profile. The profile centreline
  is 300 × 146 mm. KiCad's bounding box in the job file includes the
  0.10 mm profile stroke. Use the path centreline. Through holes use
  metric Excellon with explicit decimal points, absolute origin.
- The editable board defines circular cuts for the six 3.20 mm frame
  holes and four 1.70 mm module spacers. The exporter converts those
  circles on a temporary copy for **profile and drill output only**.
  The ten holes appear once in dual-NPTH.drl. Do not additionally mill
  them from the source drawing. Copper, mask, paste, legend and placement
  plots come from the unchanged design. The exporter checks the profile
  vertices and every plated and unplated drill against source coordinates.
- Use hole-treatment.csv to distinguish via fill from the open component
  holes in dual-PTH.drl. Include the 24 driver thermal holes made as
  footprint pads. Do not fill the motor, header or terminal holes.
  Check drill maps, finished hole tolerances and wall plating with the
  fabricator. A plot cannot verify plating or an actual cross-section.

## Assembly data

Use the component-side view with the battery terminals along the upper
edge. The upper left of the external profile is the origin. X increases
rightward. Y is **negative** down the board in the KiCad position file
and drill data. Y is **positive** down in placement-review.csv,
hole-treatment.csv and fixture.csv. Only positions.csv is the native
placement export. Keep the other tables out of machine import.

Check the assembler's zero-angle conventions against the actual packages,
especially both DF40 sockets, driver, ADC, electrolytics and diodes.
Rotation is KiCad's angle, in degrees. Verify pin 1, reel orientation,
polarities and the plug-in module on a first article. A 180° module
error can put 5 V on unintended pins. Keep the module off for initial
rail checks. Leave the jumper open unless this board terminates the bus.

J9 and J14 are through-hole headers without stencil openings. Specify
Harwin M20-9990245 and M20-9990645 respectively. The [manufacturer drawing](https://content.harwin.com/asset/640f59f4-1860-40fe-82ef-f2a104ffa7d8/DRG-00479-Technical-Drawing-Datasheet-M20-999-pdf.pdf)
(issue 23, note 1) recommends 1.02 ±0.05 mm. For these eight nominal
1.00 mm holes require **0.97–1.07 mm finished after plating**. Require
confirmation of this tolerance, mating clearance and pin length before
release. The JTAG signal order is specific to this board.

Review
the six power terminals separately for paste volume, board thickness,
insertion and thermal profile. The six motor wire positions, fiducials
and 38 probe pads have no placement operations. The FPGA module and
termination jumper are loose items. See the [fixture map](TEST-POINTS.md).

The script cross-checks board references, placement side, coordinates,
rotation, values, footprint names, layer identifiers and plotted reference
sets. It exercises a removed spacer, additional routing cut, swapped
copper, rotated socket and missing socket on disposable copies. It does
not certify the footprint library, solder wetting or process yield.
An independent CAM readback and manufacturing review are still required.

## Routing record for review candidate R

R retains the copper of Q. R168 and R175 are 39 Ω in 1206 on R.
The following routing history describes Q.

The candidate used the generator at 72680ef. It left optional group
packing and track shortening off. Rebuild in a scratch checkout after
following the schematic and local footprint generation steps. From
`board/dual` use

```sh
python3 layout.py --trial --left-seconds=1200 --rest-seconds=1900
python3 trim.py
python3 layoutcheck.py
python3 layoutplanted.py
```

The route converged in 25 and 29 rounds. No repair pass was needed.
The first KiCad check found four dangling 0.1 mm tracks and three
dangling vias. Removing these exposed two 1.425 mm 12 V stubs. The
cleanup script edits an isolated copy, refills it in KiCad and rejects
any residual violation, open or schematic difference before replacement.
Do not reuse measurements after regeneration without checking the board
hash. Generated UUIDs and routing can vary.

## Electrical warnings carried from Q

The export requires clean PCB DRC including warnings, clean schematic
parity and no ERC errors. Read the full `erc.json`. Only the following
six schematic pin-pair warnings are recognized. A new pair or any other
type of finding stops export.

- U1 pin 29 with U11 pin 12, and U22 pin 29 with U32 pin 12. Each
  driver's open-collector SDO shares the return with a tri-state ADC
  output. Verify the separate selects and release timing, pull-up,
  configuration, reset and power sequencing on both channels. Check
  for overlap on a scope. The digital model alone cannot resolve
  output contention or validate transition timing.
- U56 and U57 pins 3 and 4 with ground flag #FLG02. These are the
  unused D2 protection channels deliberately connected to ground.
  Their library pins are bidirectional. Inspect part orientation and
  ground continuity on the assembly. The drawing retains their pin types.

The custom symbol library comes from the project pin tables. The other
entries use KiCad 10's symbol directory. The footprint table expects
the installed system footprint collection under /usr/share/kicad.

## Standalone review map

Generate `Board.html` alongside the manufacturing directory using
`python3 board/dual/viewer.py manufacturing filled.json.gz Board.html`.
Use [the filled geometry](fields/README.md) from the same board. The
generator compares the board digest with the extraction and CAM audit,
checks the manufacturing files and cross-checks placed coordinates.
Open the result in a browser. It works without a network connection.

Select a component to see its position, estimate and pad connections.
Select a net to highlight the copper and list its endpoints. The display
uses the front view even on inner and back layers. It rounds to a micron
and draws guide rectangles around pads. It omits mask, paste, graphic
elements, legend and unconnected copper. It cannot verify part bodies,
mechanical clearances, socket rotation or assembly.
