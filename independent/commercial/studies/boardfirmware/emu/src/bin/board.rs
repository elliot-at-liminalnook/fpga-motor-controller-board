// SPDX-License-Identifier: MIT
//! Gives recorded readings to the compiled machine code of the stop board. usage: board firmware.elf tape state_address state_offset state_size [mode]
//! tape: u32 count, then each time `sb_raw` and `sb_out` as bytes and the 32 bit hash of the state (../../board.py). mode: "hang n" stops TIM6 after step n; "blank" gives no readings; "state n file" writes the state after step n; "dirty seed" fills the whole RAM with random bytes before power-up, as a short brown-out may leave it.
//! Prints one JSON object.
use moteus_emulator::soc::Record;
use moteus_emulator::{Board, Machine};
use zmu_cortex_m::bus::Bus;
fn crc(d: &[u8]) -> u32 { let mut c = u32::MAX; for b in d { c ^= u32::from(*b); for _ in 0..8 { c = if c & 1 != 0 { c >> 1 ^ 0xedb8_8320 } else { c >> 1 }; } } c }
fn main() {
    let a: Vec<String> = std::env::args().collect(); let num = |i: usize| -> u32 { let s = &a[i]; s.strip_prefix("0x").map_or_else(|| s.parse().unwrap(), |h| u32::from_str_radix(h, 16).unwrap()) };
    let tape = std::fs::read(&a[2]).unwrap(); let u32_at = |i: usize| u32::from_le_bytes(tape[i..i + 4].try_into().unwrap()); let u16_at = |i: usize| u32::from(u16::from_le_bytes(tape[i..i + 2].try_into().unwrap()));
    let (n, raw, out, frame) = (u32_at(0) as usize, u32_at(4) as usize, u32_at(8) as usize, u32_at(12) as usize); let size = raw + out + 4; let mut recs = vec![]; let mut want = vec![];
    for k in 0..n { let r = 16 + k * size; let mut x = Record { now: u32_at(r), pins: tape[r + 12].into(), ..Default::default() }; x.adc[12] = u16_at(r + 4); x.adc[13] = u16_at(r + 6); x.adc[14] = u16_at(r + 8); x.adc[15] = u16_at(r + 10);
        for i in 0..4 { let j = r + 16 + 20 * i; x.edge[i] = (u16_at(j + 4), u32_at(j)); x.angle[i] = (u16_at(j + 6), u16_at(j + 8), u16_at(j + 10)); x.adc[i] = u16_at(j + 12); x.adc[4 + i] = u16_at(j + 14); x.adc[8 + i] = u16_at(j + 16); }
        for f in 0..tape[r + 13] as usize { let q = r + 96 + frame * f; let len = tape[q + 8] as usize; x.frames.push((u32_at(q), u32_at(q + 4), tape[q + 9..q + 9 + len].to_vec())); }
        for _ in 0..tape[r + 14] { x.frames.push((5, x.now, vec![0; 8])); }
        recs.push(x); let o = r + raw; want.push((tape[o..o + out].to_vec(), u32_at(o + out))); }
    let mode = a.get(6).cloned().unwrap_or_default(); let hang: usize = if mode == "hang" { num(7) as usize } else { usize::MAX };
    let mut m = Machine::new(&std::fs::read(&a[1]).unwrap(), Board::Stop).unwrap(); let top = m.cpu.msp; const FILL: u32 = 0xdead_5a5a; const DEEP: u32 = 16384; for i in (0..DEEP).step_by(4) { m.cpu.write32(top - DEEP + i, FILL).unwrap(); }
    if mode == "dirty" { let mut x = u64::from(num(7)) | 1; for i in (0..80 * 1024).step_by(4) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; m.cpu.write32(0x2000_0000 + i, x as u32).unwrap(); } }
    if mode != "blank" { m.soc.borrow_mut().load(recs); }
    let (mut seen, mut bad_out, mut bad_state, mut first, mut worst, mut total, mut worst_at, mut high_before, mut answers, mut bad_answers) = (0usize, 0u32, 0u32, -1i64, 0u64, 0u64, 0usize, 0u32, 0u32, 0u32); let mut start_cycles = 0u64; let limit = 170_000_000u64 / 1000 * (n as u64 / 2 + 60); let mut ended = "done";
    loop {
        if let Err(e) = m.step() { ended = "fault"; eprintln!("{e}"); break; }
        let done = m.soc.borrow().done.len();
        if done == 0 { let s = m.soc.borrow(); let o = s.outputs(); if !s.in_step && o.iter().any(|b| *b != 0) { high_before += 1; } }
        if done > seen { if seen == 0 { start_cycles = m.cpu.cycle_count; }
            let d = m.soc.borrow().done[seen].clone(); let (w, h) = &want[seen]; let state: Vec<u8> = (0..num(5)).map(|i| m.cpu.read8(num(3) + num(4) + i).unwrap()).collect();
            // sb_out: brake_hi, brake_lo, reset, permit, stop_ok, alive, start, precharge, branch, drop, answer
            if mode == "state" && seen == num(7) as usize { std::fs::write(&a[8], &state).unwrap(); }
            if d.out[..] != w[..25] { bad_out += 1; if first < 0 { first = seen as i64; } } if crc(&state) != *h { bad_state += 1; if first < 0 { first = seen as i64; } }
            if w[25] == 1 { answers += 1; if d.answer != Some((0x6000, w[28..36].to_vec())) { bad_answers += 1; } } else if d.answer.is_some() { bad_answers += 1; }
            if d.cycles > worst { worst = d.cycles; worst_at = seen; } total += d.cycles; seen = done; if seen == hang { m.soc.borrow_mut().freeze_timer = true; } if seen == n { break; } }
        if seen > 0 && m.cpu.instruction_count % 64 == 0 { let skip = m.soc.borrow().idle(); m.cpu.cycle_count += skip; }
        if m.soc.borrow().watchdog_bites() { ended = "watchdog"; break; }
        if m.cpu.cycle_count > limit { ended = "time"; break; }
    }
    let mut free = 0; while free < DEEP && m.cpu.read32(top - DEEP + free).unwrap() == FILL { free += 4; } let s = m.soc.borrow();
    println!("{{\"steps\": {seen}, \"of\": {n}, \"ended\": \"{ended}\", \"orders_differ\": {bad_out}, \"state_differs\": {bad_state}, \"first_difference\": {first}, \"answers\": {answers}, \"answers_differ\": {bad_answers}, \"worst_cycles\": {worst}, \"worst_at\": {worst_at}, \"mean_cycles\": {:.0}, \"stack_bytes\": {}, \"instructions_with_an_order_before_step_1\": {high_before}, \"start_up_ms\": {:.3}, \"fed_to_bite_ms\": {:.3}, \"last_orders\": {:?}, \"faults\": {:?}}}", total as f64 / seen.max(1) as f64, DEEP - free, start_cycles as f64 / 170e3, (m.cpu.cycle_count - s.fed) as f64 / 170e3, s.outputs(), s.faults);
}
