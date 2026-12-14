# The controller moved both virtual motors, including one in the wrong direction

**Exchanging two motor wires reversed the joint while the controller continued to report positive current.** At the end of the trial the joint moved at −0.562 rad/s. Its requested current was +10 A. During the last 7 ms the controller reported +9.92 A while the independent motor model gave −8.66 A in the direction that produces torque. Both channels remained enabled. A current limit alone cannot establish direction.

The [test runner](../../revc/trials.py) executes the archived arithmetic, new [sensor and restart logic](INTEGRATION.md), [permission circuit](PERMISSION.md) and [power and motor equations](PLANT.md) on a common timeline. The [input hashes](../../revc/evidence/baseline.json) identify the tested sources. These trials are software evidence on a synthetic motor with no suspended load.

## The nominal runs and the faults answer different questions

The [22 cases](../../revc/evidence/events.csv) start with a stop test, a restart key action and fresh commands. A and B receive +10 A and −10 A after 0.5 ms. A new command arrives every 250 µs unless the test withholds it. Each case lasts 22 ms. The ideal source is 48 V, the winding is 39 mΩ and 16 µH, and the load has 0.2 kg m² of inertia at an 8 to 1 reduction. The [profile](../../revb/profiles.json) describes a trial motor. No robot-specific values are assumed to be measured.

The ordinary case produced +9.902 and −9.900 A over 15–22 ms. The joints ended near ±0.590 rad/s. Switching both commands to the opposite signs at 10 ms reversed both joints before the end of the run. Commanding zero at 10 ms still left A moving at 0.269 rad/s at the end. A zero torque command cannot hold a loaded joint.

| Injected condition | Observed result | Remaining consequence |
|---|---|---|
| Exchange the motor's V and W wires | Motion reversed with normal-looking feedback. No trip. | Confirm phase order and sensor direction during controlled commissioning. Associate the result with the actuator and cable. Never assume current sign proves physical direction. |
| Invert all phase current inputs or exchange the V and W output pin pairs | Current exceeded 64 A in each case. The phase trip removed permission from both motors around 1.43 ms into the run. | This detects a consequence after it happens. It does not establish fault survival. |
| Reverse the motor encoder | Axis A stopped at 13.77 ms. B continued. | Movement is required to expose inconsistent positions. |
| Freeze one position, keep the other live | A stopped about 11.02 ms after freezing the rotor position and 10.92 ms after freezing the joint position. | Actual delay depends on motion and the assumed two-degree tolerance. |
| Freeze both values with apparently fresh frames | Both channels stayed enabled. | The cross-check needs genuinely independent acquisition and a freshness indication tied to conversion. |
| Delay all six current streams by 120 µs | No trip. Startup observation disagreed with physical cycle current by 2.16 A. Matched nominal maximum was 0.08 A. | Check sample age or excitation response independently. The offline scoring threshold of 1 A is specific to this command. |
| Break an encoder frame, repeat its sequence, or force a two-bit encoder jump | Only A stopped. The two serial faults took 74.39 µs. The jump took 0.31 µs. | The selected serial protocol is provisional. |
| Hold one current bitstream low | A stopped in 5.5 µs. | A plausible incorrect density requires an additional check. |
| Lose the FPGA clock | Hardware removed permission in 139.67 µs. All switches were off by 139.89 µs. The FPGA's frozen live bits still read 3. | Independent stop and isolation must continue to work if logic freezes. |
| Open the stop contact or external permission | Both switch groups were off within 5.09 µs. | This is the nominal contact response with zero logic propagation. It does not bound fault clearing. |
| Miss commands on one or both axes | The affected switches were off about 4.75 ms after the first missed message, 5 ms after the last good one. | An unsupported coast cannot substitute for mechanical support. |
| Drop the 12 V health indication or step the source to 40 V | The health input stopped both. The voltage step alone allowed operation. | Supply dynamics, actual brownout and energy return need separate trials. |

Switch times use the end of the last 36 MHz tick with a conducting transistor in this model. A channel's last completed current word can remain visible after it stops. Check permission and freshness when reading telemetry. The [score script](../../revc/baseline.py) retains the missed cases. Reproducing those cases is a regression success and an engineering gap.

## A 50 mA change survives the more detailed model, with substantial ripple

At six starting angles, 0° to 50° electrical in 10° steps, the test held the shaft still and commanded +50 mA on A and −50 mA on B. [48 observations](../../revc/evidence/small.csv) cover the two axes and four integration resolutions. The averaging interval is 15–25 ms. Observations below apply only to this one nominal setting.

- At the base step A averaged +56.5 to +59.5 mA. B averaged −54.5 to −53.7 mA. Average within-period peak-to-peak ripple ranged from about 125 to 138 mA. The standard deviation of period means ranged from 11 to 16 mA. A low mean error cannot establish smooth force.
- Refinement to half, quarter and eighth steps changed these means by at most 0.492 mA. An earlier implementation rounded transistor delays to whole clock steps. It also used a first-order pulse density generator. The timing quantization and wrong modulator order made angle comparisons unreliable. The current solver uses individual edge times and a second-order noise-shaping model. [TI SBAS734D](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf#page=23), pp. 21–23, identifies the order. The exact internal coefficients, sample jitter and thermal noise remain unknown.
- The startup fixture can position the rotor while the drive is inhibited. It excludes the energy and risk of physical alignment. Real alignment requires an independent procedure before moving an unknown load.

The current screen covers a short command at nominal gain. It cannot resolve precision over heating, assembly variation, motor types or measured torque. Compare other sensing, switching and transmission options before carrying this circuit into a new design.
