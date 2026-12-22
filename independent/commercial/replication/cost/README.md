# Custom boards are never the cheapest 24-joint robot at the central prices

Blind replication, 2026-12-21 23:10 UTC. Project inputs come from `e77d0b5` only. No file under `docs/independent-commercial/` and no report, result, test or study under `independent/commercial/` was read. All totals are **estimates**. No supplier quoted anything, no custom board exists, and nothing was measured.

## Result

One robot has eight finger, eight arm and eight heavy joints. "Basic" means motor control, a group power switch and a simple load-sensor and brake node. "Full" adds an independent supervisor on every joint: a branch disconnect, second current check, clock check and local energy store.

| Per robot, order of 10 (5th / 50th / 95th percentile) | Electronics as sold | With motor, gearing and encoders | One-time cost, central |
|---|---:|---:|---:|
| Custom, basic | $6,700 / 7,600 / 8,500 | $12,600 / 13,800 / 15,100 | $426,000 |
| moteus, basic | $6,500 / 7,300 / 8,100 | $12,400 / 13,500 / 14,600 | $37,000 |
| Smart actuators, basic | includes motors | $8,300 / 10,700 / 13,700 | $50,000 |
| Mix, basic | includes 16 motors | $9,400 / 11,800 / 14,800 | $37,000 |
| Custom, full | $8,500 / 9,600 / 10,700 | $14,400 / 15,800 / 17,200 | $432,000 |
| moteus, full | $9,200 / 10,200 / 11,100 | $15,100 / 16,400 / 17,700 | $180,000 |
| Smart actuators, full | includes motors | $10,500 / 13,000 / 16,100 | $193,000 |
| Mix, full | includes 16 motors | $11,800 / 14,300 / 17,300 | $180,000 |

The mix uses moteus c1 on fingers and smart actuators elsewhere. Only the third column compares equal hardware across all rows. The smart rows skew upward because listed prices for a heavy actuator run from $225 to $799.

| Break-even for custom | Central | 10th / 50th / 90th percentile | Never by 10,000 robots |
|---|---:|---:|---:|
| Against moteus, basic | none | none / none / none | 93% of draws |
| Against moteus, full, engineering paid | about 350 | 250 / 710 / 1,410 | 0% |
| Against moteus, full, own labour free | about 32 | 32 / 50 / 100 | 0% |
| Against smart actuators, full | none | none / none / none | 91% |
| Against mix, full | none | 400 / none / none | 78% |

Order sizes were tried in steps of about 12%, so read these as rounded.

## What decides it

**Whether a bought smart actuator is an acceptable joint.** If yes, custom loses with or without the supervisor at central prices. The exception is dear actuators ($99.90, $398.90 and $798.90 each, full supervisor): custom then ties at about 180 robots.

If the project's goal of driving motors the builder already owns rules smart actuators out, the deciding assumption becomes **whether every joint needs its own supervisor**. Custom saves about $760 per robot at 100 with it and loses about $30 without it. The saving comes from putting two boards on one, not from a cheaper motor drive.

After that, custom engineering hours matter most: 1,500 to 8,000 hours moves the tie from about 80 to 1,260 robots.

## Where this differs from the project's notes

- The notes put a 165 USD x1 on arm joints. The $94 moteus r4.11 lists 12 A bare, 32 A cooled and 100 A peak, against a 10 A and 30 A arm target. It accepts 44 V at most. That suits nine cells (37.8 V full) but leaves 0.5 V over the project's 43.5 V late trip and fails its 50 V transient screen. With x1 on the arm, custom saves about $1,330 and ties at about 200 robots.
- A flat $100,000 development difference is repaid at 131 robots here, or 75 with x1. The notes say 57.
- The notes price no custom cooling. Both sides get the same heavy-joint allowance here.
- Added here: paid engineering, prototype rounds, equipment, emissions testing, two years of upkeep, field replacement, spares, lower yield, and the bought option's own adapter development.

## Method

`model.py` prices named parts at the recorded tier for the pooled order, adds the project's block allowances for unlisted parts, then charges board area, JLCPCB Standard assembly fees, test time and yield. `inputs.csv` gives low, central and high values with a label and source. Ranges use 1,000 triangular draws, and break-evens use the first 300. Draws are independent, which narrows the spread.

The $2,900 shared allowance is the project's harness, links, power control and mounts (about $2,140) plus gateways and later cable and brake-channel additions. The $2,000 smart figure is an estimate.

`test_model.py` rebuilds one card by hand (within 2%), checks the tie against a closed form (within 13%, one grid step), and checks price direction and item sums.

    ../../bin/light python3 -B test_model.py
    ../../bin/light python3 -B model.py > results.json

`shop.py` and `body.py` read the shop captures in `data/raw/rep-cost/`.

## Not settled

- **Engineering hours.** No source gave a figure. moteus has about 25,500 lines at the top level of its firmware folder, tests included, which shows scale only.
- **Prices not re-read.** DigiKey refused access (403). mjbots product pages rate-limited requests (429), so quantity discounts rest on the project's record. List prices were read directly.
- **Function.** The STS3215 finger servo has a 1:345 gearbox. Nothing here shows it can do fine force work. RS03 speed under load at a low battery is unchecked.
- **Stopping.** No bought drive here has a proven independent stop. ODrive says its ENABLE input is not an emergency stop. Novanta Capitan lists a rated stop input from $427.53, but only 10 A and 20 A peak.
- **Duty on imported actuators.** Sources conflicted. The range is 0 to 45% including freight.
- **Excluded everywhere.** Load sensors, brake bodies, battery, host, structure, functional-safety certification, liability, and delay.

## Sources, read 2026-12-21

[mjbots shop data](https://mjbots.com/products.json) · [ODrive shop data](https://shop.odriverobotics.com/products.json) · [RS03](https://www.seeedstudio.com/Robostride-03-Actuator-p-6774.html) · [RS04](https://www.seeedstudio.com/Robostride-04-Actuator-p-6775.html) · [JLCPCB fees](https://jlcpcb.com/help/article/pcb-assembly-price) · [BLS pay](https://www.bls.gov/ooh/architecture-and-engineering/electrical-and-electronics-engineers.htm) · [Tektronix test costs](https://www.tek.com/en/blog/financial-case-emi-emc-pre-compliance-test-solution) (search summary only). Seeed RS01, DM4340P and STS3215, CubeMars, Novanta and ODrive ENABLE come from captures in `data/raw/market/`.

Component price tiers are project records. This code reuses no vendor source.
