# Predicting the surface is easier than predicting when the grip will fail

**Check what each finger can actually support before lifting.** At 1 mm of travel our model put smooth glass ahead of coated glass in 95.4% of pairs. Yet applying 25% extra grip to its force estimate would leave **73 of 311** held-out examples short. The consequence for a robot is a choice between crushing a delicate object and guessing incorrectly about slip.

These are new calculations on [measured human fingertips](HUMAN.md#friction-can-change-by-a-factor-of-two-on-a-similar-looking-surface). The hypothetical choice of grip did not change the recorded trial. A robot pressing with a different force or using synthetic skin could behave differently.

## An earlier estimate leaves more time and larger errors

At constant 4 N normal force, a plate moved 8 mm at 5.5 mm/s. We use the authors’ reported ratio of tangential to normal force at full slip as an estimate of grip capacity, μ. If we predict μ too high, we ask for too little squeeze. The table uses a grip of 1.25 times the tangential load divided by predicted μ. It compares that choice with the grip implied by the recorded μ. A pair is one glass and one treated-glass trial, with ties worth half.

| Plate travel | Median lead before full slip | Decision at or after slip | Correct pair order | Median absolute relative error | Too little grip | More than double needed |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 mm | 760 ms | 0 | 84.9% | 27.1% | 105 | 27 |
| 1 mm | 670 ms | 0 | 95.4% | 19.4% | 73 | 16 |
| 2 mm | 487 ms | 5 | 98.2% | 14.0% | 27 | 20 |
| 4 mm | 112 ms | 106 | 99.8% | 8.4% | 15 | 2 |
| 6 mm | −264 ms | 235 | 99.5% | 4.3% | 3 | 0 |

The most accurate values often arrive after the event. At 2 mm the model correctly ranked **every** comparison within the same recording and direction. Even among the 280 trials with at least 100 ms left, 20 hypothetical grips were insufficient. These times refer to a slow experiment. A robot can run out of travel [in milliseconds](TRANSFER.md).

## A larger allowance costs squeeze

We also tried protecting against the worst error in the development set. We trained five separate times, each time leaving one recording out, and kept the largest predicted-to-observed ratio across the omissions. At 1 mm that factor was 1.707. Three examples in the new set still needed more. Multiplying this factor by another 1.1 covered all 311 here, but **121 would use more than twice the minimum grip**. At 3 mm the same rule fell short five times and 57 estimates came too late. This exploratory comparison came after the first test. No factor here is a validated margin. [Allowance sweep](../../../revc/force/evidence/shear_allowance.csv).

A simpler comparison uses the instantaneous measured tangential load divided by normal force as the estimate. At 1 mm with the original 25% allowance, no example was short but 254 would exceed double. A surface classifier, a conservative grip and a low-pressure grip solve different problems.

## The controls expose unwanted clues

We used [13 public recordings](../../../revc/force/evidence/skin_inputs.csv), one per distinct file prefix. We took the first transparent run with at least 32 valid forward trials in each group. Five runs provided 189 development trials and the next eight provided 311 test trials. The recordings contain repeated observations of relatively few fingers. Each split preserves whole recordings. The trials cannot establish independent failure probabilities.

- The two materials always occupy different blocks of columns. A predictor using only force **before motion** already ranked 67.3% of pairs correctly. The worst recording scored 34.5%. Plate offsets, order or passive hand posture could bias comparisons.
- The main model uses the force change along the plate motion, early and late slopes, their ratio, the total force ratio, the transverse component and the initial bias. We use regularized linear regression. Removing the initial offset and using longitudinal changes alone still ranks 91.0% of pairs at 1 mm, with 75 insufficient estimates. [All six predictors](../../../revc/force/evidence/shear_prediction.csv).
- Every 0.05 mm we take a trailing mean over 21 samples of raw force at 1 kHz. The apparatus provides displacement and the motion axis. Prediction has no access to future forces, file number, material, slip time or neural signals. We tested this by corrupting the unread suffix.
- We reproduced all 500 published force ratios to 10⁻⁸ using the authors’ processed vector force and one-based index. These labels use the same force recordings. They do not independently establish the first local movement inside a contact. Independent image tracking and randomized surface order would resolve those questions.

## A spring that slips in stages predicts the loading curve better

Real skin stretches and begins sliding at the edges before the center lets go. We scaled the authors’ processed tangential force and forward travel to their values at the marked event. This gives each model both endpoints. We compared the remaining **shape**, independently of the early prediction task.

| Loading model | Median curve error | 90th percentile |
|---|---:|---:|
| One linear spring | 19.7% | 31.3% |
| Two elastic spheres | 10.6% | 21.3% |
| Six parallel springs fitted to the first five recordings | 8.2% | 17.5% |

Errors are the root mean square over 101 equal travel points per trial, relative to the final increase in tangential-to-normal force ratio. The elastic sphere gives `1 − (1 − x)^1.5` at travel fraction x. Each of six springs stops increasing at a different displacement. We constrained their [force shares](../../../revc/force/evidence/shear_weights.csv) to be positive or zero and to sum to one. Excluding six events at the end of the motion changes the fitted median test error by under 0.01 percentage point. [Curve errors](../../../revc/force/evidence/shear_shape.csv).

The simulator now includes these alternative loading shapes. A normalized fit does not supply the stiffness of a robot pad, its unloading behavior, damping, force distribution or friction at other pressures. Those remain independent variables.

[Sources and licenses](SOURCES.md#contact-shape) · [Reproduction](../../../revc/force/README.md#test-the-grip-during-lift)
