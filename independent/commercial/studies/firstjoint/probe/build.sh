#!/usr/bin/env bash
# Build our interactive probe on a copy of the instrumented emulator, with ONE more observation than build/emu: every byte
# the firmware writes to a serial port's transmit register. Offline, about a minute. Run emulator/cargo build first.
set -euo pipefail
B="$(cd "$(dirname "$0")/../../.." && pwd)"; W="$B/build/firstjoint"
export CARGO_HOME="$B/build/cargo-home" CARGO_TARGET_DIR="$W/target" CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$B/vendor/moteus"
if [ ! -d "$B/build/emu/src" ] || [ ! -f "$B/build/firmware/moteus.elf" ]; then
  echo "This longer rehearsal needs the maker's firmware in a processor model, which the one-time set-up does not build (about 6 GB, independent/commercial/emulator/README.md)." >&2
  echo "You do not need it. Rehearse with  independent/commercial/studies/starter/try c1  instead." >&2; exit 2; fi
rm -rf "$W/emu" "$W/probe"; mkdir -p "$W/emu" "$W/probe/src"
cp -r "$B/build/emu/src" "$B/build/emu/Cargo.toml" "$B/build/emu/build.rs" "$W/emu/"; rm -rf "$W/emu/src/bin"
python3 -I - "$W/emu/src/soc.rs" <<'P'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text()
for a, b in [
  ("    pub can_tx_log: Vec<u64>,\n", "    pub can_tx_log: Vec<u64>,\n    /// OBSERVATION: (cycle, port base, byte) for each write to a USART TDR (offset 0x28).\n    pub uart_tx: Vec<(u64, u32, u8)>,\n"),
  ("            can_tx_log: Vec::new(),\n", "            can_tx_log: Vec::new(),\n            uart_tx: Vec::new(),\n"),
  ("        self.accesses += 1;\n        let mut value = value;\n", "        self.accesses += 1;\n        let mut value = value;\n        if let Some(base) = usart_base(addr) {\n            if addr - base == 0x28 { self.uart_tx.push((self.cycles, base, value as u8)); }\n        }\n")]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
P
cp "$B/studies/firstjoint/probe/Cargo.toml" "$W/probe/"; sed -i "s#../../../vendor#$B/vendor#" "$W/probe/Cargo.toml"
cp "$B/studies/firstjoint/probe/src/main.rs" "$W/probe/src/"
cd "$W/probe"; RTIMEOUT=600 exec "$B/bin/light" cargo build --release --offline
