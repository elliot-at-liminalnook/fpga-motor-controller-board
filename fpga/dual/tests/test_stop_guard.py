"""Exercise the synthesised design's startup and stop interlock at its clock boundary.

A test level lasts 2048 clocks (56.9 us at 36 MHz). With two synchroniser stages,
a change has two clocks of latency before the state machine samples it.
Requires Verilator. No real switch contact, board timing or power test here.
"""
from pathlib import Path
import subprocess
import tempfile
from test_quad_enc_adc import verilator

HARNESS = r"""
#include "Vstop_guard.h"
#include <cstdio>
#include <cstdlib>
Vstop_guard g;
void ticks(int n) {
    while(n--) { g.clk=0; g.eval(); g.clk=1; g.eval(); }
}
void check(int mask, const char *msg) {
    if (g.blocked != mask) { printf("FAIL %s got %d expected %d\n", msg, g.blocked, mask); exit(1); }
    printf("PASS %s\n", msg);
}
void clear(int mask) { g.clear_idle=mask; ticks(1); g.clear_idle=0; ticks(1); }
int main() {
    g.sys_ok=0; g.clear_idle=0; g.rst=1; ticks(8); g.rst=0;
    ticks(6000); clear(3); check(3, "stuck low");
    g.sys_ok=1; ticks(6000); clear(3); check(3, "power-up watchdog delay cannot count as the test");
    g.sys_ok=0; ticks(2047); g.sys_ok=1; ticks(4100); clear(3); check(3, "short low pulse rejected");
    g.sys_ok=0; ticks(2100); clear(3); g.sys_ok=1; ticks(2048); clear(3);
    check(3, "early clear discarded");
    ticks(8); check(3, "release alone does not start either motor");
    clear(1); check(2, "separate clear on channel one");
    clear(2); check(0, "separate clear on channel two");
    g.sys_ok=0; ticks(2); check(3, "loss inhibits both at the second sample");
    g.sys_ok=1; ticks(6000); check(3, "stale run remains inhibited after recovery");
    clear(3); check(0, "explicit clear after recovery");
    g.rst=1; ticks(2); g.rst=0; ticks(6000); clear(3); check(3,"new boot requires new test");
}
"""


def main():
    exe, env = verilator()
    if not exe:
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src = Path(__file__).resolve().parents[1] / "rtl/dual_top.v"
        harness = root / "test.cpp"
        harness.write_text(HARNESS)
        subprocess.run([exe, "--cc", "--exe", "--build", "-j", "2", "-Wno-fatal", "--top-module",
                        "stop_guard", "-Mdir", tmp, str(src), str(harness)], env=env, check=True,
                       stdout=subprocess.DEVNULL)
        return subprocess.run([root / "Vstop_guard"]).returncode


if __name__ == "__main__":
    raise SystemExit(main())
