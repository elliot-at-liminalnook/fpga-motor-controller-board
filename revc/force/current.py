"""Test whether current sampling or the PWM timer excites the clamped P spring."""
import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .. import dyno, m4drive
from ..baseline import tab, save
from ..held import digest, need, canonical
from . import GF, EVIDENCE, OUT
from .reference import score, rounded, rms
from .settling import Long, processor


@dataclass(frozen=True)
class Trial(Long):
    half_codes: float = 0.  # uniform, peak not standard deviation
    conversions: int = 7
    sample_shift: int = 1680
    adc_bias: float = 0.
    carrier: int = 3

    def arm(self):
        trial = m4drive.Run(self.motor, self.key, 0., 0., n=self.conversions, feed=2,
                            shift=self.sample_shift, steps=self.refinement, frames=self.frames,
                            origin=self.stage, noise=self.half_codes, bias=self.adc_bias, carrier=self.carrier)
        spec = trial.line().split(' ', 1)[1]
        line = "".join(f"{self.key} 2 {a} ok " + spec + self.task(a) for a in (0, 1))
        if not (self.half_codes or self.adc_bias) and (self.conversions, self.sample_shift, self.carrier) == (7,1680,3):
            need(line == super().arm(), "original input changed")
        return line


def grid():
    c = next(c for c in dyno.cases() if c.key == "P_small")
    for polarity in (0, 1):
        for k, x in enumerate((0., .05, .125, .25, .375, .5, .75, 1., 1.5)):
            yield Trial(**{**vars(c), "label": f"adc{polarity}_{k}", "loss": False, "frames": 6400},
                        polarity=polarity, half_codes=x)


def analyze(c, axis, trace):
    start = c.frames - 3200
    sign = 1 - 2*axis
    scale = GF*.035
    def column(key):
        return sign * np.array([r[key] for r in trace[start:]])
    need(all(r["active"] and not r["fault"] and r["task_stop"] == -1 for r in trace[40:]),
         "fixture stopped " + c.key)
    dc = c.weight*c.rating/scale
    ap = c.amplitude*c.rating/scale
    load = column("load_Nm")/scale
    obs = column("signal_Nm")/scale
    ideal = np.full_like(load, dc)
    if c.polarity:
        ideal += ap*np.sin((np.arange(start, c.frames) + .5 - 1200)*2*np.pi*c.hz/20000)
    need(c.hz == 50 and c.polarity in (0, 1) and ap > 0, "tone selection")
    r = score(load, start, dc, ap)
    iq = column("q_A")
    adc = column("sensed_A")
    current_diff = iq - adc
    spec = np.fft.rfft(load-load.mean())
    spec[len(load)//400] = 0
    j = np.argmax(np.abs(spec))
    need(0 < j < len(spec)-1, "empty spectrum")
    return rounded(dict(case=c.key, axis=axis, target_gf=dc, sine_gf=c.polarity*ap,
        samples=c.conversions, shift=c.sample_shift, carrier=c.carrier, half_codes=c.half_codes,
        noise_rms_mA=c.half_codes*8e3/1638.4/np.sqrt(3.), bias_u_codes=c.adc_bias,
        rms_gf=rms(load-ideal), avg_error_gf=r["bias"], peak_error_gf=max(abs(load - ideal)),
        gain=r["gain"] if c.polarity else "", phase_deg=r["phase"] if c.polarity else "",
        rms_residual_gf=r["other"], largest_other_Hz=20000.*j/len(load),
        largest_other_peak_gf=2*abs(spec[j])/len(load),
        sensor_rms_gf=rms(obs-load), iq_mismatch_mA=rms(current_diff)*1000,
        iq_bias_mA=np.mean(current_diff)*1000, input_peak_A=max(abs(column("wire_A"))),
        worst_instruction_count=int(max(r["service"]+r["instructions"] for r in trace))))


def evaluate(batch, raw):
    return [analyze(c, a, stream) for c, a, stream in dyno.trace(batch, raw, True)]


def run(record=False):
    batch = list(grid())
    raw, info = processor(batch)
    rows = evaluate(batch, raw)
    meta = {"method": digest(Path(__file__)), "code": info}
    path = OUT / 'arm-adcs.txt'
    path.write_text(raw)
    meta["raw"] = digest(path)
    save(EVIDENCE / 'current.csv', tab(rows), record)
    save(EVIDENCE / 'current.json', canonical(meta), record)
    for row in rows[::2]:
        print(*(row[k] for k in ("case", "half_codes", "rms_gf", "largest_other_Hz",
                                 "rms_residual_gf", "iq_mismatch_mA")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
