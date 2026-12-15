# Keep motor control local and compare two ways to synchronize it

**Advance a regional gateway serving four individual motor processors.** Compare a dedicated Ethernet switch with an EtherCAT line. Both fit the 48-motor traffic model under the stated conditions. The switch gives more time for processing. EtherCAT offers a common hardware clock and needs fewer long data cables. Neither has demonstrated 5 µs synchronization here. The [common trials](TRIALS.md) still require independent stop, power and mechanical support. Reserve fast corrections for the limb. The [reaction audit](REACTION.md) separates planned commands from unexpected contact.

## Count the return traffic as well as commands

For every motor and every millisecond, send one [48-byte target](COMMANDS.md) and return one 48-byte snapshot. Allow 945 µs to validate the last command. This reserves 5 µs from the 950 µs delivery window for clock differences. Require state back by 1,000 µs in this trial. Record two 16-byte samples per motor in that interval. The full stream adds a 48-byte packet per motor with 32 useful bytes. Half streaming rotates the selected motors. Neither carries the separate latched fault record, bulk configuration, discovery or firmware data.

The table gives the latest modeled command, state and full stream times at **48 motors**, with an isolated network. It also gives full stream completion at 24 motors. Each is relative to the sampling epoch. Transfers on separate links proceed concurrently.

| Arrangement | Last command | State back | Full stream | 24 motors, full stream |
|---|---:|---:|---:|---:|
| 1/5 Mbps CAN FD per pair, parallel host ports | 369 µs | 637 µs | 910 µs | 910 µs |
| Ethernet to paired logic | 99 µs | 107 µs | 140 µs | 106 µs |
| Ethernet to four processors over a local serial link | 281 µs | 323 µs | 492 µs | 478 µs |
| Ethernet to two CAN FD pairs per region | 383 µs | 704 µs | 975 µs | 961 µs |
| One EtherCAT line, paired logic | 354 µs | 468 µs | 661 µs | 423 µs |
| One EtherCAT line, four processors, sequential service | 622 µs | 539 µs | **1,117 µs** | **1,011 µs** |
| Same line with independent serial engines | 622 µs | 539 µs | 776 µs | 670 µs |

[All 1,200 motion cases](../../revc/evidence/fleet-motion.csv) include zero, half and full streaming where evenly divisible. A late log challenges this deliberately strict one-cycle check. A buffered recorder can instead stream later, with a declared backlog limit and explicit loss. Never delay the controller to save a log.

## Keep unscheduled traffic off the control ports

The switched case uses a 1 Gbps host link and one 100 Mbps full-duplex port per group. Each direction can send and receive at once. One multicast timing packet precedes the commands. A timestamped local clock already exists at the start of the cycle. The gateway bundles each group's commands, states and diagnostic samples into three separate packets. Prioritize state over diagnostics.

The four-motor serial gateway has **508 µs left** at 48 motors. With a maximum-size packet already in progress at each contested output it retains 237 µs. A four-packet burst and 50 µs release delay miss by 607 µs. A dedicated 100 Mbps host port also fits the quiet model with 150 µs left. The one-packet stress misses by 343 µs. A slower host link needs isolation or a strictly enforced traffic schedule.

- A 1,542-byte tagged transmission occupies 123.36 µs on a 100 Mbps port. A lower-priority packet that has started can finish. Ignoring that detail underestimated state latency in 161 of [4,000 random queue trials](../../revc/evidence/fleet.json).
- The [queue calculation](../../revc/transport.py) finds the latest possible release of each reply at the switch. For each potential start of the last busy interval, add one allowed blocking interval and the service of all messages whose release bounds reach that interval. Take the largest result. For state, the blocker can also be a diagnostic already being sent. This bound assumes a work-conserving switch with a fixed priority policy.
- An earlier bound let every group respond as late as the final group. That overcounted a diagnostic burst. The tighter bound leaves 25 µs for the four-motor gateway with two CAN FD pairs. One repeated CAN transmission per segment now misses by 135 µs at full streaming. Half streaming leaves 18 µs, with no other blocking. The two stresses together need separate evaluation.

Use a local serial peripheral interface (SPI) only for short connections within the gateway assembly. Four independent selects share the data wires. At 10.5 MHz, 52 bytes plus 3 µs per select take 42.62 µs per motor. The motor returns its captured state while accepting the command. A separate transaction reads its two stored samples. Stop a stuck peripheral from driving the common return wire or stalling transfers to its neighbors. Cable compatibility, independent clocks and processor availability remain open.

## An EtherCAT line needs time inside every gateway

The controller can forward a packet while a local processor exchanges data with its memory. The [LAN9252](https://www.microchip.com/en-us/product/LAN9252) has 4 KiB of shared memory, three logical mappings, four synchronization managers and a distributed clock. The model budgets separate command, state and diagnostic blocks. Triple buffers for four motors occupy 1,728 bytes. Mailboxes, setup, diagnostics and the exact mapping still need a controller configuration.

1. Send one minimum-size clock packet and separate logical write and read packets at 100 Mbps. Keep each group's block intact. One group of four needs 192 bytes in each direction. Twelve groups need two packets per operation. In 48-motor service the line spends 584.64 µs sending the clock, commands, states and full diagnostics. The model adds 1.5 µs per gateway for the combined traversal, including return, to the relevant deadlines. This delay is provisional.
2. Capture the state first. Upload it through the [64-byte interface buffer](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf#page=210). Read out commands when both the packet and interface are ready. Allow 20 MHz SPI, two setup registers, one status check per 64-byte burst, a final status read, three serial header bytes per operation and 1 µs between operations. A 192-byte block takes 106.2 µs. Check actual availability before each burst.
3. With a separate serial engine to the motors, collect their diagnostic samples in the interval between scanning state and the fixed command slot. Reserve time for the whole operation before starting. If a transfer overruns, abandon the log and isolate the engine. This schedule saves 340.96 µs in the 48-motor example. Hardware resource conflicts or an unbounded peripheral could erase the benefit.

Doubling the serial transfer time takes that line 226 µs beyond the window. A stress with three polls per block of 64 bytes, 4 µs traversal per gateway and slower software still leaves 32 µs. Splitting the 48 motors across two lines leaves 323 µs under nominal assumptions. The model omits software stack overhead beyond the explicit allowances, controller configuration, lost packets, working-counter enforcement and partial delivery. A returned frame cannot demonstrate that every motor has applied its target.

## A battery limit cannot tell which way a motor should push

The [monitor trial](SENTRY.md) received signed motor current intent at every 50 µs step. The [power contract](RESERVATIONS.md) only authorizes battery draw and return. A correct battery current does not establish correct motor torque. Keep the two kinds of permission separate.

In the [594 power cases](../../revc/evidence/fleet-power.csv), a second CAN FD connection carries its own 16-byte time packet plus independent 32-byte battery offers and receipts. A receipt slot can serve an earlier transaction. A full slot does not guarantee a release. The old reservation stays in force until a matching acknowledgment and credible current fall. Stagger 500 Hz battery transactions across four motors, two per millisecond. At 1/5 Mbps, adding signed current intent at 1 kHz gives these timing margins.

| Proposed intent traffic per group | Quiet | With one CAN retry | What remains |
|---|---:|---:|---|
| Omit intent | 491 µs | 363 µs | Loses independent direction check |
| One 32-byte message per motor | 73 µs | −55 µs | Single-axis binding, high load |
| One 48-byte message per four motors | 355 µs | 194 µs | Requires group membership, session and atomic validation |

For the grouped version, updating all four battery offers and four receipts every millisecond misses by 63 µs even with no retry. Use two branches per independent port or accept slower allocation. Preserve all active limits and local protection during a delayed change. Even the group proposal requires a local way to infer the intervening 20 kHz current intent. A spring or position controller can change its current in response to contact without a new host packet. A torque ramp alone cannot reproduce that behavior.

## Compare the installed connections and failure sizes

- At 48 motors, direct CAN FD per pair needs 24 parallel motion ports. The grouped 500 Hz power example needs an additional 12 independent authority ports across the supervisor system. No host throughput or controller count has been qualified.
- A four-motor switched group needs 12 edge connections and a host uplink. Losing one regional link removes coordinated service from four axes. The common switch, master or uplink can affect all 48. A single EtherCAT cable break near the master can remove every downstream module. Two equal lines cap that cable loss at 24, with a shared master still at risk.
- Keep essential supports in different fault domains and require physical support for a common outage. A link break starts the configured [per-joint response](COMMANDS.md). A timing or permission failure can block motion. Neither network topology proves that the robot remains standing.

For [native moteus messages](BUS-TIMING.md#the-packet-contents-change-the-time-on-the-wire), three motors per dedicated CAN FD channel leave 104.8 µs per turnaround for the 16-bit example or 65.2 µs with floating point. Four leave 24.8 µs or miss by 14.8 µs respectively. These [32 traffic estimates](../../revc/evidence/fleet-native.csv) serialize request and reply and charge the full extended identifier bound. They leave polling delay, synchronization, independent permission and recording unverified. A missing feature cannot earn timing credit.

## Reproduce the comparison and read its limits

Run `python3 -B -m revc.fleet` after the [bus study](BUS-TIMING.md). The [model](../../revc/transport.py) rounds each transfer up in nanoseconds. Initial allowances are 20 µs host release, 4 µs switch service, 12 µs per modeled gateway handoff, 20 µs sample preparation, 25 µs local validation, 20 µs final host service and 1 µs between CAN transfers. One CAN retry charges one maximum application frame plus 25 µs. That tests a disturbance. Persistent errors or a transmitter stuck active can lose the entire bus.

The [scenario table](../../revc/evidence/fleet.json) records the longer service assumptions. The [source log](datasheet-log.md#network-timing-uses-wire-lengths-and-interface-capacity) documents the physical inputs. The estimates assume independent link engines, bounded priority queues, prepared snapshots and sufficient host processing. They do not execute the network drivers or prove worst-case interrupt response. Verify clock discipline, actual packet loss, queue overflow, link restart and the [coordination gate](../../VERIFICATION.md) before granting hardware credit.
