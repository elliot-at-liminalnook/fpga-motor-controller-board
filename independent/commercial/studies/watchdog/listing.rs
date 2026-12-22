// ---------------------------------------------------------------------------
// Every settings list read to its end. SPDX-License-Identifier: Apache-2.0
//
//   wd ELF BOARD PWM_HZ PROGRESS_ADDRESS listing COMMAND_US LINES [hard]
//
// Copied on 2026-12-22 from ../image/image.rs, whose review found that reading only the first 3 kB hides a false stop.
// A file of its own because ../image/prepare.py takes wd.rs and has its own copy of this function.

impl Bench {
    /// Lists read to their very end while the motor holds. `lines` are separated by ';'. "@conf" and "@tel" stand for the
    /// layout and the values of every settings group and every telemetry group. A command goes out every `command_us`, 0 for none.
    /// `hard`: not holding but in the most demanding mode, as in `asked`.
    fn listing(&mut self, progress: u32, command_us: f64, lines: &str, hard: bool) -> Res<()> {
        use zmu_cortex_m::bus::Bus;
        let mut todo: Vec<String> = Vec::new();
        for l in lines.split(';') {
            let Some(kind) = l.strip_prefix('@') else { todo.push(l.into()); continue };
            let names = self.m.command(&format!("{kind} list"))?;
            for n in names.lines().map(str::trim).filter(|n| !n.is_empty() && *n != "OK") {
                todo.push(format!("{kind} schema {n}"));
                todo.push(format!("{kind} {} {n}", if kind == "conf" { "data" } else { "get" }));
            }
        }
        self.conf("servo.default_timeout_s", "nan")?;
        if hard {
            self.field_weakening_on()?;
            self.conf("servo.default_accel_limit", "40")?;
            self.conf("servo.default_velocity_limit", "100")?;
            self.conf("servo.default_jerk_limit", "20000")?;
        }
        self.enter_position("d pos nan 0 nan")?;
        let frame = if hard { position_frame(10000.0, 0.0, 0.0, 0.0, 0.0) } else { position_frame(f32::NAN, 0.0, 0.0, 1.0, 1.0) };
        let every = (command_us * 170.0) as u64;
        let begin = self.m.cpu.cycle_count;
        let (mut next, mut bytes, mut unfinished) = (begin, 0, 0);
        let (mut seen, mut since) = (0, begin);
        let (mut worst, mut at_line, mut first_stop) = (0u64, String::new(), None);
        let poll = can_frame(true, vec![0x42, 1, 48]);
        self.m.soc.borrow_mut().can_tx.clear();
        for l in &todo {
            self.m.send_line(l)?;
            let mut tail: Vec<u8> = Vec::new();
            let mut empty = 0;
            let whole = l.ends_with("enumerate") || l.ends_with("list");
            let limit = self.m.cpu.cycle_count + 3 * HZ as u64;
            loop {
                self.send(poll.clone());
                loop {
                    if every > 0 && self.m.cpu.cycle_count >= next {
                        next += every;
                        self.send(can_frame(false, frame.clone()));
                    }
                    self.m.step()?;
                    if progress > 0 {
                        let count = self.m.cpu.read32(progress).map_err(|e| e.to_string())?;
                        if count != seen { seen = count; since = self.m.cpu.cycle_count; }
                        let gap = self.m.cpu.cycle_count - since;
                        if gap > worst { worst = gap; at_line = l.clone(); }
                    }
                    if !self.m.soc.borrow().can_tx.is_empty() { break; }
                    if self.m.cpu.cycle_count > limit { break; }
                }
                let got: Vec<u8> = std::mem::take(&mut self.m.soc.borrow_mut().can_tx).iter()
                    .filter(|f| f.data.len() >= 3 && f.data[0] == 0x41 && f.data[1] == 1)
                    .flat_map(|f| f.data[3..(3 + f.data[2] as usize).min(f.data.len())].to_vec()).collect();
                bytes += got.len();
                empty = if got.is_empty() { empty + 1 } else { 0 };
                tail.extend(got);
                if tail.len() > 64 { tail.drain(..tail.len() - 64); }
                if whole && tail.ends_with(b"OK\r\n") || !whole && empty > 20 { break; }
                if self.m.cpu.cycle_count > limit { unfinished += 1; break; }
            }
            if first_stop.is_none() && self.m.soc.borrow().wd.gate_log.iter().any(|g| !g.1) { first_stop = Some(l.clone()); }
        }
        let took = (self.m.cpu.cycle_count - begin) as f64 / HZ;
        self.seconds(0.003)?;
        let (mode, fault) = self.status()?;
        println!(
            "{{\"kind\":\"listing\",\"board\":\"{}\",\"lines\":\"{lines}\",\"asked\":{},\"command_us\":{command_us},\"hard\":{hard},\"period_cycles\":{},\"bytes\":{bytes},\"seconds\":{},\"unfinished\":{unfinished},\
             \"longest_main_gap_ms\":{},\"during\":\"{at_line}\",\"mode\":{mode},\"fault\":{fault},\"resets\":{},\"outputs_low_during\":{}}}",
            self.board.name(), todo.len(), self.period_cycles(), js(took), if progress > 0 { js(worst as f64 / HZ * 1e3) } else { "null".into() }, self.m.resets.len(),
            first_stop.map_or("null".into(), |l| format!("\"{l}\""))
        );
        Ok(())
    }
}
