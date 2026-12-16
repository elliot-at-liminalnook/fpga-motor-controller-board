# Fast changes can make a vibrating grip worse

**Test the second drive against contact motion it cannot predict.** The [fast pulse test](BALANCE.md) sends the local controller the desired change. In this experiment every command stays at 4 N and an object moves by a few micrometres. A filtered response helped at 50 and 100 Hz. It made the median pressure error nearly twice as large at 200 Hz.

## The response changes sign in the useful range

The table gives median root mean square error at the contact in gram-force (gf). Twelve new devices held the object for 120 ms before a 240 ms vibration. The object moved 3 µm in each direction. I scored the last 80 ms before the final taper, then measured residual motion and peaks at all times.

| Object frequency | Primary motor only | Second drive at zero command | Second drive correcting |
|---|---:|---:|---:|
| 50 Hz | 0.604 | 0.606 | **0.349** |
| 100 Hz | 0.467 | 0.455 | **0.319** |
| 200 Hz | **0.909** | 1.218 | 1.719 |
| 500 Hz | 1.793 | **1.759** | 1.954 |

The connected winding adds mass, stiffness and electrical damping even when the command is zero. At 200 Hz both this passive effect and the added feedback increased error. At 500 Hz the worst peak rose from 5.34 to 6.70 gf. These statistics retain all cases. One primary-only accelerometer exceeded its range during the complete trial including approach. The 12 filtered trials at each frequency stayed within the simulated range. See [summary](../../../revc/force/evidence/interference.csv) and [cases](../../../revc/force/evidence/interference_cases.csv).

## Seven responses began before the object moved

The original aggressive feedback test used proportional gain 0.5 relative to the voltage scale and one 460 Hz filter. On seven devices the auxiliary correction stopped itself before the first disturbance. On device 3 the force error reached 4.19 gf in this quiet interval. The corrected sensor error reached 21.1 gf. Vibration of the scale and the delay of its acceleration correction can make a strong, fast correction create its own error.

I retained a separate candidate with gain 0.8 and two filters at 160 and 240 Hz. It limits high-frequency response more strongly. The largest quiet excursion fell to 0.13 gf. The result does not bound stability outside the tested contacts.

## A two-millisecond bump needs mechanical protection

I applied a 25 µm pulse shaped as the fourth power of a sine. The [earlier moving surface](WALL.md) provides the continuous path and work accounting. A new contact face changes the load path. I compared the same pulse on the new finger with the winding absent, connected and correcting. Worst momentary errors were 24.19, 23.43 and 23.37 gf. Eight of the twelve filtered runs inhibited the additional correction within 0.75–0.90 ms. All eight also inhibited with the winding connected at zero command. Main pressure regulation continued. This was a check of the auxiliary mode's validity, with no independent shutdown proof.

When the bump took 10 ms and moved only 5 µm, the filtered approach reduced the peak from 1.84 to 1.46 gf. Keep this option for known low-frequency tasks. The high-frequency penalties, contact motion, driver transients and false trips argue against enabling it by default. Preserve the independent limits on both drives.
