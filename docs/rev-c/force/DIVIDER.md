# When two load cells help each other

**The best mechanical alternative uses two beams pointing in opposite directions, with short flexible links so they can expand.** Near 10.5 N, opposing the beams cut a lateral-load error from 1.38 to 0.024 gf in an ideal two-dimensional model. A rigid mounting then amplified a tiny change in length into a much larger error. A flexible connection reduced that sensitivity. The simpler [one-beam design with measured shear](BENDING.md) remains the first candidate to test.

## A simple 2:1 lever loses the force reference

Place the nominal load 10 mm from a pivot and the sensor 20 mm away. The sensor sees half the force only at the intended load point. Moving the contact by 1 mm shifts its reading 10%. A sideways pull also creates a moment. With 10.5 N normal force, ±3 mm contact variation and ±6.3 N shear at a 7 mm height, the worst equivalent error reaches 771 gf. The 7.65 N beam would see up to 9.03 N.

A four-leaf guide can carry the moment and lateral force around the lever. A [linear stiffness calculation](../../../revc/force/eccentric.py) used 10 × 3 × 0.15 mm strips of spring steel separated by 11 mm vertically, on either side of a 4 mm span. The centre pickup transmits no lateral force. Its equivalent vertical stiffness is 1,100 N/mm. The calculation includes thickness variation of ±3%, width variation of ±2% and uncertainty in mounting. Each case uses its own centre calibration.

| Placement and slope uncertainty | 10.5 N within 0.25 gf | 95th percentile of worst error |
|---|---:|---:|
| ±100 µm and ±5 milliradians | 3/128 | 3.90 gf |
| ±40 µm and ±1 milliradian | 44/128 | 0.79 gf |
| ±10 µm and ±0.1 milliradian | 128/128 | 0.084 gf |

This [lever screen](../../../revc/force/evidence/lever.csv) omits pivot friction, joint compliance, changing load angle and bending under axial load. The nominal guide reaches 36% of a pinned-column buckling estimate in one strip. Do not turn the tightest alignment case into an assembly specification.

## Opposed beams trade shear sensitivity for internal tension

The [assembly model](../../../revc/force/opposition.py) attaches the fixed ends to the hand and the moving ends to one rigid pad. The two small beams sit side by side, with their centres aligned. Turning one beam around makes a sideways force stretch one and compress the other. Adding the readings cancels most of the resulting errors.

When the hand and sensor change length by different amounts, the opposing beams pull on one another. The model imposes a change in the horizontal fit at **each** beam after calibration. A 25 nm change already produced 0.77 gf of centre error. Both beams still reported essentially zero with no applied load. Resetting zero would miss this change in gain.

I replaced each rigid connection with four simulated steel strips, 6 × 3 × 0.25 mm, 10 mm apart across the platen. Their nominal lateral stiffness is 161 N/mm per group. They can bend to accommodate expansion, while remaining stiff in the force direction. This [calculation](../../../revc/force/compliant.py) uses cubic bending, second-order stretching and exact tab rotations. It independently reproduces the simpler lateral spring estimate within 0.001 gf at the medium mesh.

| Two 7.65 N beams at 10.5 N | Lateral force and position only | Also ±1 µm fit change | Also scatter in strain gauge position and gain |
|---|---:|---:|---:|
| Pointing the same way | 1.377 gf | 1.377 gf | 1.510 gf |
| Opposed, rigidly attached | 0.024 gf | 31.849 gf | 32.520 gf |
| Opposed with ideal lateral relief springs | 0.025 gf | 0.093 gf | 0.242 gf |
| Opposed with four strips per beam | 0.025 gf | 0.094 gf | 0.242 gf |
| Also change the second beam and strip dimensions | 0.084 gf | 0.148 gf | 0.289 gf |

The first two columns give the maximum over nine combinations of offsets and shear in each fit condition. The last gives the 95th percentile over 128 patterns of ±0.12 mm grid displacement and ±0.5% gain error. The last row uses a second beam sized for 0.70 mV/V, ±3% strip thickness and ±1 milliradian strip slope. All comparisons reference a **known centred force at this exact load**. No credit for a full working range, converter noise, thermal drift, strain memory or unknown force calibration.

[Refining the mesh](../../../revc/force/evidence/relief.csv) from 8 to 12 layers through each beam changed the matched flexible result from 0.0942 to 0.0948 gf. The rigid pair would carry up to 76 N internally along the beam, well outside any established combination of forces. That is a reason to reject this constraint. The flexible model reduced that peak to 3.32 N with about 21 µm horizontal flexure, 85 MPa estimated peak strip stress and 0.28 g of strips. No fatigue, attachment or overload qualification follows.

## A real pair needs another test across its width

The section models cannot see sideways tipping out of their plane. As a limiting example, if two simple supports were 12 mm apart, a 10.5 N load 3 mm towards one would put 7.875 N on that support. That exceeds the single beam rating before any shock. Actual sharing depends on torsional stiffness. Unknown gain differences also matter when the two beams carry different loads.

Allow at least $12 for the two listed sensors, two full bodies, wiring, alignment, the common pad and its links. Paralleling bridge outputs assumes matching electrical impedances. Separate converters allow balancing and detection of a failed channel. A physical comparison would need independent normal force, shear and moment references, different temperatures at each mount and a check for error after a large squeeze. The [current holds](../../../VERIFICATION.md) still apply.
