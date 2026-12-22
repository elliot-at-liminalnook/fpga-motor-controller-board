"""Choose drive settings on development seeds. Prints a table; nothing is reported from here."""
import itertools, sys
from studies.smoothfinger import pinned as p
SEEDS = (1, 2)
def avg(**kw):
    r = [p.drive(seed=s, **kw) for s in SEEDS]; return [round(sum(x[k] for x in r)/len(r), 3) for k in ("rms_gf", "ripple_gf", "peak_gf", "phase_deg")]
if __name__ == "__main__":
    for noise in (.6, 1.65, 4.7):
        for gain, bw in itertools.product((20, 40), (25, 50, 100, 200, 400)):
            try: print(noise, gain, bw, avg(noise=noise, bw=bw, opts={"csa_gain": gain}), flush=True)
            except Exception as e: print(noise, gain, bw, e)
