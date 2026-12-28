"""Replay the shipped verifier's timing log without executing any checks or timers."""
import argparse
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median


HERE = Path(__file__).resolve().parent
MANIFEST = "d3ad9768fef909c55035add9fa708bc537fc41c7f7e0b4089940f34c0a597026"
HISTORY = {
    "metrics.json": "d1659f6632defa924ba3fb91008d6c3180091f5faebd4c3214791d38715c3b75",
    "order.json": "af592f2c6cbe933ff8a4f21336a58bd1ad71be4c03bb5b768bc62b740b0a29b7",
}
VERSIONS = dict(system="Windows", python="3.12.14", node="24.15.0",
                playwright="1.62.1", chromium="159.0.8154.113")
BLOCKS = ("1243", "2314", "3421", "4132")
N = range(1, 5)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def historical(folder):
    """Reconstruct the two forecasts using only the pinned 152-command trials."""
    for name, expected in HISTORY.items():
        require(digest(folder/name) == expected, "Historical file changed: " + name)
    sweep, trial = (json.loads((folder/name).read_bytes()) for name in HISTORY)
    require(sweep["count"] == 152 and sweep["commands_sha256"] == trial["commands"]
            and sweep["trees"]["C"] == trial["tree"], "Different historical workloads")
    values = {n: [F(r["elapsed"]) for r in sweep["runs"]
                  if r["phase"] == "main" and r["tree"] == "C" and r["n"] == n] for n in N}
    require(all(len(v) == 4 for v in values.values()), "Incomplete historical sweep")
    h = {n: median(v) for n, v in values.items()}
    pairs = {(r["block"], r["label"]): r["elapsed"] for r in trial["runs"]
             if r["phase"] == "pair" and r["n"] == 4}
    scale = median(F(pairs[b, "B"], pairs[b, "A"]) for b in N)
    f = 2*h[2]/h[1] - 1
    print(f"Historical f {float(f):.12f}, paired B/A {float(scale):.12f}")
    return {"fixed": {n: f+(1-f)/n for n in N},
            "transfer": {n: h[n]/h[1]*(scale if n == 4 else 1) for n in N}}


def verify(log):
    body = {k: v for k, v in log.items() if k != "digest"}
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    require(log["format"] == "shipping-1" and log["digest"] == sha256(encoded).hexdigest(),
            "Wrong format or digest")
    require(log["plan_sha256"] == digest(HERE/"Plan.md")
            and log["runner_sha256"] == digest(HERE/"measure.py")
            and log["manifest_sha256"] == MANIFEST, "Plan, runner or release manifest changed")
    require(all(log["runtime"].get(k) == v for k, v in VERSIONS.items()), "Runtime mismatch")
    start, end = (datetime.fromisoformat(log[k]) for k in ("start", "end"))
    require(end > start, "Invalid time span")
    design = [(0, 4)] + [(b, int(n)) for b, order in enumerate(BLOCKS, 1) for n in order]
    runs = log["runs"]
    require(len(runs) == len(design), "Wrong number of runs")
    output = runs[0]["output_sha256"]
    require(re.fullmatch("[a-f0-9]{64}", output), "Invalid output digest")
    times = {b: {} for b in N}
    for r, (b, n) in zip(runs, design, strict=True):
        require(all(type(r[k]) is int for k in ("block", "workers", "elapsed_ns", "commands", "tests"))
                and r["elapsed_ns"] > 0 and (r["block"], r["workers"]) == (b, n), "Run order or time")
        require(r["commands"] == 166 and r["tests"] == 256 and r["output_sha256"] == output,
                "Different command, test or output results")
        if b:
            times[b][n] = F(r["elapsed_ns"], 10**9)
    require(sum(r["elapsed_ns"] for r in runs) <= ((end-start).total_seconds()+1)*10**9,
            "Sequential runs exceed recorded span")
    print("PASS one warm-up and 16 measured runs with matching output and 166 commands, 256 tests each.")
    return times


def stats(times, forecasts, skip=None):
    samples = {n: [times[b][n] for b in N if b != skip] for n in N}
    t = {n: median(v) for n, v in samples.items()}
    best = ",".join(str(n) for n in N if t[n] == min(t.values()))
    f = 2*t[2]/t[1] - 1
    models = {**forecasts, "refit": {n: f+(1-f)/n for n in (3, 4)}}
    if not skip:
        print("n  min_s  median_s  max_s  speedup  efficiency  saving_vs_previous  equivalent_f")
        for n in N:
            v = samples[n]
            speed = t[1]/t[n]
            detail = (f"{float(t[n-1]-t[n]):+.5f}s {float(1-t[n]/t[n-1]):+.3%} "
                      f"{float((n*t[n]/t[1]-1)/(n-1)):.8f}" if n > 1 else "- -")
            print(n, f"{float(min(v)):.5f} {float(t[n]):.5f} {float(max(v)):.5f}",
                  f"{float(speed):.5f}x {float(speed/n):.3%}", detail)
        print(f"Fastest median at {best} workers. Refit f {float(f):.9f}.")
        print("model  n  forecast_s  signed_error  within_10_percent")
    summary = []
    for name, ratios in models.items():
        hits = 0
        held_out = sorted(k for k in ratios if k > 1)
        for n in held_out:
            pred = ratios[n] * t[1]
            err = pred/t[n] - 1
            ok = abs(err) <= F(1, 10)
            hits += ok
            if not skip:
                print(name, n, f"{float(pred):.5f} {float(err):+.3%}", ok)
        summary.append(f"{name} {hits}/{len(held_out)}")
    label = f"Omit block {skip}" if skip else "All blocks"
    print(f"{label}, fastest {best}, 4-worker speedup {float(t[1]/t[4]):.4f}x, within 10%: "
          + ", ".join(summary))


def check(path):
    forecasts = historical(HERE.parent/"kernels")
    times = verify(json.loads(path.read_bytes()))
    for b, t in times.items():
        print(f"Block {b} order {BLOCKS[b-1]}, T1/Tn (n=1..4)",
              " ".join(f"{float(t[1]/t[n]):.5f}" for n in N))
    stats(times, forecasts)
    for b in N:
        stats(times, forecasts, b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, nargs="?", default=HERE/"times.json")
    check(parser.parse_args().log)
