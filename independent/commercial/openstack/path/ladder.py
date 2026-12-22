"""Which stage may start next, what it costs and what it needs. SPDX-License-Identifier: MIT
  python3 -m independent.commercial.openstack.path.ladder [state.json]

state.json: {"passed": [{"stage", "gate", "kind": "simulation" | "measurement" | "review", "file", "sha256", "date_utc"}],
             "owner": [{"stage", "words", "date_utc"}]}
It never grants permission by itself: a stage that spends money or powers anything also needs the owner's own words."""
import hashlib, json, sys, tomllib
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]


class Refused(Exception): "Not allowed yet."


def read(p=HERE / "ladder.toml"):
    d = tomllib.loads(Path(p).read_text()); s = {x["id"]: x for x in d["stage"]}; seen = set()
    for x in d["stage"]:
        if not set(x["needs"]) <= seen: raise ValueError(f"{x['id']}: needs a stage that comes later or does not exist")
        if any(not a <= b <= c for a, b, c in (x["usd"], x["hours"])): raise ValueError(f"{x['id']}: price or hours out of order")
        seen.add(x["id"])
    return s


def problem(e, gate, root=TOP):
    """Why this entry does not pass this gate, or None. A real-hardware gate takes a measurement and nothing else."""
    if gate.endswith("*") and e["kind"] != "measurement": return f"needs a measurement, got a {e['kind']}"
    if gate == "owner-review" and e["kind"] != "review": return "needs the owner's review"
    if gate == "owner-review": return None if e.get("words") else "the owner's words are missing"
    p = Path(root) / e.get("file", ""); sha = e.get("sha256")
    if not e.get("file") or not p.is_file(): return "its file is missing"
    if hashlib.sha256(p.read_bytes()).hexdigest() != sha: return "its file changed after it was entered"
    if gate.endswith("*"):
        try: r = json.loads(p.read_text())
        except ValueError: return "its file is not a compare.py result"
        name = gate[:-1]; g = r.get("gates", {}).get(name, {})
        if r.get("evidence") != "measurement": return "the file itself says it is a simulation"
        if g.get("verdict") != "pass": return f"the file says {name}: {g.get('verdict', 'not tested')}"
    return None


def open_gates(stage, state, root=TOP):
    """-> {gate: reason it is still open}"""
    out = {}
    for g in stage["exit"]:
        why = [problem(e, g, root) for e in state.get("passed", []) if e["stage"] == stage["id"] and e["gate"] == g.rstrip("*")]
        if None not in why: out[g] = why[-1] if why else "not tested"
    return out


def start(name, state, stages=None, root=TOP):
    """Returns the stage if it may start. Raises Refused with every reason otherwise."""
    s = stages or read()
    if name not in s: raise Refused(f"no stage {name}; there are: {' '.join(s)}")
    bad = [f"{n}: {g} ({w})" for n in s[name]["needs"] for g, w in open_gates(s[n], state, root).items()]
    if s[name]["usd"][2] and not any(o["stage"] == name and o.get("words") for o in state.get("owner", [])): bad.append(f"{name}: the owner has not said yes to this stage")
    if bad: raise Refused(f"{name} may not start. " + "; ".join(bad))
    return s[name]


def total(names, s, k="usd"): return [round(sum(s[n][k][i] for n in names), 1) for i in range(3)]


def show(state):
    s = read(); run = []; print("stage       USD likely (range)      hours likely (range)   sum so far, likely   may it start?")
    for n, x in s.items():
        run += [n] if n != "openjoint" else []; u, h = x["usd"], x["hours"]; t = total(run, s)[1], total(run, s, "hours")[1]
        try: start(n, state, s); ok = "yes"
        except Refused as e: ok = f"no: {str(e).split('. ', 1)[1][:90]}"
        print(f"{n:<11}{u[1]:>6} ({u[0]}-{u[2]})".ljust(36) + f"{h[1]:>6} ({h[0]}-{h[2]})".ljust(23) + (f"${t[0]:.0f}, {t[1]:.0f} h" if n != "openjoint" else "side branch").ljust(21) + ok)


if __name__ == "__main__": show(json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {})
