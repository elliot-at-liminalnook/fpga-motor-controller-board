// ---------------------------------------------------------------------------
// Measurements added after an independent review. SPDX-License-Identifier: Apache-2.0
//
//   more ELF BOARD PWM_HZ MEASUREMENT [FEATURES]
//
// A program of its own, so that the numbers from `ext` do not have to be taken again.

const EVERY: u64 = 170_000; // 1 ms

/// One query a millisecond, each at a random moment within 50 us. The host never waits:
/// it sends the next query whether or not the last one was answered. The drive answers in
/// order, so the nth reply belongs to the nth query.
fn queries(b: &mut Bench, count: usize, extra: bool) -> Res<()> {
    // The same load as `margin`: field weakening and a trajectory at its limits.
    b.conf("servo.default_timeout_s", "nan")?;
    b.field_weakening_on()?;
    b.conf("servo.default_accel_limit", "40")?;
    b.conf("servo.default_velocity_limit", "100")?;
    b.conf("servo.default_jerk_limit", "20000")?;
    b.enter_position("d pos nan 0 nan")?;
    let period = u64::from(b.period_cycles());
    let base = position_frame(10000.0, 0.0, 0.0, 0.0, 0.0);
    let mut random = 9001u64;
    let mut phases = std::collections::BTreeSet::new();
    let mut sent = Vec::new();
    {
        let mut soc = b.m.soc.borrow_mut();
        soc.can_tx_log.clear();
        soc.can_tx.clear();
    }
    let (start, steps) = (b.m.cpu.cycle_count, b.m.control_steps);
    for k in 0..count as u64 {
        random = (random * 1_103_515_245 + 12_345) % (1 << 31);
        b.step_to(start + k * EVERY + (random >> 8) % 8500)?;
        let mut data = base.clone();
        if extra {
            // A new lease and the host's clock in every frame.
            data.extend(w32(0x180, &[((k as i32 & 0x3fff) + 1) << 16 | 20]));
            data.extend(w32(0x1d0, &[(k * 1000) as i32]));
        }
        phases.insert((b.m.cpu.cycle_count - start) % period * 20 / period);
        sent.push(b.m.cpu.cycle_count);
        b.send(can_frame(true, data));
    }
    b.step_to(start + (count as u64 + 5) * EVERY)?;
    let ran = (b.m.control_steps - steps) as f64 * period as f64 / (b.m.cpu.cycle_count - start) as f64;
    let log = b.m.soc.borrow().can_tx_log.clone();
    let reply: Vec<f64> = log.iter().zip(&sent).map(|(t, s)| *t as f64 - *s as f64).collect();
    if log.len() > sent.len() || reply.iter().any(|t| *t < 0.0) {
        return Err("a reply without a query".into());
    }
    let late = reply.iter().filter(|t| **t > EVERY as f64).count() + sent.len() - log.len();
    let s = b.servo()?;
    println!(
        "{{\"kind\":\"queries\",\"board\":\"{}\",\"period_cycles\":{period},\"lease_and_clock\":{extra},\
         \"queries\":{},\"replies\":{},\"late\":{late},\"phases_seen_of_20\":{},\"reply_us\":{},\
         \"rate_kept\":{},\"mode\":{},\"fault\":{}}}",
        b.board.name(), sent.len(), log.len(), phases.len(),
        stats(reply.iter().map(|t| t / 170.0).collect()), js(ran), num(&s, "mode"), num(&s, "fault")
    );
    Ok(())
}

/// A healthy encoder on a joint that a hard stop holds still, with the documented limits.
fn press(b: &mut Bench) -> Res<()> {
    b.conf("servo.default_timeout_s", "nan")?;
    b.conf("servo.pid_dq_hz", "400")?;
    b.m.soc.borrow_mut().motor().unwrap().friction_nm = 50.0;
    for (k, v) in LIMITS {
        b.conf(k, v)?;
    }
    for (stuck, counts) in [("3", 0.0), ("3", 0.2), ("3", 1.0), ("20", 0.0)] {
        b.conf("ext_supervisor.stuck_A", stuck)?;
        b.m.soc.borrow_mut().inject.encoder_noise = counts / 16384.0;
        for nm in [0.05f32, 0.07, 0.1, 0.2] {
            b.m.command("d stop")?;
            b.isrs(200)?;
            b.enter_position("d pos nan 0 nan")?;
            b.send(can_frame(false, torque_frame(0.0)));
            b.seconds(0.02)?;
            b.send(can_frame(false, torque_frame(nm)));
            b.seconds(0.05)?;
            let s = b.servo()?;
            println!(
                "{{\"kind\":\"press\",\"board\":\"{}\",\"stuck_A\":{stuck},\"encoder_noise_counts\":{counts},\
                 \"torque_Nm\":{nm},\"mode\":{},\"fault\":{}}}",
                b.board.name(), num(&s, "mode"), num(&s, "fault")
            );
        }
    }
    Ok(())
}

/// The encoder faults that need stuck_A, again with it set above contact current.
fn raised(elf: &str, board: Board, pwm: u32) -> Res<()> {
    let freeze = |m: &mut Machine| {
        let mut soc = m.soc.borrow_mut();
        let word = (soc.encoder_position().rem_euclid(1.0) * 65536.0) as u32 & 0xffff;
        soc.inject.encoder = EncoderFault::Frozen(word);
    };
    let confs = [LIMITS, &[("ext_supervisor.stuck_A", "20")]].concat();
    for (name, spin) in [("frozen, turning slowly", 0.2), ("frozen, turning", 2.0), ("frozen, turning at 10 rev/s", 10.0)] {
        Bench::inject_case(elf, board, pwm, "raised", name, spin, 0.0, &confs, 0.3, &freeze)?;
    }
    Ok(())
}

fn main() -> Res<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.len() < 4 {
        return Err("usage: more ELF BOARD PWM_HZ MEASUREMENT [FEATURES]".into());
    }
    let elf = args[0].as_str();
    let board = Board::from_name(&args[1]).ok_or("unknown board")?;
    let pwm: u32 = args[2].parse().map_err(|e| format!("{}: {e}", args[2]))?;
    if args[3] == "raised" {
        return raised(elf, board, pwm);
    }
    let mut b = Bench::new(elf, board, pwm)?;
    features_conf(&mut b, args.get(4).map_or("", String::as_str))?;
    match args[3].as_str() {
        "queries" => queries(&mut b, 500, false),
        "queries-extra" => queries(&mut b, 500, true),
        "press" => press(&mut b),
        // The reflex with the encoder check really on: its documented limits, then with
        // stuck_A above the current of the contact.
        "together" | "together-raised" => {
            for (k, v) in LIMITS {
                b.conf(k, v)?;
            }
            let stuck = if args[3] == "together" { "3" } else { "20" };
            b.conf("ext_supervisor.stuck_A", stuck)?;
            let done = b.reflex();
            let s = b.servo()?;
            println!(
                "{{\"kind\":\"together\",\"board\":\"{}\",\"stuck_A\":{stuck},\"finished\":{},\"mode\":{},\"fault\":{}}}",
                b.board.name(), done.is_ok(), num(&s, "mode"), num(&s, "fault")
            );
            Ok(())
        }
        other => Err(format!("unknown measurement {other}")),
    }
}
