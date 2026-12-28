"""Forecast the shipped verifier from two previous trial logs only. No new runs."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from statistics import median


def forecast(folder):
    prior, scheduling = [json.loads((folder / file).read_text(encoding="utf8"))
                         for file in ("metrics.json", "order.json")]
    if prior["count"] != 152 or scheduling["commands"] != prior["commands_sha256"]:
        raise ValueError("Unexpected historical command inventory")
    if prior["trees"]["C"] != scheduling["tree"]:
        raise ValueError("Unexpected historical workload")
    times = []
    for n in range(1, 5):
        runs = [r for r in prior["runs"] if r["phase"] == "main" and r["n"] == n]
        if sorted(r["block"] for r in runs) != [1, 2, 3, 4]:
            raise ValueError("Expected four scaling observations per worker count")
        times.append(median(Fraction(r["elapsed"]) for r in runs))
    pairs = [r for r in scheduling["runs"] if r["phase"] == "pair" and r["n"] == 4]
    elapsed = {(r["block"], r["label"]): r["elapsed"] for r in pairs}
    if len(pairs) != 8 or len(elapsed) != 8:
        raise ValueError("Expected four A/B pairs")
    transfer = median(Fraction(elapsed[i, "B"], elapsed[i, "A"]) for i in range(1, 5))
    f = 2 * times[1] / times[0] - 1
    print(f"Historical effective f {float(f):.12f}, median paired B/A {float(transfer):.12f}")
    print("workers  prior seconds    strict Tn/T1  practical Tn/T1")
    for n, t in enumerate(times, 1):
        strict = f + (1 - f) / n
        empirical = t / times[0] * (transfer if n == 4 else 1)
        print(f"{n:7d}  {float(t/10**9):13.8f}  {float(strict):14.12f}  {float(empirical):16.12f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernels", type=Path, help="Directory containing the historical metrics.json and order.json")
    forecast(parser.parse_args().kernels)
