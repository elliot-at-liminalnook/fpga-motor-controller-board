# Rev A output guide

**Engineering review only. No fabrication or assembly release.** Read
[the construction requirements](MANUFACTURING.md) before comparing
processes. Several dimensions, the hole treatment and the stencil need
written process confirmation. The parts list includes pricing substitutes
and unverified stock. Do not purchase from this list.

Run `python3 board/dual/cam.py board/dual/out/review-01` from a cleanly
generated routed design. Use a new destination for each review. The
exporter checks construction, BOM, fixture, layout, schematic parity,
DRC and ERC. It records the original four KiCad file hashes in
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

J9 and J14 are through-hole headers without stencil openings. Review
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
