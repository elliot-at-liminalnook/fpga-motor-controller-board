# A sensor can help a task without measuring a one gram-force change

**Use the published experiments for the quantity each measured.** Motion prediction, knowing where something touched, identifying a slide and measuring force are four different outcomes. The following sources were checked December 16, 2026. A paper's results belong to its authors. Our calculations and simulations have their own evidence. None of these sources measures our proposed hinge.

## Physical data for independent tests

We retrieved public data over HTTPS from the linked author accounts. The [telemetry file list](../../../../revc/force/affordable/public.csv) and [indentation file list](../../../../revc/force/affordable/skin_files.csv) retain the upstream object identifiers, byte counts and our SHA-256 digests. Only numeric tables, labels and limited registry metadata enter the analysis. No third-party program or serialized model executes. No account, credential or private recording is needed. The [reproduction guide](../../../../revc/force/affordable/README.md) covers access. Raw data stay outside Git.

- **The NeuralActuator authors, 2026.** [Dataset and schemas](https://github.com/Frank-ZY-Dou/Dynamics-Modeling/blob/541a93aac4368e73883e86a51f31a7add6bde059/NeuralActuator/docs/dataset.md), MIT, [notice](../../../../revc/force/affordable/notices/NAD.txt). GitHub lists an unsigned commit. All 485 CSV Git identifiers and sizes also match [the authors’ Hugging Face revision](https://huggingface.co/datasets/frankzydou/NAD/tree/88838bce278e381a830a71af83e27dfbb1dac414). We process telemetry separately from known weight labels. No video, robot assets, checkpoints or upstream training software.
- **Pollen Robotics, 2025.** [Reachy 2 AnySkin pulls](https://huggingface.co/datasets/pollen-robotics/anyskin_slip_detection/tree/d9f5e315006482635a2effa34488715871d55c13), [Apache 2.0](../../../../revc/force/affordable/notices/Apache-2.0.txt). Seventeen CSV files. We changed the unit of analysis to frame classification and new alarms, formed whole-object folds and trained our own [warning models](SLIP.md).
- **Kirk Haskell, 2026.** [Magnetic Tactile Skin Presses](https://huggingface.co/datasets/KirkHaskell/magnetic-skin-presses/tree/4eb9025bee6499a2250af8541038adb2b74da5c4), copyright 2026 Kirk Haskell, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [license text](../../../../revc/force/affordable/notices/CC-BY-4.0.txt). Our analysis uses the registry and averaged step data, with new partitions, features, models and scores. We checked ordinary Git objects and large-file SHA-256 entries. The index reports 27,323 presses over 75 listed runs, 60 with step tables. The [related project](https://github.com/KirkEHaskell/magnetic-skin-calibration/tree/478ebad33e1361a5aa18782f61c0729b15b44ce5) is unsigned. We read its scoring code to identify scope. We did not run it or use its model files.

## Measurements and limitations

| Original work | What carries over |
|---|---|
| Z. Dou et al., [NeuralActuator](https://arxiv.org/pdf/2607.11734v2), Tables IV, IX–XII and §§IV–V | The SO-101 model reads load registers. Its 300–500 g payload trials report 0.47–0.73 N force mean absolute error at a 500-step horizon. The force labels on that platform come from known weights. The gauge and instrumented push tests are different experiments. A learned effort for motion prediction is not a calibrated shaft torque. |
| J. Hou, X. Zhou and A. J. Spiers, [VecTile](https://arxiv.org/pdf/2610.31472v1), Tables I–II, §IV-D | One flexible circuit in a lot of 30 contributes $0.89 to a $34.67 system. The $14.67 version assumes a substitute microcontroller. Four resistive readings per protrusion feed a quadratic fit. Manual calibration gives 0.43 N normal and 0.22 N shear root mean square error per site. The 343 Hz scan coexists with a measured 25 ms median lag. The [project](https://jiannnh.github.io/VecTile/) marked code and fabrication files for a future release. |
| R. Bhirangi et al., [ReSkin](https://proceedings.mlr.press/v164/bhirangi22a/bhirangi22a.pdf), Table 2 and §6 | Across sensors, the reported mean **squared** force error falls from 0.420 to 0.155 N² with multi-unit training and to 0.142 N² after adaptation using 390 indentations. The square root of 0.142 is 0.377 N, about 38 gram-force. Useful transfer still leaves a large force uncertainty. |
| R. Bhirangi et al., [AnySkin](https://arxiv.org/pdf/2409.08276v3), pp. 5–8, Tables II–III | Self-alignment and a fast swap make a replaceable surface more credible. With the original skin, plug insertion averaged 6.7 successes out of ten. A different skin gave 5.3. They classify slip on unseen objects. We test alarm timing on a separate public set. [Sensor interface](https://github.com/raunaqbhirangi/anyskin). |
| K. Haskell, [Calibrate, Don’t Fabricate](https://github.com/KirkEHaskell/magnetic-skin-calibration/blob/478ebad33e1361a5aa18782f61c0729b15b44ce5/paper.pdf), self-directed project report, §§2.3, 3, 6–8 | Five calibration presses reportedly give 0.58 mm location and 14 gram-force error on five copies. On I75g the two flat tests reach 70 gram-force. The author discloses tuning on four test copies. The [step filter](https://github.com/KirkEHaskell/magnetic-skin-calibration/blob/478ebad33e1361a5aa18782f61c0729b15b44ce5/ml/loc_force.py) excludes loads below 20 g. A press includes many steps. The rig uses a scale near 11 Hz. This cannot establish rapid response at first contact. |

The respective SHA-256 digests of the five papers as retrieved follow in table order.

```text
d18e698a507f3ea162a085d6a6c31edbb440f42be0e1bd11cb9765649cf3bc26
55cadd190ecd87ba1dd38c9c83143456fbe860575b7d2d311365f0ed966d3da1
d2a185be40dc4d8644121b08f7d6e1cf11c916c489dc147262e312e246e28df2
8647220f04f8afc4f102844e312e5eccb8c0683c8124788940917df23ca0e336
03481c0b488a545b780a66af2266932f1304abe423bf4643165e3b2fde68b049
```
