# Host software: `motorctl`

A small Python library and command-line tool that talks to the two-channel
motor controller board over CAN FD. Nothing here has been run against a
real board or a real CAN adapter. Read "What is not tested" before trusting
it with a motor.

## What to take away

- The board is commanded by reading and writing 44 numbered **registers**
  (a register is one 16-bit number held in the FPGA). The library turns
  amperes, rpm, turns and volts into those numbers and back.
- The library was tested against the **real Verilog** of the board's
  register block, run in simulation one clock at a time, and against the
  project's reference CAN FD encoder. It was **not** tested on hardware.
- The motor only runs while the host keeps sending a **heartbeat** (a
  message that says "I am still here"). After about 10 ms of silence the FPGA invokes the
  configured [link-loss action](#when-the-host-stops-sending-heartbeats).
  A settled joint in hold mode may continue to apply torque.

## What is in the folder

| File | What it is |
|---|---|
| `motorctl/protocol.py` | The frames: which bytes mean "write register 7" or "read register 8". |
| `motorctl/registers.py` | The list of registers, their units, and the status word's bits. |
| `motorctl/controller.py` | `Channel`: one motor channel in physical units. Heartbeat, enable, stop, targets, limits, identification, self-test, saving a motor's figures. |
| `motorctl/identify.py` | Turns what the board measured about a motor into ohms, henries and volt-seconds. |
| `motorctl/transport.py` | How frames reach the board: a simulated board (`LoopbackTransport`) or a real adapter (`PythonCanTransport`, untested). |
| `motorctl/simboard.py` | A board simulated in Python, for trying the software with no hardware. |
| `motorctl/canfd_bits.py` | CAN FD frames as single bits. Only the tests need it. |
| `motorctl/cli.py` | The command line. |
| `tests/` | The tests. Each runs alone. |

It needs Python 3 and nothing else. `python-can` is needed only for a real
adapter. Verilator is needed only for `tests/test_verilog.py`.

## The protocol, in short

Read from `fpga/dual/rtl/can_regs2.v`, which calls it a PLACEHOLDER.

- CAN FD frames with an 11-bit identifier, three data bytes, no bit-rate
  switch. The bit rate is 1 Mbit/s (`fpga/can/can_fd.v`: 36 clocks of
  36 MHz per bit).
- Channel 1 listens to identifier `0x100`, channel 2 to `0x110`.
- The three bytes: register address, value high byte, value low byte.
  The address is 0 to 63. Adding `0x80` to the first byte makes it a write.
- A read is answered with one frame, identifier one higher (`0x101`,
  `0x111`): the first byte as sent, then the value. A write is not
  answered.
- There is no sequence number and no check beyond CAN's own checksum.

Units:

| What | In the register | One step |
|---|---|---|
| Current | amperes / 165 x 32768, signed | 5 mA |
| Speed | encoder counts per millisecond, signed | 7.32 rpm |
| Position | encoder counts, 8192 to a turn, signed | 0.044 degrees |
| Bus voltage | converter code x 85.7 / 4096 | 21 mV |
| Electrical angle | 65536 to an electrical turn | 0.0055 degrees |

`python3 -m motorctl registers` prints all 44 with their units.

## Using the command line

Run from this folder (`host/`).

```
python3 -m motorctl --sim status              # a simulated board, no hardware
python3 -m motorctl --sim selftest --powered
python3 -m motorctl --sim identify --current 10 --save motor.json
python3 -m motorctl --sim --channel 2 load motor.json
python3 -m motorctl --sim limits --draw 30 --charge 10 --winding 60
python3 -m motorctl --sim torque 5 --seconds 2
python3 -m motorctl --sim speed 3000 --limit 20 --seconds 2
```

Leave out `--sim` and give `--interface socketcan --bus can0` for a real
adapter (untested). Exit status: 0 done, 1 a check failed or the board
refused, 2 wrong usage.

Each `--sim` command starts a fresh simulated board, so nothing carries
from one command to the next. The simulated board keeps the real 10 ms
heartbeat timeout, so on a very busy computer a `--sim` run can report
"link lost"; that is the simulation being honest, not a fault.

## Using the library

```python
from motorctl import Channel, LoopbackTransport, SimBoard

ch = Channel(LoopbackTransport(SimBoard()), channel=1)
with ch.heartbeat_running():        # a thread sends a heartbeat every 2 ms
    # This simulated board starts after a successful manual clear.
    ch.set_battery_limits(draw_amps=30, charge_amps=10)
    ch.enable()
    ch.set_torque(5.0)              # amperes of torque-making current
    print(ch.status().lines())
    print(ch.measurements())
    ch.stop()
```

What the methods do, and the reason for their order (all read from the
Verilog; `controller.py` cites the lines):

- **Heartbeat.** The board counts the link as lost after 200 PWM periods
  (10 ms) without a write to register 5. `start_heartbeat()` sends one
  every 2 ms from its own thread. Leaving `with heartbeat_running()`
  writes "stop" first, so the board stops by command and not by noticing
  the silence.
- **Enable.** `enable()` reads the status, refuses if a fault is standing,
  sends a heartbeat, asks for run, and waits until the board says RUN and
  "gate driver awake" (1.2 ms). If the board does not start, it takes the
  run request away again. That matters: the board remembers a run
  request, and one left behind would start the bridge at the next
  heartbeat.
- **Clear faults.** The board only clears faults while the channel is OFF,
  and ignores a clear at any other time without saying so.
  `clear_faults()` stops, waits for OFF, checks the [startup test](../board/dual/TRIP.md),
  requests a clear and reads back. On a failed startup it requests a retest
  and raises. Investigate the failure before issuing another manual clear.
  Motion commands and identification leave faults latched. Use `status`
  to inspect the cause, `clear` as a separate action and verify OFF before
  a new command. An older board returning zero for register 33 is inhibited.
- **Targets.** `set_torque(amps)`, `set_speed(rpm, limit_amps)`,
  `set_position(turns, limit_amps)`. Register 1 is the torque target in
  torque mode and the current *limit* in the other two. The library
  changes mode in an order in which a limit is never read as a torque:
  it writes 0 there first, changes the mode, then writes the new figure.
- **Limits.** `set_battery_limits()` (register 30 drawing, 31 charging.
  Zero draw selects the board allowance. Zero charge requests no
  regeneration. Both are soft targets. Read `pack_budget()` for the
  allocations and DC estimate in registers 40 through 43. The control
  loop reserves one eighth of the positive draw allocation shown in 41.
  Field weakening also reserves one sixteenth of the winding cap on
  the torque axis. These reserves allow for tracking error. Require
  independent pack protection and reverse-current blocking),
  `set_winding_limit()` (register 32; maximum 60 A, including calls using
  the deprecated override). Read `thermal()` for the current cap and
  thermal state (36 and 37). The timer rounds down to 102.4 ms bins.
  `thermistors()` and `status` label both sensor codes (34 and 35).
  The host marks 576–661 as near shutdown. Code 661 corresponds to about
  75 °C at the nominal [board sensor](../board/dual/COOLING.md#implemented-guard-and-remaining-uncertainties).
  Confirm the motor sensor separately. These sequential snapshots give
  no guaranteed lead time. Reading them never changes torque or clears
  a fault. The separate shutdown latch can stay set as a sensor cools.
  The startup cap is 30 A for at least 58 s. The cold burst lasts up to
  0.24 s from first heavy demand. Cooling or a thermal fault can reduce
  the cap independently of the requested value. Use `set_field_weakening()` (whole amps, in
  the high byte of register 6).
- **Identification.** `identify(test_current_a)` runs the board's own
  measurement of the motor (`fpga/dual/rtl/identify.v`). THE MOTOR TURNS.
  It returns resistance, inductance, pole pairs, sensor offset and
  direction, and the back-EMF constant. The sums are those of
  `sim/16_identify/run.py`, and a test runs that file's own lines to
  prove it.
- **Saving a motor.** `motor_parameters()` reads the six registers a motor
  needs (pole pairs, sensor offset, direction, two gains, feed-forward);
  `.save(path)` writes them as JSON; `MotorParameters.load(path)` and
  `apply_motor_parameters()` put them back, only while the channel is OFF.
- **Self-test.** `self_test()` is a bring-up sequence for a new board.
  Without `powered=True` it never enables the bridge: it checks that the
  board answers, that it is OFF with no fault, that registers keep what
  is written, and that the bus voltage, the current limit and the idle
  currents are sensible. With `powered=True` it also enables the bridge
  with a target of zero, checks the currents stay near zero, then stops
  the heartbeat on purpose and checks the board switches off and reports
  the lost link.

### The status word

Register 8, from `channel_core.v`'s `assign status`:

| Bits | Name | Meaning |
|---|---|---|
| 1:0 | state | 0 OFF, 1 RUN, 2 RAMP (stopping) |
| 2 | run | the bridge is enabled |
| 3 | fault_over | a phase current stayed above the FPGA's limit; must be cleared |
| 4 | fault_link | the heartbeat stopped; must be cleared |
| 5 | driver_ok | the gate driver's fault line is high. **0 means it reports a fault** |
| 6 | fault_sense | the three phase currents did not add up to zero; must be cleared |
| 7 | tripped | the board's own hardware trip latched (80 A or 60 V); must be cleared |
| 8 | adc_ready | the current converters are set up |
| 9 | awake | the gate driver has had its wake-up time |
| 10 | multiplier_bad | a multiplier block failed its self-check; the channel will not run |
| 15:11 | | always 0 |

## The tests

```
python3 host/tests/run_all.py            # all five, about a minute and a half
python3 host/tests/test_registers.py     # or any one alone
```

| Test | What it compares |
|---|---|
| `test_registers.py` | Every register's frames and units against bytes worked out by hand; the status word bit by bit; the register list against the Verilog's text. |
| `test_frames.py` | The library's frames as bits against `fpga/can/canfd_ref.py` (7424 protocol frames, 300 random ones); the decoder. |
| `test_identify.py` | The identification sums against a hand calculation (0.1 %), and against the lines of `sim/16_identify/run.py` read from that file and run (1 part in 10^12). |
| `test_controller.py` | The sequences (heartbeat, enable, faults, limits, identification, JSON, self-test, command line) on the simulated board. |
| `test_verilog.py` | The library against the real `can_regs2.v` + `can_fd.v`, built by Verilator and driven one clock at a time: every address written and read back, the output pins, the reply frames bit for bit, damaged frames, channel 2, and three planted faults that must be caught. |

`test_verilog.py` builds in a temporary folder (or the one named by the
environment variable `MOTORCTL_BUILD`). It does not touch
`sim/14_closed_loop/build`.

`case_can_fd_error_flag.py` is not a test of this library. It is a failure
found on the way, kept as a small case, and **expected to fail** until
`fpga/can/can_fd.v` is looked at: the error flag after an error in the
fast part of a rate-switched frame is five bit times long, not six. This
board's protocol never switches rate, so the host's frames do not go down
that path.

The root `make check` runs `host/tests/run_all.py` and the
[closed-loop host demonstration](../sim/14_closed_loop/host_demo.py).
The latter connects the Python controller to two FPGA channels on the
same simulated bus, with motor feedback. Only the verifier inspects the
plant output. See the test logs for the current counts.

## What is not tested

- **A real CAN adapter.** `PythonCanTransport` has never been run against
  the real `python-can` package, which is not installed here. It was
  written from memory of that package's interface, and the only test runs
  it against a stand-in written from the same memory. Treat its first run
  as a test. With Linux's SocketCAN the bit rate is set on the interface
  itself before use, not by this program; how (the `ip link` command) is
  not written here because it was not tried.
- **Timing on a real bus.** Everything in `test_verilog.py` shares one
  clock with the FPGA's logic. A real adapter has its own clock, a cable,
  and edges that are not square. `fpga/can/` looks at some of that for the
  controller; nothing looks at an adapter.
- **The heartbeat on a real computer.** The thread aims at 2 ms; the board
  allows 10 ms. A desktop operating system can stall a Python thread for
  longer than that, and a USB adapter adds delay of its own. The test
  prints the longest gap it saw on the test machine (about 4 ms on a busy
  one) but that says nothing about another machine or an adapter. A missed
  deadline can initiate a stop, braking or powered hold. Check the
  selected response, CAN latency and load support before operation.
- **Both channels on a physical bus.** The demonstration uses
  a simulated transport and scheduled frames. Check arbitration,
  bus load, error recovery and adapter buffering on the target system.
- **What the board does with a register.** The library is tested up to the
  register block's pins. That 10 A in register 1 becomes 10 A in a motor
  is the subject of lessons 14 to 16, in simulation.
- **The simulated board's behaviour.** `simboard.py` has two layers. The
  register layer is compared with the Verilog for every address. The layer
  behind it (run, stop, faults, identification) is a crude stand-in that
  is *not* compared with anything: it has no ramp-down, no motor, and
  reaches a speed at once. A sequence that passes on it has shown its
  order of commands, not that the real board accepts it.
- **Identification over CAN.** Lesson 16 reads the results from inside
  its simulation. Reading them through registers 21 to 29 loses nothing
  the sums need, with one change: the bus voltage is read when the results
  are read, not when they were measured.
- **Position beyond 4 turns.** The target register and the position
  register are 16 bits of counts, 8192 to a turn. The position read back
  wraps every 8 turns, and the library does not unwrap it.
- **A real motor, and a real board.**

### When the host stops sending heartbeats

Set each channel separately with `ch.set_link_action("ramp")`,
`"brake"` or `"hold"` while OFF. Read the selection with
`ch.settings()["link_action"]`. Register 6 bits 5–4 encode 0, 1 and
2 respectively. Value 3 falls back to ramp. Software should configure
these settings at each boot. The Python stand-in only models the
register bits. Use the closed-loop Verilator test for motion.

- **Ramp** is the default. It takes current toward zero. The existing
  high-speed stop logic still brakes while field weakening is needed.
- **Brake** requests 10 A opposite rotation until below 16 counts/ms
  (about 117 rpm), subject to limits. The ramp follows. The brake
  timeout and normal fault shutdown remain active. Verify the actual
  pack, brake and load energy before enabling this mode.
- **Hold** continues a settled position command. It requires 20 ms in
  position mode within ±64 counts and ±4 counts/ms. A moving joint
  outside that window falls back to the default. Once holding after
  loss, allow up to ±8 counts/ms for load pickup within the same
  position window. A loss of hold requires a new start. The hold ends on STOP,
  loss of eligibility, temperature shutdown or hardware fault. Normal
  thermal caps still apply. Verify deflection and allowable torque for
  the joint and provide independent mechanical support for loss of power.
  An encoder that freezes at a plausible position can defeat this check.

During autonomous operation status shows RAMP and link fault. The
controller ignores motion, settings, RUN and heartbeat writes. It still
answers reads and accepts STOP. Transfer any load to independent support
before STOP or clear. After OFF, inspect the fault and use the explicit
manual recovery sequence. Physical stop and loss of cable power override
all three policies.

### Choosing a speed ceiling

Use `set_speed_ceiling(rpm, pole_pairs, peak_flux_vs, reserve_rpm)`
with the channel OFF. Set the pole pairs first. Supply the lowest
mechanical limit across the motor, bearings, encoder and load, an upper
bound on per-phase flux in V·s per electrical radian, and an allowance
for acceleration during detection and torque decay. Use worst-case
flux including calibration, temperature and tolerance. A single
identification result is insufficient.

The method takes the lowest of the requested speed, 19,040 rpm,
2500 electrical Hz and the speed giving 58 V peak line-to-line,
subtracts the reserve and rounds down to counts per millisecond.
Register 38 holds that request. Zero or a value over 2599 selects
409 counts/ms (2996 rpm). Missing or nonpositive feed-forward
calibration also caps it at 409. Even this commissioning value needs
verification against the motor. Read `speed_guard()` for the effective
mechanical ceiling and intervention history. Register 39 bits 15–12
indicate a torque cut since clear, present electrical limit, present
mechanical limit, and absent positive calibration. The low 12 bits
give the effective mechanical ceiling.

The FPGA independently compares the unsaturated feed-forward estimate
against 35108 counts (about 54 V if calibrated at 50.4 V) and the
electrical angle change against 8192 counts per carrier period. Wrong
scaling or aliased encoder data can defeat these checks. Recommission
after changing the motor, sensor, voltage reference, drive ratio or
calibration. Limits suppress torque in the direction of motion while
preserving reverse torque and field weakening. The controller cannot
restrain external acceleration or guarantee the motor stops on a fault.
See [braking limits](../board/dual/BRAKING.md).
