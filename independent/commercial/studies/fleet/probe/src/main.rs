//! What stock moteus firmware does with fleet-style traffic. Vendor code executed in the
//! vendor's emulator. usage: fleet_probe ELF BOARD   -> JSON lines
use moteus_emulator::machine::Machine;
use moteus_emulator::motor::Motor;
use moteus_emulator::soc::{Board, CanFrame};
type Res<T> = Result<T, Box<dyn std::error::Error>>;

fn frame(id: u32, mut data: Vec<u8>) -> CanFrame {
    let n = [1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64].into_iter().find(|&l| l >= data.len()).unwrap();
    data.resize(n, 0x50);
    CanFrame { id, extended: id > 0x7ff, data }
}
fn f32s(d: &mut Vec<u8>, v: &[f32]) { for x in v { d.extend(x.to_le_bytes()) } }
/// position, velocity, feedforward torque, kp scale, kd scale at 0x020
fn command(mode: bool, vel: f32, ff: f32, gain: f32) -> Vec<u8> {
    let mut d = if mode { vec![0x01, 0x00, 10] } else { vec![] };
    d.extend([0x0c, 5, 0x20]);
    f32s(&mut d, &[f32::NAN, vel, ff, gain, gain]);
    d
}
/// mode, position, velocity, torque as float; voltage, temperature, fault as int8
const QUERY: [u8; 5] = [0x1c, 0x04, 0x00, 0x13, 0x0d];
fn quant(mut v: Vec<f64>) -> String {
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    if v.is_empty() { return "null".into() }
    let at = |q: f64| v[((v.len() - 1) as f64 * q).round() as usize];
    format!("{{\"n\":{},\"min\":{:.2},\"p50\":{:.2},\"p90\":{:.2},\"p99\":{:.2},\"max\":{:.2}}}", v.len(), at(0.), at(0.5), at(0.9), at(0.99), at(1.))
}
const US: f64 = 170.0;

struct B { m: Machine }
impl B {
    fn run(&mut self, cycles: u64) -> Res<()> {
        let end = self.m.cpu.cycle_count + cycles;
        while self.m.cpu.cycle_count < end { self.m.step()?; }
        Ok(())
    }
    fn send(&mut self, f: CanFrame) { self.m.soc.borrow_mut().can_send(f) }
    fn clear(&mut self) { let mut s = self.m.soc.borrow_mut(); s.can_tx.clear(); s.can_tx_log.clear(); }
    fn reply(&self) -> Option<(u64, u32, Vec<u8>)> {
        let s = self.m.soc.borrow();
        let f = s.can_tx.first()?;
        Some((*s.can_tx_log.first()?, f.id, f.data.clone()))
    }
    /// (torque register, mode register) read back through the ordinary protocol
    fn torque(&mut self) -> Res<(f32, f32)> {
        self.clear();
        self.send(frame(0x8001, QUERY.to_vec()));
        self.run(340_000)?;
        let r = self.reply().ok_or("no reply")?.2;
        let g = |i: usize| f32::from_le_bytes(r[3 + 4 * i..7 + 4 * i].try_into().unwrap());
        Ok((g(3), g(0)))
    }
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().collect();
    let board = match a[2].as_str() { "c1" => Board::C1, "n1" => Board::N1, "x1" => Board::X1, _ => return Err("board".into()) };
    let mut m = Machine::new(&std::fs::read(&a[1])?, board)?;
    m.run_isrs(100, 50_000_000)?;
    m.attach_motor()?;
    m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // 30 C, as ../../../emulator does
    let p = Motor::params();
    for c in [format!("motor.poles {}", 2 * p.pole_pairs), format!("motor.resistance_ohm {}", p.resistance_ohm),
        format!("motor.inductance_d_H {}", p.inductance_h), format!("motor.inductance_q_H {}", p.inductance_h),
        format!("motor.Kv {}", p.kv), "servopos.position_min nan".into(), "servopos.position_max nan".into(),
        "servo.default_timeout_s nan".into()] {
        m.command(&format!("conf set {c}"))?;
    }
    let mut b = B { m };
    b.send(frame(1, command(true, 0., 0., 1.)));
    b.run(3_400_000)?;

    // Gains are zero so the torque register shows the feedforward alone, 5 ms after the frame.
    // 1. Staged command without a mode write, then one broadcast "mode = position".
    let zero = b.torque()?;
    b.send(frame(1, command(false, 0., 0.2, 0.)));
    b.run(170_000)?;
    b.send(frame(0x7f, vec![0x01, 0x00, 10]));
    b.run(850_000)?;
    let staged = b.torque()?;
    b.send(frame(1, command(true, 0., 0.2, 0.)));
    b.run(850_000)?;
    let normal = b.torque()?;
    println!("{{\"kind\":\"staged_commit\",\"board\":\"{}\",\"asked_nm\":0.2,\"before_nm\":{:.4},\"after_broadcast_commit_nm\":{:.4},\"after_ordinary_frame_nm\":{:.4},\"mode\":{}}}", a[2], zero.0, staged.0, normal.0, staged.1);

    // 2. A broadcast command reaches the drive too (same numbers for every axis).
    b.send(frame(0x7f, command(true, 0., -0.1, 0.)));
    b.run(850_000)?;
    println!("{{\"kind\":\"broadcast_command\",\"board\":\"{}\",\"asked_nm\":-0.1,\"got_nm\":{:.4}}}", a[2], b.torque()?.0);

    // 3. At steady speed: command with no reply, then one broadcast query. The position in the
    //    reply dates the snapshot, because position = speed * time.
    const REV_S: f32 = 20.0;
    b.send(frame(1, command(true, REV_S, 0., 1.)));
    b.run(85_000_000)?;
    let mut rng = 12345u64;
    for (name, gap_us) in [("query_alone", 0u64), ("command_60us_before", 60), ("command_200us_before", 200)] {
        let (mut lat, mut pts, mut lost, mut id) = (vec![], vec![], 0, 0);
        for _ in 0..300 {
            rng = (rng * 1_103_515_245 + 12_345) % (1 << 31);
            b.run(170_000 + (rng >> 8) % 170_000)?;
            b.clear();
            if gap_us > 0 { b.send(frame(1, command(true, REV_S, 0., 1.))); b.run(gap_us * 170)?; }
            let sent = b.m.cpu.cycle_count;
            b.send(frame(0x807f, QUERY.to_vec()));
            b.run(200_000)?;
            match b.reply() {
                Some((t, i, d)) => { lat.push((t - sent) as f64 / US); id = i;
                    pts.push((sent as f64 / 170e6, f32::from_le_bytes(d[7..11].try_into().unwrap()) as f64)); }
                None => lost += 1,
            }
        }
        // least squares line; residual / speed = when the snapshot was taken, relative to the mean
        let n = pts.len() as f64;
        let (mt, mp) = (pts.iter().map(|q| q.0).sum::<f64>() / n, pts.iter().map(|q| q.1).sum::<f64>() / n);
        let v = pts.iter().map(|q| (q.0 - mt) * (q.1 - mp)).sum::<f64>() / pts.iter().map(|q| (q.0 - mt).powi(2)).sum::<f64>();
        let res: Vec<f64> = pts.iter().map(|q| (q.1 - mp - v * (q.0 - mt)) / v * 1e6).collect();
        println!("{{\"kind\":\"broadcast_query\",\"board\":\"{}\",\"case\":\"{name}\",\"reply_id\":{id},\"unanswered\":{lost},\"rev_s\":{v:.4},\"query_to_reply_us\":{},\"snapshot_time_about_mean_us\":{}}}", a[2], quant(lat), quant(res));
    }
    Ok(())
}
