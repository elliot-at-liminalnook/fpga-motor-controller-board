# New areas, and why each is worth it

Added 2026-12-23 after the first 20 areas and the design debates.

| Area | Why |
|---|---|
| `legloads`: what the legs really need | The battery debate turned on one number, 12 rad/s at the joint, that nobody had checked. Below about 9 rad/s, eight cells beat nine. It also moves motor and gear choice |
| `fullsim`: from one joint to the full robot | The project's goal is a testing environment for the whole robot. No report covered how to carry the detailed joint into it |
| `wiring`: wires, connectors and noise | The stop design rests on three thin wires. The false-stop estimates rest on a guessed noise burst |
| `support`: holding the robot up | Reviewers now require an overhead support for stepping. Nobody had looked at how to make one or how to bring a robot up in stages |
| `cost`: the whole robot | The advice rests on cost and hours. Prices were gathered joint by joint, and the light joints were never separated |
| `ownboards`: making open drive boards | The owner wants more control. The debate said "buy first", but nobody wrote down which measured result should change that |
| `openmech`: open gears, motors and brakes | The drive is open, but the gear, motor and brake are not. The weakest parts found so far are mechanical |
| `identify`: keeping the simulation true | Reviews found that our guessed inputs, not our code, decide many results. Each needs a routine measurement |
| `upkeep`: keeping 24 joints healthy | Brake tests every shift and settings compares were added as rules, but nobody planned the upkeep of a whole robot |
| `guide`: field guide of proven rules | The owner asked for well-known easy wins and strong heuristics, because much of our simulation may repeat common knowledge |
