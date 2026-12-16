# Let the calibration station reject the wrong mechanics

**Selecting a compatible force model bought more than fine-tuning the wrong one.** On a stiff printed surface, the original soft model missed by 133 gram-force (gf). Giving it five known presses and allowing a twofold gain change left 106.7 gf of error. A second model trained on two stiffer copies reduced the error to 19.4 gf. A larger training set cannot be assumed to deliver one gf accuracy.

These are our predictions against **previously recorded scale readings**, not tests of a powered finger. [Kirk Haskell's project](https://github.com/KirkEHaskell/magnetic-skin-calibration/tree/478ebad33e1361a5aa18782f61c0729b15b44ce5) supplies the measurements. We changed the models, splits, acceptance tests and evaluation. Data © 2026 Kirk Haskell, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Recordings and attribution](SOURCES.md) · [Reproduction](../../../../revc/force/affordable/README.md) · [Model weights](../../../../revc/force/affordable/evidence/elastic_memory.json)

## The same electronics can read two different materials

A printer moves a soft covering containing five magnets onto tips of different shapes. Each pickup measures three components of the magnetic field. A scale provides the training labels. We feed the controller only the fields and an indication of when to take a fresh unloaded reading. No actual depth, position, shape or scale reading enters the deployed estimator. The jig knows which contacts it requested during calibration.

Fit the soft model to copies I75a–e. Use the second reader on I75d and a new I75f to develop it. The [frozen choice](../../../../revc/force/affordable/elastic_memory.py) at `f7ffacb` uses a memory of compression. It calibrates one multiplier from the five spherical contacts nearest a cross pattern among 48 early programmed positions. Five presses on g supply 120 labeled steps. These data identify which contacts a new jig might request. We have not demonstrated the elapsed time or yield of a five-cycle production test.

| Withheld record | Later presses | All steps, no multiplier | All steps, five-press multiplier | 95th percentile absolute error | Worst step |
|---|---:|---:|---:|---:|---:|
| New I75g | 3,335 | 14.70 gf | 14.98 gf | 29.70 gf | 177.18 gf |
| Same g, second indenter sheet | 440 | 15.08 gf | 15.49 gf | 28.59 gf | 169.21 gf |
| Same g, three days later | 49 | 28.84 gf | 29.53 gf | 62.13 gf | 180.88 gf |
| Stiffer K with reused magnets | 835 | 133.00 gf | 106.68 gf | 208.80 gf | 293.20 gf |

The two central columns give root mean square (RMS) error against the scale. Include loading and unloading steps through 1.05 mm, including the lightest steps. Each later session on g reuses the original gain. The last session has different positions and few presses. It cannot isolate wear or temperature. [All scores](../../../../revc/force/affordable/evidence/elastic_test.csv).

The [material check](../../../../revc/force/affordable/material.py) is an exploratory follow-up after seeing K fail. It adds a predictor trained on skins I and J and chooses the lower unadjusted error on the five calibration presses. It chooses the soft predictor on g and the stiff predictor on K. Eight additional presses, two per shape, check the choice. With a provisional 20 gf RMS cutoff, the original wrong fit on K would fail at 138.7 gf. The alternative scores 15.5 on those eight and 19.4 on the 835 later presses. Applying a gain as well gives 19.6. The two materials also had different collection protocols. This identifies a model mismatch, without establishing a single mechanical cause. [All records](../../../../revc/force/affordable/evidence/material.csv) include the 49-press session with only one query left after selecting a new gain. Do not use that row as evidence for successful recalibration.

## A realistic calibration can still teach the wrong thing

A neural network with 24 and 12 hidden units takes spatial readings, changes over the previous one and three samples, and an unloaded reference. It can infer whether the printer is pushing or withdrawing. It may also infer stiffness from the fixed motion per step. We changed how frequently readings reach the software, holding the physical measurements fixed.

| Input to the software on g | Static model | Recent samples | Compression memory |
|---|---:|---:|---:|
| Original readings | 19.78 gf | **14.35 gf** | 14.98 gf |
| Repeat every reading | 19.78 gf | 30.50 gf | **14.98 gf** |
| Drop every other reading, hold last prediction | 19.20 gf | 37.92 gf | **17.46 gf** |
| Grade only the readings still delivered | 19.79 gf | 35.60 gf | **14.99 gf** |
| Use the initial unloaded field throughout | 27.44 gf | 27.99 gf | **24.68 gf** |

The compression model remembers the peak and four sliding thresholds like springs with different amounts of play. For a band of 0.2, a reading that goes from 0 to 0.6 slides its memory to 0.4. At 0.48 the memory stays at 0.4. Repeating 0.48 cannot change it. This is a mathematical property. Our [tests](../../../../revc/force/affordable/tests/test_skin.py) check it independently. The calculation cannot model creep while the readings stay unchanged. Delivery changes do not simulate a new physical pressing speed.

## Where a simpler sensor loses information

- **Shape.** In the [chronological comparison](../../../../revc/force/affordable/evidence/skin_test.csv), five early spherical calibration strokes plus a history model trained only on spheres gave 48.1 gf RMS on flat 8 mm contacts of at least 20 gf on g. Including broad contacts in training cut that to 21.4 gf. This comparison starts after the 20th eligible spherical contact, so it has a different denominator from the table.
- **Channel count.** In that same comparison, training on all shapes and reading one, three and five pickups gave 32.1, 23.4 and 13.2 gf RMS across all scored steps on g. The cheaper models receive only the selected channels. Removing a physical magnet could change all fields.
- **Gentle contact.** In the frozen compression trial on g, 3,824 of 17,457 steps between 0 and 20 gf had error at most 1 gf. The RMS error there was 3.88 gf. A scale sampled around 11 Hz and averaged in each step cannot certify the force of initial impact.
- **Calibration order.** On [the development fixtures](../../../../revc/force/affordable/evidence/pattern_develop.csv), distributing five spherical points reduced one history model's 17.39 gf error to 10.16 on d with a second reader. It barely changed f, 9.29 to 9.11 gf. On new g the corresponding errors were [13.22 and 14.35 gf](../../../../revc/force/affordable/evidence/pattern_test.csv). More uniform coverage did not guarantee improvement.

**Use two different measurements where force matters.** Let the contact covering report deformation or position. Test an independent, simpler spring behind the entire patch to measure total load. Changing the contact shape then redistributes pressure without requiring the network to infer total force solely from the pattern. Off-centre moments and sideways loading still need tests.
