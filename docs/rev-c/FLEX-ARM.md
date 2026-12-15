# Real gear twist can look like a position fault

**Use the joint sensor for position and start with its speed estimate. Keep the motor reading as an independent check.** The flexible shoulder and elbow completed the 97 ms move using 8.42 J. Substituting motor speed for joint speed cost 1.03 J and increased peak hand error. With extra gear play the original speed estimate tripped the shoulder and the motor estimate completed the move. The best choice depends on the mechanical assembly.

## The plant now separates six moving parts

The [new mechanism](../../revc/plant/flex_arm.hpp) tracks the two links and the drive and backup shafts of each joint. A shaft can move through the gear play before it starts transmitting force. Once in contact, a spring transmits torque. A damper resists further compression. The two elbow shafts turn on the shoulder, so their absolute speed includes shoulder rotation. The [mass calculation](LIMB-BUDGET.md) supplies the same inertia as the rigid model when all shafts move together.

The shoulder drive uses 22,000 N·m per radian and 0.05° full clearance. The backup uses 4,000 N·m per radian and 0.15°. The two elbow spring constants are one quarter these values. Each damping coefficient is 0.2 times the square root of shaft inertia times stiffness. The estimates for brake rotors follow the [manufacturer reference](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support), page 15. The gear stiffness, damping, play, transfer efficiency and reflected motor inertia are assumptions.

Both joint outputs stay fixed for the first 12 ms. Motors can wind up the springs while supported. This fixture releases on a timer to expose bad behavior. A real controller still needs a [verified handoff](TRANSFER.md). The drive processors execute the same [capture, position checks and current routines](SHAFT-WORD.md). The host calculates the position correction every 0.5 ms. All three speed choices filter changes in position at 75 Hz.

## Joint position feedback performed well on the initial mechanism

The simulated arm carries four finger drives. The nearby controllers use the [earlier cable inventory](ROBOT-BILL.md) with a stiff 26.1 V source. The move rises for 97 ms, pauses, returns and settles. Energy covers both drive inputs including returned energy during the full 279 ms trial. The hand error uses the intended path.

| Speed signal and corrections | Peak hand error | Root mean square error during motion and settling | Net energy | Maximum shoulder phase current |
|---|---:|---:|---:|---:|
| Joint, both joints corrected together | 1.319 mm | 0.715 mm | 8.42 J | 36.71 A |
| Equal mix of motor and joint, corrected together | 1.426 mm | 0.724 mm | 8.94 J | 38.29 A |
| Motor, corrected together | 1.657 mm | 0.787 mm | 9.45 J | 39.52 A |
| Joint, share only the planned acceleration | 1.567 mm | 0.790 mm | 10.44 J | 38.27 A |
| Joint, no shared corrections or acceleration | 1.171 mm | 0.568 mm | 9.51 J | 36.58 A |

The independent axes achieved the smallest errors among those five settings. Their forces can move individual joints in opposite directions while keeping the hand on course. Live coordination saved energy. Raising the coupled position bandwidth from 12 to 18 Hz gave 1.053 mm and 8.25 J on this one trajectory. The [rigid result](ARM-TRIAL.md) alone cannot justify requiring or discarding live coordination. Test timing and loss of the other drive before trusting a shared correction.

## The same protection can reject a sound mechanism

The processor compares the motor and joint positions, allowing 2,548 electrical counts of difference. The 68 ms move reached exactly that threshold with no measurement margin. At 12,000 N·m per radian the 97 ms trial stopped the shoulder at 30.55 ms. The unprotected hand then missed by up to 268 mm. With the original stiffness and 0.15° clearance the joint-speed loop stopped at 116.55 ms. Blending in motor speed avoided that particular stop. Widening the threshold to 4,700 counts still missed the intended fast move in one soft, loose case and would delay fault detection. Keep the tighter reference.

In a 97 ms approach to the same [test obstacle](CONTACT-STOP.md), normal tracking reached 116.7 N. A 3 mm withdrawal reduced the peak to 65.1 N but the reversal tripped the shoulder. The shorter 150 ms approach reached 8.84 N with no stop. All three speed choices tripped during fast withdrawal. Test motion planning, transmission compliance and independent support together. In the [data](../../revc/evidence/flex-arm-results.csv), hand errors for contact rows are relative to the original unobstructed path. The [traces](../../revc/evidence/flex-arm-traces.csv) retain the revised local target.

## Independent checks can catch wrong inertia or energy

Run `python3 -B -m revc.flex_arm`. The [manifest](../../revc/evidence/flex-arm.json) records 74 cases and 1,519,360 emulated calls. The [reference test](../../revc/test/flex_arm.cpp) substitutes calculated accelerations into all six unreduced equations at 501 states within 10⁻⁸ N·m. It checks a locked spring against the quarter-period solution and a free rotor against the 0.10 J stopping work. Each recorded time step reconstructs stored energy from absolute rotor speeds and the bare links within 20 nJ. Worst total mechanical residual was 32 µJ against 200 µJ allowed.

Halving the integration step in the three standard speed comparisons changed peak error by at most 0.026 mm and energy by 0.021 J. The [regression](../../revc/test/test_flex_arm.py) reserves 0.05 mm, 0.05 J and 0.10 A for numerical variation, small compared with the observed speed-policy differences. The 0.015 mm apparent advantage of the motor-mounted system over the regional system is smaller than this numerical variation. Real transmission properties, torque and timing remain unmeasured.
