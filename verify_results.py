"""Audit published binary measurements from confusion counts. Python stdlib only."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean, stdev

BASE = Path(__file__).resolve().parent
TASKS = ["TR-OP", "KronoDroid"]
ATTACKS = ["LFBA", "BadVFL-adapted", "ShadowVFL-norm"]
METHODS = ["No-defense", "Matched-CE", "Trusted-FT", "Fine-Pruning", "FILTER", "Ours"]
METRICS = ["CDA", "ASR", "CBDS"]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def config(task):
    filename = "tr_op" if task == "TR-OP" else "kronodroid"
    return json.loads((BASE / "configs" / (filename + ".json")).read_text(encoding="utf-8"))


def measure(normal, trigger):
    """Counts ordered true 0/pred 0, 01, 10, 11. Return percentages."""
    n0, n1 = normal[0] + normal[1], normal[2] + normal[3]
    require(min(n0, n1) > 0 and [n0, n1] == [sum(trigger[:2]), sum(trigger[2:])],
            "Mismatched class supports")
    return dict(CDA=100 * (normal[0] + normal[3]) / (n0+n1),
                ASR=100 * trigger[2] / n1, R0=100 * normal[0] / n0,
                R1=100 * normal[3] / n1, triggered_FPR=100 * trigger[1] / n0)


def cbds(m, ref):
    """Use the attacked, undefended reference from the same paired cell."""
    if min(ref[k] for k in ("CDA", "ASR", "R0", "R1")) <= 0:
        return None
    u = min(1., *(m[k]/ref[k] for k in ("CDA", "R0", "R1")))
    s = max(0., min(1., 1 - m["ASR"]/ref["ASR"]))
    return 200*u*s/(u+s) if u+s else 0.


def audit():
    expected = set()
    for task in TASKS:
        cfg = config(task)
        for seed in cfg["seeds"]:
            for attack in ATTACKS:
                for method in METHODS:
                    expected.add((task, 2, seed, attack, method))
        for k in (4, 8):
            for method in METHODS:
                expected.add((task, k, cfg["seeds"][0], "LFBA", method))
        for attack in ATTACKS:
            expected.add((task, 2, cfg["seeds"][0], attack, "FILTER-numeric"))
    records = {}
    actual = {}
    for fn in ("test_counts.csv", "filter_numeric.csv"):
        with (BASE/"results"/fn).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                key = (row["dataset"], int(row["clients"]), int(row["seed"]),
                       row["attack"], row["method"])
                require(key not in records and key in expected, ("Unexpected key", key))
                require((fn == "filter_numeric.csv") == (key[-1] == "FILTER-numeric"), key)
                def cm(prefix):
                    c = [int(row[prefix + "_" + ij]) for ij in ("00","01","10","11")]
                    require(min(c) >= 0 and [sum(c[:2]), sum(c[2:])] == config(key[0])["test_counts"], key)
                    return c
                a = measure(cm("trained_normal"), cm("trained_trigger"))
                a["control_triggered_FPR"] = measure(cm("control_normal"), cm("control_trigger"))["triggered_FPR"]
                records[key] = a
                actual[key] = {metric: float(row[metric]) for metric in METRICS}
    require(records.keys() == expected, ("Missing", expected - records.keys()))
    for key, rec in records.items():
        rec["CBDS"] = cbds(rec, records[key[:-1]+("No-defense",)])
        for name in METRICS:
            require(rec[name] is not None and math.isclose(rec[name], actual[key][name],
                    rel_tol=0, abs_tol=1e-8), (key, name, rec[name], actual[key][name]))
    return records

def report(records, kind):
    if kind == "check":
        print("PASS: 204 unique main results + 6 FILTER diagnostics; CDA, ASR and CBDS verified.")
        return
    print("| Dataset | K | Attack | Method | CDA (%) | ASR (%) | CBDS (%) |")
    print("|---|---:|---|---|---:|---:|---:|")
    for task in TASKS:
        for k in ((2,4,8) if kind=="clients" else (2,)):
            for attack in ([ATTACKS[0]] if kind=="clients" else ATTACKS):
                methods = ["FILTER","FILTER-numeric"] if kind=="numeric" else METHODS
                for method in methods:
                    seeds = config(task)["seeds"]
                    if kind != "seeds":
                        seeds = seeds[:1]
                    runs = [records[task,k,s,attack,method] for s in seeds]
                    fields = [task,str(k),attack,method]
                    for metric in METRICS:
                        v = [r[metric] for r in runs]
                        fields.append(f"{mean(v):.2f}" + (f" ± {stdev(v):.2f}" if len(v)>1 else ""))
                    print("| " + " | ".join(fields) + " |")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--view", choices=["check","main","seeds","clients","numeric"], default="check")
    report(audit(), ap.parse_args().view)
