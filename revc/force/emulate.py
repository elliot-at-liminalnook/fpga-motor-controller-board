"""Instrument the isolated, host-only C test harness for the pressure study."""
from contextlib import contextmanager

from .. import acquired, m4run
from ..arm_tools import THUMB
from ..held import need, digest, data_hash


def edit(path, was, now):
    s = path.read_text()
    need(s.count(was) == 1, f"fixture changed in {path.name}")
    path.write_text(s.replace(was, now))


def recompile(wd, tool):
    tool(*THUMB, 'm4/step.c', '-o', 'candidate.o')
    syms = tool('nm', '-S', 'candidate.o').split()
    need(syms[0] == '00000000' and syms[2:] == ['T', 'current_step'], "unexpected new entry")
    rel = tool('objdump', '-r', '-j', '.text', 'candidate.o')
    need('R_ARM_' not in rel, "relocation in control code")
    tool('objcopy', '-j', '.text', '-O', 'binary', 'candidate.o', 'function.text')
    obj = wd / 'function.text'
    need(int(syms[1], 16) == obj.stat().st_size, "unexpected literal contents")
    return dict(object=digest(obj), size=obj.stat().st_size,
                step=digest(wd / "m4/step.c"), ABI=digest(wd / "m4/execute.hpp"),
                disassembly=data_hash(tool('objdump', '-d', 'candidate.o').encode()))


@contextmanager
def rig(transform=None):
    with m4run.test_program("dyno.cpp", acquired.EXTRA) as (wd, tool, info):
        info["capture"] = acquired.compile_collector(wd, tool)
        if transform is not None:
            transform(wd)
            info["candidate"] = recompile(wd, tool)
        live = wd / "m4/live.cpp"
        host = wd / "m4/dyno.cpp"
        edit(live, "frames<=3500", "frames<=16000")
        # Use the scheduled time of the previous frame's last sample.
        # All windows have N equally spaced groups on the 42 MHz clock.
        edit(host, "c.ctrl.cfg.n==7 && c.ctrl.shift==1680",
             "c.ctrl.shift>ticks/int(2*c.ctrl.cfg.n) && ticks%(4*c.ctrl.cfg.n)==0")
        edit(host, "offset-2280u", "offset-c.ctrl.shift-ticks/(2*c.ctrl.cfg.n)")
        info["host"] = {p.name: digest(p) for p in (host, live)}
        tool(*m4run.CXX, 'm4/dyno.cpp', '-l:libunicorn.so.2', '-o', 'study')
        def run(batch):
            inputs = "".join(c.arm() for c in batch)
            need(len(set(c.key for c in batch)) == len(batch), "test names")
            (wd / "study.txt").write_text(inputs)
            trace = tool("bash", "-ec", "exec ./study <study.txt")
            return trace, dict(input=data_hash(inputs.encode()), output=data_hash(trace.encode()))
        yield run, info
