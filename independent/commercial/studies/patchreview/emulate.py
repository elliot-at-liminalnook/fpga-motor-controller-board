#!/usr/bin/env python3
"""Our own copy of the emulator, with ./review.rs. SPDX-License-Identifier: Apache-2.0

  PATCHREVIEW_WORK=/some/empty/folder python3 -B studies/patchreview/emulate.py      # copies, changes, compiles; about a minute

It copies the emulator that ../faultwire prepared (build/faultwire/emu; run ../faultwire/cargo.sh first) and never writes there.
Two changes, each checked to apply exactly once:
 1. a pin in analog mode reads 0, as RM0440 Rev 9 section 9.3.12 says. The copied model returned the level of the wire;
 2. a machine can start with settings already in its flash.
"""
import os, pathlib, shutil, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]
WORK = pathlib.Path(os.environ.get('PATCHREVIEW_WORK') or BASE / 'build/patchreview')
PROGRAM = WORK / 'target/release/review'


def once(text, old, new):
    if text.count(old) != 1: raise SystemExit(f'expected once: {old!r}, found {text.count(old)}')
    return text.replace(old, new)


def prepare():
    emu = WORK / 'emu-review'
    if emu.exists(): shutil.rmtree(emu)  # ours: only this script makes it
    shutil.copytree(BASE / 'build/faultwire/emu', emu, symlinks=False)
    soc = emu / 'src/soc.rs'; machine = emu / 'src/machine.rs'; wire = (emu / 'src/bin/wire.rs').read_text()
    soc.write_text(once(soc.read_text(), 'let high = if (base, pin) == EXPANDER_SDA && self.expander_ack {',
                        'let high = if (moder >> (2 * pin)) & 3 == 3 {\n                false  // analog: RM0440 9.3.12\n            } else if (base, pin) == EXPANDER_SDA && self.expander_ack {'))
    old = '    /// Create a machine with the given contents of flash, as read\n'
    machine.write_text(once(machine.read_text(), old, '''    /// Like `new`, with words already in the last 4 KB of flash, where the settings are.
    pub fn with_settings(image: &[u8], board: Board, settings: &[u32]) -> Result<Self, String> {
        let elf = Elf::parse(image)?;
        let mut flash = vec![0xffu8; FLASH_SIZE];
        for s in &elf.segments {
            let at = (s.paddr - FLASH_BASE) as usize;
            flash[at..at + s.data.len()].copy_from_slice(&s.data);
        }
        for (i, w) in settings.iter().enumerate() {
            flash[0x7f000 + 4 * i..0x7f004 + 4 * i].copy_from_slice(&w.to_le_bytes());
        }
        let mut result = Self::with_flash(&flash, elf, board);
        result.cpu.reset().map_err(|fault| format!("reset: {fault}"))?;
        result.cpu.running = true;
        Ok(result)
    }

''' + old))
    head, _ = wire.split('fn main() -> Res<()> {')
    for f in (emu / 'src/bin').glob('*.rs'): f.unlink()  # in our copy
    (emu / 'src/bin/review.rs').write_text(head + (HERE / 'review.rs').read_text())
    return emu


def main():
    WORK.mkdir(parents=True, exist_ok=True); emu = prepare()
    env = dict(os.environ, CARGO_HOME=str(BASE / 'build/cargo-home'), CARGO_TARGET_DIR=str(WORK / 'target'), CARGO_BUILD_JOBS='1', MOTEUS_VENDOR=str(BASE / 'vendor/moteus'), RTIMEOUT='900')
    subprocess.run([BASE / 'bin/light', 'cargo', 'build', '--release', '--locked', '--offline', '--bin', 'review'], cwd=emu, env=env, check=True)


if __name__ == '__main__': main()
