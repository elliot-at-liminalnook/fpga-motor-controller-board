"""Command line:  python3 -m motorctl [where] [--channel 1|2] command ...      (run from the host/ folder)

where:     --sim                              a board simulated in Python (no hardware; see simboard.py)
           --interface socketcan --bus can0   a real adapter through python-can (UNTESTED, see README.md)

commands:  status                     the status word, every bit named, and the measurements
           selftest [--powered]       the bring-up sequence (README.md says what each step is)
           read REG | write REG VALUE one register, by number or name (raw 16-bit value)
           registers                  the list of registers
           clear                      stop, wait until off, clear faults
           identify --current A [--save FILE] [--name TEXT]      find out the motor: IT TURNS
           load FILE                  write a saved motor's figures to the board
           save FILE                  save the figures the board holds now
           limits [--draw A] [--charge A] [--winding A] [--field-weakening A]
           torque A --seconds S       run with A amperes of torque current for S seconds, then stop
           speed RPM --limit A --seconds S [--g1 N --g2 N]
           position TURNS --limit A --seconds S [--g1 N --g2 N]
Exit status: 0 done, 1 a check failed or the board refused, 2 wrong usage.
"""
import argparse
import sys
import time

from . import registers as R
from .controller import Channel, MotorParameters
from .identify import IdentifyError
from .simboard import SimBoard
from .transport import LoopbackTransport, PythonCanTransport, TransportError


def _reg(text):
    if text in R.BY_NAME:
        return R.BY_NAME[text].address
    return int(text, 0)


def build_parser():
    p = argparse.ArgumentParser(prog="motorctl", description="Host tool for the two-channel motor controller board.",
                                epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sim", action="store_true", help="use the board simulated in Python")
    p.add_argument("--interface", default="socketcan", help="python-can interface name (default socketcan)")
    p.add_argument("--bus", default="can0", help="python-can channel (default can0)")
    p.add_argument("--channel", type=int, choices=(1, 2), default=1, help="motor channel on the board")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    sub.add_parser("registers")
    sub.add_parser("clear")
    s = sub.add_parser("selftest"); s.add_argument("--powered", action="store_true")
    s = sub.add_parser("read"); s.add_argument("reg", type=_reg)
    s = sub.add_parser("write"); s.add_argument("reg", type=_reg); s.add_argument("value", type=lambda t: int(t, 0))
    s = sub.add_parser("identify"); s.add_argument("--current", type=float, required=True); s.add_argument("--save"); s.add_argument("--name", default="")
    s = sub.add_parser("load"); s.add_argument("file")
    s = sub.add_parser("save"); s.add_argument("file"); s.add_argument("--name", default="")
    s = sub.add_parser("limits")
    s.add_argument("--draw", type=float); s.add_argument("--charge", type=float); s.add_argument("--winding", type=float)
    s.add_argument("--field-weakening", type=int)
    s = sub.add_parser("torque"); s.add_argument("amps", type=float); s.add_argument("--seconds", type=float, required=True)
    for name, what in (("speed", "rpm"), ("position", "turns")):
        s = sub.add_parser(name); s.add_argument(what, type=float); s.add_argument("--limit", type=float, required=True)
        s.add_argument("--seconds", type=float, required=True); s.add_argument("--g1", type=int); s.add_argument("--g2", type=int)
    return p


def _show(ch, out):
    for line in ch.status().lines():
        print(line, file=out)
    startup = ch.startup()
    print(f"  startup 0x{startup.raw:04X}  {startup.message}", file=out)
    print(f"  on host silence  {ch.settings()['link_action']}", file=out)
    guard = ch.speed_guard()
    print(f"  speed ceiling {guard['ceiling_rpm']:.0f} rpm  intervened {guard['intervened']}"
          f"  uncalibrated {guard['uncalibrated']}", file=out)
    pack = ch.pack_budget()
    print(f"  pack {pack['mode']}  {pack['remaining_s']:.1f} s  draw target {pack['draw_a']:.2f} A"
          f"  charge target {pack['charge_a']:.2f} A  bridge estimate {pack['estimated_a']:.2f} A",file=out)
    heat = ch.thermal()
    print(f"  winding cap {heat['applied_a']:.2f} A  {heat['mode']}  {heat['remaining_s']:.1f} s"
          f"  warm {heat['warm']}  critical {heat['critical']}  shutdown {heat['shutdown']}", file=out)
    for name, sensor in ch.thermistors().items():
        print(f"  {name} thermistor  {sensor['code']}  {sensor['state']}", file=out)
    m = ch.measurements()
    print(f"  bus {m['bus_volts']:.1f} V   id {m['id_a']:+.2f} A   iq {m['iq_a']:+.2f} A   speed {m['speed_rpm']:+.0f} rpm   "
          f"position {m['position_turns_mod_8']:+.3f} turns (wraps every 8)", file=out)


def _prepare_start(ch):
    # Never clear a fault as part of requesting motion. Remove a stale
    # run request before starting the periodic heartbeat. Check writes
    # before enabling, including after speed and position control.
    if ch.status().state != 0:
        raise TransportError("start requires an idle channel")
    ch.stop()
    proof = ch.startup()
    if not proof.ready_at_rest:
        raise TransportError(proof.message)
    faults = ch.status().faults
    if faults:
        raise TransportError(f"inspect and clear faults separately: {', '.join(faults)}")
    ch.write_checked(1, 0)
    ch.write_checked(2, 0)
    ch.write_checked(6, ch.read(6) & ~0x0c)


def _run_for(ch, seconds, out, set_target):
    _prepare_start(ch)
    with ch.heartbeat_running():
        ch.enable()
        try:
            set_target()
            end = time.monotonic() + seconds
            while time.monotonic() < end:
                time.sleep(min(0.25, max(0.0, end - time.monotonic())))
                s, m = ch.status(), ch.measurements()
                print(f"  {s.state_name}  iq {m['iq_a']:+7.2f} A  speed {m['speed_rpm']:+8.0f} rpm  position {m['position_turns_mod_8']:+.3f}  bus {m['bus_volts']:.1f} V", file=out)
                if s.state != 1:
                    raise TransportError(f"the channel stopped by itself: {', '.join(s.faults) or s.state_name}")
        finally:
            ch.stop()
        ch.wait_off()


def main(argv=None, out=None, transport=None):
    out = out or sys.stdout
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if args.command == "registers":
        for r in R.REGISTERS.values():
            print(f"{r.address:3d}  {r.name:14s} {r.access:2s}  {r.unit:32s} {r.what}", file=out)
        return 0
    try:
        if transport is None:
            transport = LoopbackTransport(SimBoard()) if args.sim else PythonCanTransport(args.interface, args.bus)
        ch = Channel(transport, args.channel)
        c = args.command
        if c == "status":
            _show(ch, out)
        elif c == "selftest":
            print(f"Bring-up self-test, channel {args.channel}{' (powered steps included)' if args.powered else ''}", file=out)
            steps = ch.self_test(powered=args.powered, log=lambda line: print(line, file=out))
            bad = sum(1 for _, passed, _ in steps if not passed)
            print(f"{len(steps) - bad} of {len(steps)} steps passed", file=out)
            return 1 if bad else 0
        elif c == "read":
            v = ch.read(args.reg)
            print(f"register {args.reg} = {v} (0x{v:04X}, signed {v - 65536 if v & 0x8000 else v})", file=out)
        elif c == "write":
            ch.write(args.reg, args.value)
        elif c == "clear":
            for line in ch.clear_faults().lines():
                print(line, file=out)
        elif c == "identify":
            print("Finding out the motor. It will turn.", file=out)
            _prepare_start(ch)
            with ch.heartbeat_running():
                result = ch.identify(args.current)
            for line in result.lines():
                print(line, file=out)
            if args.save:
                ch.motor_parameters(name=args.name, measured=result.as_dict(), test_current_a=args.current).save(args.save)
                print(f"saved to {args.save}", file=out)
        elif c == "save":
            ch.motor_parameters(name=args.name).save(args.file)
            print(f"saved to {args.file}", file=out)
        elif c == "load":
            p = MotorParameters.load(args.file)
            ch.apply_motor_parameters(p)
            print(f"loaded {p.name or args.file}: {p.pole_pairs} pole pairs, offset {p.sensor_offset}, kp {p.kp}, ki {p.ki}, feed-forward {p.kff}", file=out)
        elif c == "limits":
            ch.set_battery_limits(args.draw, args.charge)
            if args.winding is not None:
                ch.set_winding_limit(args.winding)
            if args.field_weakening is not None:
                ch.set_field_weakening(args.field_weakening)
            lim = ch.limits()
            none = lambda a: "none" if a == 0 else f"{a:.1f} A"                 # noqa: E731
            print(f"battery, drawing {none(lim['battery_draw_a']) if lim['battery_draw_a'] else 'board allowance'}, charging {lim['battery_charge_a']:.2f} A, "
                  f"windings {lim['winding_a']:.1f} A; field weakening {none(lim['field_weakening_a'])}", file=out)
        elif c == "torque":
            _run_for(ch, args.seconds, out, lambda: ch.set_torque(args.amps))
        elif c == "speed":
            _run_for(ch, args.seconds, out, lambda: ch.set_speed(args.rpm, args.limit, args.g1, args.g2))
        elif c == "position":
            _run_for(ch, args.seconds, out, lambda: ch.set_position(args.turns, args.limit, args.g1, args.g2))
        return 0
    except (TransportError, IdentifyError, ValueError, OSError) as e:
        print(f"motorctl: {e}", file=sys.stderr)
        return 1
    finally:
        if transport is not None:
            transport.close()
