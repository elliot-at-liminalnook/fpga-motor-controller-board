# A single broken line now leaves a defined input

**Keep independent support engaged until the joint has proved it can carry the load.** The revised copper fixes 72 ways a broken trace or via could leave a control input electrically undecided. The board can still report permission after losing one or more motor commands. Permission alone cannot establish holding torque.

## The resistor must stay with the receiver

Each of the six phase legs contains two power switches. The board sends three control lines to all twelve switches. The first two lines below can block a command independently. The third controls the driver chips that turn the switches on and off.

| Line | How it prevents drive | Bias after loss of the source | Old cuts with floating inputs | Revised cuts with floating inputs |
|---|---|---|---:|---:|
| ALLOW_A | Low stops each command at an AND gate | One 47 kΩ resistor to ground per leg | 48 of 257 | 0 of 287 |
| BLOCK_B | High forces the disable inputs high | One 47 kΩ resistor to the 3.3 V supply per leg | 24 of 187 | 0 of 223 |
| DRIVER_EN | Low disables each gate driver | One 47 kΩ resistor per leg and an internal pull at each input | 0 of 294 | 0 of 294 |

On PCB `7cf915dd`, removing just the 0.30 mm top trace between (69.05, 56.85) and (68.75, 56.85) mm disconnected U107 pin 10 from both the source and R128. Charge or interference could then determine whether the low switch of motor A phase U accepted a command.

On `bffa57f7`, each mask enters the far receiver first. It continues through the second input to the 47 kΩ resistor. A break before the receivers leaves them with their resistor. A break after them leaves them with their source. The [shared cell](../routes/leg.json) uses 12 extra vias across the six legs. It adds no parts. The [UCC21750 data sheet](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) shows an internal pull-down of about 50 kΩ on the reset and enable input (SLUSD78C, pp. 29 and 33–34).

## A broken line can still remove drive during a hold

Of the 804 revised faults, 694 isolate at least one receiver. In each of those 694, both permission chains can still authorize motion. For example, opening the trace from (83.15, 71.65) to (80.55, 74.25) mm disables U101 pin 14. This prevents the upper switch of motor A phase U from turning on even while U1801 reports `GRANTED`.

U1801 samples the two authorizations upstream of the board-wide wiring. J1801 pins 1 and 3 carry requests to release the mechanical supports. Pin 5 reports authorization. None measures the joint. [The two input connectors](../safety.py) J1601 and J1701 accept independent vetoes on pins 3–4. The support contacts on pins 5–6 are startup conditions. The signal name `A_RELEASED` refers to releasing the manual restart button.

Require [independent support](../../../revb/rtl/support_guard.sv) and a separately validated handoff, including proof of load transfer, detection of lost torque and a bound on travel while the support re-engages. Test the actual joint and support under loss of power before relying on them. The logic model and this board do not establish that performance.

## All modelled stops stayed latched

[The cut test](disconnect.py) constructs a contact graph from the saved board geometry. It removes one of 657 routed segments, 144 via barrels or three 33 Ω series resistors at a time. Removing a via leaves separate rings on the layers. The test checks each disconnected input for a surviving pull and replays each distinct input condition in the [schematic model](../permission.py).

The revised board produced 57 distinct conditions. Each ran with upper and lower commands separately and seven ways to stop. Both stop loops, both external vetoes, temperature, current and withdrawal of the arm command each shut down all modeled outputs. None of the 798 trials restarted on restoration. The original 738 cuts produced 69 conditions and 117 assignments after trying both levels of every floating input. All 1,638 old stop trials also passed. Those stop tests alone missed the undriven pins.

The test assumes valid supplies, intact parts and steady logic levels. It removes whole trace segments. It does not cover cracked pads, internal package opens, shorts, intermittent connections, several simultaneous faults or motion during the transition. Counts are test coverage, not field failure rates.

## Reproduce the comparison

From `board/rev-b`, follow [the component checks](README.md) through the inventory and saved metal. Run these commands in the same environment.

~~~sh
python3 -B qualification/disconnect.py
python3 -B qualification/tests_disconnect.py -v
~~~

Inspect `out/qualification/live/permission-cuts.csv` for each opening and `permission-replay.csv` for the distinct logic tests. The [regression](tests_disconnect.py) substitutes the [old branches](old-mask-routes.json) in the first phase only. It must recover eight floating cases on ALLOW_A and four on BLOCK_B. Other tests reverse a pull, remove one driver enable and check that changing a trial leaves the original metal intact.

| Input | SHA-256 of the filled PCB |
|---|---|
| Earlier routing | `7cf915ddb1ef53346ec36cd5e9f12f9f4bba0facf24a311f92f055698d37e8bf` |
| Revised routing | `bffa57f7f86e10740a33228b5a2e2b6531dd28a28ba09faefbe9628e4e7d7adf` |
