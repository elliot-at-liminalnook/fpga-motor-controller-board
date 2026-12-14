# Give unused battery power to the joints that need it

**Use a shared power supervisor and separate local limits.** A useful emergency motion can need much less than all motors peaking at once. Protect required loads first, then allocate the remaining supply current. Keep independent hardware cutoff, direct signed current sensing at the battery and each branch, and separate control of braking energy.

The numerical comparison uses the [24-axis wiring example](WIRING.md) with individual drives and shared regional feeds. The trial pack supplies 23.2 V. A proposed 150 A allowance illustrates the difference between policies. It is no battery rating. Each rotating motor starts at its continuous trial current. Two heavy joints ask for 60 A each while the other 22 stay at their original requests. The full demand would take 157.4 A at the battery.

| Method | Highest phase current on a joint asking for help | Battery current | Consequence |
|---|---:|---:|---|
| Divide pack current equally | 16.0 A | 64.8 A | The heavy joints miss even their starting 30 A. Most of the allowance is stranded. |
| Assign permanent shares proportional to maximum demand | 32.1 A | 121.4 A | All 24 baseline requests fit. The two urgent joints get about 7% of their extra request. |
| Reassign unused capacity after protecting the baseline | 54.9 A | 150.0 A | All baseline requests fit. Both urgent joints get 83% of their extra request. |

Phase current produces motor effort. Battery current pays for electrical power. At full-speed continuous demand the reference needs 119.1 A at the battery. Holding the same currents at zero speed needs 30.6 A. The loss in the windings still heats the stationary motor.

## A fixed current ceiling is a poor description of the robot

- **At 100 A the continuous moving example is already infeasible.** The model refuses the requested baseline. The robot needs a planned lower-demand motion or independent support. The model makes no assumption that every limb can coast.
- **At 150 A two urgent joints can nearly double effort.** If all eight heavy joints make the same request together, they reach about 37.0 A each. If every motor requests peak effort, the same sharing rule gives each heavy joint 35.2 A. Different priorities can favor remaining supports. That requires explicit knowledge of what is holding the robot.
- **Changing hardware changes the answer.** The 12 to 1 heavy gear option needs just 135.9 A for the two-joint event. Using ten cells at 29 V with the original gear requires 127.0 A. Neither option settles cooling, weight, sensor precision, bill of materials or failure handling.
- **Returning energy cannot be promised.** When four heavy motors brake and four accelerate, 142.3 A of gross demand fits this cap. The modeled battery sees only 113.7 A. If the four returns vanish, the other four must stay within their grants. If the battery instead disconnects, each braking branch needs somewhere for the energy to go.

## The solver checks the power required at each branch

The [planner](../../revc/dispatch.py) uses each motor's torque constant, speed, winding and wire resistance, plus the drive loss fit. At fixed speed the required direct-current power is a constant plus a term proportional to phase current plus a term proportional to its square. A fixed share solves that equation for current using local terminal voltage. Dynamic sharing uses the [feed model](../../revc/feed.py) to find the largest common fraction of the requested increase that fits after funding continuous use. A negative load is set to zero during positive allocation. Separate signed power flow evaluates what the battery would actually see.

The [2,304 cases](../../revc/evidence/allocation.csv) vary placement, 24 and 48 axes, 8 and 10 series cells, gearing and the allowance. The larger robot uses twice each trial limit. The comparison tests aggregate demand only. The selected cases leave **no transient reserve** at the numerical ceiling. Reduce the grants to cover measured errors, loads outside the model, communication and local response time before any real application.

The [transaction tests](RESERVATIONS.md) bound a deliberate handoff under explicit assumptions. The planner alone cannot guarantee enforcement. Never spend the same watts twice during a handoff. Check branch isolation, late or missing updates, measured current decay, local energy, sensor plausibility and loss of the supervisor. A motor can retain electrical and mechanical energy after a command expires.
