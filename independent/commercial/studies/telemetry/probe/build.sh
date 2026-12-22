#!/usr/bin/env bash
# Build our probe on a copy of the instrumented emulator, with TWO more observations: every byte
# the firmware writes to a serial port's transmit register, with its time, and how many CAN frames wait unread. Offline. Run emulator/cargo first.
set -euo pipefail
B="$(cd "$(dirname "$0")/../../.." && pwd)"; W="$B/build/telemetry"
export CARGO_HOME="$B/build/cargo-home" CARGO_TARGET_DIR="$W/target" CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$B/vendor/moteus"
rm -rf "$W/emu" "$W/probe"; mkdir -p "$W/emu" "$W/probe/src"
cp -r "$B/build/emu/src" "$B/build/emu/Cargo.toml" "$B/build/emu/build.rs" "$W/emu/"; rm -rf "$W/emu/src/bin"
python3 -I - "$W/emu/src/soc.rs" <<'P'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text()
for a, b in [
  ("    pub can_tx_log: Vec<u64>,\n", "    pub can_tx_log: Vec<u64>,\n    /// OBSERVATION: (cycle, port base, byte) for each write to a USART TDR (offset 0x28).\n    pub uart_tx: Vec<(u64, u32, u8)>,\n"),
  ("            can_tx_log: Vec::new(),\n", "            can_tx_log: Vec::new(),\n            uart_tx: Vec::new(),\n"),
  ("        self.accesses += 1;\n        let mut value = value;\n", "        self.accesses += 1;\n        let mut value = value;\n        if let Some(base) = usart_base(addr) {\n            if addr - base == 0x28 { self.uart_tx.push((self.cycles, base, value as u8)); }\n        }\n"),
  ("    pub fn can_rx_empty(&self) -> bool {\n", "    /// OBSERVATION: frames the firmware has not yet read. The real chip holds 3.\n    pub fn can_rx_depth(&self) -> usize { self.can_rx.len() }\n    pub fn can_rx_empty(&self) -> bool {\n")]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
P
sed "s#../../../build/emu#../emu#; s#../../../vendor#$B/vendor#" "$B/studies/telemetry/probe/Cargo.toml" >"$W/probe/Cargo.toml"
cp "$B/studies/telemetry/probe/src/main.rs" "$W/probe/src/"
cd "$W/probe"; RTIMEOUT=600 exec "$B/bin/light" cargo build --release --offline
