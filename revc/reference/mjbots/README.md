# The comparison uses published numerical inputs, with no firmware installation

The [derived points](points.json) contain losses at three currents, thermal parameters and limits calculated from the [mjbots performance tool](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/mpat.html). Source by mjbots Robotic Systems, LLC and contributors. The [upstream Apache 2.0 license](LICENSE) is included unchanged. The extracted numbers are a subset transformed for this independent comparison. The [C study calculator](../../commercial.py) is new. No vendor code was executed. The commercial products and firmware have not been tested.

The [extraction script](../../tools/reference.py) verifies the public Git tree and blobs first. The December 4, 2026 snapshot is an unsigned commit. Use it as published reference data only. The ordinary offline checks use the small stored data file. To recheck the extraction with the original texts, place the following public inputs in a scratch folder and use `python3 -B -m revc.tools.reference --folder PATH` from the repository root.

| Local file | Public source |
|---|---|
| moteus-tree.json | [GitHub tree record](https://api.github.com/repos/mjbots/moteus/git/trees/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5?recursive=1) |
| mj-mpat.html | [Operating model](https://raw.githubusercontent.com/mjbots/moteus/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/mpat.html) |
| mj-hardware.md | [Hardware ratings](https://raw.githubusercontent.com/mjbots/moteus/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/reference/hardware.md) |
| mj-foc.h | [Coordinate transform](https://raw.githubusercontent.com/mjbots/moteus/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/foc.h) |
| mj-fet_thermal_model.h | [Junction model reference](https://raw.githubusercontent.com/mjbots/moteus/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/fet_thermal_model.h) |
| mj-LICENSE | [License](https://raw.githubusercontent.com/mjbots/moteus/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/LICENSE) |

Recalculate the derived table with `--record` only after checking the hash and changes. The archived Git tree hash is for the exact received bytes. A future formatting change in that public response requires review even if every Git blob still matches.

## Extra data for stationary and moving estimates

The [derived heat data](heat.json) preserve three numerical networks, with converted loss coefficients and thermal conductances. The [extractor](../../tools/hot_reference.py) checks the original data and three additional Git blobs. Use `python3 -B -m revc.tools.hot_reference --folder PATH` with the first table and the additional public files below to verify it. The [network solver](../../thermal.py) and [applied comparison](../../junction.py) are independent implementations. The upstream terms described above also apply to these transformed inputs.

| Local file | Public source |
|---|---|
| mj-moteus_hw.h | [Family codes](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/moteus_hw.h#L26-L30) |
| mj-bldc_servo_structs.h | [Configuration](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L539-L560) |
| mj-bldc_servo_control.h | [Temperature-dependent current limit](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L1000-L1032) |
