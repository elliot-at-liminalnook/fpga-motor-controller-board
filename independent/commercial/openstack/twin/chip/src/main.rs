// One moteus image on the maker's processor model as a drive in simulated time. SPDX-License-Identifier: Apache-2.0
// Grown from fwnode in ../../SPEC.md. Arguments: image, board, then "name value" drive settings.
// stdin, one line each:  "run <until_us> <load_nm> [us:id:data ...]"  "enc ok|freeze|slip <rotor turns>"
// stdout: "ready <pole pairs> <ohm> <henry> <rpm/V>", then per run "<us> <rev> <rev/s> <nm> [us:id:data ...]". id and data in hex.
use moteus_emulator::{motor::Motor, soc::{Board, CanFrame, EncoderFault}, Machine};
use std::io::{BufRead, Write};
fn hex(s: &str) -> Vec<u8> { (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect() }
fn main() -> Result<(), String> {
    let a: Vec<String> = std::env::args().collect();
    let mut m = Machine::new(&std::fs::read(&a[1]).unwrap(), Board::from_name(&a[2]).unwrap())?;
    m.run_isrs(100, 50_000_000)?;
    m.attach_motor()?;
    m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // switch sensor at 30 C, see emulator/README.md section 9
    let p = Motor::params();
    let own = [format!("motor.poles {}", 2 * p.pole_pairs), format!("motor.resistance_ohm {}", p.resistance_ohm),
        format!("motor.inductance_d_H {}", p.inductance_h), format!("motor.inductance_q_H {}", p.inductance_h),
        format!("motor.Kv {}", p.kv), "servopos.position_min nan".into(), "servopos.position_max nan".into()];
    for c in own.iter().chain(&a[3..]) { m.command(&format!("conf set {c}"))?; }
    { let mut s = m.soc.borrow_mut(); s.can_tx.clear(); s.can_tx_log.clear(); }
    let t0 = m.cpu.cycle_count;
    println!("ready {} {} {} {}", p.pole_pairs, p.resistance_ohm, p.inductance_h, p.kv);
    for l in std::io::stdin().lock().lines() {
        let l = l.unwrap();
        let w: Vec<&str> = l.split(' ').collect();
        if w[0] == "enc" {
            let mut s = m.soc.borrow_mut();
            let word = |x: f64| (x.rem_euclid(1.0) * 65536.0) as u32 & 0xffff;
            s.inject.encoder = match w[1] {
                "freeze" => EncoderFault::Frozen(word(s.encoder_position())),
                "slip" => EncoderFault::Offset(w[2].parse().unwrap()),
                _ => EncoderFault::Healthy,
            };
            continue;
        }
        let at = |x: &str| t0 + (x.parse::<f64>().unwrap() * 170.) as u64;
        let until = at(w[1]);
        m.soc.borrow_mut().motor().unwrap().load_nm = w[2].parse().unwrap();
        for f in &w[3..] {
            let v: Vec<&str> = f.split(':').collect();
            let due = at(v[0]);
            while m.cpu.cycle_count < due { m.step()?; }
            let id = u32::from_str_radix(v[1], 16).unwrap();
            m.soc.borrow_mut().can_send(CanFrame { id, extended: id > 0x7ff, data: hex(v[2]) });
        }
        while m.cpu.cycle_count < until { m.step()?; }
        let mut s = m.soc.borrow_mut();
        let st = s.motor().unwrap().state();
        let mut r = format!("{:.1} {} {} {}", (m.cpu.cycle_count - t0) as f64 / 170., st.position_rev, st.velocity_rev_s, st.torque_nm);
        for (f, t) in s.can_tx.iter().zip(&s.can_tx_log) {
            r += &format!(" {:.1}:{:x}:", (*t - t0) as f64 / 170., f.id);
            for b in &f.data { r += &format!("{b:02x}"); }
        }
        s.can_tx.clear();
        s.can_tx_log.clear();
        println!("{r}");
        std::io::stdout().flush().unwrap();
    }
    Ok(())
}
