# The closest modeled bodies are 0.500 mm apart

**Keep R1333 at the revised location on PCB `e631886711e3`.** Its clearance to U1301 is 0.730 mm after including molding allowances. The closest nominal pair is now C906 and C908. The [lead and solder checks](../qualification/LEADS.md) answer a different question. Two bodies can clear each other while a lead misses the solder print.

**The new [JST drawing check](../qualification/ALIGNMENT.md#the-jst-plugs-stand-73-mm-high-in-the-reference-drawing) corrects the mated top-entry reference height from 7.9 to 7.3 mm.** The present model also allows 1.65 mm at both unmated module sockets. Keep the 15 mm insertion spaces and verify cables separately.

**Keep J2401 at its new location and check the case before accepting a panel.** The corrected jack position from `7cf915dd` also clears the flat panel on `e6318867`. It leaves only 0.075 mm per side at the smallest recommended opening. No case or harness has been selected.

## The previous jack position put the panel through the board

The [Würth 7499010121A drawing](https://www.we-online.com/components/products/datasheet/7499010121A.pdf), revision 003.001 page 1, places the jack lip 10.8 mm beyond the locating holes. The panel sits 2.03 mm behind the lip. The circuit board ends at x = 294 mm. We used the maximum 16.35 × 13.8 mm jack cross-section and a 1 mm thick flat panel with a 16.50 × 13.95 mm opening. A custom notch could work with a different case.

| Board | Lip overhang | Gap to panel | Intersection with the board |
|---|---:|---:|---:|
| 687ca4dd position reproduced on the same outline | −0.41 mm | −2.44 mm | 54.4 mm³ |
| 7cf915dd and e6318867 | 3.59 mm | 1.56 mm | 0 mm³ |

A trial with 0.25 mm lip error, 0.10 mm panel setback error and 0.10 mm each of hole and board edge error leaves 1.01 mm along the plug axis. The last two are assumptions. Registration across the opening is more sensitive. Shifting the cutout sideways by 0.10 mm clips the jack by 0.345 mm³. Dropping the opening 0.20 mm clips 0.818 mm³. Specify the opening with actual alignment, board thickness, assembly sag, shielding, spring tabs and latch access before making a case.

We moved the protection device and its short connections with the jack. The routed transmit and receive pairs measure 27.916 and 29.773 mm respectively. Each pair matches internally. The return scan found ground at 42,705 sample points. The changed line length still requires the [signal check](SI.md).

## Allow for mounting post and connector movement

The [analytic check](../qualification/envelope.py) uses [manufacturer dimensions](../qualification/README.md), the saved board coordinates, center offsets and assembly rotations. It evaluated both populations of R2304. The larger one includes 1,131 components from 145 order codes. Of 743,590 pairs, 62,964 occupy opposite faces and eight intentionally mate. We compared 1,055 distances with [CadQuery](solid_run.py) including nearest neighbors, small gaps and cooling hardware. The maximum difference was 5.0 × 10⁻⁹ mm against a 0.00001 mm numerical allowance for rounded coordinates and solid geometry. Both methods share the dimension inputs.

| Potential interference | Closest objects | Model gap |
|---|---|---:|
| Two parts | C906 and C908 | 0.500 mm |
| Carrier mounting post and module socket | H1 and J2501 | 0.525 mm |
| Module and neighboring part | Module and R2622 | 0.650 mm |
| Rear cooling strip and wire tail | J101 or J401 | 3.550 mm |
| Plug entry above a header | J1601 and C110, J1701 and C510 | 4.900 mm |

The post and socket leave the smallest trial margin, 0.192 mm. Component allowances combine 0.10 mm radial shift with 1° rotation around the placement origin. For the post we assumed 0.10 mm shift. These are trial errors. Demand supplier tolerance data, particularly for paired sockets.

- Keep chassis contact within **6 mm diameter**. The [outer copper check](../fields/FEED.md) allows less than 0.60 mm combined radial error at that diameter. The 6.4 mm cylinders in the mechanical model reserve space for hardware. They do not enlarge the permitted contact area.
- Model 3.2 mm module posts, straight 7 mm insulated wires and ten 15 mm high insertion paths with the header cross-section. The plug shell, latch, tools, cable bends, strain relief and extraction need a harness model.
- Use a 22.9 × 17.8 × 3.1 mm [module envelope](../qualification/MODULE.md) starting 0.4 mm above the carrier. Its sockets and four posts mate intentionally. Confirm the real stack height and underside clearances.
- Use two rear 218 × 32 × 1 mm insulating strips below the power stages. Two 5.31 mm aluminum blocks represent approximately 200 g of metal. This tests the interface common to both [cooling models](THERMAL.md). The frame, fins, pressure, insulation, flatness and mounting loads remain open.
- Deliberately move R1333 onto U1301, enlarge H1 to 5 mm, lower the module 0.65 mm, shift a bar over a wire and restore the old jack position. All five intersections must be positive. Distances between test boxes and a cylinder also have exact reference answers.

## Reopen the fitted model after each layout change

The [STEP exporter](step_out.py) reopened 1,220 solids with a maximum bounding coordinate difference of 5.7 × 10⁻¹⁴ mm. It checks the count and all six bounds within 0.0001 mm. The file includes 1,130 fitted component bodies and 50 mounting, wire and connector drills in a 294 × 242 × 1.60 mm carrier. The module envelope has cutouts over the mated zones for this view only. Use the file for planning space. It omits detailed leads, solder, traces and vias.

After the [qualification inputs](../qualification/README.md) and [source verification](README.md), run from `board/rev-b` on the recorded Linux x86-64 Python 3.14 host.

~~~sh
python3 -B independent/cq_runtime.py --fetch --check
python3 -B qualification/envelope.py
(cd independent && python3 -B -m unittest tests_clearance)
independent/run.sh clearance
~~~

Read `out/qualification/live/body-clearance.csv`, `neighbors.csv` and `out/independent/results/clearance.json`. The last file identifies the run directory containing `fit.json`, `RevB-H-HOLD-envelopes.step` and `solid-count.json`.

## CadQuery ran locally with the geometry modules only

[CadQuery](https://github.com/CadQuery/cadquery) contributors, Apache-2.0, v2.8.0 at `fb4c6d41863aee270c46ab64397f0d2675e74be0`. Retain LICENSE and CITATION.cff. We load the unmodified solid modules through a Python namespace. The full application requires additional packages including a solver without a compatible wheel on this host. The [adapter](cq_runtime.py) isolates native libraries and loads the pinned VTK first to avoid a symbol conflict. It never installs system packages.

[Dependency pins](cq-wheels.json) record authors, upstreams, licenses, sizes, package index hashes and wheel hashes. They cover OCP and its proxy 7.9.3.1.1, VTK 9.6.2, multimethod 1.12 and runtype 0.5.3. The OCP bindings use the Apache license with Open CASCADE under LGPL-2.1 and its exception. The index supplied hashes, without attestations for these five files. The adapter checks paths and startup hooks, extracts distinct read-only roots and runs without network access. No third-party code ships in the STEP file.
