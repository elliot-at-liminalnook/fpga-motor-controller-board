# A CAN FD controller for the channel's FPGA: trial

Started 2026-11-28. The owner chose that day that commands reach each
channel by CAN only, that the FPGA speaks CAN itself, and that it should
be CAN FD if that fits, falling back to classic CAN if it does not.

**This is a trial, to answer "does CAN FD fit?". It has never run on a
real FPGA or a real bus.**

## What to take away

- **CAN FD fits.** The controller takes 769 logic cells, 15 % of the
  iCE40UP5K. With the motor logic that is 64 %, under the 80 % limit. So
  there is no need to fall back to classic CAN on size.
- **It is fast enough:** 41 to 45 MHz on four placements, against the
  36 MHz clock.
- **It works in simulation.** Two controllers on one bus exchange 40
  frames of every length, settle who goes first, recover from a forced
  error, and cope with being alone on the bus.
- **Its frame format is now checked against an outside source.** 270
  frames recorded from a commercial CAN interface (a Kvaser) match our
  encoder exactly, and our controller receives all 270 correctly.
- **Those recordings found a real fault** that our own two-controller
  test could not see. It is fixed. See "What the recordings found".
- **Two things for the owner to know about:** the reference's licence
  allows non-commercial use only, so nothing of it is copied here; and
  its licence text says CAN is protected by Bosch patents. See "Licences".

## Terms

- **CAN:** a two-wire network. Every node hears every message ("frame").
- **CAN FD:** a newer form. A frame carries up to 64 data bytes, where
  classic CAN carries 8, and the data part can be sent at a faster bit
  rate.
- **Dominant and recessive:** the bus's two levels, 0 and 1. If any node
  sends dominant, the bus is dominant.
- **Arbitration:** how two nodes that start together are told apart. The
  lower identifier wins and the other waits.
- **Stuff bit:** after five equal bits the sender adds one opposite bit,
  so receivers always have edges to stay in step with.
- **CRC:** a checksum sent after the data. A receiver works it out too,
  and rejects the frame if the two differ.
- **Acknowledge (ACK):** one bit near the end that any receiver that got
  the frame intact pulls dominant.
- **Error counters:** each node counts its own errors. Past 127 it goes
  "error passive" and may no longer interrupt others; past 255 it goes
  "bus-off" and falls silent.

## What is here

| File | What it is |
|---|---|
| `can_fd.v` | The controller. 11-bit identifiers, 0 to 64 data bytes, 1 Mbit/s with the data at 2 Mbit/s |
| `canfd_ref.py` | A separate frame encoder in Python, used to check the Verilog bit for bit |
| `tb_can.v` | The test bench: two controllers on one bus, one with its clock 0.3 % slow |
| `check.py` | Runs the simulation and the build: 12 simulation checks, 3 build checks |
| `reference_check.py` | Compares the encoder, and then the controller as a receiver, with frames recorded by someone else: 5 checks |
| `tb_ref.v` | The test bench that plays the recordings into the controller |
| `planted.py` | Breaks the controller in 14 small ways (16 with the recordings) and confirms the checks fail each time |
| `can_fit.v` | A wrapper used only to measure size and speed |

```bash
python3 fpga/can/check.py
```

```bash
python3 fpga/can/planted.py
```

Like the other FPGA checks, these are run by hand, not by `make check`.
sigrok-cli was installed from Ubuntu's archive on 2026-11-28 for them.

## Results

| Check | Result |
|---|---|
| Frames sent, against the Python encoder | 0 wrong bits in 9,218, over 40 frames: all 16 lengths, 423 stuff bits, with and without the rate switch |
| The same recording read by sigrok's CAN decoder | The same identifier, length and data bytes in 40 of 40 frames |
| A second controller, its clock 0.3 % slow | Received all 40 frames correctly, with no error raised |
| Both ask to send at once | The lower identifier goes first; the other receives it, then sends by itself |
| The bus forced dominant for two bit times mid-frame | Both raise an error; the frame is sent again and arrives once, intact |
| Error counters after that | Sender 7, receiver 0. By hand: 8 − 1, and 1 − 1 |
| Alone on the bus (nobody acknowledges) | It keeps trying; its counter stops at 135 and it does not go bus-off |
| The other controller comes back | The waiting frame goes through |
| Size | 769 logic cells and 2 memory blocks; 3,377 of 5,280 with the motor logic (64 %) |
| Fastest clock | 40.7 to 44.8 MHz on four placements; 39.6 MHz needed |
| Our encoder against 270 recorded frames | 0 differ: 39,032 bits, 829 stuff bits, all 16 lengths, 127 with the rate switch |
| Our controller receiving those 270 recordings | All accepted with the right contents and acknowledged; no error raised |

The size figure adds two separate builds. The logic that would join the
controller to the motor logic's registers is not written, so it is not in
the sum.

## The check against an outside source

**Where the recordings come from.** The CTU CAN FD IP core is an open
CAN FD controller from the Czech Technical University and its
successors ([github.com/Logic-Design-Services/CTU-CAN-FD](https://github.com/Logic-Design-Services/CTU-CAN-FD),
commit a910013, read 2026-11-28 with the owner's permission). Its test
suite includes "reference data sets": frames sent by a Kvaser CAN
interface, a commercial product, and captured from the bus with a logic
analyser, as levels and durations in nanoseconds. Its own notes say how
they were made (`tools/Kvaser_logger/README.md`). They are at 500 kbit/s
with the data at 2 Mbit/s, sampled at 80 %.

**What was compared** (`reference_check.py`, data set 1, 270 of its
1,000 entries: the CAN FD frames with 11-bit identifiers):

1. **Our encoder against each recording,** run by run. All 270 match.
   That confirms the details that were only from memory: both CRC
   polynomials and their starting value, what the CRC covers, the stuff
   count's coding and parity, the fixed stuff bits, and the instants of
   the rate switch.
2. **Our controller receiving each recording** in simulation. All 270 are
   accepted with the right contents, each acknowledged, with no error.

The core's source was also read for three facts, which agree: the
polynomials (0x3685B and 0x302899), the starting value (a 1 followed by
zeros, for the ISO form), and that these CRCs include the stuff bits.

**The chain of evidence for sending:** the controller sends exactly what
the encoder produces (`check.py`, bit for bit), and the encoder produces
exactly what the Kvaser sent. The controller has not itself been heard by
outside equipment.

To rerun it, fetch the data set yourself (the address and its sha256 are
at the top of `reference_check.py`) and run:

```bash
python3 fpga/can/reference_check.py PATH/reference_data_set_1.vhd
```

## What the recordings found

The first run rejected 64 of the 127 fast-rate frames. The cause was in
how the controller stays in step with the bus. When an edge arrived a
little early, it counted the old bit out to its end before starting the
new one, which left its clock four counts behind the bus. Our own test
never showed this, because both of its controllers have ideal edges. The
recordings have a real bus's edges: recessive bits about 30 ns short and
a clock 0.5 % off ours. The controller now starts the new bit on the
early edge. A planted fault that puts the old behaviour back fails the
recordings and passes our own test, which shows why the outside check
was worth having.

A second, smaller fix: the bit counter was 6 bits wide, too narrow for
500 kbit/s at this clock (72 clocks a bit). It is now 8.

## Licences

- **The CTU core's licence allows non-commercial use only.** This
  project means to be freely usable by anyone, so nothing from the core
  is copied into it: no code, and not the recordings. They are read as
  data from wherever you fetch them. An earlier note of mine called the
  core "open"; it is, but not permissively.
- **Bosch patents.** The core's licence text says: "The CAN protocol is
  developed by Robert Bosch GmbH and protected by patents. Anybody who
  wants to implement this IP core on silicon has to obtain a CAN protocol
  license from Bosch." Whether that applies to CAN FD in an FPGA on a
  board anyone may build, and which patents are still in force, has not
  been looked into here. It is a question for the owner before the
  licence for this project is chosen (features.md, row AD).

## What is still not verified

- **The standard itself** (ISO 11898-1:2015) was not read. The frame
  format rests on the recordings above.
- **Sending, heard by outside equipment.** See the chain of evidence.
- **Other bit rates and sample points** than the two sets tried.
- **Error handling against an outside source.** The recordings are all
  good frames.

## Left out of the trial

Each of these is logic still to add. None has been sized.

- **Frames this controller does not read:** 29-bit identifiers and
  classic CAN frames. When it sees one it waits for the bus to go quiet.
  A bus shared with other makers' nodes needs both.
- **Rates above about 2 Mbit/s.** They need "transmitter delay
  compensation", which allows for the delay through the isolator and the
  bus driver chip. That delay has not been read from any datasheet.
- **Some rules of the error counters,** and full handling of
  "overload" frames.
- **Message filters,** more than one frame waiting to send, and the link
  to the motor logic's registers.
- **The bus driver chip (transceiver) and the isolator.** No part is
  chosen.

## Decisions for the owner

1. **Answered 2026-11-28: yes, a reference was downloaded,** and the
   frame format checked against it.
2. **Answered 2026-11-28: CAN FD frames with 11-bit identifiers only,
   for now.** The other three kinds of frame (classic CAN, and 29-bit
   identifiers in either form) wait until something needs them.
3. **The data bit rate:** 2 Mbit/s as here, or faster. Faster needs the
   delay compensation and a look at the isolator's delay.
4. **The Bosch patent notice** in the reference's licence: does it
   matter for an open board, and should a licence be sought? Not looked
   into. See "Licences".

## Rev A error handling trial

The design includes the previously proposed error flag, startup, overload,
suspend and bus-off recovery logic. It retains the sender role through
the error delimiter. Test the sender with 1, 7, 8, 15 and 16 extra
dominant bits after an unacknowledged frame. Check the boundary after
each group of eight against [Bosch CAN 2.0 part B, §8](https://www.tekeye.uk/downloads/can2spec.pdf#page=63).
The test suite also checks the receiver separately and includes a
mutation which forgets the sender role.

Protocol recovery does not clear a motor fault or establish that an old
reply is fresh. Pending transmissions can resume after recovery. Verify
host request expiry, stale replies, two active nodes, errors on real wires
and restart with the actual transceiver. This trial does not establish
CAN FD compliance.
