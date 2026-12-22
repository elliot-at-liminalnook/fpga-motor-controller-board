"""Our own copy of the emulator with our motor in it, and the program that core.py talks to. SPDX-License-Identifier: Apache-2.0

    python3 -B -m independent.commercial.joint.image.prepare        (repository root, about a minute, no network)

Copies build/faultwire/emu (made by studies/faultwire/cargo.sh; never written here) to build/joint/emu. Three changes, each checked to apply once:
1. src/motor.rs becomes ./motor.rs; 2. a pin in analog mode reads 0 (RM0440 Rev 9 9.3.12, as studies/patchreview/emulate.py); 3. src/bin holds only ./joint.rs."""
import hashlib, os, shutil, subprocess as sp
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/joint'; EXE = WORK / 'emu-target/release/joint'; STAMP = WORK / 'emu.stamp'


TIMER = WORK / 'emu-timing-target/release/timing'      # never the same target folder: cargo takes both copies for one package and links the wrong motor (seen 2026-12-22: motor with 0 poles, fault 36)


def stamp(): return hashlib.sha256(b''.join((HERE / f).read_bytes() for f in ('motor.rs', 'joint.rs', 'timing.rs', 'prepare.py'))).hexdigest()
def ready(): return EXE.exists() and STAMP.exists() and STAMP.read_text() == stamp()


def main():
    src = TOP / 'build/faultwire/emu'; to = WORK / 'emu'
    if not src.exists(): raise SystemExit('build/faultwire/emu is missing: run studies/faultwire/cargo.sh build --release --locked first')
    if to.is_symlink(): raise SystemExit(f'{to} is a link')
    shutil.copytree(src, to, dirs_exist_ok=True); shutil.copy(HERE / 'motor.rs', to / 'src/motor.rs')
    for f in (to / 'src/bin').glob('*.rs'): f.unlink()              # in our copy only
    shutil.copy(HERE / 'joint.rs', to / 'src/bin/joint.rs'); p = to / 'src/soc.rs'; s = p.read_text(); old = 'let high = if (base, pin) == EXPANDER_SDA && self.expander_ack {'
    if s.count(old) != 1: raise SystemExit('the pin model has changed')
    p.write_text(s.replace(old, 'let high = if (moder >> (2 * pin)) & 3 == 3 {\n                false  // analog: RM0440 9.3.12\n            } else if (base, pin) == EXPANDER_SDA && self.expander_ack {'))
    # A second copy with the maker's own small motor, only to time control steps: the same bench as studies/faultwire, with our settings.
    slow = WORK / 'emu-timing'
    if slow.is_symlink(): raise SystemExit(f'{slow} is a link')
    shutil.copytree(src, slow, dirs_exist_ok=True); w = (src / 'src/bin/wire.rs').read_text(); head, tail = w.split('\nfn main() -> Res<()> {\n')
    for f in (slow / 'src/bin').glob('*.rs'): f.unlink()            # in our copy only
    (slow / 'src/bin/timing.rs').write_text(head + '\n' + (HERE / 'timing.rs').read_text())
    env = dict(os.environ, CARGO_HOME=str(TOP / 'build/cargo-home'), CARGO_TARGET_DIR=str(WORK / 'emu-target'), CARGO_BUILD_JOBS='1', MOTEUS_VENDOR=str(TOP / 'vendor/moteus'), RTIMEOUT='600')
    sp.run([str(TOP / 'bin/light'), 'cargo', 'build', '--release', '--locked', '--offline', '--bin', 'joint'], cwd=to, env=env, check=True); sp.run([str(TOP / 'bin/light'), 'cargo', 'build', '--release', '--locked', '--offline', '--bin', 'timing'], cwd=slow, env=dict(env, CARGO_TARGET_DIR=str(WORK / 'emu-timing-target')), check=True); STAMP.write_text(stamp()); print(EXE)


if __name__ == '__main__': main()
