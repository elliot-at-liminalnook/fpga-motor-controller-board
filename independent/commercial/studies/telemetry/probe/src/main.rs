//! How fast stock moteus firmware can report on itself. VENDOR CODE EXECUTED in the vendor's emulator.
//! usage: telemetry_probe ELF BOARD poll|stream|uart   -> JSON lines
use moteus_emulator::machine::Machine;
use moteus_emulator::motor::Motor;
use moteus_emulator::soc::{Board, CanFrame};
type Res<T> = Result<T, Box<dyn std::error::Error>>;
const US: f64 = 170.0;

fn frame(id: u32, mut data: Vec<u8>) -> CanFrame {
    let n = [1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64].into_iter().find(|&l| l >= data.len()).unwrap();
    data.resize(n, 0x50);
    CanFrame { id, extended: id > 0x7ff, data }
}
fn quant(mut v: Vec<f64>) -> String {
    v.sort_by(f64::total_cmp);
    if v.is_empty() { return "null".into() }
    let at = |q: f64| v[((v.len() - 1) as f64 * q).round() as usize];
    format!("{{\"n\":{},\"min\":{:.2},\"p50\":{:.2},\"p90\":{:.2},\"p99\":{:.2},\"max\":{:.2}}}", v.len(), at(0.), at(0.5), at(0.9), at(0.99), at(1.))
}
/// (name, request). `rich`: mode i8; position, velocity, torque, q and d current f32; voltage, temperature,
/// fault i16; duty a b c i16; d and q volts f32; millisecond counter i16. `record`: the closest to a 16 byte
/// record: position f32; velocity, torque, q, d current i16; voltage, temperature, fault i8. `default` is the
/// maker's library default: mode..torque, voltage..fault.
fn queries() -> Vec<(&'static str, Vec<u8>)> {
    vec![("default", vec![0x11, 0x00, 0x1f, 0x01, 0x13, 0x0d]),
         ("record", vec![0x1d, 0x01, 0x14, 0x04, 0x02, 0x13, 0x0d]),
         ("rich", vec![0x11, 0x00, 0x1c, 0x05, 0x01, 0x17, 0x0d, 0x17, 0x10, 0x1e, 0x1a, 0x15, 0x70])]
}
struct B { m: Machine, name: String }
impl B {
    fn new(elf: &str, board: &str) -> Res<B> {
        let b = match board { "c1" => Board::C1, "n1" => Board::N1, "x1" => Board::X1, _ => return Err("board".into()) };
        let mut m = Machine::new(&std::fs::read(elf)?, b)?;
        m.run_isrs(100, 50_000_000)?;
        m.attach_motor()?;
        m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // 30 C, as ../../../emulator does
        let p = Motor::params();
        for c in [format!("motor.poles {}", 2 * p.pole_pairs), format!("motor.resistance_ohm {}", p.resistance_ohm),
            format!("motor.inductance_d_H {}", p.inductance_h), format!("motor.inductance_q_H {}", p.inductance_h),
            format!("motor.Kv {}", p.kv), "servopos.position_min nan".into(), "servopos.position_max nan".into(), "servo.default_timeout_s nan".into()] {
            m.command(&format!("conf set {c}"))?;
        }
        Ok(B { m, name: board.into() })
    }
    fn spin(&mut self) -> Res<()> { self.m.command("d pos nan 5 1")?; self.m.run_isrs(6000, 50_000_000_000)?; Ok(()) }
    fn now(&self) -> u64 { self.m.cpu.cycle_count }
    fn until(&mut self, t: u64) -> Res<()> { while self.now() < t { self.m.step()?; } Ok(()) }
    fn clear(&mut self) { let mut s = self.m.soc.borrow_mut(); s.can_tx.clear(); s.can_tx_log.clear(); s.can_rx_log.clear(); }
}

/// Queries arriving on a fixed clock, whatever the drive does.
fn poll(b: &mut B) -> Res<()> {
    b.spin()?;
    for (name, q) in queries() {
        for hz in [1000u64, 2000, 3000, 4000, 5000, 6000, 8000, 10000, 12000] {
            let n = 400usize; let gap = 170_000_000 / hz;
            while b.m.soc.borrow().can_rx_depth() > 0 { b.m.step()?; }           // finish the previous test's backlog
            let t = b.now() + 3_400_000; b.until(t)?; b.clear();
            let isr0 = b.m.isr_samples.len(); let start = b.now(); let mut sent = vec![]; let mut deepest = 0;
            for k in 0..n {
                b.until(start + k as u64 * gap)?;
                b.m.soc.borrow_mut().can_send(frame(0x8001, q.clone()));
                sent.push(b.now());
                let d = b.m.soc.borrow().can_rx_depth(); deepest = deepest.max(d);
            }
            let in_time = b.m.soc.borrow().can_tx.len();
            let isrs = b.m.isr_samples.len() - isr0;
            b.until(start + n as u64 * gap + 3_400_000)?;
            let s = b.m.soc.borrow();
            let lat: Vec<f64> = s.can_tx_log.iter().zip(&sent).map(|(a, c)| (*a as f64 - *c as f64) / US).collect();
            let same = s.can_tx.windows(2).filter(|w| w[0].data == w[1].data).count();
            println!("{{\"kind\":\"poll\",\"board\":\"{}\",\"query\":\"{name}\",\"hz\":{hz},\"request_B\":{},\"reply_B\":{},\"sent\":{n},\"answered\":{},\"answered_by_last_query\":{in_time},\"identical_neighbours\":{same},\"deepest_unread\":{deepest},\"control_steps_per_s\":{:.0},\"query_to_reply_us\":{}}}",
                b.name, q.len(), s.can_tx.first().map_or(0, |f| f.data.len()), s.can_tx.len(), isrs as f64 / ((n - 1) as f64 * gap as f64 / 170e6), quant(lat));
        }
    }
    Ok(())
}

/// The diagnostic stream (what tview plots), drained with 64 byte frames as fast as `poll_us` allows.
fn stream(b: &mut B) -> Res<()> {
    b.m.schema("servo_stats")?;
    b.spin()?;
    for (rate_ms, poll_us) in [(1u32, 250u64), (5, 250), (10, 250), (10, 1000), (20, 1000), (50, 1000)] {
        b.m.send_line(&format!("tel rate servo_stats {rate_ms}"))?;
        b.m.run_isrs(200, 50_000_000_000)?;
        b.clear();
        let (start, dur) = (b.now(), 170_000_000u64); let mut bytes: Vec<u8> = vec![]; let mut polls = 0; let mut t = start;
        while b.now() < start + dur {
            t += poll_us * 170; b.until(t)?;
            b.m.soc.borrow_mut().can_send(frame(0x8001, vec![0x42, 1, 59])); polls += 1;
            let f: Vec<CanFrame> = std::mem::take(&mut b.m.soc.borrow_mut().can_tx);
            for x in f { if x.data.len() > 3 && x.data[0] == 0x41 { let e = (3 + x.data[2] as usize).min(x.data.len()); bytes.extend(&x.data[3..e]); } }
        }
        let head = b"emit servo_stats\r\n"; let at: Vec<usize> = bytes.windows(head.len()).enumerate().filter(|(_, w)| w == head).map(|(i, _)| i).collect();
        let len = if at.len() > 1 { at[1] - at[0] } else { 0 };
        println!("{{\"kind\":\"stream\",\"board\":\"{}\",\"asked_ms\":{rate_ms},\"poll_us\":{poll_us},\"polls\":{polls},\"seconds\":1,\"records\":{},\"bytes_per_record\":{len},\"payload_bytes\":{}}}", b.name, at.len(), bytes.len());
        b.m.stop_telemetry()?;
    }
    // One record on request, repeated as fast as it completes.
    let start = b.now(); let mut n = 0;
    while b.now() < start + 34_000_000 { b.m.telemetry("servo_stats")?; n += 1; }
    println!("{{\"kind\":\"get\",\"board\":\"{}\",\"per_s\":{:.1}}}", b.name, n as f64 / ((b.now() - start) as f64 / 170e6));
    Ok(())
}

/// The debug serial output, one record per control step. The first two setups are on the connector the maker assigns to serial.
fn uart(b: &mut B, port: &str) -> Res<()> {
    b.spin()?;
    let isr = |b: &B, n: usize| -> f64 { let s = &b.m.isr_samples; let mut v: Vec<f64> = s[s.len() - n..].iter().map(|x| x.cycles as f64).collect(); v.sort_by(f64::total_cmp); v[v.len() / 2] };
    for baud in [921_600u32, 3_000_000, 6_000_000] {
        for (what, mask) in [("nothing", 0u32), ("q_A", 1 << 3), ("d_A q_A velocity", 0b1110), ("cur1 cur2 cur3", 7 << 7), ("raw encoder q_A q_V", 1 << 11 | 1 << 3 | 1 << 16), ("six fields asked", 0b1110 | 7 << 7)] {
            b.m.command("d stop")?; b.m.run_isrs(600, 50_000_000_000)?;    // changing settings while running is fault 41
            b.m.command(&format!("conf set {port}.uart.mode 3"))?;
            b.m.command(&format!("conf set {port}.uart.baud_rate {baud}"))?;
            b.m.command(&format!("conf set servo.emit_debug {mask}"))?;
            b.m.command("d stop")?; b.m.run_isrs(600, 50_000_000_000)?; b.spin()?;    // a changed port can leave the drive stopped
            let st = b.m.telemetry("servo_stats")?; let g = |k: &str| st.get_path(k).and_then(moteus::reader::Value::as_f64).unwrap_or(f64::NAN);
            let (mode, fault, vel, qa) = (g("mode"), g("fault"), g("velocity"), g("q_A"));
            b.m.soc.borrow_mut().uart_tx.clear();
            let n = 1000; b.m.run_isrs(n, 50_000_000_000)?;
            let cyc = isr(b, 900);
            let s = b.m.soc.borrow(); let u = &s.uart_tx;
            if u.is_empty() { println!("{{\"kind\":\"uart\",\"board\":\"{}\",\"port\":\"{port}\",\"baud\":{baud},\"fields\":\"{what}\",\"mode\":{mode},\"fault\":{fault},\"bytes\":0,\"step_cycles\":{cyc}}}", b.name); continue; }
            let base_addr = u[0].1; let r = |o: u32| s.peek(base_addr + o);
            // 8 byte transmit queue plus the shift register: anything written when full is gone.
            let over8 = r(0) >> 15 & 1; let brr = r(0x0c) & 0xffff; let fifo = r(0) >> 29 & 1;
            let div = if over8 == 1 { ((brr & 0xfff0) | (brr & 7) << 1) as f64 / 2. } else { brr as f64 };
            let apb = 170e6 / s.apb_divider() as f64; let real = apb / div; let byte = 10. * 170e6 / real;
            let depth = if fifo == 1 { 8usize } else { 1 };
            let mut q: std::collections::VecDeque<f64> = Default::default(); let (mut free, mut lost) = (0f64, 0usize); let mut kept = vec![];
            for &(t, _, v) in u.iter() {
                let t = t as f64;
                while q.front().is_some_and(|&x| x <= t) { q.pop_front(); }        // these have left the queue for the wire
                if q.len() >= depth { lost += 1; continue; }
                let go = free.max(t); q.push_back(go); free = go + byte; kept.push(v);
            }
            let per = u.len() as f64 / n as f64;
            // records an offline reader recovers by the sync byte spacing (as the maker's plot_highrate.py does)
            let size = per.round() as usize; let good = |d: &[u8]| (0..size).map(|o| d[o..].chunks(size).filter(|c| c.len() == size && c[0] == 0x5a).count()).max().unwrap_or(0);
            println!("{{\"kind\":\"uart\",\"board\":\"{}\",\"port\":\"{port}\",\"baud\":{baud},\"real_baud\":{real:.0},\"fifo\":{fifo},\"fields\":\"{what}\",\"mode\":{mode},\"fault\":{fault},\"rev_s\":{vel:.3},\"q_A\":{qa:.3},\"bytes_per_step\":{per:.3},\"control_steps\":{n},\"bytes\":{},\"lost_bytes\":{lost},\"records_found\":{},\"first\":{:?},\"step_cycles\":{cyc}}}",
                b.name, u.len(), good(&kept), u.iter().take(8).map(|x| x.2).collect::<Vec<_>>());
        }
    }
    Ok(())
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().collect();
    let mut b = B::new(&a[1], &a[2])?;
    match a[3].as_str() { "poll" => poll(&mut b), "stream" => stream(&mut b), "uart" => uart(&mut b, if a[2] == "c1" { "aux2" } else { "aux1" }), _ => Err("mode".into()) }
}
