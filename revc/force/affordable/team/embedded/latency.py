"""Force-sample latency and sensor-rate screen on the FROZEN bench (simulation).

latency L: force sample handed to the law L x 50 us late (rig latency).
force_period P: sensor CIC output every P x 50 us (law stays 4 kHz).
Usage: python3 -B -m revc.force.affordable.team.embedded.latency [n]
"""
import json, sys
from ..common import devices, cheap, reference, scorecard, retention, save_csv, OUT

DIR = OUT / "embedded"
VARIANTS = [("lat_0", dict()), ("lat_100us", dict(latency=2)), ("lat_250us", dict(latency=5)),
            ("lat_500us", dict(latency=10)), ("lat_1ms", dict(latency=20)), ("lat_2ms", dict(latency=40)),
            ("sensor_2kHz", dict(force_period=10)), ("sensor_1kHz", dict(force_period=20)),
            # encoder age (default 2 ticks = 100 us for gm28): a remote or shared position loop
            ("enc_200us", dict(read_delay=4)), ("enc_400us", dict(read_delay=8)),
            ("enc_800us", dict(read_delay=16)), ("enc_1600us", dict(read_delay=32)),
            ("enc_5kHz", dict(encoder_hz=5000.)), ("enc_2kHz", dict(encoder_hz=2000.))]


def main(n=8):
    cases = devices("development", n)
    ref, _ = scorecard(reference, cases)
    out, rows = {}, []
    for name, rig in VARIANTS:
        alt, r = scorecard(lambda c, rig=rig: cheap(c, "gm28").modify(rig=rig), cases)
        fam, mean = retention(ref, alt)
        out[name] = dict(mean_retention=mean, successes={k: v["alt_successes"] for k, v in fam.items()})
        print(name, json.dumps(out[name]), flush=True)
        rows += [dict(variant=name, **x) for x in r]
    save_csv(DIR / f"latency_n{n}.csv", rows)
    (DIR / f"latency_n{n}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
