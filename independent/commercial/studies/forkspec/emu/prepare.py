#!/usr/bin/env python3
"""Make build/forkspec/emu: the reset study's copy of the vendor's emulator (studies/resetstop/emu/prepare.py, unchanged) with our stop.rs.

No further change to the emulator and none to the firmware. The external gates, the latch and the driver chip going to sleep are in stop.rs. SPDX: Apache-2.0
"""
import importlib.util, pathlib
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[2]
spec = importlib.util.spec_from_file_location('resetprep', BASE / 'studies/resetstop/emu/prepare.py'); rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
if __name__ == '__main__':
    rp.OUT = BASE / 'build/forkspec/emu'; rp.main(); (rp.OUT / 'src/bin/reset.rs').unlink(missing_ok=True)
    rp.base.write(rp.OUT / 'src/bin/stop.rs', (HERE / 'stop.rs').read_text())
