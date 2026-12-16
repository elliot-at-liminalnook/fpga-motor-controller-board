# The alarm can be late even when the classifier looks accurate

**Use a separate check on whether the object is supported.** Five magnetic pickups and a small neural network classified 86.3% of samples correctly in our replay. At that threshold, only one fresh warning arrived within 250 ms of the 63 labeled starts we could time. A simpler two-pickup version at a more selective threshold warned on 14 of 63. Neither result establishes a reliable rescue.

[All held-out results](../../../../revc/force/affordable/evidence/slip_summary.csv) · [Each object](../../../../revc/force/affordable/evidence/slip_trials.csv) · [Individual warnings](../../../../revc/force/affordable/evidence/slip_events.csv) · [Code](../../../../revc/force/affordable/slip.py)

## A warning is a new event

The [Pollen Robotics data](https://huggingface.co/datasets/pollen-robotics/anyskin_slip_detection/tree/d9f5e315006482635a2effa34488715871d55c13) record hand pulls on 16 objects in a Reachy 2 gripper equipped with AnySkin. An operator marked slip intervals. Those marks give us no independent slip distance or exact mechanical onset. We measured time from the label, including actual sampling gaps. The cup starts with the label already high. It contributes to the classification count, but we cannot time that first start.

We divided the 16 objects into four groups. Each turn uses eight objects to fit, four to choose an alarm level and four to test. Every test object is new to its model. The separate 105.07 second no-slip file stays out of training and selection in all four turns. These are different objects on the same setup, not different sensors. Downselecting channels tests information content. It does not prove a physically smaller board gives the same signals.

After an alert the detector needs 300 ms below threshold before it can raise another. A fresh alert during the manual interval counts as detected. An earlier alert outside the label counts as false even if it continues into the event. This penalizes a real early warning as well as a false alarm. The records alone cannot distinguish those two. One always-on classifier cannot win by remaining high.

| Detector and choice on validation data | Frame accuracy | Timely at 100 ms / 63 | Timely at 250 ms / 63 | False starts per minute | Extra starts in no-slip file¹ |
|---|---:|---:|---:|---:|---:|
| Always quiet | 82.4% | 0 | 0 | 0 | 0 |
| Threshold on relative motion, favor classification | 62.2% | 1 | 1 | 22.09 | 35–47 |
| Linear fit, favor classification | 82.8% | 3 | 4 | 16.75 | 8–22 |
| Five pickups, favor classification | 86.3% | 0 | 1 | 13.47 | 6–9 |
| Five pickups, limit false starts | 84.4% | 4 | 9 | 2.31 | 0 |
| First and fifth, limit false starts | 84.5% | 5 | 14 | 1.21 | 0 |
| First only, limit false starts | 83.8% | 5 | 9 | 1.70 | 0 |

¹ Range over the four fitted models on the same extra recording. The main counts cover 105,074 frames and 494.28 seconds. Of these, 18,494 frames have the slip label. Predicting no slip gets the rest right automatically.

## Learning the start did not solve the problem

The first neural model uses 24 features from magnetic amplitude and changes over the past 390 ms, 16 hidden units and one output. The first threshold maximizes F1, the harmonic mean of precision and recall on frames. The second maximizes timely warnings with at most two false starts a minute on the validation objects. That limit did not always carry over to test objects.

A [second learner](../../../../revc/force/affordable/onset.py) emphasizes the first 250 ms. It examines changes perpendicular to the previous field, an attempt to separate dragging from squeezing. With the same false-start budget, [all three channel choices](../../../../revc/force/affordable/evidence/onset_summary.csv) gave just 3 timely warnings each. Allowing ten false starts a minute on validation gave 7 with all pickups and 11 with the first. This exploratory change also changed features and used the same four folds. It does not isolate a training effect.

[The AnySkin paper](https://arxiv.org/pdf/2409.08276v3) reports a different task, classifying sequences from 30 training and ten unseen objects at 92% accuracy (pp. 5–6). Our timing exercise uses different data, labels, model, split and unit of success. It does not dispute that result. Neither experiment demonstrates the ability to stop a falling object.

**Design implication.** Keep slip detection advisory. Test whether a measured tangential load, a known squeeze and a slower transfer off support reduce the need to react after slip starts. A warning cannot authorize unlimited extra force on a fragile object.

Our statistics, models and classifications adapt the Pollen Robotics recordings under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). [Acquisition and attribution](SOURCES.md) identify the files and authors. Original recordings remain separate.
