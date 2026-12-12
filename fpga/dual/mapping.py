"""Shared Yosys passes for the area estimate and the pin-constrained build."""
from pathlib import Path


def comparators(top):
    # Map both register and constant comparisons to LUTs to reduce carry chains.
    # Test the signed and unsigned replacements in tests/test_const_order.py.
    table = Path(__file__).resolve().with_name('cmp.v')
    return (f'hierarchy -top {top}\nproc\ntribuf -logic\nopt -full\nwreduce\n'
            f'techmap -map "{table}"\nopt -full\n')


def lut4(abc):
    # ABC's area-oriented mapping, four flow and four exact-area passes.
    # Keep this after FF mapping. The input networks are combinational.
    return (f'opt -full\nabc -exe {abc} -lut 4 -script '
            '+strash;ifraig;scorr;dc2;dretime;strash;dch,-f;if,-a,-K,4,-F,4,-A,4;mfs2;lutpack\n')


def startup_buffers(top):
    """Check the post-ABC enable cone before attempting placement.

    An early opt -full before tribuf converted Z to don't-care, silently
    changing all five ports into push-pull outputs. RTL tests missed it.
    """
    expected = {bit for name in ("adc_cs_n", "cs_drv_n", "can_tx")
                for bit in top["ports"][name]["bits"]}
    cells = top["cells"].values()
    outputs = [c["connections"] for c in cells if c["type"] == "TBUF"]
    if len(expected) != 5 or len(outputs) != 5 or {o["O"][0] for o in outputs} != expected:
        return False
    ready = top["netnames"]["ok36"]["bits"][1]
    if not isinstance(ready, int):
        return False
    inverted = {c["connections"]["F"][0] for c in cells
                if c["type"] == "LUT1" and c["parameters"]["INIT"] == "01"
                and c["connections"]["I0"] == [ready]}
    return all(o["OEN"][0] in inverted for o in outputs)
