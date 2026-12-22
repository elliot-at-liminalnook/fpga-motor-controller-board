//! A moteus board running the maker's compiled firmware (VENDOR CODE EXECUTED), driven line by line from another program.
//! SPDX-License-Identifier: Apache-2.0
//! usage: firstjoint_probe ELF BOARD      then on stdin:
//!   say LINE              send one line over the board's text channel, print what it answers
//!   stat                  print mode, fault and supply voltage
//!   play CODES N OUT      feed N triples of current readings (u16 little endian, phases as the firmware numbers them) to
//!                         the converters, one triple per control step, and write the bytes that reach the wire to OUT
use moteus_emulator::machine::Machine;
use moteus_emulator::soc::Board;
use std::io::{BufRead, Write};
type Res<T> = Result<T, Box<dyn std::error::Error>>;

fn play(m: &mut Machine, codes: &str, n: usize, out: &str) -> Res<String> {
    let raw = std::fs::read(codes)?; if raw.len() < 6 * n { return Err("codes file too short".into()) }
    m.soc.borrow_mut().uart_tx.clear();
    for k in 0..n {
        let c = |i: usize| Some(u16::from_le_bytes([raw[6 * k + 2 * i], raw[6 * k + 2 * i + 1]]) as u32);
        m.soc.borrow_mut().inject.current_counts = [c(0), c(1), c(2)];
        m.run_isrs(1, 50_000_000)?;
    }
    m.soc.borrow_mut().inject.current_counts = [None; 3];
    let s = m.soc.borrow(); let u = &s.uart_tx;
    if u.is_empty() { std::fs::write(out, [])?; return Ok("{\"bytes\":0,\"lost\":0,\"baud\":0}".into()) }
    // The wire: 8 byte transmit queue plus the shift register. Anything written when it is full is gone.
    let r = |o: u32| s.peek(u[0].1 + o); let over8 = r(0) >> 15 & 1; let brr = r(0x0c) & 0xffff; let fifo = r(0) >> 29 & 1;
    let div = if over8 == 1 { ((brr & 0xfff0) | (brr & 7) << 1) as f64 / 2. } else { brr as f64 };
    let baud = 170e6 / s.apb_divider() as f64 / div; let byte = 10. * 170e6 / baud; let depth = if fifo == 1 { 8usize } else { 1 };
    let mut q: std::collections::VecDeque<f64> = Default::default(); let (mut free, mut lost) = (0f64, 0usize); let mut kept = vec![];
    for &(t, _, v) in u.iter() {
        let t = t as f64; while q.front().is_some_and(|&x| x <= t) { q.pop_front(); }
        if q.len() >= depth { lost += 1; continue; }
        let go = free.max(t); q.push_back(go); free = go + byte; kept.push(v);
    }
    std::fs::write(out, &kept)?; Ok(format!("{{\"bytes\":{},\"lost\":{lost},\"baud\":{baud:.0}}}", u.len()))
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().collect();
    let b = match a[2].as_str() { "c1" => Board::C1, "n1" => Board::N1, "x1" => Board::X1, _ => return Err("board".into()) };
    let mut m = Machine::new(&std::fs::read(&a[1])?, b)?;
    m.run_isrs(100, 50_000_000)?; m.attach_motor()?;
    m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // 30 C, as ../../../emulator does
    println!("ready"); std::io::stdout().flush()?;
    for line in std::io::stdin().lock().lines() {
        let line = line?; let w: Vec<&str> = line.split_whitespace().collect();
        let r: Res<String> = match w.first().copied() {
            Some("say") => m.command(&line[4..]).map_err(|e| e.into()),
            Some("stat") => (|| { m.run_isrs(300, 50_000_000_000)?; let s = m.telemetry("servo_stats")?; let g = |k: &str| s.get_path(k).and_then(moteus::reader::Value::as_f64).unwrap_or(f64::NAN);
                Ok(format!("{{\"mode\":{},\"fault\":{},\"bus_v\":{:.3}}}", g("mode"), g("fault"), g("bus_V"))) })(),
            Some("play") if w.len() == 4 => play(&mut m, w[1], w[2].parse()?, w[3]),
            _ => Err("unknown".into()) };
        match r { Ok(s) => println!("ok {}", s.trim().replace(['\r', '\n'], " ")), Err(e) => println!("err {}", e.to_string().replace(['\r', '\n'], " ")) }
        std::io::stdout().flush()?;
    }
    Ok(())
}
