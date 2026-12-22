# A less aggressive landing response worked better with the moving foot

**Commission the local response together with the mechanism and the approach speed.** On a new set of 64 simulated legs, changing two gains recovered all four missed landings at 1.2 m/s. Substitute the previous shoe and 17 of 64 exceed the impact warning. At 1.5 m/s only three meet the full screen. There is no general landing approval.

## Give the spring time to work

The [existing local law](../../reve/controller/stance.h) uses measured compression and its filtered rate. Once the leg touches, it asks for acceleration proportional to position error and damping proportional to speed, plus the modeled acceleration of gravity. A larger position gain tries harder to correct the displacement. The motor can end up driving a compliant foot while the body is still bouncing.

The simulated 8 kg load has a separate [moving plate](TOE.md), a 28 kN/m spring, 240 N·s/m of damping in both directions and a 12:1 M8325s. Feedback runs at 2 kHz. Switching runs at 60 kHz. The channel has 31.5 A peak and 20 A holding command limits, a separate 42.07 A early phase screen and a speed check. The current screen counts conflicts, without actually shutting off power.

| Local law | Position term, per second squared | Rate term, per second | Worst final speed | Worst impact | Clean at 1.2 m/s |
|---|---:|---:|---:|---:|---:|
| Prior · 32 rad/s, damping ratio 0.75 | 1,024 | 48 | 40.1 mm/s | 310 N | 60/64 |
| Revised · 22 rad/s, damping ratio 1.00 | 484 | 44 | 5.70 mm/s | 324 N | 64/64 |

The damping ratio rose because the position term fell faster. The actual velocity coefficient also fell. Neither profile uses predicted landing time, hidden spring constants or the true contact force as feedback. The normal contact alarm measures compression. It can be fooled by preload or bad sensing.

## This success costs most of the impact margin

The [frozen sweep](RESPONSE-TEST.md) tested 525 different gain combinations plus an explicit paired replay of the previous setting on 24 selection motors. The [seven finalists](../../reve/evidence/leg_gain-selection.csv) kept the existing electrical and position criteria. Six settled all selection landings. We selected the lowest worst final speed among these before the new 64 motors. We did not retune on them.

The [384 new trials](../../reve/evidence/leg_gain_fresh-scores.csv) keep 64 matched mechanisms in each row. A clean trial needs the 327.54 N warning avoided, leg and plate within travel, acceptable supply and peak current, contact maintained, and final compression 20–30 mm with speed under 30 mm/s throughout the final 40 ms. All times are relative to the release. The experiment ends at 400 ms or earlier at a stop.

| Change with revised gains | Settled | Clean | Peak N | Interpretation |
|---|---:|---:|---:|---|
| Ordinary scatter | 64 | 64 | 323.58 | Less than 4 N reserve |
| Inductance 55% nominal | 64 | 64 | 323.51 | Little effect on this task |
| Substitute 32 kN/m plate with compression damping | 64 | 47 | 350.77 | Reconfigure after a change |
| Increase speed to 1.5 m/s | 60 | 3 | 386.60 | 60 impact flags and four stops |
| Receive 2 ms old data marked 0.5 ms | 64 | 64 | 311.79 | Good task scores did not expose a wrong timestamp |

A successful motion is weak evidence for clock integrity. The [independent timing and motion checks](ARREST.md) still matter. Real inertia, lash, spring response, rebound, structural loading, support on power loss and interference limits remain unresolved. The proposed controller should retain **the calibration record, the allowed speed range, the mechanical configuration and the test used to qualify it**. Changing a foot can invalidate the profile even with an identical motor and gearbox.

[Fast search](../../reve/evidence/leg_gain-grid.csv) · [Full trials](../../reve/evidence/leg_gain_fresh-cases.csv.gz) · [Representative histories](../../reve/evidence/leg_gain_fresh-signals.csv.gz) · [Selection receipt](../../reve/evidence/leg_gain.json) · [Confirmation receipt](../../reve/evidence/leg_gain_fresh.json)
